# Label Mapping Audit

Updated: 2026-12-16

This audit describes what is encoded in the repository metadata. It does not independently certify each third-party annotation file's provenance.

## Five-grade endpoint

Use a shared numeric output order `0, 1, 2, 3, 4` and document the grade names as no DR, mild, moderate, severe, and proliferative DR. This five-grade mapping is consistent with the source dataset descriptions for APTOS, IDRiD, and DDR. Messidor-2 in the repository uses an adjudicated five-grade label file; its exact file provenance needs to be cited and documented separately.

## Binary grade-only endpoint

Recommended common derivation: **negative = grade 0–1; positive = grade 2–4**. Derive the model score as `P(grade 2) + P(grade 3) + P(grade 4)` from the five-grade probabilities, without a separately tuned threshold.

| Dataset / evaluated split | Repository label source | Grade-only negatives (0–1) | Positives (2–4) | Check |
|---|---|---:|---:|---|
| APTOS test, n=366 | `data/experiment_metadata_verified.csv` (`label`) and `data/aptos/aptos_metadata.csv` (`dr_grade`, `referable_dr`) | 229 | 137 | Stored `referable_dr` equals `dr_grade >= 2` for all 3,662 images. |
| Messidor-2, n=1,744 | `data/messidor2/messidor_metadata.csv` (`dr_grade`, `referable_dr`) | 1,287 | 457 | Stored `referable_dr` equals `dr_grade >= 2` for all 1,744 images. |
| IDRiD official test, n=103 | `data/experiment_metadata_verified.csv` (`label`) | 39 | 64 | Binary target derived from grade. |
| DDR test, n=3,759 | `data/experiment_metadata_verified.csv` (`label`) | 2,069 | 1,690 | Ungradable images are absent from this five-grade evaluation metadata. |

## Messidor-2 DME distinction

The local metadata includes `adjudicated_dme`. Of 1,744 images, 151 have DME=1. Eight are grade 1; the other 143 are already grade 2–4. Therefore:

- Current stored `referable_dr` is **grade-only** and marks 457 images positive.
- A rule that marks grade 2–4 **or DME-positive** would mark 465 positive images, flipping 8 grade-1/DME cases.
- Do not call the current binary target DME-inclusive. If included, report it as a separately named secondary endpoint and retain the grade-only endpoint for cross-dataset comparison.

## Provenance and limits

- APTOS grade definitions are stated on the Kaggle competition page: https://www.kaggle.com/competitions/APTOS2019-blindness-detection/data
- IDRiD describes image-level DR grades 0–4 and its official 413/103 train/test split: https://www.mdpi.com/2306-5729/3/3/25
- DDR describes five DR severity levels plus a separate ungradable category; the current external metadata contains only grade 0–4: https://github.com/nkicsl/DDR-dataset
- The local image set is a **strong match, but not a proven match**, to Kaggle's `mariaherrerot/messidor2preprocess`: all 1,744 images are 512 × 512; grade counts are 1,017/270/347/75/35; and the filenames/CSV structure are consistent with that distribution. A recent paper explicitly used this Kaggle distribution. However, this repository contains no download record or Kaggle version identifier.
- Local SHA-256 values: `messidor_data.csv` = `5ddc3facb6677851758a407b6a85a8940e2f3a777400029529774a8dd057d4cb`; `messidor_metadata.csv` = `44688ff4bef1dd1336472d226f5a8410a8dc9a8e12d03a147ae17ce2d197976d`; `messidor_unified_metadata.csv` = `3b979e10471a2258d6212c11c324e8a3755d807f7e064ee5aa432a154fe774a2`.
- A recent cross-dataset analysis states that the Kaggle label file has the same structure as the Google Brain adjudication file, but says the Kaggle dataset description does not establish that it is an unmodified copy. Treat our local labels as third-party adjudicated labels with uncertain file provenance unless the download/source documentation can be recovered: https://pmc.ncbi.nlm.nih.gov/articles/PMC13761502/
- Before submission, cite the actual Kaggle image/label distribution and Google Brain/Krause adjudication reference, report the provenance limitation, and retain these local checksums. Do not describe the CSV as a verified official label release.
