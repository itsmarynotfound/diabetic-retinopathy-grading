# Exact-Duplicate and Split Audit

Updated: 2026-12-21

## Finding in the previous metadata

The previous `data/experiment_metadata_verified.csv` contains 9,268 records across the APTOS train/validation/test partitions and the configured external evaluation partitions. No patient or subject identifier field is present.

An exact SHA-256 audit of both original file bytes and decoded RGB pixels found the same 159 duplicate groups (325 records; 166 duplicate excess records). The byte-hash and decoded-pixel group memberships matched exactly. There were no exact duplicate groups spanning different datasets.

| Dataset | Exact duplicate groups | Records in groups | Groups crossing splits | Conflicting-label groups |
|---|---:|---:|---:|---:|
| APTOS | 123 | 251 | 46 | 30 |
| DDR test | 32 | 66 | 0 | 0 |
| Messidor-2 external test | 4 | 8 | 0 | 0 |
| IDRiD test | 0 | 0 | 0 | 0 |

Within APTOS, 22 duplicate groups crossed train/test, 22 crossed train/validation, and 2 crossed validation/test. Eleven of those cross-split groups also had conflicting labels. Across all 30 APTOS conflicting-label groups, 62 metadata records were associated with identical image content but different grades. These records cannot safely be assigned one severity label without an authoritative adjudication source.

Thus the old APTOS internal test was not an image-content-independent holdout. Its historical internal metrics should not be used as paper results. The old external sets had no exact cross-dataset image overlap, but the duplicated/conflicting APTOS training examples make those historical model fits less clean than the new protocol.

## Leakage-controlled metadata for new runs

Created `data/experiment_metadata_leakage_controlled.csv` without modifying the original metadata:

- Excluded all 62 records belonging to the 30 APTOS exact-content groups with inconsistent grades.
- A 64-bit DCT perceptual-hash screen alone produced many false positives on similar retinal scenes. The first strict cross-split candidate set (pHash distance ≤2, dHash distance ≤3) contained 21 pairs. Side-by-side visual review plus 224 × 224 grayscale SSIM ≥0.995 confirmed three APTOS near-duplicate groups (four pair links, seven records); six additional records were excluded, while one member was already removed with a conflicting exact-image group. Repeated scans after split regeneration then found two further near-identical APTOS pairs with conflicting grades 3 and 4: pHash=0, dHash=0, SSIM=0.999744 and 0.999638. Visual review confirmed the same retinal image in each pair. Both pairs were added to the exclusion manifest before regenerating the metadata. The five groups contain 11 source rows; one was already removed with its conflicting exact-image group, so near-duplicate exclusions removed 10 additional rows. The manifest is `results/data_leakage_audit/confirmed_near_duplicate_exclusions.csv`.
- Collapsed consistent exact duplicates to one record per dataset and image content: 96 APTOS, 34 DDR, and 4 Messidor-2 records removed.
- Recreated the APTOS split after exclusions and deduplication using stratification: test random state `20261219`, then validation random state `20261220`; train 2,794; validation 350; test 350.
- Retained 1,740 unique Messidor-2, 3,725 unique DDR, and 103 IDRiD test images.
- The current prepared metadata contains 9,062 records total, including 3,494 APTOS records across its three splits.
- Re-screened the final 9,062-row metadata after all five confirmed groups were removed. The run checked all records and produced 19 strict manual-review candidates; none reached SSIM ≥0.995. No further high-confidence near-duplicate exclusions were made. Its detailed outputs are in `results/data_leakage_audit_final_v2/`; the report binds the run to the current metadata SHA-256.
- Re-hashed all 9,062 image files in the current controlled metadata and compared them with the byte-level SHA-256 values recorded by the exact-duplicate audit. All metadata rows had a matching audit record, all files were present, and there were zero content mismatches across every dataset/split. This confirms the current local files still match the files used in the duplicate audit; it does not recover the original download archive version or license receipt.
- Repeat the integrity check with `python scripts/verify_image_hashes.py`.
- Verified zero exact RGB-content duplicates remain within any dataset and zero APTOS exact-content overlap remains across train, validation, and test.

The new split excludes exact image-content repeats and the five visually confirmed near-duplicate groups found by the stated screens. The perceptual-hash screen is low precision on fundus images, so comprehensive near-duplicate exclusion is not established. Patient IDs are unavailable, and the split is not patient-disjoint or an official preassigned test split.

Reproduce the audit and metadata generation with:

```bash
python scripts/audit_image_duplicates.py
python scripts/audit_near_duplicates.py
python scripts/prepare_leakage_controlled_metadata.py
```

The raw hash records and aggregate reports are in `results/data_leakage_audit/`. The common experiment config now points to the leakage-controlled metadata and revised sample counts. Historical result artifacts remain unchanged and must be labeled as exploratory.
