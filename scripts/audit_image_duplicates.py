"""Audit exact file and decoded-pixel duplicates in the fixed study metadata."""

from __future__ import annotations

import argparse
import hashlib
import io
import json
import re
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
from PIL import Image


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_METADATA = ROOT / "data/experiment_metadata_verified.csv"
DEFAULT_OUTPUT = ROOT / "results/data_leakage_audit"


def decoded_rgb_hash(payload: bytes) -> str:
    with Image.open(io.BytesIO(payload)) as source:
        image = source.convert("RGB")
        digest = hashlib.sha256()
        digest.update(f"{image.width}x{image.height}:RGB:".encode())
        digest.update(image.tobytes())
        return digest.hexdigest()


def duplicate_groups(records: list[dict], hash_field: str) -> list[list[dict]]:
    grouped: dict[str, list[dict]] = defaultdict(list)
    for record in records:
        grouped[record[hash_field]].append(record)
    return [members for members in grouped.values() if len(members) > 1]


def summarize_groups(groups: list[list[dict]]) -> dict:
    cross_split = []
    cross_dataset = []
    conflicting_labels = []
    for members in groups:
        datasets = {item["dataset"] for item in members}
        dataset_splits = {(item["dataset"], item["split"]) for item in members}
        if len(datasets) > 1:
            cross_dataset.append(members)
        if any(
            len({item["split"] for item in members if item["dataset"] == dataset}) > 1
            for dataset in datasets
        ):
            cross_split.append(members)
        if len({str(item["label"]) for item in members}) > 1:
            conflicting_labels.append(members)
    return {
        "duplicate_group_count": len(groups),
        "records_in_duplicate_groups": sum(map(len, groups)),
        "duplicate_excess_records": sum(len(group) - 1 for group in groups),
        "groups_spanning_splits_within_dataset": len(cross_split),
        "groups_spanning_datasets": len(cross_dataset),
        "groups_with_label_conflicts": len(conflicting_labels),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--metadata", type=Path, default=DEFAULT_METADATA)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    metadata_path = args.metadata if args.metadata.is_absolute() else ROOT / args.metadata
    output_dir = args.output_dir if args.output_dir.is_absolute() else ROOT / args.output_dir

    metadata = pd.read_csv(metadata_path)
    required = {"image_path", "label", "split", "dataset"}
    missing_columns = sorted(required.difference(metadata.columns))
    if missing_columns:
        raise ValueError(f"Metadata lacks required columns: {missing_columns}")
    metadata_ids = metadata.assign(
        image_id=metadata["image_path"].map(lambda path: Path(path).name)
    )
    if metadata_ids.duplicated(["dataset", "image_id"]).any():
        raise ValueError("Image IDs are not unique within a dataset; use a stable relative path key")
    patient_fields = [
        column for column in metadata.columns
        if re.search(r"patient|subject|person|participant", column, flags=re.IGNORECASE)
    ]

    records = []
    missing_paths = []
    for row in metadata.itertuples(index=False):
        image_path = Path(row.image_path)
        if not image_path.is_file():
            missing_paths.append(str(image_path))
            continue
        payload = image_path.read_bytes()
        records.append({
            "dataset": str(row.dataset),
            "split": str(row.split),
            "label": int(row.label),
            "image_id": image_path.name,
            "metadata_path_key": f"{row.dataset}::{image_path.name}",
            "file_sha256": hashlib.sha256(payload).hexdigest(),
            "decoded_rgb_sha256": decoded_rgb_hash(payload),
        })
    if missing_paths:
        preview = "\n".join(missing_paths[:20])
        raise FileNotFoundError(f"Missing {len(missing_paths)} image files; first paths:\n{preview}")

    file_groups = duplicate_groups(records, "file_sha256")
    pixel_groups = duplicate_groups(records, "decoded_rgb_sha256")
    report = {
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "metadata_path": str(metadata_path),
        "metadata_sha256": hashlib.sha256(metadata_path.read_bytes()).hexdigest(),
        "records_checked": len(records),
        "dataset_split_counts": {
            f"{dataset} / {split}": int(count)
            for (dataset, split), count in metadata.groupby(["dataset", "split"]).size().items()
        },
        "patient_identifier_fields_in_study_metadata": patient_fields,
        "patient_level_split_claim_supported": bool(patient_fields),
        "raw_file_hash": summarize_groups(file_groups),
        "decoded_rgb_content_hash": summarize_groups(pixel_groups),
        "method_note": "Exact duplicate audit only. Decoded RGB hashing catches byte-different encodings with identical decoded pixels; it does not detect resized, cropped, rotated, or otherwise near-duplicate images.",
    }

    duplicate_rows = []
    for group_id, members in enumerate(pixel_groups, start=1):
        datasets = sorted({item["dataset"] for item in members})
        splits = sorted({f"{item['dataset']}:{item['split']}" for item in members})
        for item in members:
            duplicate_rows.append({
                "duplicate_group": group_id,
                "decoded_rgb_sha256": item["decoded_rgb_sha256"],
                "dataset": item["dataset"],
                "split": item["split"],
                "label": item["label"],
                "image_id": item["image_id"],
                "datasets_in_group": ";".join(datasets),
                "splits_in_group": ";".join(splits),
            })
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "exact_duplicate_audit.json").write_text(json.dumps(report, indent=2) + "\n")
    pd.DataFrame(records).to_csv(output_dir / "image_hash_records.csv", index=False)
    pd.DataFrame(duplicate_rows, columns=[
        "duplicate_group", "decoded_rgb_sha256", "dataset", "split", "label",
        "image_id", "datasets_in_group", "splits_in_group",
    ]).to_csv(output_dir / "exact_duplicate_groups.csv", index=False)
    print(json.dumps(report, indent=2))
    print(f"Saved audit artifacts under {output_dir}")


if __name__ == "__main__":
    main()
