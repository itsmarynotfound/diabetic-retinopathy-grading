#!/usr/bin/env python3
"""Summarize per-grade errors from the frozen primary confusion matrices."""

from __future__ import annotations

import csv
import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "experiments/aptos_baseline_runs"
AGGREGATE = ROOT / "results/continue_until_matrix_complete_20261225/aggregate_summary.json"
OUTPUT = ROOT / "docs/CLASS_ERROR_ANALYSIS.md"
DATASETS = ["APTOS", "Messidor-2", "IDRiD", "DDR"]
DATASET_FILE = {
    "APTOS": "aptos",
    "Messidor-2": "messidor_2",
    "IDRiD": "idrid",
    "DDR": "ddr",
}
CLASS_COUNTS = {
    "APTOS": [180, 34, 92, 17, 27],
    "Messidor-2": [1017, 268, 345, 75, 35],
    "IDRiD": [34, 5, 32, 19, 13],
    "DDR": [1846, 189, 1344, 71, 275],
}
MODEL_LABEL = {
    "efficientnet_b0": "EfficientNet-B0",
    "deit_small": "DeiT-S",
    "coatnet_0": "CoAtNet-0",
    "hybrid_coral": "Cross-attention + CORAL",
    "hybrid_late_coral": "Late fusion + CORAL",
    "hybrid_cross_attention_ce": "Cross-attention + CE",
}


def read_matrix(path: Path) -> list[list[int]]:
    with path.open(newline="", encoding="utf-8") as stream:
        rows = list(csv.reader(stream))
    expected_columns = [f"pred_{grade}" for grade in range(5)]
    if rows[0][1:] != expected_columns:
        raise ValueError(f"Unexpected confusion-matrix columns in {path}")
    matrix = []
    for grade, row in enumerate(rows[1:]):
        if row[0] != f"true_{grade}":
            raise ValueError(f"Unexpected confusion-matrix row in {path}: {row[0]}")
        matrix.append([int(value) for value in row[1:]])
    if len(matrix) != 5:
        raise ValueError(f"Expected five grades in {path}")
    return matrix


def aggregate_matrix(model_key: str, dataset: str) -> tuple[list[list[int]], list[Path]]:
    file_name = DATASET_FILE[dataset] + "_confusion_matrix.csv"
    paths = sorted(RUNS.glob(f"{model_key}_seed*/evaluation/{file_name}"))
    if len(paths) != 3:
        raise ValueError(f"Expected 3 matrices for {model_key}/{dataset}; found {len(paths)}")
    seeds = {int(match.group(1)) for path in paths if (match := re.search(r"_seed(\d+)_", path.parts[-3]))}
    if seeds != {42, 43, 44}:
        raise ValueError(f"Unexpected seed set for {model_key}/{dataset}: {sorted(seeds)}")
    matrix = [[0] * 5 for _ in range(5)]
    for path in paths:
        current = read_matrix(path)
        for i in range(5):
            for j in range(5):
                matrix[i][j] += current[i][j]
    expected_rows = [count * 3 for count in CLASS_COUNTS[dataset]]
    observed_rows = [sum(row) for row in matrix]
    if observed_rows != expected_rows:
        raise ValueError(
            f"Confusion rows do not match expected class counts for {model_key}/{dataset}: "
            f"{observed_rows} != {expected_rows}"
        )
    return matrix, paths


def summarize(matrix: list[list[int]]) -> tuple[list[float], list[float], str]:
    recalls = []
    for grade in range(5):
        support = sum(matrix[grade])
        recalls.append(matrix[grade][grade] / support if support else float("nan"))
    predicted = [sum(matrix[row][grade] for row in range(5)) / 3 for grade in range(5)]
    off_diagonal = [
        (matrix[actual][predicted_grade] / 3, actual, predicted_grade)
        for actual in range(5)
        for predicted_grade in range(5)
        if actual != predicted_grade
    ]
    count, actual, predicted_grade = max(off_diagonal)
    mistake = f"{actual}→{predicted_grade} (mean {count:.1f} images/run)"
    return recalls, predicted, mistake


def main() -> None:
    with AGGREGATE.open(encoding="utf-8") as stream:
        aggregate = json.load(stream)
    primary = [group for group in aggregate["groups"] if group["seed_count"] == 3]

    qwk_leaders = {
        dataset: max(
            (group for group in primary if group["dataset"] == dataset),
            key=lambda group: group["metrics"]["qwk"]["mean"],
        )["model_key"]
        for dataset in DATASETS
    }
    cases = [(dataset, qwk_leaders[dataset]) for dataset in DATASETS]
    cases.extend((dataset, "hybrid_coral") for dataset in DATASETS if dataset != "APTOS")
    recall_by_dataset: dict[str, dict[str, list[float]]] = {dataset: {} for dataset in DATASETS}
    for dataset in DATASETS:
        for model_key in MODEL_LABEL:
            matrix, _paths = aggregate_matrix(model_key, dataset)
            recalls, _predicted, _mistake = summarize(matrix)
            recall_by_dataset[dataset][model_key] = recalls

    lines = [
        "# Primary-model class-error summary",
        "",
        "Generated from the three frozen per-seed confusion matrices for each listed model/dataset. This is descriptive error analysis, not a model-selection or target-tuning step.",
        "",
        "Recall is the diagonal count divided by that true-grade row, after summing the same fixed test set across three seeds. The last column is the largest off-diagonal cell, expressed as its average count per seed. Predicted-grade counts are also averaged per seed.",
        "",
        "| Dataset | Model | Recall grade 0 | Grade 1 | Grade 2 | Grade 3 | Grade 4 | Largest confusion | Predicted counts 0/1/2/3/4 (mean per seed) |",
        "|---|---|---:|---:|---:|---:|---:|---|---|",
    ]

    for dataset, model_key in cases:
        matrix, _paths = aggregate_matrix(model_key, dataset)
        recalls, predicted, mistake = summarize(matrix)
        recall_cells = [f"{value:.1%}" for value in recalls]
        predicted_counts = "/".join(f"{value:.1f}" for value in predicted)
        lines.append(
            f"| {dataset} | {MODEL_LABEL[model_key]} | "
            + " | ".join(recall_cells)
            + f" | {mistake} | {predicted_counts} |"
        )

    lines.extend(
        [
            "",
            "## Grade 1 and grade 2 recall across all primary models",
            "",
            "These ranges show whether low mild/moderate-grade recall is isolated to the highlighted model or appears across the full six-condition comparison.",
            "",
            "| Dataset | Grade 1 recall range | Grade 2 recall range |",
            "|---|---:|---:|",
        ]
    )
    for dataset in DATASETS:
        grade1 = [recall_by_dataset[dataset][model][1] for model in MODEL_LABEL]
        grade2 = [recall_by_dataset[dataset][model][2] for model in MODEL_LABEL]
        lines.append(
            f"| {dataset} | {min(grade1):.1%}–{max(grade1):.1%} | {min(grade2):.1%}–{max(grade2):.1%} |"
        )

    lines.extend(
        [
            "",
            "## Reading limits",
            "",
            "- The QWK-leading model is identified separately within each dataset only to summarize its errors; this must not be interpreted as a deployable model-selection rule.",
            "- The proposed cross-attention/CORAL rows are shown on external targets to expose its class-wise behavior; they do not imply that target results were used for tuning.",
            "- A low grade-1 recall can be unstable on IDRiD because only five grade-1 images are present. Per-grade recall is descriptive and no patient-level uncertainty is available.",
            "- Do not infer a cause such as camera shift from these confusion matrices alone. They show where errors occur, not why.",
            "",
            "Source: `results/continue_until_matrix_complete_20261225/aggregate_summary.json` and the corresponding `experiments/aptos_baseline_runs/*/evaluation/*_confusion_matrix.csv` files.",
        ]
    )
    OUTPUT.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
