"""Frozen DINOv2 ViT-S/14 encoder with an APTOS-trained linear head."""

from __future__ import annotations

import hashlib
from pathlib import Path

import torch
from torch import nn


class FrozenDINOv2LinearProbe(nn.Module):
    output_type = "categorical_logits"

    def __init__(self, backbone: nn.Module, num_classes: int):
        super().__init__()
        self.backbone = backbone
        self.head = nn.Linear(384, num_classes)
        for parameter in self.backbone.parameters():
            parameter.requires_grad_(False)
        self.backbone.eval()

    def train(self, mode: bool = True):
        super().train(mode)
        self.backbone.eval()
        return self

    def forward(self, images: torch.Tensor) -> torch.Tensor:
        with torch.no_grad():
            features = self.backbone.forward_features(images)["x_norm_clstoken"]
        return self.head(features)


def _state_sha256(state_dict: dict[str, torch.Tensor]) -> str:
    digest = hashlib.sha256()
    for name, tensor in sorted(state_dict.items()):
        digest.update(name.encode())
        digest.update(tensor.detach().cpu().contiguous().numpy().tobytes())
    return digest.hexdigest()


def create_dinov2_probe(model_config: dict, num_classes: int):
    hub_repo = model_config["hub_repo"]
    code_revision = model_config["code_revision"]
    hub_model = model_config["hub_model"]
    # Keep PyTorch Hub's trust list and source cache inside the project. The
    # managed local runtime cannot write to the user's ~/.cache directory.
    hub_cache_dir = Path(__file__).resolve().parents[1] / "data" / "cache" / "torch_hub"
    hub_cache_dir.mkdir(parents=True, exist_ok=True)
    torch.hub.set_dir(str(hub_cache_dir))
    backbone = torch.hub.load(
        f"{hub_repo}:{code_revision}", hub_model, pretrained=True, trust_repo=True
    )
    if getattr(backbone, "embed_dim", None) != 384:
        raise ValueError("Configured DINOv2 model is not ViT-S/14 (384-dimensional CLS token)")
    source = {
        "backend": "dinov2",
        "hub_repo": hub_repo,
        "code_revision": code_revision,
        "hub_model": hub_model,
        "pretrained_weights": "official DINOv2 pretrained backbone via PyTorch Hub",
        "backbone_state_sha256": _state_sha256(backbone.state_dict()),
        "input_size": [model_config["input_size"], model_config["input_size"]],
        "mean": model_config["mean"],
        "std": model_config["std"],
        "feature": "x_norm_clstoken",
        "pretraining_note": "LVD-142M web-curated pretraining; exact overlap with retinal evaluation sets cannot be ruled out",
    }
    return FrozenDINOv2LinearProbe(backbone, num_classes), source
