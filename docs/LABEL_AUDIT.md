# Label Mapping Audit

Updated: 2026-12-23

This audit describes what is encoded in the repository metadata. It does not independently certify each third-party annotation file's provenance.

## Five-grade endpoint

Use a shared numeric output order `0, 1, 2, 3, 4` and document the grade names as no DR, mild, moderate, severe, and proliferative DR. This five-grade mapping is consistent with the source dataset descriptions for APTOS, IDRiD, and DDR. Messidor-2 in the repository uses an adjudicated five-grade label file; its exact file provenance needs to be cited and documented separately.

## Binary grade-only endpoint

Recommended common derivation: **negative = grade 0–1; positive = grade 2–4**. Derive the model score as `P(grade 2) + P(grade 3) + P(grade 4)` from the five-grade probabilities, without a separately tuned threshold.

| Dataset / evaluated split | Repository label source | Grade-only negatives (0–1) | Positives (2–4) | Check |
|---|---|---:|---:|---|
| APTOS test, n=350 | `data/experiment_metadata_leakage_controlled.csv` (`label`) and `data/aptos/aptos_metadata.csv` (`dr_grade`, `referable_dr`) | 214 | 136 | Current fixed test partition after exact- and reviewed near-duplicate controls. |
| Messidor-2, n=1,740 | `data/experiment_metadata_leakage_controlled.csv` (`label`) | 1,285 | 455 | Four exact duplicate image records were collapsed from the 1,744 gradable labeled records. |
| IDRiD official test, n=103 | `data/experiment_metadata_leakage_controlled.csv` (`label`) | 39 | 64 | Binary target derived from grade. |
| DDR test, n=3,725 | `data/experiment_metadata_leakage_controlled.csv` (`label`) | 2,035 | 1,690 | Ungradable images are absent; 34 exact duplicate rows were removed from the prior 3,759 test records. |

The current five-grade counts (0/1/2/3/4) are: APTOS test 180/34/92/17/27; Messidor-2 1,017/268/345/75/35; IDRiD test 34/5/32/19/13; DDR test 1,846/189/1,344/71/275. Earlier versions of this audit and historical result artifacts refer to the pre-control partitions (APTOS test n=366, Messidor-2 n=1,744, DDR test n=3,759); those counts are not the current protocol evaluation sizes.

## Messidor-2 DME distinction

The DME audit below joins the 1,740 current leakage-controlled Messidor-2 records by image filename to `data/messidor2/messidor_metadata.csv`. Of these current records, 150 have DME=1. Eight are grade 1; the other 142 are already grade 2–4. Therefore:

- Current grade-only referable target marks 455 images positive.
- A rule that marks grade 2–4 **or DME-positive** would mark 463 positive images, flipping 8 grade-1/DME cases.
- Do not call the current binary target DME-inclusive. If included, report it as a separately named secondary endpoint and retain the grade-only endpoint for cross-dataset comparison.

## Provenance and limits

- APTOS grade definitions are stated on the Kaggle competition page: https://www.kaggle.com/competitions/APTOS2019-blindness-detection/data
- IDRiD describes image-level DR grades 0–4 and its official 413/103 train/test split: https://www.mdpi.com/2306-5729/3/3/25
- DDR describes five DR severity levels plus a separate ungradable category; the current external metadata contains only grade 0–4: https://github.com/nkicsl/DDR-dataset
- The local image set is attributed in notebook output to Kaggle `mariaherrerot/messidor2preprocess`, version 2. Before duplicate removal, all 1,744 gradable images are 512 × 512 and have grade counts 1,017/270/347/75/35. The shared Kaggle labels were matched by image identifier to the Google Brain adjudicated-grade CSV with no grade, DME, or gradability mismatches. The original image-access receipt and a first-party license/card snapshot are still not archived, so package identity in notebook output does not by itself resolve the license and redistribution question.
- Local SHA-256 values: `messidor_data.csv` = `5ddc3facb6677851758a407b6a85a8940e2f3a777400029529774a8dd057d4cb`; `messidor_metadata.csv` = `44688ff4bef1dd1336472d226f5a8410a8dc9a8e12d03a147ae17ce2d197976d`; `messidor_unified_metadata.csv` = `3b979e10471a2258d6212c11c324e8a3755d807f7e064ee5aa432a154fe774a2`.
- A recent cross-dataset analysis states that the Kaggle label file has the same structure as the Google Brain adjudication file, but says the Kaggle dataset description does not establish that it is an unmodified copy. Treat our local labels as third-party adjudicated labels with uncertain file provenance unless the download/source documentation can be recovered: https://pmc.ncbi.nlm.nih.gov/articles/PMC13761502/
- Before submission, cite the actual Kaggle image/label distribution and Google Brain/Krause adjudication reference, report the provenance limitation, and retain these local checksums. Do not describe the CSV as a verified official label release.
