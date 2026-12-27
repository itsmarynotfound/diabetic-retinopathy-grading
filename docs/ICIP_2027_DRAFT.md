# ICIP 2027 author writing outline and verified content map

**Status:** working target, not a submission-ready manuscript  
**Prepared:** 27 December 2026  
**Target:** 2027 IEEE International Conference on Image Processing (ICIP)

## How to use this file

This document is an outline and fact map for the author team. It preserves study design, measured results, and issues that must be resolved. Authors should compose the manuscript’s scientific prose themselves, check every statement against the cited source or project artifact, and make all scientific decisions. Do not copy this file as a paper manuscript.

The IEEE Signal Processing Society’s published LLM policy permits language editing, code/visualization assistance, and research ideation; it prohibits using an LLM to generate most or significant components of a manuscript and requires thorough verification of any tool output used. This outline is not a disclosure statement. Authors must follow the current policy and accurately describe tool use if a disclosure is requested. [IEEE SPS LLM policy](https://signalprocessingsociety.org/publications-resources/ieee-open-journal-signal-processing/information-authors-ojsp)

## Venue facts to recheck before submission

- ICIP 2027 is scheduled for 29 November–3 December 2027 in Singapore.
- The official publishing page says a conference paper may use up to five pages for technical content, figures, and references, with an optional sixth page for references only.
- The official call lists 31 March 2027 as the paper deadline; verify it again near submission.
- ICIP 2027’s “submission instructions” link currently opens a page titled “Submit a Paper to the ICASSP Review Track” and containing 2023 ICASSP information. Do not use that page to infer ICIP 2027 requirements.
- Locate the correct 2027 template and review/anonymization instructions before making a submission PDF. The current call states double-anonymous review; verify the final author kit.

Sources: [ICIP 2027 publishing and presentation options](https://2027.ieeeicip.org/publishing-paper-presentation-options/), [ICIP 2027 call for papers](https://2027.ieeeicip.org/call-for-papers/), [mislinked submission instructions](https://2027.ieeeicip.org/paper-submission-instructions/).

## Working title options

Choose only after the author team agrees on the central contribution:

1. Matched CNN, ViT, and Hybrid Models for Diabetic Retinopathy Grading Under Cross-Dataset Shift
2. Cross-Dataset Evaluation of Matched ImageNet CNN, ViT, and Hybrid Systems for Diabetic Retinopathy Grading

Avoid “generalization improvement,” “robust,” or “superior” unless the measured evidence supports those claims. The current results do not show universal hybrid superiority.

## Abstract: author-composed, 100–150 words as a working target

Include, in this order:

1. The clinical/technical problem: DR grade transfer between image collections.
2. The specific comparison: six primary conditions, one APTOS development source, three external sets, fixed recipe, three seeds.
3. The strongest measured result with mean ± seed SD, without implying significance.
4. The finding that the leading model differs by target and cross-attention/CORAL does not lead on any target.
5. The principal limitations: image-level splits, small IDRiD test set, and unresolved Messidor-2 package provenance.

Do not claim prospective clinical readiness, patient-independent validation, or a statistically established universal ranking.

## 1. Introduction: paragraph plan

- Motivate five-grade DR grading and the difference between internal performance and cross-dataset transfer.
- Summarize the established landscape: CNNs, ViTs, hybrid fusion, ordinal objectives, and external validation already appear in prior DR literature.
- State the narrow research question: under one APTOS-only development source and a fixed shared recipe, how do matched CNN, ViT, ready-made hybrid, and explicit fusion/loss variants compare on frozen targets?
- State contribution as repeated, audited comparisons and matched contrasts, not a new claim for hybrids, ordinal learning, or external testing.
- Cite and compare prior work using verified details. Do not write a novelty claim until every cited paper and protocol is checked.

Evidence candidates: references [14], [16]–[19] below. The literature comparison still needs an author verification pass against full papers.

## 2. Related work: evidence to cover

Build a compact table or concise author-written synthesis covering; the primary sources have been checked for the points below, but the author team still needs to verify the exact target partitions and claims before citing them:

- APTOS-to-Messidor-2 evaluation (Boumeshed et al.).
- APTOS-only FSMT-1 source evaluation on IDRiD, Messidor-2, DDR, EyePACS, and mBRSET (PRISM-DR). Its reported IDRiD grade counts in the relevant table sum to 413, while the dataset description lists 516 images, so its score is not directly comparable to this study's official 103-image IDRiD test.
- Multi-source CNN/Transformer cross-attention and leave-one-dataset-out evaluation (Emam et al.).
- APTOS and DDR development with Messidor-2 as an untouched external evaluation (EviProto-DR); it uses five seeds and ImageNet-initialized EfficientNet-B4.
- Frozen foundation/ImageNet encoder comparison and calibration focus (Poyrazer et al.).

For each paper, verify: dataset roles, split construction, label mapping, whether target adaptation occurred, model initialization, and exact metric. Emam et al. pools five sources for its pooled protocol and separately reports five-fold LODO; each LODO fold develops on four sources and holds one out. Do not misdescribe the pooled experiment as LODO, and do not rank reported scores against this study unless protocols are demonstrably comparable.

## 3. Methods: content map

### 3.1 Study design and datasets

- Five ordinal grades: 0–4 (no, mild, moderate, severe, proliferative DR).
- APTOS 2019 is the only supervised development source; Messidor-2, IDRiD, and DDR are frozen external tests.
- Current audited counts:

| Dataset / split | Role | n | Grade counts (0/1/2/3/4) |
|---|---|---:|---|
| APTOS train | Training | 2,794 | 1,436/270/737/138/213 |
| APTOS validation | Checkpoint selection | 350 | 180/34/92/17/27 |
| APTOS test | Internal testing | 350 | 180/34/92/17/27 |
| Messidor-2 | External testing | 1,740 | 1,017/268/345/75/35 |
| IDRiD official test | External testing | 103 | 34/5/32/19/13 |
| DDR test | External testing | 3,725 | 1,846/189/1,344/71/275 |

- APTOS records: 3,662 original to 3,494 after duplicate/label-conflict controls; image-level train/validation/test split. Patient IDs unavailable, so patient-level independence is unknown.
- Dataset audit: total 9,268 to 9,062 records; 62 APTOS conflict-group records excluded; consistent exact duplicates collapsed; five near-duplicate groups manually reviewed/removed; 34 DDR and four Messidor-2 exact duplicate records removed.
- IDRiD test has only five grade-1 cases; call out uncertainty.
- Messidor-2: the study’s 1,744 gradable label rows matched the Google Brain CSV on grade, DME, and gradability. Four ungradable rows in a 1,748-row release were absent in the third-party package. Four exact duplicate image records were removed, leaving 1,740. Google Brain released adjudicated labels; ADCIS says the official image set has no official DR ground-truth labels. The Kaggle package card/license and original image access receipt are not archived.
- Before submission, resolve or clearly bound Messidor-2 package lineage, permission, required attribution, and redistribution restrictions. Do not include restricted images or row-level derivatives in a public package until terms are confirmed.

Relevant sources/artifacts: dataset references [1]–[5], [15]; `docs/DATASET_PROVENANCE.md`, `docs/LABEL_AUDIT.md`, `docs/DATA_LEAKAGE_AUDIT.md`.

### 3.2 Models and training

Six primary conditions, each with seeds 42, 43, 44:

1. EfficientNet-B0, ImageNet initialization, inverse-frequency weighted cross-entropy.
2. DeiT-S, ImageNet initialization, same weighted cross-entropy.
3. CoAtNet-0, ImageNet initialization, same weighted cross-entropy.
4. EfficientNet-B0 + DeiT-S cross-attention + CORAL.
5. Same branches with late fusion + CORAL.
6. Cross-attention with unweighted categorical cross-entropy.

Implementation facts to report only after checking configuration/code:

- 224 × 224 RGB inputs; pretrained checkpoint-associated normalization; horizontal flip p=0.5 and rotation ±10°.
- AdamW, learning rate 1e-4, weight decay 1e-4, batch size 16, 10 epochs; no per-model hyperparameter tuning; AMP off.
- Cross-attention: CNN spatial tokens query DeiT patch tokens, one 8-head block; projected dimension 256; residual normalization and two-layer feed-forward block; mean pooling and CORAL head.
- CORAL uses shared score and four ordered threshold biases initialized from APTOS training grade frequencies.
- Late fusion uses pooled CNN features and DeiT class token.
- Primary comparison is of complete systems. Baseline/hybrid differences do not isolate architecture from training objective.
- DINOv2 ViT-S/14 is a supplementary one-seed frozen-encoder linear probe trained on APTOS. Keep it outside the ImageNet-controlled primary comparison; web-pretraining overlap with retinal images cannot be excluded.
- EfficientNet-B0 runs had resume events with RNG reseeding; document these transparently and check reproducibility implications before making seed claims.

### 3.3 Evaluation and statistics

- Primary metric: five-grade quadratic weighted kappa (QWK).
- Secondary: macro-F1, macro one-vs-rest ROC-AUC, 15-bin expected calibration error (ECE).
- Referable endpoint: grades 2–4 positive; probability is sum of predicted probabilities for grades 2–4. Report AUC, average precision, and sensitivity/specificity at fixed threshold 0.5; no target threshold tuning.
- Three-seed mean and sample SD; 2,000 replicate class-stratified image-bootstrap intervals per seed.
- Paired QWK contrasts use same image resamples and are conditional on observed class counts; they do not represent patient or seed uncertainty and are not multiplicity-adjusted hypothesis tests.
- Parameter counts and synchronized batch-1 latency: one checkpoint per condition on one Apple ARM CPU. Do not report FLOPs as complete; profiler operator coverage is partial.

## 4. Results: verified values to report

Primary QWK, mean ± sample SD across three seeds:

| Model condition | APTOS test | Messidor-2 | IDRiD | DDR |
|---|---:|---:|---:|---:|
| EfficientNet-B0 | 0.847 ± 0.019 | 0.442 ± 0.068 | 0.492 ± 0.034 | 0.291 ± 0.038 |
| DeiT-S | 0.839 ± 0.021 | 0.323 ± 0.051 | 0.425 ± 0.150 | 0.246 ± 0.100 |
| CoAtNet-0 | **0.893 ± 0.012** | **0.493 ± 0.054** | **0.599 ± 0.078** | 0.303 ± 0.088 |
| Cross-attention + CORAL | 0.870 ± 0.022 | 0.383 ± 0.114 | 0.520 ± 0.079 | 0.244 ± 0.017 |
| Late fusion + CORAL | 0.878 ± 0.013 | 0.439 ± 0.064 | 0.526 ± 0.119 | **0.314 ± 0.067** |
| Cross-attention + unweighted CE | 0.884 ± 0.004 | 0.396 ± 0.044 | 0.500 ± 0.012 | 0.223 ± 0.088 |

Safe descriptive findings:

- CoAtNet-0 has the highest mean QWK on APTOS test, Messidor-2, and IDRiD; late fusion is highest on DDR.
- Cross-attention/CORAL is not top-QWK on any dataset.
- Cross-attention/CORAL minus late-fusion/CORAL mean seed-level QWK deltas, dataset order APTOS/Messidor-2/IDRiD/DDR: −0.007 ± 0.010 / −0.056 ± 0.061 / −0.006 ± 0.114 / −0.069 ± 0.051.
- CORAL minus unweighted CE deltas in same order: −0.014 ± 0.026 / −0.013 ± 0.112 / +0.020 ± 0.067 / +0.021 ± 0.085. Signs vary by dataset.
- Treat rankings as descriptive, not significant or universal. IDRiD sample size is small.
- Secondary-metric winners vary by metric and dataset. Copy exact values only from `docs/SUPPLEMENTARY_RESULTS.md`; do not rely on prose summaries alone.
- The primary model does not lead every secondary metric. Across the six primary conditions, lowest ECE is DeiT-S on APTOS and Messidor-2, late fusion on IDRiD, and EfficientNet-B0 on DDR. Macro-F1/AUC leaders also change by dataset; see `docs/CLAIM_EVIDENCE_MAP.md`.
- For grade≥2 referable DR at the fixed 0.5 threshold, sensitivity across the six primary conditions is 0.186–0.353 on Messidor-2 and 0.110–0.186 on DDR, while specificity is 0.977–0.994 and 0.985–0.998, respectively. No target threshold was tuned. Keep these operating-point results distinct from AUC/AP ranking results, and do not imply an adequate clinical referral operating point.
- Confusion matrices show that poor mild/moderate-grade performance is shared across all six primary conditions: grade-1 recall is 0.1–3.5% and grade-2 recall 6.8–17.2% on Messidor-2; the corresponding DDR ranges are 0.0–1.8% and 1.5–6.0%. Many such cases are assigned grade 0. See `docs/CLASS_ERROR_ANALYSIS.md`. Treat this as an observed error pattern; the analysis does not identify its cause.
- The dataset-specific QWK leaders assign grade 0 to 84.7% of Messidor-2 images (observed grade-0 prevalence 58.4%) and 91.1% of DDR images (prevalence 49.6%). This supports a descriptive under-calling statement; it does not establish a specific cause or clinical mechanism.
- Current aggregate records 18 primary runs plus one DINOv2 probe, 28 model/dataset groups, and 76 frozen evaluations. Confirm the final artifact before paper freeze.

Model-cost evidence to consider for the five-page paper:

| Model | Parameters | CPU latency p50 |
|---|---:|---:|
| CoAtNet-0 | 26.67 M | 23.11 ms |
| Cross-attention + CORAL | 26.63 M | 101.84 ms |
| Late fusion + CORAL | 26.23 M | 101.14 ms |

These are single-image measurements at 224 × 224 on one Apple ARM CPU, with 50 warmups and 500 timed forwards; preprocessing is excluded. The cross-attention hybrid has approximately the same parameter count as CoAtNet-0 but about 4.4× its measured CPU latency. These numbers are machine-specific, not a hardware-independent efficiency claim. Do not report profiler FLOPs because operator coverage is partial. The cost evidence reinforces the need to discuss accuracy and inference cost together: the tested cross-attention design did not lead in QWK and cost more latency than the ready-made CoAtNet hybrid on this device.

## 5. Discussion and conclusion: author decision prompts

- Explain why changing target datasets changes model ranking; distinguish observation from causal explanation.
- Discuss that the proposed hybrid did not lead in QWK and that measured fusion/loss contrasts were dataset dependent.
- Relate to prior work only where protocol differences have been verified.
- Limitations to include: image-level rather than patient-level split; unavailable patient identifiers; small IDRiD test; possible transformed duplicates; resumed EfficientNet runs; one-seed DINOv2 and uncertain pretraining overlap; unresolved Messidor-2 package provenance; no prospective clinical validation; fixed shared recipe rather than individually optimized systems.
- Conclusion must stay within measured evidence: dataset-specific external evaluation is necessary for this comparison; no universal hybrid/ordinal-loss advantage is established.

## Reference verification queue

This is a working bibliography, not a verified final reference list. Check title, author order, venue, year, volume/pages/article number, DOI/URL, and the exact claim supported before citing.

1. APTOS 2019 Blindness Detection, Kaggle competition data/rules.
2. Porwal et al., IDRiD, *Data*, 3(3), 25, 2018.
3. Li et al., DDR/deep-learning DR assessment, *Information Sciences*, 501, 511–522, 2019.
4. Google Brain, adjudicated DR severity/DME/gradability for Messidor-2, Kaggle.
5. `mariaherrerot`, Messidor-2 Preprocess, Kaggle version 2; license/receipt unarchived.
6. Tan and Le, EfficientNet, ICML 2019.
7. Touvron et al., DeiT, ICML 2021.
8. Dai et al., CoAtNet, NeurIPS 2021.
9. Cao, Mirjalili, and Raschka, CORAL ordinal regression, *Pattern Recognition Letters*, 140, 325–331, 2020.
10. Oquab et al., DINOv2, TMLR 2024.
11. Cohen, weighted kappa, *Psychological Bulletin*, 70(4), 213–220, 1968.
12. Guo et al., neural network calibration, ICML 2017.
13. Tejani et al., CLAIM 2024 update, *Radiology: Artificial Intelligence*, 6(4), e240300, 2024.
14. Boumeshed et al., APTOS-to-Messidor-2 DR framework, *Diagnostics*, 16(21), 3596, 2026.
15. ADCIS, Messidor-2 access/collection/use terms; verify exact page and accessed date.
16. Bragança et al., PRISM-DR / reliable DR screening, *Sensors*, 26(14), 4515, 2026.
17. Emam et al., multi-source CNN-Transformer cross-attention DR classification, *Computer Modeling in Engineering & Sciences*, 149(2), 2026.
18. Kirubakaran and Vijayarajan, EviProto-DR, *Frontiers in Artificial Intelligence*, 9, 1941228, 2026.
19. Poyrazer, Yağcı, and Erten, frozen foundation-model calibration benchmark for DR, *Frontiers in Medicine*, 13, 1815982, 2026.
20. Decencière et al., Messidor database feedback, *Image Analysis & Stereology*, 33(3), 231–234, 2014.

## Work remaining, in order

1. Resolve Messidor-2 package provenance/access terms and required attribution with the project team.
2. Verify all 20 references and map each manuscript claim to a source or local result artifact.
3. Ask all authors to agree on the contribution, title, and limitations; authors write the scientific prose.
4. Resolve exact ICIP 2027 template, submission portal rules, double-anonymous requirements, and any AI-use disclosure instructions from the valid 2027 author kit.
5. Recheck all numeric values against final logs, write the paper in the official template, then run a blinded-PDF and consistency review with all authors.
