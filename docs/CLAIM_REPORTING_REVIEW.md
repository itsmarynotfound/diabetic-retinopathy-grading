# CLAIM 2024 Reporting Review (working)

Updated: 2026-12-26

This is a focused completeness review of the results-complete working manuscript using selected items from the Checklist for Artificial Intelligence in Medical Imaging (CLAIM) 2024 Update. CLAIM is a reporting guideline, not a study-design or methodological-quality score. The review does not claim full checklist compliance. Final item/page mapping must be completed against the target conference template.

Primary source: Tejani et al., *Radiology: Artificial Intelligence* 2024, 6(4), e240300, DOI [10.1148/ryai.240300](https://doi.org/10.1148/ryai.240300). The update prefers “reference standard” over “ground truth” and recommends “internal testing” and “external testing” where “validation” could be ambiguous.

| CLAIM topic | Current draft evidence | Status / remaining action |
|---|---|---|
| Study design and intended role (items 5–6) | Retrospective image-level model comparison; no target adaptation; manuscript disclaims prospective/clinical performance. | Present. Keep intended use as research comparison, not a clinical diagnostic claim. |
| Data source and subset selection (items 7–10) | Dataset source/version, initial and final counts, exclusions, duplicate collapses, and final APTOS partitions are listed in Methods and audit docs. | Present in text. Convert to a flow diagram only if the selected venue benefits from it and has space. |
| Acquisition and population context (items 8, 13) | The manuscript records available source-reported acquisition details and distinguishes them from missing package-level metadata. | Partly addressed. Patient demographics and patient-level identifiers are unavailable in harmonized metadata; keep this limitation and do not attribute target-score differences to specific acquisition factors. |
| Reference standard (items 14–16) | Five-grade mappings and third-party Messidor-2 label provenance are described; grade/DME/gradable labels were matched by image identifier. | Partly present. State source-reported grader protocol and its limits; retain unresolved Kaggle image-package license/access caveat. |
| Preprocessing and model implementation (items 9, 17–20) | Resize, normalization, augmentation, checkpoint IDs, architecture, losses, optimizer, seeds, and validation-only checkpoint selection are specified and aligned with the completed run records. | Present in the working draft; verify exact venue-required software/version details during final copy edit. |
| Partition level and testing design (items 21, 32–33) | Image-level split and exact/near-duplicate audit are described; patient-level separation is not claimed. | Present. Say “internal testing” and “external testing” for this study; preserve “validation” inside titles or descriptions of cited prior studies. |
| Statistical uncertainty (items 29, 37–38) | Per-seed class-stratified bootstrap intervals, cross-seed mean/SD, and paired descriptive QWK contrasts are reported. | Results are present in the manuscript and supplements. Keep paired intervals explicitly descriptive, conditional on class counts, and not significance tests. |
| Data exclusions and error analysis (items 35, 39) | Audits record exclusions; the manuscript summarizes APTOS and external-set controls; evaluation artifacts include confusion matrices and predictions. | Exclusion counts are described. A compact flow summary and any qualitative error examples remain optional improvements subject to venue space and lawful artifact use. |
| Limitations and clinical implications (items 40–41) | Limits include fixed recipe, image-level splits, small IDRiD grade-1 count, label uncertainty, and no prospective testing. | Present in draft. Revisit wording after results; do not imply clinical deployment readiness. |
| Protocol and artifact availability (item 43) | Protocol v1.0/config/code are in the repository; source images are omitted. Derived metadata, predictions, and weights have unresolved source-term constraints. | Incomplete. Before release, identify which artifacts can legally be shared and give exact access conditions; do not promise public data or weights prematurely. |
| Funding and conflicts (item 44) | Not yet supplied in the working draft. | Add author-confirmed funding and conflict statements in the submission version. |

## Submission gate

- [ ] Confirm target venue and its reporting/supplement requirements.
- [x] Complete the 19-run experiment matrix, all 76 frozen evaluations, and replace results-pending language with verified results.
- [x] Add a compact data selection/exclusion summary and source-reported acquisition context.
- [ ] Resolve or accurately disclose dataset access terms; decide permitted code, metadata, predictions, and checkpoint release.
- [ ] Add author-confirmed funding/conflict statements and complete final CLAIM item/page mapping if requested or useful.
