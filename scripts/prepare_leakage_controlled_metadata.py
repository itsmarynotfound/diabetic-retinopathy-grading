"""Deduplicate exact images and create a fixed stratified APTOS split."""

from __future__ import annotations

import argparse
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
from sklearn.model_selection import train_test_split


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_METADATA = ROOT / "data/experiment_metadata_verified.csv"
DEFAULT_HASHES = ROOT / "results/data_leakage_audit/image_hash_records.csv"
DEFAULT_NEAR_DUPLICATE_EXCLUSIONS = ROOT / "results/data_leakage_audit/confirmed_near_duplicate_exclusions.csv"
DEFAULT_OUTPUT = ROOT / "data/experiment_metadata_leakage_controlled.csv"
SPLIT_SEED = 20261219


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--metadata", type=Path, default=DEFAULT_METADATA)
    parser.add_argument("--hash-records", type=Path, default=DEFAULT_HASHES)
    parser.add_argument("--near-duplicate-exclusions", type=Path, default=DEFAULT_NEAR_DUPLICATE_EXCLUSIONS)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--report", type=Path, default=ROOT / "results/data_leakage_audit/leakage_controlled_split.json")
    args = parser.parse_args()
    metadata_path = args.metadata if args.metadata.is_absolute() else ROOT / args.metadata
    hashes_path = args.hash_records if args.hash_records.is_absolute() else ROOT / args.hash_records
    near_exclusions_path = (
        args.near_duplicate_exclusions if args.near_duplicate_exclusions.is_absolute()
        else ROOT / args.near_duplicate_exclusions
    )
    output_path = args.output if args.output.is_absolute() else ROOT / args.output
    report_path = args.report if args.report.is_absolute() else ROOT / args.report

    source = pd.read_csv(metadata_path)
    hashes = pd.read_csv(hashes_path)
    source["metadata_path_key"] = source["image_path"].map(
        lambda path: Path(path).name
    )
    source["metadata_path_key"] = source["dataset"].astype(str) + "::" + source["metadata_path_key"]
    if source["metadata_path_key"].duplicated().any() or hashes["metadata_path_key"].duplicated().any():
        raise ValueError("Source metadata or hash audit contains repeated paths; resolve before preparing splits")
    merged = source.merge(
        hashes[["metadata_path_key", "decoded_rgb_sha256"]],
        on="metadata_path_key", how="left", validate="one_to_one",
    )
    if merged["decoded_rgb_sha256"].isna().any() or len(merged) != len(source):
        raise ValueError("Hash audit does not cover every metadata row exactly once")

    group_keys = ["dataset", "decoded_rgb_sha256"]
    group_stats = merged.groupby(group_keys, sort=False).agg(
        record_count=("image_path", "size"),
        label_count=("label", "nunique"),
    ).reset_index()
    conflicting_keys = group_stats[group_stats["label_count"] > 1][group_keys]
    conflicts = merged.merge(conflicting_keys, on=group_keys, how="inner")

    near_exclusions = pd.read_csv(near_exclusions_path)
    if near_exclusions.duplicated(["dataset", "image_id"]).any():
        raise ValueError("Near-duplicate exclusion manifest repeats an image")
    near_matches = merged.assign(
        image_id=merged["image_path"].map(lambda path: Path(path).name)
    ).merge(
        near_exclusions[["dataset", "image_id", "original_split", "label"]],
        left_on=["dataset", "image_id", "split", "label"],
        right_on=["dataset", "image_id", "original_split", "label"],
        how="inner",
    )
    if len(near_matches) != len(near_exclusions):
        raise ValueError("Near-duplicate exclusion manifest does not match source dataset/split/grade records")
    excluded_near_keys = set(zip(near_exclusions["dataset"], near_exclusions["image_id"]))
    exact_exclusion_keys = set(zip(
        conflicts["dataset"], conflicts["image_path"].map(lambda path: Path(path).name)
    ))
    near_exclusions_already_removed = excluded_near_keys & exact_exclusion_keys
    clean = merged.merge(conflicting_keys.assign(_conflict=True), on=group_keys, how="left")
    clean = clean[clean["_conflict"].isna()].drop(columns="_conflict")
    clean_ids = clean["image_path"].map(lambda path: Path(path).name)
    clean = clean.loc[
        ~pd.MultiIndex.from_arrays([clean["dataset"], clean_ids]).isin(excluded_near_keys)
    ].copy()

    cross_dataset = clean.groupby("decoded_rgb_sha256")["dataset"].nunique()
    if (cross_dataset > 1).any():
        raise ValueError("Exact pixel duplicates cross dataset boundaries; resolve these manually before splitting")

    duplicate_mask = clean.duplicated(group_keys, keep="first")
    removed_consistent_duplicates = clean.loc[duplicate_mask].copy()
    clean = clean.loc[~duplicate_mask].copy()

    aptos = clean[clean["dataset"] == "APTOS"].copy()
    if aptos["label"].nunique() != 5:
        raise ValueError("APTOS must retain all five grades after excluding conflicting exact duplicates")
    train_validation, test = train_test_split(
        aptos, test_size=350, random_state=SPLIT_SEED, stratify=aptos["label"]
    )
    train, validation = train_test_split(
        train_validation, test_size=350, random_state=SPLIT_SEED + 1,
        stratify=train_validation["label"],
    )
    aptos_split = pd.Series(index=aptos.index, dtype="object")
    aptos_split.loc[train.index] = "train"
    aptos_split.loc[validation.index] = "validation"
    aptos_split.loc[test.index] = "test"
    clean.loc[aptos.index, "split"] = aptos_split

    output = clean[["image_path", "label", "split", "dataset"]].sort_values(
        ["dataset", "split", "image_path"]
    ).reset_index(drop=True)
    if output.duplicated(["dataset", "image_path"]).any():
        raise ValueError("Prepared metadata still contains repeated image paths")
    verification = output.copy()
    verification["metadata_path_key"] = (
        verification["dataset"].astype(str)
        + "::"
        + verification["image_path"].map(lambda path: Path(path).name)
    )
    verification = verification.merge(
        hashes[["metadata_path_key", "decoded_rgb_sha256"]],
        on="metadata_path_key", how="left", validate="one_to_one",
    )
    if verification["decoded_rgb_sha256"].isna().any():
        raise ValueError("Prepared metadata is missing decoded-pixel hashes")
    if verification.duplicated(["dataset", "decoded_rgb_sha256"]).any():
        raise ValueError("Prepared metadata still contains exact duplicates within a dataset")
    aptos_splits = {
        split: set(group["decoded_rgb_sha256"])
        for split, group in verification[verification["dataset"] == "APTOS"].groupby("split")
    }
    split_names = sorted(aptos_splits)
    for index, first in enumerate(split_names):
        for second in split_names[index + 1 :]:
            if aptos_splits[first] & aptos_splits[second]:
                raise ValueError(f"APTOS exact image content overlaps {first} and {second}")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output.to_csv(output_path, index=False)

    report = {
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "source_metadata_path": str(metadata_path),
        "source_metadata_sha256": file_sha256(metadata_path),
        "exact_hash_records_path": str(hashes_path),
        "exact_hash_records_sha256": file_sha256(hashes_path),
        "manual_near_duplicate_exclusions_path": str(near_exclusions_path),
        "manual_near_duplicate_exclusions_sha256": file_sha256(near_exclusions_path),
        "output_metadata_path": str(output_path),
        "output_metadata_sha256": file_sha256(output_path),
        "source_record_count": int(len(source)),
        "conflicting_exact_image_groups_excluded": int(len(conflicting_keys)),
        "records_excluded_for_conflicting_labels": int(len(conflicts)),
        "confirmed_near_duplicate_groups_excluded": int(near_exclusions["group_id"].nunique()),
        "records_excluded_for_confirmed_near_duplicates": int(len(excluded_near_keys - near_exclusions_already_removed)),
        "near_duplicate_manifest_rows_already_excluded_for_conflicting_labels": int(len(near_exclusions_already_removed)),
        "consistent_exact_duplicate_records_removed": int(len(removed_consistent_duplicates)),
        "output_record_count": int(len(output)),
        "aptos_split_seed": SPLIT_SEED,
        "aptos_test_split_random_state": SPLIT_SEED,
        "aptos_validation_split_random_state": SPLIT_SEED + 1,
        "aptos_split_method": "two-stage stratified random split after conflicting exact-image groups and manually confirmed near-duplicate groups were excluded, then consistent exact duplicates collapsed",
        "dataset_split_counts": {
            f"{dataset} / {split}": int(count)
            for (dataset, split), count in output.groupby(["dataset", "split"]).size().items()
        },
        "aptos_class_counts_by_split": {
            split: {
                str(int(label)): int(count)
                for label, count in rows.groupby("label").size().items()
            }
            for split, rows in output[output["dataset"] == "APTOS"].groupby("split")
        },
        "excluded_conflicting_image_ids": sorted(conflicts["image_path"].map(lambda path: Path(path).name).unique().tolist()),
        "remaining_exact_duplicates_within_dataset": 0,
        "patient_level_split_claim_supported": False,
        "method_limitations": f"{near_exclusions['group_id'].nunique()} high-confidence near-duplicate APTOS groups were manually excluded after side-by-side review and 224px grayscale SSIM scoring. The broad perceptual-hash screen is low precision; comprehensive near-duplicate exclusion is not established. Patient identifiers are unavailable, so this is not patient-level split validation.",
    }
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
