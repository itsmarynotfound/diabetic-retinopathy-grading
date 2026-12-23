"""Read-only preflight for the frozen APTOS experiment matrix.

Checks study metadata/image availability, accelerator visibility, and cached
pretrained checkpoints. It does not download weights, create outputs, or train.
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import timm
import torch
from torchvision import models


ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "configs/aptos_baselines.json"


def cached_url(url: str | None, checkpoint_dir: Path) -> bool:
    if not url:
        return False
    filename = url.rsplit("/", 1)[-1].split("?", 1)[0]
    return (checkpoint_dir / filename).is_file()


def main() -> int:
    config = json.loads(CONFIG_PATH.read_text())
    metadata_path = ROOT / config["data"]["metadata"]
    issues: list[str] = []
    print("DR experiment readiness (read-only)")
    print(f"Python torch: {torch.__version__}; CUDA: {torch.cuda.is_available()}; MPS: {torch.backends.mps.is_available()}")

    if not metadata_path.is_file():
        issues.append(f"Missing metadata: {metadata_path}")
    else:
        data = pd.read_csv(metadata_path)
        required_columns = {"image_path", "label", "split", "dataset"}
        missing_columns = required_columns - set(data.columns)
        if missing_columns:
            issues.append(f"Metadata is missing required columns: {sorted(missing_columns)}")
        else:
            invalid_labels = ~data["label"].isin(range(config["data"]["num_classes"]))
            if invalid_labels.any():
                issues.append(f"Metadata contains {int(invalid_labels.sum())} labels outside the configured class range")
            duplicate_paths = data.duplicated(["dataset", "image_path"])
            if duplicate_paths.any():
                issues.append(f"Metadata contains {int(duplicate_paths.sum())} repeated dataset/image paths")

        for split, expected in (
            (config["data"]["train_split"], config["data"]["expected_train_images"]),
            (config["data"]["validation_split"], config["data"]["expected_validation_images"]),
        ):
            subset = data[(data.dataset == config["data"]["dataset"]) & (data.split == split)]
            absent = sum(not Path(path).is_file() for path in subset.image_path)
            print(f"APTOS {split}: {len(subset)}/{expected}; missing images: {absent}")
            if len(subset) != expected or absent:
                issues.append(f"APTOS {split} count or image availability mismatch")

        for dataset, specification in config["evaluation"]["datasets"].items():
            subset = data[(data.dataset == dataset) & (data.split == specification["split"])]
            absent = sum(not Path(path).is_file() for path in subset.image_path)
            expected = specification["expected_images"]
            print(f"Evaluation {dataset}/{specification['split']}: {len(subset)}/{expected}; missing images: {absent}")
            if len(subset) != expected or absent:
                issues.append(f"Evaluation {dataset}/{specification['split']} count or image availability mismatch")

    checkpoint_dir = Path(torch.hub.get_dir()) / "checkpoints"
    weights = models.EfficientNet_B0_Weights.IMAGENET1K_V1
    weight_status = {
        "efficientnet_b0": cached_url(weights.url, checkpoint_dir),
    }
    for key in ("deit_small", "coatnet_0"):
        model = config["models"][key]
        model_name, tag = model["weights"].split(".", 1)
        pretrained = timm.get_pretrained_cfg(model_name, tag)
        weight_status[key] = bool(pretrained and cached_url(pretrained.url, checkpoint_dir))
    dinov2_cache = list(checkpoint_dir.glob("*dinov2*")) if checkpoint_dir.exists() else []
    weight_status["dinov2_linear_probe"] = bool(dinov2_cache)

    for model, available in weight_status.items():
        print(f"Cached pretrained weights {model}: {'yes' if available else 'no'}")
        if not available:
            issues.append(f"Pretrained weights are not cached: {model}")

    accelerator = torch.cuda.is_available() or torch.backends.mps.is_available()
    if not accelerator:
        issues.append("No CUDA/MPS accelerator is visible; the 19-run matrix would use CPU")

    if issues:
        print("READY: no")
        for issue in issues:
            print(f"BLOCKER: {issue}")
        print("No weights were downloaded and no experiment was started.")
        return 1
    print("READY: yes; the full 19-run matrix can be launched.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
