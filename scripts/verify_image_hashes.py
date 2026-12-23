"""Verify current study image files against the exact-duplicate audit hashes."""

from __future__ import annotations

import argparse
import hashlib
from pathlib import Path

import pandas as pd


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_METADATA = ROOT / "data/experiment_metadata_leakage_controlled.csv"
DEFAULT_HASHES = ROOT / "results/data_leakage_audit/image_hash_records.csv"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for block in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--metadata", type=Path, default=DEFAULT_METADATA)
    parser.add_argument("--hash-records", type=Path, default=DEFAULT_HASHES)
    args = parser.parse_args()
    metadata_path = args.metadata if args.metadata.is_absolute() else ROOT / args.metadata
    hashes_path = args.hash_records if args.hash_records.is_absolute() else ROOT / args.hash_records

    metadata = pd.read_csv(metadata_path)
    required = {"image_path", "split", "dataset"}
    if missing := required.difference(metadata.columns):
        raise ValueError(f"Metadata is missing columns: {sorted(missing)}")
    metadata["image_id"] = metadata["image_path"].map(lambda value: Path(value).name)
    metadata["metadata_path_key"] = metadata["dataset"].astype(str) + "::" + metadata["image_id"]
    if metadata["metadata_path_key"].duplicated().any():
        raise ValueError("Metadata repeats dataset/image identifiers")

    hashes = pd.read_csv(hashes_path)
    hash_required = {"metadata_path_key", "file_sha256"}
    if missing := hash_required.difference(hashes.columns):
        raise ValueError(f"Hash records are missing columns: {sorted(missing)}")
    if hashes["metadata_path_key"].duplicated().any():
        raise ValueError("Hash records repeat dataset/image identifiers")
    records = metadata.merge(
        hashes[["metadata_path_key", "file_sha256"]],
        on="metadata_path_key", how="left", validate="one_to_one",
    )
    missing_hashes = int(records["file_sha256"].isna().sum())
    missing_files: list[tuple[str, str, str]] = []
    mismatches: list[tuple[str, str, str]] = []
    for row in records.itertuples():
        path = Path(row.image_path)
        identity = (str(row.dataset), str(row.split), str(row.image_id))
        if not path.is_file():
            missing_files.append(identity)
        elif sha256_file(path) != row.file_sha256:
            mismatches.append(identity)

    print(f"Study images checked: {len(records)}")
    print(f"Missing audit hashes: {missing_hashes}")
    print(f"Missing image files: {len(missing_files)}")
    print(f"SHA-256 mismatches: {len(mismatches)}")
    print("Rows by dataset/split:")
    print(records.groupby(["dataset", "split"]).size().to_string())
    if missing_hashes or missing_files or mismatches:
        if missing_files:
            print(f"Missing file examples: {missing_files[:10]}")
        if mismatches:
            print(f"Mismatch examples: {mismatches[:10]}")
        return 1
    print("PASS: all current files match their exact-duplicate audit byte hashes")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
