"""EfficientNet-B0/DeiT-S fusion model and CORAL utilities for five-grade DR."""

from __future__ import annotations

import math

import timm
import torch
import torch.nn as nn
import torch.nn.functional as functional
from torchvision import models


NUM_GRADES = 5
NUM_THRESHOLDS = NUM_GRADES - 1


def coral_targets(labels: torch.Tensor) -> torch.Tensor:
    thresholds = torch.arange(1, NUM_GRADES, device=labels.device)
    return (labels.unsqueeze(1) >= thresholds.unsqueeze(0)).to(torch.float32)


def coral_loss(logits: torch.Tensor, labels: torch.Tensor) -> torch.Tensor:
    """Standard equal-importance CORAL BCE over cumulative grade thresholds."""
    targets = coral_targets(labels)
    return functional.binary_cross_entropy_with_logits(logits, targets, reduction="mean")


def coral_probabilities(logits: torch.Tensor) -> torch.Tensor:
    """Convert rank-monotone P(y > k) logits into a five-grade distribution."""
    exceedance = torch.sigmoid(logits)
    probabilities = torch.cat(
        (
            1.0 - exceedance[:, :1],
            exceedance[:, :-1] - exceedance[:, 1:],
            exceedance[:, -1:],
        ),
        dim=1,
    ).clamp_min(0.0)
    return probabilities / probabilities.sum(dim=1, keepdim=True).clamp_min(1e-12)


def coral_prediction(logits: torch.Tensor) -> torch.Tensor:
    """Decode the ordinal grade as the count of exceeded thresholds at 0.5."""
    return (torch.sigmoid(logits) >= 0.5).sum(dim=1)


def _inverse_softplus(value: float) -> float:
    return math.log(math.expm1(value))


class CoralHead(nn.Module):
    """Shared CORAL score with explicitly ordered threshold biases."""

    def __init__(self, input_dim: int, grade_counts: list[int] | None = None):
        super().__init__()
        self.shared_score = nn.Linear(input_dim, 1, bias=False)
        self.raw_thresholds = nn.Parameter(torch.zeros(NUM_THRESHOLDS))
        if grade_counts is not None:
            if len(grade_counts) != NUM_GRADES or min(grade_counts) < 1:
                raise ValueError("CORAL bias initialization requires positive counts for all five grades")
            counts = torch.tensor(grade_counts, dtype=torch.float64)
            cumulative = torch.stack([counts[index + 1 :].sum() for index in range(NUM_THRESHOLDS)])
            probabilities = (cumulative / counts.sum()).clamp(1e-5, 1.0 - 1e-5)
            desired_bias = torch.logit(probabilities).tolist()
            initial = [desired_bias[0]]
            for index in range(1, NUM_THRESHOLDS):
                gap = max(desired_bias[index - 1] - desired_bias[index], 1e-5)
                initial.append(_inverse_softplus(gap))
            with torch.no_grad():
                self.raw_thresholds.copy_(torch.tensor(initial, dtype=self.raw_thresholds.dtype))

    def ordered_bias(self) -> torch.Tensor:
        base = self.raw_thresholds[:1]
        if NUM_THRESHOLDS == 1:
            return base
        gaps = functional.softplus(self.raw_thresholds[1:])
        offsets = torch.cat((gaps.new_zeros(1), torch.cumsum(gaps, dim=0)))
        return base - offsets

    def forward(self, features: torch.Tensor) -> torch.Tensor:
        return self.shared_score(features) + self.ordered_bias().unsqueeze(0)


class HybridDRGrader(nn.Module):
    """EfficientNet/DeiT grader with selectable fusion and CORAL/CE output."""

    def __init__(
        self,
        cnn_backbone: nn.Module,
        vit_backbone: nn.Module,
        grade_counts: list[int],
        fusion_type: str = "cross_attention",
        loss_type: str = "coral",
    ):
        super().__init__()
        if fusion_type not in {"cross_attention", "late"}:
            raise ValueError(f"Unsupported fusion type: {fusion_type}")
        if loss_type not in {"coral", "cross_entropy", "weighted_cross_entropy"}:
            raise ValueError(f"Unsupported output/loss type: {loss_type}")
        self.cnn_backbone = cnn_backbone
        self.vit_backbone = vit_backbone
        self.fusion_type = fusion_type
        self.loss_type = loss_type
        self.output_type = "coral_threshold_logits" if loss_type == "coral" else "categorical_logits"
        self.cnn_projection = nn.Conv2d(1280, 256, kernel_size=1, bias=False)
        self.vit_projection = nn.Linear(384, 256)
        if fusion_type == "cross_attention":
            self.cross_attention = nn.MultiheadAttention(256, 8, batch_first=True)
            self.fusion_norm = nn.LayerNorm(256)
            self.fusion_ffn = nn.Sequential(
                nn.Linear(256, 512), nn.GELU(), nn.Dropout(0.1), nn.Linear(512, 256)
            )
            self.output_norm = nn.LayerNorm(256)
        else:
            self.late_fusion = nn.Sequential(
                nn.Linear(512, 256), nn.GELU(), nn.Dropout(0.1), nn.LayerNorm(256)
            )
        if loss_type == "coral":
            self.output_head = CoralHead(256, grade_counts)
        else:
            self.output_head = nn.Linear(256, NUM_GRADES)

    def forward(self, images: torch.Tensor) -> torch.Tensor:
        cnn_map = self.cnn_backbone(images)
        vit_tokens = self.vit_backbone.forward_features(images)
        if vit_tokens.ndim != 3 or vit_tokens.shape[1] < 2:
            raise RuntimeError(f"Expected DeiT patch tokens; got shape {tuple(vit_tokens.shape)}")
        if self.fusion_type == "cross_attention":
            cnn_tokens = self.cnn_projection(cnn_map).flatten(2).transpose(1, 2)
            vit_patches = self.vit_projection(vit_tokens[:, 1:, :])
            attended, _ = self.cross_attention(
                cnn_tokens, vit_patches, vit_patches, need_weights=False
            )
            fused_tokens = self.fusion_norm(cnn_tokens + attended)
            fused_tokens = self.output_norm(fused_tokens + self.fusion_ffn(fused_tokens))
            fused_features = fused_tokens.mean(dim=1)
        else:
            cnn_features = self.cnn_projection(cnn_map).mean(dim=(2, 3))
            vit_features = self.vit_projection(vit_tokens[:, 0, :])
            fused_features = self.late_fusion(torch.cat((cnn_features, vit_features), dim=1))
        return self.output_head(fused_features)


def create_hybrid(model_config: dict, grade_counts: list[int], pretrained: bool):
    weight_name = model_config.get("cnn_weights", "").rsplit(".", maxsplit=1)[-1]
    if weight_name not in models.EfficientNet_B0_Weights.__members__:
        raise ValueError(f"Unsupported configured EfficientNet-B0 weights: {weight_name}")
    cnn_weights = models.EfficientNet_B0_Weights[weight_name]
    cnn_full = models.efficientnet_b0(weights=cnn_weights if pretrained else None)
    cnn_backbone = cnn_full.features

    vit_name, vit_tag = model_config["vit_weights"].split(".", maxsplit=1)
    if vit_name != model_config["vit_architecture"]:
        raise ValueError("Configured DeiT-S weight tag and architecture do not match")
    vit_cfg = timm.get_pretrained_cfg(model_config["vit_architecture"], vit_tag)
    if vit_cfg is None:
        raise ValueError(f"Unknown DeiT-S pretrained tag: {model_config['vit_weights']}")
    vit_backbone = timm.create_model(
        model_config["vit_architecture"],
        pretrained=pretrained,
        pretrained_cfg=vit_tag,
        num_classes=0,
    )

    model = HybridDRGrader(
        cnn_backbone,
        vit_backbone,
        grade_counts,
        fusion_type=model_config.get("fusion_type", "cross_attention"),
        loss_type=model_config.get("loss_type", "coral"),
    )
    sources = {
        "cnn": {
            "backend": "torchvision",
            "architecture": "efficientnet_b0",
            "weight_enum": str(cnn_weights),
            "weight_url": cnn_weights.url,
            "input_size": list(cnn_weights.transforms().crop_size),
            "mean": list(cnn_weights.transforms().mean),
            "std": list(cnn_weights.transforms().std),
        },
        "vit": {
            "backend": "timm",
            "architecture": model_config["vit_architecture"],
            "tag": vit_cfg.tag,
            "url": vit_cfg.url,
            "hf_hub_id": vit_cfg.hf_hub_id,
            "input_size": list(vit_cfg.input_size),
            "mean": list(vit_cfg.mean),
            "std": list(vit_cfg.std),
            "license": vit_cfg.license,
        },
    }
    return model, sources


def create_pretrained_hybrid(model_config: dict, grade_counts: list[int]):
    return create_hybrid(model_config, grade_counts, pretrained=True)
