"""Aggregate completed frozen evaluations across seeds into paper-ready tables."""

from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import numpy as np
import pandas as pd


ROOT = Path(__file__).resolve().parents[1]


def fingerprint(value: dict) -> str:
    payload = json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(payload).hexdigest()


def collect_runs(run_root: Path) -> list[dict]:
    runs = []
    for run_dir in sorted(path for path in run_root.iterdir() if path.is_dir()):
        metadata_path = run_dir / "run_metadata.json"
        config_path = run_dir / "config.json"
        evaluation_path = run_dir / "evaluation" / "evaluation_results.json"
        if not (metadata_path.is_file() and config_path.is_file() and evaluation_path.is_file()):
            continue
        metadata = json.loads(metadata_path.read_text())
        snapshot = json.loads(config_path.read_text())
        evaluation = json.loads(evaluation_path.read_text())
        if metadata.get("test_evaluated") or metadata.get("external_data_used"):
            raise ValueError(f"Training metadata flags evaluation leakage: {run_dir}")
        if evaluation.get("checkpoint_sha256") != metadata.get("checkpoint_sha256"):
            raise ValueError(f"Evaluation/checkpoint fingerprint mismatch: {run_dir}")
        if evaluation.get("config_sha256") != metadata.get("config_sha256"):
            raise ValueError(f"Evaluation/config fingerprint mismatch: {run_dir}")
        if evaluation.get("model_key") != metadata.get("model_key") or evaluation.get("seed") != metadata.get("seed"):
            raise ValueError(f"Evaluation run identity mismatch: {run_dir}")
        protocol = {
            "config": snapshot["config"],
            "selected_model": snapshot["selected_model"],
        }
        runs.append({
            "run_dir": run_dir,
            "metadata": metadata,
            "evaluation": evaluation,
            "protocol_fingerprint": fingerprint(protocol),
        })
    if not runs:
        raise FileNotFoundError(f"No completed frozen evaluations found under {run_root}")
    return runs


def aggregate(runs: list[dict]) -> tuple[pd.DataFrame, dict]:
    groups: dict[tuple[str, str], list[dict]] = {}
    for run in runs:
        evaluation = run["evaluation"]
        for result in evaluation["results"]:
            groups.setdefault((evaluation["model_key"], result["dataset"]), []).append({
                "run_id": evaluation["run_id"],
                "seed": int(evaluation["seed"]),
                "protocol_fingerprint": run["protocol_fingerprint"],
                "checkpoint_sha256": evaluation["checkpoint_sha256"],
                "split": result["split"],
                "n_images": int(result["n_images"]),
                "metrics": result["metrics"],
                "bootstrap_95ci": result["bootstrap_95ci"],
            })

    rows = []
    report = {"aggregation": "mean and sample standard deviation across independent seeds", "groups": []}
    for (model_key, dataset), members in sorted(groups.items()):
        fingerprints = {item["protocol_fingerprint"] for item in members}
        if len(fingerprints) != 1:
            raise ValueError(f"Protocol/config mismatch within {model_key} on {dataset}")
        seeds = [item["seed"] for item in members]
        if len(seeds) != len(set(seeds)):
            raise ValueError(f"Duplicate seed for {model_key} on {dataset}: {seeds}")
        metric_names = sorted(set.intersection(*(set(item["metrics"]) for item in members)))
        row = {
            "model_key": model_key,
            "dataset": dataset,
            "split": members[0]["split"],
            "n_images": members[0]["n_images"],
            "seed_count": len(members),
            "seeds": ";".join(str(seed) for seed in sorted(seeds)),
            "protocol_fingerprint": next(iter(fingerprints)),
        }
        metric_summary = {}
        for metric in metric_names:
            values = np.asarray([item["metrics"][metric] for item in members], dtype=float)
            values = values[np.isfinite(values)]
            mean = float(values.mean()) if len(values) else None
            sd = float(values.std(ddof=1)) if len(values) > 1 else None
            row[f"{metric}_mean"] = mean
            row[f"{metric}_sd"] = sd
            metric_summary[metric] = {"mean": mean, "sample_sd": sd, "per_seed": {
                str(item["seed"]): item["metrics"].get(metric) for item in members
            }}
        rows.append(row)
        report["groups"].append({
            "model_key": model_key,
            "dataset": dataset,
            "split": members[0]["split"],
            "n_images": members[0]["n_images"],
            "seeds": sorted(seeds),
            "seed_count": len(members),
            "protocol_fingerprint": next(iter(fingerprints)),
            "metrics": metric_summary,
            "per_seed_records": members,
        })
    return pd.DataFrame(rows), report


def check_complete_matrix(runs: list[dict], config: dict) -> list[str]:
    """Return missing model/seed/evaluation-dataset entries from the frozen plan."""
    expected: dict[str, set[int]] = {}
    for model_key, model_config in config["models"].items():
        expected[model_key] = set(model_config.get("seeds", config["training"]["seeds"]))

    observed: dict[str, dict[int, set[str]]] = {}
    for run in runs:
        metadata = run["metadata"]
        model_key = metadata["model_key"]
        seed = int(metadata["seed"])
        observed.setdefault(model_key, {}).setdefault(seed, set()).update(
            result["dataset"] for result in run["evaluation"].get("results", [])
        )

    required_datasets = set(config["evaluation"]["datasets"])
    missing: list[str] = []
    for model_key, seeds in expected.items():
        for seed in sorted(seeds):
            datasets = observed.get(model_key, {}).get(seed, set())
            if not datasets:
                missing.append(f"{model_key} seed {seed}: run/evaluation missing")
            else:
                for dataset in sorted(required_datasets - datasets):
                    missing.append(f"{model_key} seed {seed}: {dataset} evaluation missing")
    return missing


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run-root", type=Path, default=ROOT / "experiments/aptos_baseline_runs")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "results/aptos_baseline_runs")
    parser.add_argument(
        "--allow-incomplete",
        action="store_true",
        help="Write a clearly partial aggregate before every planned seed/dataset is available.",
    )
    args = parser.parse_args()
    run_root = args.run_root if args.run_root.is_absolute() else ROOT / args.run_root
    output_dir = args.output_dir if args.output_dir.is_absolute() else ROOT / args.output_dir
    runs = collect_runs(run_root)
    config = json.loads((ROOT / "configs/aptos_baselines.json").read_text())
    missing = check_complete_matrix(runs, config)
    if missing and not args.allow_incomplete:
        raise ValueError(
            "Frozen 19-run matrix is incomplete; refusing to write final aggregate. "
            "Use --allow-incomplete only for interim inspection. Missing entries: "
            + "; ".join(missing)
        )
    table, report = aggregate(runs)
    report["complete_frozen_matrix"] = not missing
    report["missing_entries"] = missing
    report["interim_aggregate_allowed"] = bool(args.allow_incomplete)
    output_dir.mkdir(parents=True, exist_ok=True)
    table.to_csv(output_dir / "aggregate_summary.csv", index=False)
    (output_dir / "aggregate_summary.json").write_text(json.dumps(report, indent=2, allow_nan=True) + "\n")
    print(table.to_string(index=False))
    print(f"Saved aggregate table and audit record to {output_dir}")


if __name__ == "__main__":
    main()
