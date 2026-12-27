"""Reproducible APTOS trainer for ImageNet-initialized models and ablations.

This runner trains one model/seed at a time and uses only the fixed APTOS
train/validation partitions. It deliberately does not evaluate the held-out
APTOS test set or any external dataset; use the evaluation stage after the
training protocol has been frozen.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import random
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import timm
import torch
import torch.nn as nn
import torch.optim as optim
import torchvision
from PIL import Image
from sklearn.metrics import accuracy_score, cohen_kappa_score, f1_score
from torch.utils.data import DataLoader, Dataset
from torchvision import models, transforms


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CONFIG = ROOT / "configs/aptos_baselines.json"
sys.path.insert(0, str(ROOT))

from models.hybrid_coral import (
    coral_loss,
    coral_prediction,
    coral_probabilities,
    create_pretrained_hybrid,
)


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for block in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def canonical_json_hash(value: dict) -> str:
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(encoded).hexdigest()


def manifest_hash(dataframe: pd.DataFrame) -> str:
    rows = dataframe[["image_path", "label"]].copy()
    rows["image_id"] = rows["image_path"].map(lambda item: Path(item).name)
    rows["file_sha256"] = rows["image_path"].map(
        lambda item: sha256_file(Path(item))
    )
    payload = rows[["image_id", "label", "file_sha256"]].sort_values(
        "image_id"
    ).to_csv(index=False)
    return hashlib.sha256(payload.encode()).hexdigest()


def set_seed(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
    torch.use_deterministic_algorithms(True, warn_only=True)


def choose_device() -> torch.device:
    if torch.cuda.is_available():
        return torch.device("cuda")
    if torch.backends.mps.is_available():
        return torch.device("mps")
    return torch.device("cpu")


class FundusDataset(Dataset):
    def __init__(self, records: pd.DataFrame, transform):
        self.records = records.reset_index(drop=True)
        self.transform = transform

    def __len__(self):
        return len(self.records)

    def __getitem__(self, index):
        row = self.records.iloc[index]
        image_path = Path(row["image_path"])
        with Image.open(image_path) as source:
            image = source.convert("RGB")
        return self.transform(image), int(row["label"])


def build_model(model_config: dict, num_classes: int, grade_counts: list[int]):
    if not model_config.get("pretrained", False):
        raise ValueError("This runner requires ImageNet-pretrained model weights.")

    if model_config["backend"] == "hybrid":
        model, pretrained_source = create_pretrained_hybrid(model_config, grade_counts)
    elif model_config["backend"] == "dinov2":
        from models.dinov2_probe import create_dinov2_probe

        model, pretrained_source = create_dinov2_probe(model_config, num_classes)
    elif model_config["backend"] == "torchvision":
        if model_config["architecture"] != "efficientnet_b0":
            raise ValueError(f"Unsupported torchvision model: {model_config['architecture']}")
        weight_name = model_config["weights"].rsplit(".", maxsplit=1)[-1]
        weights = getattr(models.EfficientNet_B0_Weights, weight_name)
        model = models.efficientnet_b0(weights=weights)
        model.classifier[1] = nn.Linear(model.classifier[1].in_features, num_classes)
        pretrained_source = {
            "backend": "torchvision",
            "architecture": model_config["architecture"],
            "weight_enum": str(weights),
            "weight_url": weights.url,
            "input_size": list(weights.transforms().crop_size),
            "mean": list(weights.transforms().mean),
            "std": list(weights.transforms().std),
        }
    elif model_config["backend"] == "timm":
        weight_model, weight_tag = model_config["weights"].split(".", maxsplit=1)
        if weight_model != model_config["architecture"]:
            raise ValueError(
                f"Configured pretrained weights {model_config['weights']} do not match "
                f"architecture {model_config['architecture']}"
            )
        pretrained_cfg = timm.get_pretrained_cfg(model_config["architecture"], weight_tag)
        if pretrained_cfg is None:
            raise ValueError(f"Unknown pretrained tag: {model_config['weights']}")
        model = timm.create_model(
            model_config["architecture"],
            pretrained=True,
            pretrained_cfg=weight_tag,
            num_classes=num_classes,
        )
        pretrained_source = {
            "backend": "timm",
            "architecture": model_config["architecture"],
            "tag": pretrained_cfg.tag,
            "url": pretrained_cfg.url,
            "hf_hub_id": pretrained_cfg.hf_hub_id,
            "input_size": list(pretrained_cfg.input_size),
            "mean": list(pretrained_cfg.mean),
            "std": list(pretrained_cfg.std),
            "license": pretrained_cfg.license,
        }
    else:
        raise ValueError(f"Unsupported model backend: {model_config['backend']}")

    return model, pretrained_source


def calculate_metrics(labels: list[int], predictions: list[int]) -> dict:
    return {
        "accuracy": float(accuracy_score(labels, predictions)),
        "qwk": float(cohen_kappa_score(labels, predictions, weights="quadratic")),
        "macro_f1": float(f1_score(labels, predictions, average="macro", zero_division=0)),
    }


def run_epoch(model, loader, device, criterion, output_type, optimizer=None):
    training = optimizer is not None
    model.train(training)
    losses = []
    all_labels = []
    all_predictions = []

    with torch.set_grad_enabled(training):
        for images, labels in loader:
            images = images.to(device)
            labels = labels.to(device)
            if training:
                optimizer.zero_grad(set_to_none=True)

            logits = model(images)
            if output_type == "coral_threshold_logits":
                loss = coral_loss(logits, labels)
                predictions = coral_prediction(logits)
            else:
                loss = criterion(logits, labels)
                predictions = logits.detach().argmax(dim=1)

            if training:
                loss.backward()
                optimizer.step()

            losses.append(float(loss.detach().cpu()) * len(labels))
            all_labels.extend(labels.detach().cpu().tolist())
            all_predictions.extend(predictions.detach().cpu().tolist())

    metrics = calculate_metrics(all_labels, all_predictions)
    metrics["loss"] = float(sum(losses) / len(loader.dataset))
    return metrics


@torch.no_grad()
def export_predictions(model, loader, records: pd.DataFrame, device, output_path: Path, output_type: str) -> None:
    model.eval()
    all_logits = []
    all_labels = []
    for images, labels in loader:
        logits = model(images.to(device))
        all_logits.append(logits.detach().cpu())
        all_labels.extend(labels.tolist())

    logits = torch.cat(all_logits)
    if output_type == "coral_threshold_logits":
        probabilities = coral_probabilities(logits).numpy()
        predictions = coral_prediction(logits).numpy()
    else:
        probabilities = logits.softmax(dim=1).numpy()
        predictions = probabilities.argmax(axis=1)
    output = pd.DataFrame({
        "image_id": records["image_path"].map(lambda value: Path(value).name).to_list(),
        "true_grade": all_labels,
        "predicted_grade": predictions,
        "confidence": probabilities[np.arange(len(predictions)), predictions],
    })
    for grade in range(probabilities.shape[1]):
        output[f"probability_grade_{grade}"] = probabilities[:, grade]
    output.to_csv(output_path, index=False)


def load_records(config: dict) -> tuple[pd.DataFrame, pd.DataFrame]:
    metadata_path = ROOT / config["data"]["metadata"]
    if not metadata_path.is_file():
        raise FileNotFoundError(metadata_path)
    metadata = pd.read_csv(metadata_path)
    required = {"image_path", "label", "split", "dataset"}
    missing = required.difference(metadata.columns)
    if missing:
        raise ValueError(f"Metadata is missing columns: {sorted(missing)}")

    aptos = metadata[metadata["dataset"] == config["data"]["dataset"]].copy()
    train = aptos[aptos["split"] == config["data"]["train_split"]].copy()
    validation = aptos[aptos["split"] == config["data"]["validation_split"]].copy()

    expected_train = config["data"]["expected_train_images"]
    expected_validation = config["data"]["expected_validation_images"]
    if len(train) != expected_train or len(validation) != expected_validation:
        raise ValueError(
            f"Unexpected APTOS split sizes: train={len(train)} (expected {expected_train}), "
            f"validation={len(validation)} (expected {expected_validation})"
        )
    if set(train["image_path"]) & set(validation["image_path"]):
        raise ValueError("APTOS train and validation contain overlapping image paths")
    for split_name, records in (("train", train), ("validation", validation)):
        if records["label"].isna().any() or not records["label"].isin(range(5)).all():
            raise ValueError(f"Invalid labels in APTOS {split_name} split")
        missing_images = [path for path in records["image_path"] if not Path(path).is_file()]
        if missing_images:
            raise FileNotFoundError(f"{len(missing_images)} APTOS {split_name} images are missing")
    return train, validation


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    parser.add_argument("--model", required=True)
    parser.add_argument("--seed", required=True, type=int)
    parser.add_argument(
        "--resume-run-dir", type=Path,
        help="Resume an interrupted run directory from its latest complete epoch checkpoint.",
    )
    args = parser.parse_args()

    config_path = args.config if args.config.is_absolute() else ROOT / args.config
    config = json.loads(config_path.read_text())
    if args.model not in config["models"]:
        raise ValueError(f"Model {args.model} is not defined in {config_path}")
    model_config = config["models"][args.model]
    allowed_seeds = model_config.get("seeds", config["training"]["seeds"])
    if args.seed not in allowed_seeds:
        raise ValueError(f"Seed {args.seed} is not in the config seed list")
    if config["training"].get("amp", False):
        raise ValueError("AMP is not implemented in this runner; use amp=false for recorded runs")

    set_seed(args.seed)
    device = choose_device()
    train_records, validation_records = load_records(config)
    train_config = config["training"]
    size = train_config["image_size"]
    counts = train_records["label"].value_counts().reindex(range(5), fill_value=0).to_numpy()
    if (counts == 0).any():
        raise ValueError(f"Training split is missing a grade: {counts.tolist()}")
    class_weights = len(train_records) / (len(counts) * counts.astype(np.float32))
    model, pretrained_source = build_model(
        model_config, config["data"]["num_classes"], counts.tolist()
    )
    output_type = model_config.get("output_type", "categorical_logits")
    if model_config["backend"] == "hybrid":
        input_mean = pretrained_source["cnn"]["mean"]
        input_std = pretrained_source["cnn"]["std"]
        if input_mean != pretrained_source["vit"]["mean"] or input_std != pretrained_source["vit"]["std"]:
            raise ValueError("Hybrid backbones have incompatible pretrained input normalization")
    elif model_config["backend"] == "dinov2":
        input_mean = pretrained_source["mean"]
        input_std = pretrained_source["std"]
        size = model_config["input_size"]
    else:
        input_mean = pretrained_source["mean"]
        input_std = pretrained_source["std"]

    train_transform = transforms.Compose([
        transforms.Resize((size, size)),
        transforms.RandomHorizontalFlip(p=train_config["horizontal_flip_probability"]),
        transforms.RandomRotation(degrees=train_config["rotation_degrees"]),
        transforms.ToTensor(),
        transforms.Normalize(input_mean, input_std),
    ])
    eval_transform = transforms.Compose([
        transforms.Resize((size, size)),
        transforms.ToTensor(),
        transforms.Normalize(input_mean, input_std),
    ])

    generator = torch.Generator().manual_seed(args.seed)
    train_loader = DataLoader(
        FundusDataset(train_records, train_transform),
        batch_size=train_config["batch_size"],
        shuffle=True,
        num_workers=0,
        generator=generator,
    )
    validation_loader = DataLoader(
        FundusDataset(validation_records, eval_transform),
        batch_size=train_config["batch_size"],
        shuffle=False,
        num_workers=0,
    )

    criterion = None
    class_weighting = model_config.get(
        "class_weighting",
        "inverse_frequency" if output_type == "categorical_logits" else "none",
    )
    if output_type == "categorical_logits":
        if class_weighting == "inverse_frequency":
            criterion_weights = torch.tensor(class_weights, dtype=torch.float32, device=device)
        elif class_weighting == "none":
            criterion_weights = None
        else:
            raise ValueError(f"Unsupported class weighting policy: {class_weighting}")
        criterion = nn.CrossEntropyLoss(
            weight=criterion_weights
        )

    model.to(device)
    optimizer = optim.AdamW(
        model.parameters(),
        lr=train_config["learning_rate"],
        weight_decay=train_config["weight_decay"],
    )

    frozen_config = {
        "config": config,
        "selected_model": args.model,
        "seed": args.seed,
    }
    config_hash = canonical_json_hash(frozen_config)
    resume_events = []
    if args.resume_run_dir:
        run_dir = args.resume_run_dir if args.resume_run_dir.is_absolute() else ROOT / args.resume_run_dir
        run_dir = run_dir.resolve()
        expected_root = (ROOT / config["output_dir"]).resolve()
        if run_dir.parent != expected_root:
            raise ValueError(f"Resume directory must be a direct child of {expected_root}")
        run_id = run_dir.name
        run_config_path = run_dir / "config.json"
        history_path = run_dir / "training_history.csv"
        if not run_config_path.is_file() or not history_path.is_file():
            raise FileNotFoundError("Resume directory must contain config.json and training_history.csv")
        saved_frozen_config = json.loads(run_config_path.read_text())
        if saved_frozen_config != frozen_config:
            raise ValueError("Resume config/model/seed does not match the current frozen configuration")
        metadata_path = run_dir / "run_metadata.json"
        if metadata_path.exists():
            raise FileExistsError("This run already has final metadata and cannot be resumed")
        history = pd.read_csv(history_path).to_dict(orient="records")
        if not history:
            raise ValueError("Cannot resume a run without at least one completed epoch")
        resume_events_path = run_dir / "resume_events.json"
        if resume_events_path.exists():
            resume_events = json.loads(resume_events_path.read_text())
    else:
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        run_id = f"{args.model}_seed{args.seed}_{timestamp}"
        run_dir = ROOT / config["output_dir"] / run_id
        run_dir.mkdir(parents=True, exist_ok=False)
        (run_dir / "config.json").write_text(json.dumps(frozen_config, indent=2) + "\n")
        history = []

    checkpoint_path = run_dir / "best_checkpoint.pth"
    latest_checkpoint_path = run_dir / "latest_checkpoint.pth"
    best_qwk = -float("inf")
    best_val_loss = float("inf")
    start_epoch = 1
    if args.resume_run_dir:
        source_checkpoint = latest_checkpoint_path if latest_checkpoint_path.is_file() else checkpoint_path
        if not source_checkpoint.is_file():
            raise FileNotFoundError("No complete checkpoint is available to resume")
        resume_checkpoint = torch.load(source_checkpoint, map_location=device, weights_only=True)
        checkpoint_epoch = int(resume_checkpoint["epoch"])
        history_epoch = int(history[-1]["epoch"])
        if checkpoint_epoch != history_epoch:
            raise ValueError(
                f"Checkpoint epoch {checkpoint_epoch} does not match last completed history epoch {history_epoch}; "
                "refusing an ambiguous resume."
            )
        if resume_checkpoint.get("config_sha256") != config_hash:
            raise ValueError("Resume checkpoint config fingerprint does not match the frozen configuration")
        model.load_state_dict(resume_checkpoint["model_state_dict"], strict=True)
        optimizer.load_state_dict(resume_checkpoint["optimizer_state_dict"])
        best_qwk = float(resume_checkpoint.get("best_validation_qwk", resume_checkpoint["best_validation_qwk"]))
        best_val_loss = float(resume_checkpoint.get("best_validation_loss", resume_checkpoint["best_validation_loss"]))
        start_epoch = checkpoint_epoch + 1
        if start_epoch > train_config["epochs"]:
            raise ValueError("The run already reached the configured epoch limit")
        resume_events.append({
            "resumed_at_utc": datetime.now(timezone.utc).isoformat(),
            "resume_from_epoch": checkpoint_epoch,
            "checkpoint_file": source_checkpoint.name,
            "rng_policy": "reseeded at resume; exact uninterrupted random-stream equivalence is not claimed",
        })
        resume_events_path.write_text(json.dumps(resume_events, indent=2) + "\n")
        print(f"Resuming {run_id} from epoch {checkpoint_epoch}; next epoch={start_epoch}", flush=True)

    for epoch in range(start_epoch, train_config["epochs"] + 1):
        started = time.perf_counter()
        train_metrics = run_epoch(model, train_loader, device, criterion, output_type, optimizer)
        validation_metrics = run_epoch(model, validation_loader, device, criterion, output_type)
        row = {
            "epoch": epoch,
            **{f"train_{key}": value for key, value in train_metrics.items()},
            **{f"validation_{key}": value for key, value in validation_metrics.items()},
            "epoch_seconds": time.perf_counter() - started,
        }
        history.append(row)
        pd.DataFrame(history).to_csv(run_dir / "training_history.csv", index=False)

        better = validation_metrics["qwk"] > best_qwk
        tied_better_loss = (
            validation_metrics["qwk"] == best_qwk
            and validation_metrics["loss"] < best_val_loss
        )
        if better or tied_better_loss:
            best_qwk = validation_metrics["qwk"]
            best_val_loss = validation_metrics["loss"]
        checkpoint_data = {
            "model_state_dict": model.state_dict(),
            "optimizer_state_dict": optimizer.state_dict(),
            "epoch": epoch,
            "best_validation_qwk": best_qwk,
            "best_validation_loss": best_val_loss,
            "model_key": args.model,
            "architecture": model_config["architecture"],
            "seed": args.seed,
            "class_weights_computed": class_weights.tolist(),
            "class_weighting": class_weighting,
            "class_weights_used": class_weights.tolist() if class_weighting == "inverse_frequency" else None,
            "output_type": output_type,
            "config_sha256": config_hash,
        }
        if better or tied_better_loss:
            torch.save(checkpoint_data, checkpoint_path)
        torch.save(checkpoint_data, latest_checkpoint_path)

        print(
            f"{run_id} epoch {epoch}/{train_config['epochs']} "
            f"train_qwk={train_metrics['qwk']:.4f} "
            f"val_qwk={validation_metrics['qwk']:.4f} "
            f"val_loss={validation_metrics['loss']:.4f}", flush=True
        )

    best_checkpoint = torch.load(checkpoint_path, map_location=device, weights_only=True)
    model.load_state_dict(best_checkpoint["model_state_dict"])
    validation_predictions_path = run_dir / "validation_predictions.csv"
    export_predictions(
        model,
        validation_loader,
        validation_records,
        device,
        validation_predictions_path,
        output_type,
    )

    metadata = {
        "run_id": run_id,
        "model_key": args.model,
        "architecture": model_config["architecture"],
        "output_type": output_type,
        "loss": model_config.get("loss_type", train_config["loss"]),
        "class_weighting": class_weighting,
        "seed": args.seed,
        "device": str(device),
        "pretrained_source": pretrained_source,
        "input_normalization": {"mean": input_mean, "std": input_std},
        "software": {
            "torch": torch.__version__,
            "torchvision": torchvision.__version__,
            "timm": timm.__version__,
            "numpy": np.__version__,
            "pandas": pd.__version__,
        },
        "data": {
            "metadata_path": config["data"]["metadata"],
            "train_count": len(train_records),
            "validation_count": len(validation_records),
            "train_manifest_sha256": manifest_hash(train_records),
            "validation_manifest_sha256": manifest_hash(validation_records),
            "class_counts": counts.tolist(),
            "class_weights_computed": class_weights.tolist(),
            "class_weighting": class_weighting,
            "class_weights_used": class_weights.tolist() if class_weighting == "inverse_frequency" else None,
        },
        "selection": {
            "metric": "validation_qwk",
            "best_epoch": int(torch.load(checkpoint_path, map_location="cpu", weights_only=True)["epoch"]),
            "best_validation_qwk": best_qwk,
            "best_validation_loss": best_val_loss,
        },
        "config_sha256": config_hash,
        "checkpoint_path": str(checkpoint_path.relative_to(ROOT)),
        "checkpoint_sha256": sha256_file(checkpoint_path),
        "validation_predictions_path": str(validation_predictions_path.relative_to(ROOT)),
        "validation_predictions_sha256": sha256_file(validation_predictions_path),
        "test_evaluated": False,
        "external_data_used": False,
        "resume_events": resume_events,
        "resume_rng_note": (
            "Exact uninterrupted random-stream equivalence is not claimed after resume."
            if resume_events else None
        ),
        "finished_at_utc": datetime.now(timezone.utc).isoformat(),
    }
    (run_dir / "run_metadata.json").write_text(json.dumps(metadata, indent=2) + "\n")
    print(f"Completed {run_id}; best epoch={metadata['selection']['best_epoch']}")
    print(f"Run record: {run_dir.relative_to(ROOT) / 'run_metadata.json'}")


if __name__ == "__main__":
    main()
