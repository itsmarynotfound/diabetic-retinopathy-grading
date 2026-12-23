"""Compute paired, class-stratified image-bootstrap QWK differences from frozen predictions.

Positive deltas favor the first model in each comparison. Intervals condition on
observed class counts and image-level sampling; they do not quantify seed or patient
sampling uncertainty and are descriptive rather than multiplicity-adjusted tests.
"""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import cohen_kappa_score


ROOT = Path(__file__).resolve().parents[1]
COMPARISONS = {
    "hybrid_coral_vs_efficientnet": ("hybrid_coral", "efficientnet_b0"),
    "hybrid_coral_vs_deit": ("hybrid_coral", "deit_small"),
    "hybrid_coral_vs_coatnet": ("hybrid_coral", "coatnet_0"),
    "cross_attention_vs_late_fusion": ("hybrid_coral", "hybrid_late_coral"),
    "coral_vs_unweighted_ce": ("hybrid_coral", "hybrid_cross_attention_ce"),
}


def load_prediction(run_dir: Path, dataset: str) -> tuple[dict, pd.DataFrame]:
    evaluation_path = run_dir / "evaluation" / "evaluation_results.json"
    metadata_path = run_dir / "run_metadata.json"
    if not evaluation_path.is_file() or not metadata_path.is_file():
        raise FileNotFoundError(f"Missing frozen evaluation/metadata in {run_dir}")
    evaluation = json.loads(evaluation_path.read_text())
    metadata = json.loads(metadata_path.read_text())
    if evaluation.get("model_key") != metadata.get("model_key"):
        raise ValueError(f"Model identity mismatch in {run_dir}")
    if int(evaluation.get("seed", -1)) != int(metadata.get("seed", -2)):
        raise ValueError(f"Seed identity mismatch in {run_dir}")
    if evaluation.get("checkpoint_sha256") != metadata.get("checkpoint_sha256"):
        raise ValueError(f"Checkpoint fingerprint mismatch in {run_dir}")
    if evaluation.get("config_sha256") != metadata.get("config_sha256"):
        raise ValueError(f"Config fingerprint mismatch in {run_dir}")
    matching = [item for item in evaluation["results"] if item["dataset"] == dataset]
    if len(matching) != 1:
        raise ValueError(f"Expected one {dataset} result in {run_dir}, found {len(matching)}")
    prediction_path = ROOT / matching[0]["predictions_path"]
    if not prediction_path.is_file():
        raise FileNotFoundError(prediction_path)
    actual_hash = hashlib.sha256(prediction_path.read_bytes()).hexdigest()
    if actual_hash != matching[0].get("predictions_sha256"):
        raise ValueError(f"Prediction file fingerprint mismatch: {prediction_path}")
    dataset_manifest = evaluation.get("datasets", {}).get(dataset, {}).get("manifest_sha256")
    if not dataset_manifest:
        raise ValueError(f"Missing {dataset} manifest fingerprint in {evaluation_path}")
    predictions = pd.read_csv(prediction_path)
    required = {"image_id", "true_grade", "predicted_grade"}
    if not required.issubset(predictions.columns):
        raise ValueError(f"Prediction file missing columns: {sorted(required - set(predictions.columns))}")
    if predictions["image_id"].duplicated().any():
        raise ValueError(f"Duplicate image IDs in {prediction_path}")
    return metadata, predictions


def paired_bootstrap_delta(
    labels: np.ndarray,
    first: np.ndarray,
    second: np.ndarray,
    replicates: int,
    rng: np.random.Generator,
) -> dict:
    class_indices = [np.flatnonzero(labels == grade) for grade in range(5)]
    if any(len(indices) == 0 for indices in class_indices):
        raise ValueError("Every evaluation set must contain all five grades")
    sampled_deltas = np.empty(replicates, dtype=np.float64)
    for replicate in range(replicates):
        indices = np.concatenate([
            rng.choice(group, size=len(group), replace=True) for group in class_indices
        ])
        sampled_deltas[replicate] = (
            cohen_kappa_score(labels[indices], first[indices], weights="quadratic")
            - cohen_kappa_score(labels[indices], second[indices], weights="quadratic")
        )
    return {
        "lower_95": float(np.quantile(sampled_deltas, 0.025)),
        "upper_95": float(np.quantile(sampled_deltas, 0.975)),
        "replicates": replicates,
        "method": "paired class-stratified image bootstrap; same sampled images for both models",
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-root", type=Path, default=ROOT / "experiments/aptos_baseline_runs")
    parser.add_argument("--output", type=Path, default=ROOT / "results/aptos_baseline_runs/paired_qwk_deltas.json")
    parser.add_argument("--replicates", type=int, default=2000)
    parser.add_argument("--seed", type=int, default=20261223)
    parser.add_argument("--allow-incomplete", action="store_true", help="Write a marked partial result before the full paired matrix exists.")
    args = parser.parse_args()
    run_root = args.run_root if args.run_root.is_absolute() else ROOT / args.run_root
    output_path = args.output if args.output.is_absolute() else ROOT / args.output
    run_dirs = [path for path in sorted(run_root.iterdir()) if path.is_dir()]
    models_by_seed: dict[tuple[str, int], Path] = {}
    for run_dir in run_dirs:
        metadata_path = run_dir / "run_metadata.json"
        evaluation_path = run_dir / "evaluation" / "evaluation_results.json"
        if not metadata_path.is_file() or not evaluation_path.is_file():
            continue
        metadata = json.loads(metadata_path.read_text())
        key = (metadata["model_key"], int(metadata["seed"]))
        if key in models_by_seed:
            raise ValueError(f"Duplicate completed model/seed run found: {key}")
        models_by_seed[key] = run_dir
    rng = np.random.default_rng(args.seed)
    rows = []
    datasets = ("APTOS", "Messidor-2", "IDRiD", "DDR")
    for comparison, (first_model, second_model) in COMPARISONS.items():
        for dataset in datasets:
            seed_rows = []
            for seed in (42, 43, 44):
                first_dir = models_by_seed.get((first_model, seed))
                second_dir = models_by_seed.get((second_model, seed))
                if first_dir is None or second_dir is None:
                    continue
                first_meta, first_frame = load_prediction(first_dir, dataset)
                second_meta, second_frame = load_prediction(second_dir, dataset)
                if first_meta["seed"] != second_meta["seed"]:
                    raise ValueError("Paired comparison must use matching seeds")
                first_eval = json.loads((first_dir / "evaluation" / "evaluation_results.json").read_text())
                second_eval = json.loads((second_dir / "evaluation" / "evaluation_results.json").read_text())
                first_manifest = first_eval["datasets"][dataset]["manifest_sha256"]
                second_manifest = second_eval["datasets"][dataset]["manifest_sha256"]
                if first_manifest != second_manifest:
                    raise ValueError(f"Dataset manifest mismatch for {comparison}, {dataset}, seed {seed}")
                paired = first_frame[["image_id", "true_grade", "predicted_grade"]].merge(
                    second_frame[["image_id", "true_grade", "predicted_grade"]],
                    on="image_id", how="outer", suffixes=("_first", "_second"), indicator=True,
                )
                if not paired["_merge"].eq("both").all():
                    raise ValueError(f"Image ID mismatch for {comparison}, {dataset}, seed {seed}")
                if not paired["true_grade_first"].equals(paired["true_grade_second"]):
                    raise ValueError(f"Label mismatch for {comparison}, {dataset}, seed {seed}")
                labels = paired["true_grade_first"].to_numpy(dtype=int)
                first_pred = paired["predicted_grade_first"].to_numpy(dtype=int)
                second_pred = paired["predicted_grade_second"].to_numpy(dtype=int)
                delta = float(
                    cohen_kappa_score(labels, first_pred, weights="quadratic")
                    - cohen_kappa_score(labels, second_pred, weights="quadratic")
                )
                interval = paired_bootstrap_delta(labels, first_pred, second_pred, args.replicates, rng)
                seed_rows.append({"seed": seed, "delta_qwk": delta, "bootstrap_95ci": interval})
            rows.append({
                "comparison": comparison,
                "first_model": first_model,
                "second_model": second_model,
                "dataset": dataset,
                "seed_count": len(seed_rows),
                "mean_seed_delta_qwk": float(np.mean([item["delta_qwk"] for item in seed_rows])) if seed_rows else None,
                "sample_sd_seed_delta_qwk": float(np.std([item["delta_qwk"] for item in seed_rows], ddof=1)) if len(seed_rows) > 1 else None,
                "per_seed": seed_rows,
            })
    if not any(row["seed_count"] for row in rows):
        raise FileNotFoundError(f"No paired frozen runs found under {run_root}")
    missing = [
        f"{row['comparison']} on {row['dataset']}: {row['seed_count']}/3 seeds"
        for row in rows if row["seed_count"] != 3
    ]
    if missing and not args.allow_incomplete:
        raise RuntimeError("Paired result matrix is incomplete:\n" + "\n".join(missing))
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps({
        "metric": "QWK difference (first model minus second model)",
        "interpretation": "Descriptive paired contrasts; bootstrap intervals are conditional on observed grade counts and image-level sampling, not patient-level or seed-level confidence intervals. No multiplicity adjustment is applied.",
        "bootstrap_seed": args.seed,
        "complete_matrix": not missing,
        "missing_comparisons": missing,
        "results": rows,
    }, indent=2) + "\n")
    print(f"Wrote paired QWK contrasts to {output_path}")


if __name__ == "__main__":
    main()
