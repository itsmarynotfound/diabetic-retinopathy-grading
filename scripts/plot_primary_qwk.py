#!/usr/bin/env python3
"""Plot the six primary conditions' QWK mean and across-seed SD by dataset."""

from __future__ import annotations

import json
from pathlib import Path

import matplotlib.pyplot as plt


ROOT = Path(__file__).resolve().parents[1]
AGGREGATE = ROOT / "results/continue_until_matrix_complete_20261225/aggregate_summary.json"
OUT_DIR = ROOT / "docs/figures"

MODEL_ORDER = [
    ("efficientnet_b0", "EfficientNet-B0"),
    ("deit_small", "DeiT-S"),
    ("coatnet_0", "CoAtNet-0"),
    ("hybrid_coral", "Cross-attn + CORAL"),
    ("hybrid_late_coral", "Late fusion + CORAL"),
    ("hybrid_cross_attention_ce", "Cross-attn + CE"),
]
DATASET_ORDER = ["APTOS", "Messidor-2", "IDRiD", "DDR"]
COLORS = ["#4477AA", "#66CCEE", "#228833", "#CCBB44", "#EE6677", "#AA3377"]


def main() -> None:
    with AGGREGATE.open(encoding="utf-8") as stream:
        aggregate = json.load(stream)

    primary = [group for group in aggregate["groups"] if group["seed_count"] == 3]
    fig, axes = plt.subplots(2, 2, figsize=(9.0, 6.1), sharex=True, sharey=True)
    axes = axes.ravel()

    for ax, dataset in zip(axes, DATASET_ORDER):
        rows = {group["model_key"]: group for group in primary if group["dataset"] == dataset}
        for y, (model_key, label), color in zip(range(len(MODEL_ORDER)), MODEL_ORDER, COLORS):
            metric = rows[model_key]["metrics"]["qwk"]
            mean = metric["mean"]
            sd = metric["sample_sd"]
            ax.errorbar(
                mean,
                y,
                xerr=sd,
                fmt="o",
                color=color,
                ecolor=color,
                markersize=5.2,
                capsize=2.5,
                linewidth=1.2,
                zorder=3,
            )
        ax.set_title(dataset, loc="left", fontsize=10, fontweight="bold")
        ax.set_yticks(range(len(MODEL_ORDER)), [label for _, label in MODEL_ORDER])
        ax.grid(axis="x", color="#dddddd", linewidth=0.7)
        ax.set_axisbelow(True)
        ax.spines[["top", "right", "left"]].set_visible(False)
        ax.tick_params(axis="y", length=0, labelsize=8)
        ax.tick_params(axis="x", labelsize=8)

    for ax in axes:
        ax.set_xlim(0.1, 1.0)
        ax.set_xticks([0.2, 0.4, 0.6, 0.8, 1.0])
    axes[0].invert_yaxis()
    fig.supxlabel("Quadratic weighted kappa (mean ± sample SD across 3 seeds)", fontsize=9, y=0.018)
    fig.suptitle("Primary model comparison across internal and external test sets", fontsize=12, y=0.99)
    fig.tight_layout(rect=(0.0, 0.065, 1.0, 0.96), h_pad=1.1, w_pad=1.2)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT_DIR / "ICIP_primary_QWK_by_dataset.pdf", bbox_inches="tight")
    fig.savefig(OUT_DIR / "ICIP_primary_QWK_by_dataset.png", dpi=240, bbox_inches="tight")
    plt.close(fig)


if __name__ == "__main__":
    main()
