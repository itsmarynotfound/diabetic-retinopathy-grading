"""Evaluate one frozen APTOS run on its internal test and external datasets.

The script reads a training run directory, verifies its checkpoint fingerprint,
and never fits, calibrates, or selects anything using evaluation labels.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import timm
import torch
import torch.nn as nn
import torchvision
from PIL import Image
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    auc,
    cohen_kappa_score,
    confusion_matrix,
    f1_score,
    mean_absolute_error,
    roc_auc_score,
    precision_recall_curve,
)
from torch.utils.data import DataLoader, Dataset
from torchvision import models, transforms


ROOT = Path(__file__).resolve().parents[1]
NUM_CLASSES = 5
NUM_THRESHOLDS = NUM_CLASSES - 1
sys.path.insert(0, str(ROOT))

from models.hybrid_coral import coral_prediction, coral_probabilities, create_hybrid


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for block in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def manifest_hash(records: pd.DataFrame) -> str:
    rows = records[["dataset", "split", "image_path", "label"]].copy()
    rows["image_id"] = rows["image_path"].map(lambda value: Path(value).name)
    rows["file_sha256"] = rows["image_path"].map(
        lambda value: sha256_file(Path(value))
    )
    payload = rows[["dataset", "split", "image_id", "label", "file_sha256"]].sort_values(
        ["dataset", "split", "image_id"]
    ).to_csv(index=False)
    return hashlib.sha256(payload.encode()).hexdigest()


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
        path = Path(row["image_path"])
        try:
            with Image.open(path) as source:
                image = source.convert("RGB")
            return self.transform(image), int(row["label"]), path.name
        except Exception as exc:
            raise RuntimeError(f"Could not load evaluation image {path}") from exc


def build_model(model_config: dict):
    if model_config["backend"] == "torchvision":
        if model_config["architecture"] != "efficientnet_b0":
            raise ValueError(f"Unsupported torchvision architecture: {model_config['architecture']}")
        model = models.efficientnet_b0(weights=None)
        model.classifier[1] = nn.Linear(model.classifier[1].in_features, NUM_CLASSES)
        return model
    if model_config["backend"] == "hybrid":
        model, _ = create_hybrid(model_config, [1, 1, 1, 1, 1], pretrained=False)
        return model
    if model_config["backend"] == "dinov2":
        from models.dinov2_probe import create_dinov2_probe

        model, _ = create_dinov2_probe(model_config, NUM_CLASSES)
        return model
    if model_config["backend"] == "timm":
        return timm.create_model(
            model_config["architecture"], pretrained=False, num_classes=NUM_CLASSES
        )
    raise ValueError(f"Unsupported backend: {model_config['backend']}")


def expected_calibration_error(y_true: np.ndarray, probabilities: np.ndarray, predictions: np.ndarray | None = None, bins: int = 15) -> float:
    if predictions is None:
        predictions = probabilities.argmax(axis=1)
    confidence = probabilities[np.arange(len(predictions)), predictions]
    correct = (predictions == y_true).astype(float)
    edges = np.linspace(0.0, 1.0, bins + 1)
    ece = 0.0
    for index in range(bins):
        if index == bins - 1:
            mask = (confidence >= edges[index]) & (confidence <= edges[index + 1])
        else:
            mask = (confidence >= edges[index]) & (confidence < edges[index + 1])
        if mask.any():
            ece += mask.mean() * abs(correct[mask].mean() - confidence[mask].mean())
    return float(ece)


def coral_predictions_from_probabilities(probabilities: np.ndarray) -> np.ndarray:
    threshold_probabilities = np.stack(
        [probabilities[:, grade + 1 :].sum(axis=1) for grade in range(NUM_THRESHOLDS)],
        axis=1,
    )
    return (threshold_probabilities >= 0.5).sum(axis=1)


def calculate_metrics(y_true: np.ndarray, probabilities: np.ndarray, predictions: np.ndarray | None = None) -> dict:
    if predictions is None:
        predictions = probabilities.argmax(axis=1)
    referable_true = (y_true >= 2).astype(int)
    referable_probability = probabilities[:, 2:].sum(axis=1)
    referable_prediction = referable_probability >= 0.5
    precision, recall, _ = precision_recall_curve(referable_true, referable_probability)
    true_positive = int(((referable_true == 1) & referable_prediction).sum())
    false_negative = int(((referable_true == 1) & ~referable_prediction).sum())
    true_negative = int(((referable_true == 0) & ~referable_prediction).sum())
    false_positive = int(((referable_true == 0) & referable_prediction).sum())

    return {
        "accuracy": float(accuracy_score(y_true, predictions)),
        "qwk": float(cohen_kappa_score(y_true, predictions, weights="quadratic")),
        "mae": float(mean_absolute_error(y_true, predictions)),
        "macro_f1": float(f1_score(y_true, predictions, labels=np.arange(NUM_CLASSES), average="macro", zero_division=0)),
        "macro_auc_ovr": float(roc_auc_score(y_true, probabilities, labels=np.arange(NUM_CLASSES), multi_class="ovr", average="macro")),
        "ece_15": expected_calibration_error(y_true, probabilities, predictions),
        "referable_auc": float(roc_auc_score(referable_true, referable_probability)),
        "referable_pr_auc_trapezoidal": float(auc(recall, precision)),
        "referable_average_precision": float(average_precision_score(referable_true, referable_probability)),
        "referable_threshold": 0.5,
        "referable_sensitivity": float(true_positive / (true_positive + false_negative)),
        "referable_specificity": float(true_negative / (true_negative + false_positive)),
    }


def bootstrap_intervals(y_true: np.ndarray, probabilities: np.ndarray, replicates: int, seed: int, coral_decoding: bool) -> dict:
    """Class-stratified image bootstrap; preserves the observed grade counts."""
    rng = np.random.default_rng(seed)
    class_indices = [np.flatnonzero(y_true == grade) for grade in range(NUM_CLASSES)]
    samples: dict[str, list[float]] = {}
    for _ in range(replicates):
        indices = np.concatenate([
            rng.choice(indices, size=len(indices), replace=True)
            for indices in class_indices if len(indices)
        ])
        sample_probabilities = probabilities[indices]
        sample_predictions = (
            coral_predictions_from_probabilities(sample_probabilities)
            if coral_decoding else sample_probabilities.argmax(axis=1)
        )
        values = calculate_metrics(y_true[indices], sample_probabilities, sample_predictions)
        for name, value in values.items():
            if isinstance(value, float) and np.isfinite(value):
                samples.setdefault(name, []).append(value)
    return {
        name: {
            "lower_95": float(np.quantile(values, 0.025)),
            "upper_95": float(np.quantile(values, 0.975)),
            "method": "class-stratified image bootstrap",
            "replicates": replicates,
            "seed": seed,
        }
        for name, values in samples.items()
    }


def load_evaluation_records(config: dict) -> dict[str, pd.DataFrame]:
    metadata_path = ROOT / config["data"]["metadata"]
    records = pd.read_csv(metadata_path)
    required = {"image_path", "label", "split", "dataset"}
    missing = required.difference(records.columns)
    if missing:
        raise ValueError(f"Evaluation metadata missing columns: {sorted(missing)}")

    selections = config["evaluation"]["datasets"]
    selected: dict[str, pd.DataFrame] = {}
    for name, spec in selections.items():
        subset = records[
            (records["dataset"] == name) & (records["split"] == spec["split"])
        ].copy()
        expected = spec["expected_images"]
        if len(subset) != expected:
            raise ValueError(f"{name}: expected {expected} images, found {len(subset)}")
        if subset["label"].isna().any() or not subset["label"].isin(range(NUM_CLASSES)).all():
            raise ValueError(f"{name}: labels must be integers from 0 to 4")
        if set(subset["label"].astype(int).unique()) != set(range(NUM_CLASSES)):
            raise ValueError(f"{name}: expected all five grades for macro-AUC evaluation")
        missing_images = [value for value in subset["image_path"] if not Path(value).is_file()]
        if missing_images:
            raise FileNotFoundError(f"{name}: {len(missing_images)} evaluation images are missing")
        selected[name] = subset.reset_index(drop=True)
    return selected


def evaluate_dataset(model, records: pd.DataFrame, transform, device: torch.device, batch_size: int, bootstrap_count: int, seed: int, output_type: str):
    loader = DataLoader(
        FundusDataset(records, transform), batch_size=batch_size, shuffle=False, num_workers=0
    )
    model.eval()
    all_labels: list[int] = []
    all_probabilities: list[np.ndarray] = []
    all_predictions: list[int] = []
    all_image_ids: list[str] = []
    if device.type == "mps":
        torch.mps.synchronize()
    started = time.perf_counter()
    with torch.inference_mode():
        for images, labels, image_ids in loader:
            logits = model(images.to(device))
            all_labels.extend(labels.numpy().tolist())
            if output_type == "coral_threshold_logits":
                probabilities = coral_probabilities(logits)
                predictions = coral_prediction(logits)
            else:
                probabilities = torch.softmax(logits, dim=1)
                predictions = probabilities.argmax(dim=1)
            all_probabilities.extend(probabilities.cpu().numpy())
            all_predictions.extend(predictions.cpu().numpy().tolist())
            all_image_ids.extend(image_ids)
    if device.type == "mps":
        torch.mps.synchronize()
    elapsed = time.perf_counter() - started

    y_true = np.asarray(all_labels, dtype=int)
    probabilities = np.asarray(all_probabilities, dtype=np.float64)
    predictions = np.asarray(all_predictions, dtype=int)
    metrics = calculate_metrics(y_true, probabilities, predictions)
    intervals = bootstrap_intervals(
        y_true, probabilities, bootstrap_count, seed,
        coral_decoding=(output_type == "coral_threshold_logits"),
    )
    prediction_table = pd.DataFrame({
        "image_id": all_image_ids,
        "true_grade": y_true,
        "predicted_grade": predictions,
        "confidence": probabilities[np.arange(len(predictions)), predictions],
    })
    for grade in range(NUM_CLASSES):
        prediction_table[f"probability_grade_{grade}"] = probabilities[:, grade]
    prediction_table["referable_probability_grade_ge_2"] = probabilities[:, 2:].sum(axis=1)

    return {
        "metrics": metrics,
        "bootstrap_95ci": intervals,
        "predictions": prediction_table,
        "confusion_matrix": confusion_matrix(y_true, predictions, labels=np.arange(NUM_CLASSES)),
        "n_images": len(y_true),
        "label_counts": np.bincount(y_true, minlength=NUM_CLASSES).tolist(),
        "inference_seconds": float(elapsed),
        "milliseconds_per_image": float(elapsed * 1000 / len(y_true)),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-dir", required=True, type=Path, help="Training run directory containing run_metadata.json and config.json")
    args = parser.parse_args()
    run_dir = args.run_dir if args.run_dir.is_absolute() else ROOT / args.run_dir
    run_dir = run_dir.resolve()
    metadata_path = run_dir / "run_metadata.json"
    config_path = run_dir / "config.json"
    if not metadata_path.is_file() or not config_path.is_file():
        raise FileNotFoundError("Run directory must contain run_metadata.json and config.json")

    run_metadata = json.loads(metadata_path.read_text())
    run_config = json.loads(config_path.read_text())
    if run_metadata.get("test_evaluated") or run_metadata.get("external_data_used"):
        raise ValueError("Training run metadata indicates evaluation data were already used during training")
    checkpoint_path = ROOT / run_metadata["checkpoint_path"]
    expected_checkpoint_hash = run_metadata["checkpoint_sha256"]
    actual_checkpoint_hash = sha256_file(checkpoint_path)
    if actual_checkpoint_hash != expected_checkpoint_hash:
        raise ValueError("Checkpoint SHA-256 does not match the training run metadata")

    config = run_config["config"]
    evaluation_config = config["evaluation"]
    selected_records = load_evaluation_records(config)
    model_key = run_metadata["model_key"]
    model = build_model(config["models"][model_key])
    checkpoint = torch.load(checkpoint_path, map_location="cpu", weights_only=True)
    if checkpoint.get("config_sha256") != run_metadata.get("config_sha256"):
        raise ValueError("Checkpoint config fingerprint does not match run metadata")
    model.load_state_dict(checkpoint["model_state_dict"], strict=True)
    device = choose_device()
    model.to(device)

    image_size = config["models"][model_key].get("input_size", config["training"]["image_size"])
    normalization = run_metadata["input_normalization"]
    transform = transforms.Compose([
        transforms.Resize((image_size, image_size)),
        transforms.ToTensor(),
        transforms.Normalize(normalization["mean"], normalization["std"]),
    ])
    output_dir = run_dir / "evaluation"
    if output_dir.exists():
        raise FileExistsError(
            f"Frozen evaluation already exists for this run: {output_dir}. "
            "Do not rerun or replace it after inspecting test/external results."
        )
    output_dir.mkdir(parents=True, exist_ok=False)
    (output_dir / "evaluation_started.json").write_text(json.dumps({
        "run_id": run_metadata["run_id"],
        "checkpoint_sha256": actual_checkpoint_hash,
        "config_sha256": run_metadata["config_sha256"],
        "started_at_utc": datetime.now(timezone.utc).isoformat(),
    }, indent=2) + "\n")
    results = []
    dataset_records = {}
    for offset, (dataset_name, records) in enumerate(selected_records.items()):
        result = evaluate_dataset(
            model,
            records,
            transform,
            device,
            evaluation_config["batch_size"],
            evaluation_config["bootstrap_replicates"],
            evaluation_config["bootstrap_seed"] + offset,
            run_metadata["output_type"],
        )
        safe_name = dataset_name.lower().replace("-", "_")
        prediction_path = output_dir / f"{safe_name}_predictions.csv"
        matrix_path = output_dir / f"{safe_name}_confusion_matrix.csv"
        result["predictions"].to_csv(prediction_path, index=False)
        pd.DataFrame(
            result["confusion_matrix"],
            index=[f"true_{grade}" for grade in range(NUM_CLASSES)],
            columns=[f"pred_{grade}" for grade in range(NUM_CLASSES)],
        ).to_csv(matrix_path)

        summary = {
            "dataset": dataset_name,
            "split": evaluation_config["datasets"][dataset_name]["split"],
            "n_images": result["n_images"],
            "label_counts": result["label_counts"],
            "metrics": result["metrics"],
            "bootstrap_95ci": result["bootstrap_95ci"],
            "inference_seconds": result["inference_seconds"],
            "milliseconds_per_image": result["milliseconds_per_image"],
            "manifest_sha256": manifest_hash(records),
            "predictions_path": str(prediction_path.relative_to(ROOT)),
            "predictions_sha256": sha256_file(prediction_path),
            "confusion_matrix_path": str(matrix_path.relative_to(ROOT)),
        }
        results.append(summary)
        dataset_records[dataset_name] = {
            "split": summary["split"],
            "n_images": summary["n_images"],
            "label_counts": summary["label_counts"],
            "manifest_sha256": summary["manifest_sha256"],
        }

    parameter_count = sum(parameter.numel() for parameter in model.parameters())
    evaluation_record = {
        "run_id": run_metadata["run_id"],
        "model_key": model_key,
        "architecture": run_metadata["architecture"],
        "seed": run_metadata["seed"],
        "checkpoint_sha256": actual_checkpoint_hash,
        "config_sha256": run_metadata["config_sha256"],
        "pretrained_source": run_metadata["pretrained_source"],
        "device": str(device),
        "parameter_count": parameter_count,
        "input_size": [3, image_size, image_size],
        "input_normalization": normalization,
        "ece_bins": 15,
        "referable_definition": "grade >= 2; probability is sum of grade-2, grade-3, and grade-4 probabilities",
        "referable_operating_threshold": 0.5,
        "timing_note": "Single evaluation pass; includes data loading/transforms and has no warm-up. Treat as descriptive only, not as the prespecified latency benchmark.",
        "bootstrap": {
            "method": "class-stratified image bootstrap",
            "replicates": evaluation_config["bootstrap_replicates"],
            "base_seed": evaluation_config["bootstrap_seed"],
        },
        "datasets": dataset_records,
        "results": results,
        "software": {
            "torch": torch.__version__,
            "torchvision": torchvision.__version__,
            "timm": timm.__version__,
            "numpy": np.__version__,
            "pandas": pd.__version__,
        },
        "evaluated_at_utc": datetime.now(timezone.utc).isoformat(),
    }
    (output_dir / "evaluation_results.json").write_text(json.dumps(evaluation_record, indent=2, allow_nan=True))
    flat_rows = []
    for result in results:
        row = {
            "run_id": run_metadata["run_id"],
            "model_key": model_key,
            "checkpoint_sha256": actual_checkpoint_hash,
            "dataset": result["dataset"],
            "split": result["split"],
            "n_images": result["n_images"],
            **result["metrics"],
        }
        for metric_name, interval in result["bootstrap_95ci"].items():
            row[f"{metric_name}_lower_95"] = interval["lower_95"]
            row[f"{metric_name}_upper_95"] = interval["upper_95"]
        flat_rows.append(row)
    pd.DataFrame(flat_rows).to_csv(output_dir / "evaluation_summary.csv", index=False)
    print(pd.DataFrame(flat_rows).to_string(index=False))
    print(f"Saved frozen evaluation artifacts to {output_dir}")


if __name__ == "__main__":
    main()
