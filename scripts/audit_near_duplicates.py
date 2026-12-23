"""Find perceptual-hash near-duplicate candidates for manual review."""

from __future__ import annotations

import argparse
import hashlib
import itertools
import json
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image
from scipy.ndimage import gaussian_filter


ROOT = Path(__file__).resolve().parents[1]
DEFAULT_METADATA = ROOT / "data/experiment_metadata_verified.csv"
DEFAULT_HASH_RECORDS = ROOT / "results/data_leakage_audit/image_hash_records.csv"
DEFAULT_OUTPUT = ROOT / "results/data_leakage_audit"
PHASH_SIZE = 32
PHASH_LOW_FREQUENCY_SIZE = 8


def dct_matrix(size: int) -> np.ndarray:
    positions = np.arange(size, dtype=np.float64)
    frequencies = positions[:, None]
    basis = np.cos(np.pi * (2.0 * positions + 1.0) * frequencies / (2.0 * size))
    basis[0] *= 1.0 / np.sqrt(2.0)
    return basis * np.sqrt(2.0 / size)


DCT_MATRIX = dct_matrix(PHASH_SIZE)


def perceptual_hash(path: Path) -> int:
    with Image.open(path) as source:
        grayscale = source.convert("L").resize(
            (PHASH_SIZE, PHASH_SIZE), Image.Resampling.LANCZOS
        )
        pixels = np.asarray(grayscale, dtype=np.float64)
    coefficients = DCT_MATRIX @ pixels @ DCT_MATRIX.T
    low = coefficients[:PHASH_LOW_FREQUENCY_SIZE, :PHASH_LOW_FREQUENCY_SIZE].reshape(-1)
    median = np.median(low[1:])
    bits = low > median
    bits[0] = False
    return int.from_bytes(np.packbits(bits, bitorder="big").tobytes(), "big")


def difference_hash(path: Path) -> int:
    with Image.open(path) as source:
        grayscale = source.convert("L").resize(
            (9, 8), Image.Resampling.LANCZOS
        )
        pixels = np.asarray(grayscale, dtype=np.uint8)
    bits = pixels[:, 1:] > pixels[:, :-1]
    return int.from_bytes(np.packbits(bits.reshape(-1), bitorder="big").tobytes(), "big")


def ssim_224_grayscale(first_path: Path, second_path: Path) -> float:
    with Image.open(first_path) as source:
        first = np.asarray(
            source.convert("L").resize((224, 224), Image.Resampling.LANCZOS),
            dtype=np.float64,
        )
    with Image.open(second_path) as source:
        second = np.asarray(
            source.convert("L").resize((224, 224), Image.Resampling.LANCZOS),
            dtype=np.float64,
        )
    mean_first = gaussian_filter(first, 1.5)
    mean_second = gaussian_filter(second, 1.5)
    variance_first = gaussian_filter(first * first, 1.5) - mean_first * mean_first
    variance_second = gaussian_filter(second * second, 1.5) - mean_second * mean_second
    covariance = gaussian_filter(first * second, 1.5) - mean_first * mean_second
    c1, c2 = 6.5025, 58.5225
    similarity = ((2 * mean_first * mean_second + c1) * (2 * covariance + c2)) / (
        (mean_first * mean_first + mean_second * mean_second + c1)
        * (variance_first + variance_second + c2)
    )
    return float(similarity.mean())


def candidate_pairs(hashes: list[int], max_distance: int) -> set[tuple[int, int]]:
    """Use pigeonhole chunk buckets, then verify full Hamming distance."""
    chunk_count = max_distance + 1
    buckets: dict[tuple[int, int], list[int]] = defaultdict(list)
    for index, value in enumerate(hashes):
        for chunk in range(chunk_count):
            start = chunk * 64 // chunk_count
            end = (chunk + 1) * 64 // chunk_count
            width = end - start
            shift = 64 - end
            part = (value >> shift) & ((1 << width) - 1)
            buckets[(chunk, part)].append(index)

    pairs: set[tuple[int, int]] = set()
    for members in buckets.values():
        if len(members) < 2:
            continue
        for first, second in itertools.combinations(members, 2):
            pair = (first, second) if first < second else (second, first)
            if pair not in pairs and (hashes[first] ^ hashes[second]).bit_count() <= max_distance:
                pairs.add(pair)
    return pairs


def components(size: int, pairs: set[tuple[int, int]]) -> dict[int, int]:
    parent = list(range(size))

    def find(value: int) -> int:
        while parent[value] != value:
            parent[value] = parent[parent[value]]
            value = parent[value]
        return value

    for first, second in pairs:
        root_first, root_second = find(first), find(second)
        if root_first != root_second:
            parent[root_second] = root_first
    involved = {index for pair in pairs for index in pair}
    roots = sorted({find(index) for index in involved})
    names = {root: index + 1 for index, root in enumerate(roots)}
    return {index: names[find(index)] for first, second in pairs for index in (first, second)}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--metadata", type=Path, default=DEFAULT_METADATA)
    parser.add_argument("--hash-records", type=Path, default=DEFAULT_HASH_RECORDS)
    parser.add_argument("--output-dir", type=Path, default=DEFAULT_OUTPUT)
    parser.add_argument("--max-hamming-distance", type=int, default=4)
    parser.add_argument("--max-dhash-distance", type=int, default=8)
    args = parser.parse_args()
    if not 1 <= args.max_hamming_distance <= 8:
        raise ValueError("max-hamming-distance must be between 1 and 8")
    if not 1 <= args.max_dhash_distance <= 16:
        raise ValueError("max-dhash-distance must be between 1 and 16")
    metadata_path = args.metadata if args.metadata.is_absolute() else ROOT / args.metadata
    hash_path = args.hash_records if args.hash_records.is_absolute() else ROOT / args.hash_records
    output_dir = args.output_dir if args.output_dir.is_absolute() else ROOT / args.output_dir

    metadata = pd.read_csv(metadata_path)
    metadata["image_id"] = metadata["image_path"].map(lambda value: Path(value).name)
    metadata["metadata_path_key"] = metadata["dataset"].astype(str) + "::" + metadata["image_id"]
    exact = pd.read_csv(hash_path)[["metadata_path_key", "decoded_rgb_sha256"]]
    records = metadata.merge(exact, on="metadata_path_key", how="left", validate="one_to_one")
    if records["decoded_rgb_sha256"].isna().any():
        raise ValueError("Exact-hash audit does not cover every study image")

    output_dir.mkdir(parents=True, exist_ok=True)
    metadata_hash = hashlib.sha256(metadata_path.read_bytes()).hexdigest()
    cache_path = output_dir / "near_duplicate_image_hashes.npz"
    if cache_path.is_file():
        with np.load(cache_path) as cached:
            if str(cached["metadata_sha256"].item()) != metadata_hash:
                raise ValueError("Near-duplicate hash cache belongs to different metadata")
            perceptual_hashes = cached["phash"].astype(object).tolist()
            difference_hashes = cached["dhash"].astype(object).tolist()
    else:
        perceptual_hashes = []
        difference_hashes = []
        for path in records["image_path"]:
            image_path = Path(path)
            if not image_path.is_file():
                raise FileNotFoundError(image_path)
            perceptual_hashes.append(perceptual_hash(image_path))
            difference_hashes.append(difference_hash(image_path))
        np.savez_compressed(
            cache_path,
            phash=np.asarray(perceptual_hashes, dtype=np.uint64),
            dhash=np.asarray(difference_hashes, dtype=np.uint64),
            metadata_sha256=metadata_hash,
        )

    pairs = candidate_pairs(perceptual_hashes, args.max_hamming_distance)
    refined_pairs = {
        pair for pair in pairs
        if (difference_hashes[pair[0]] ^ difference_hashes[pair[1]]).bit_count()
        <= args.max_dhash_distance
    }
    group_ids = components(len(records), refined_pairs)
    rows = []
    for first, second in sorted(pairs):
        a, b = records.iloc[first], records.iloc[second]
        rows.append({
            "image_id_a": a["image_id"],
            "dataset_a": a["dataset"],
            "split_a": a["split"],
            "label_a": int(a["label"]),
            "image_id_b": b["image_id"],
            "dataset_b": b["dataset"],
            "split_b": b["split"],
            "label_b": int(b["label"]),
            "hamming_distance": (perceptual_hashes[first] ^ perceptual_hashes[second]).bit_count(),
            "dhash_distance": (difference_hashes[first] ^ difference_hashes[second]).bit_count(),
            "same_decoded_rgb_sha256": a["decoded_rgb_sha256"] == b["decoded_rgb_sha256"],
            "passes_combined_filter": (first, second) in refined_pairs,
            "candidate_group": group_ids.get(first) if (first, second) in refined_pairs else None,
        })
    candidates = pd.DataFrame(rows)
    review_mask = (
        (candidates["hamming_distance"] <= 2)
        & (candidates["dhash_distance"] <= 3)
        & ~candidates["same_decoded_rgb_sha256"]
        & (
            ((candidates["dataset_a"] == "APTOS") & (candidates["dataset_b"] == "APTOS")
             & (candidates["split_a"] != candidates["split_b"]))
            | (candidates["dataset_a"] != candidates["dataset_b"])
        )
    )
    manual_review = candidates[review_mask].copy()
    path_lookup = {
        (str(row.dataset), str(row.image_id)): Path(row.image_path)
        for row in records.itertuples()
    }
    manual_review["ssim_224_gray"] = [
        ssim_224_grayscale(
            path_lookup[(str(row.dataset_a), str(row.image_id_a))],
            path_lookup[(str(row.dataset_b), str(row.image_id_b))],
        )
        for row in manual_review.itertuples()
    ]
    output_dir.mkdir(parents=True, exist_ok=True)
    phash_path = output_dir / "near_duplicate_candidates_phash.csv"
    combined_path = output_dir / "near_duplicate_candidates_phash_dhash.csv"
    review_path = output_dir / "near_duplicate_manual_review.csv"
    candidates.to_csv(phash_path, index=False)
    candidates[candidates["passes_combined_filter"]].to_csv(combined_path, index=False)
    manual_review.to_csv(review_path, index=False)
    refined = candidates[candidates["passes_combined_filter"]]
    summary = {
        "created_at_utc": datetime.now(timezone.utc).isoformat(),
        "metadata_sha256": metadata_hash,
        "records_checked": len(records),
        "method": "64-bit perceptual hash from 32x32 grayscale DCT; candidate retrieval by (threshold+1) chunk buckets; full Hamming distance verification",
        "max_hamming_distance": args.max_hamming_distance,
        "max_dhash_distance": args.max_dhash_distance,
        "phash_only_candidate_pair_count": len(pairs),
        "combined_filter_candidate_pair_count": len(refined_pairs),
        "combined_filter_candidate_group_count": len(set(group_ids.values())),
        "exact_pixel_pair_count": int(candidates["same_decoded_rgb_sha256"].sum()) if len(candidates) else 0,
        "combined_filter_candidate_pairs_crossing_aptos_splits": int((
            (refined.dataset_a == "APTOS") & (refined.dataset_b == "APTOS")
            & (refined.split_a != refined.split_b)
        ).sum()) if len(refined) else 0,
        "combined_filter_candidate_pairs_crossing_datasets": int((refined.dataset_a != refined.dataset_b).sum()) if len(refined) else 0,
        "combined_filter_candidate_pairs_with_label_disagreement": int((refined.label_a != refined.label_b).sum()) if len(refined) else 0,
        "manual_review_candidate_pair_count": int(len(manual_review)),
        "manual_review_pairs_ssim_ge_0_995": int((manual_review["ssim_224_gray"] >= 0.995).sum()),
        "review_note": "Perceptual-hash matches are candidates only. The cross-filter is a conservative retrieval aid, not proof of identity. Inspect pairs visually before changing metadata, labels, or splits; similar fundus appearance can yield false positives.",
        "phash_candidate_csv": str(phash_path.relative_to(ROOT)) if phash_path.is_relative_to(ROOT) else phash_path.name,
        "combined_candidate_csv": str(combined_path.relative_to(ROOT)) if combined_path.is_relative_to(ROOT) else combined_path.name,
        "manual_review_csv": str(review_path.relative_to(ROOT)) if review_path.is_relative_to(ROOT) else review_path.name,
    }
    summary_path = output_dir / "near_duplicate_audit.json"
    summary_path.write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
