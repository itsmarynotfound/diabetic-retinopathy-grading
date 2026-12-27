# Claim–Evidence Map for the DR Grading Paper

Updated: 27 December 2026  
Purpose: advisor/author review aid; this is not manuscript prose.

Every paper statement should be checked against the frozen artifacts listed below. Results are descriptive unless a prespecified inferential procedure supports stronger wording. The paired image-bootstrap intervals are conditional on observed grade counts; they do not capture seed or patient sampling uncertainty and are not multiplicity-adjusted tests.

## Main claims and evidence

| Candidate claim | Direct evidence | Safe interpretation | Boundary / wording to avoid |
|---|---|---|---|
| The planned primary matrix completed. | `results/continue_until_matrix_complete_20261225/aggregate_summary.json`: 24 primary model×dataset groups (six conditions × four datasets), each with seeds 42/43/44; plus four one-seed DINOv2 groups. `paired_qwk_deltas.json` records `complete_matrix: true`, no missing contrasts. | Report 18 primary training runs, one supplementary DINOv2 run, 76 frozen run×dataset evaluations, and the dataset-specific counts. | Do not say DINOv2 has three seeds or belongs in the ImageNet-controlled primary model comparison.
| QWK rankings depend on the target dataset. | Aggregated QWK mean ± sample SD: CoAtNet-0 APTOS 0.893±0.012, Messidor-2 0.493±0.054, IDRiD 0.599±0.078; late fusion DDR 0.314±0.067. | These are the highest observed mean QWKs in the respective datasets among the six primary conditions. | Do not call these statistically significant winners or universally best models.
| The proposed cross-attention/CORAL condition is not the QWK leader in any dataset. | Its QWKs are 0.870±0.022 (APTOS), 0.383±0.114 (Messidor-2), 0.520±0.079 (IDRiD), and 0.244±0.017 (DDR). CoAtNet leads on the first three; late fusion leads on DDR. | State the observed ranking; interpret it as evidence against a general superiority claim for this tested hybrid configuration. | Do not conclude that all cross-attention hybrids are inferior.
| Cross-attention/CORAL did not outperform CoAtNet-0 in the paired seed-level QWK contrasts. | `paired_qwk_deltas.json`, comparison `hybrid_coral_vs_coatnet`: mean deltas −0.022, −0.109, −0.079, and −0.059 in APTOS/Messidor-2/IDRiD/DDR order; sample SDs 0.024, 0.074, 0.130, and 0.071. | The paired mean differences are negative in all four evaluated datasets under this protocol. IDRiD seed variability is large. | Do not describe this as a confirmatory statistical test or infer a causal architecture effect; training objectives differ between the complete systems.
| Late fusion had higher mean QWK than cross-attention/CORAL in these runs. | Paired comparison `cross_attention_vs_late_fusion`: −0.007±0.010, −0.056±0.061, −0.006±0.114, and −0.069±0.051, in APTOS/Messidor-2/IDRiD/DDR order (first model minus second). | Say that late fusion had higher observed mean QWK in all four datasets, while noting substantial seed variability, especially on IDRiD. | Do not claim proven general superiority of late fusion.
| The CORAL-versus-unweighted-CE contrast changes by dataset. | `coral_vs_unweighted_ce`: −0.014±0.026 (APTOS), −0.013±0.112 (Messidor-2), +0.020±0.067 (IDRiD), +0.021±0.085 (DDR). | The sign of the observed difference changes; no consistent objective advantage is established. | Do not call CORAL uniformly better or worse.
| Secondary-metric rankings are not the same as the QWK rankings. | Among the six primary conditions, metric leaders by dataset (QWK / macro-F1 / macro-AUC / lowest ECE): APTOS CoAtNet / CoAtNet / CoAtNet / DeiT; Messidor-2 CoAtNet / EfficientNet / cross-attention+CORAL / DeiT; IDRiD CoAtNet / late fusion / CoAtNet / late fusion; DDR late fusion / EfficientNet / cross-attention+CE / EfficientNet. | Report secondary outcomes compactly and as descriptive. Calibration and class-balanced scores do not identify one common winner. | Do not imply that the QWK leader also leads in calibration or all secondary metrics.
| Fixed-threshold referable sensitivity falls on the two largest external datasets despite useful ranking metrics. | Across the six primary models, grade≥2 sensitivity at the prespecified 0.5 threshold ranges from 0.186–0.353 on Messidor-2 and 0.110–0.186 on DDR; specificity ranges 0.977–0.994 and 0.985–0.998, respectively. No target threshold was tuned. | Explain that AUC/AP describe ranking, while sensitivity/specificity are operating-point outcomes at a fixed threshold. These retrospective results do not establish a suitable clinical operating point. | Do not present AUC/AP as proof of adequate referral sensitivity or imply deployment readiness.
| Poor external grade-1/grade-2 recognition and overprediction of grade 0 are shared across primary conditions, not unique to the proposed hybrid. | Three-seed confusion-matrix summaries in `docs/CLASS_ERROR_ANALYSIS.md`: grade-1 recall ranges 0.1–3.5% and grade-2 recall 6.8–17.2% on Messidor-2; on DDR they range 0.0–1.8% and 1.5–6.0%. The QWK-leading models predict grade 0 for 84.7% of Messidor-2 and 91.1% of DDR images, versus observed grade-0 prevalence 58.4% and 49.6%. | This is a major descriptive failure pattern under external testing. Report it alongside QWK and referral results; interpret it as cross-dataset error, without assigning an untested cause. | Do not attribute the pattern to camera shift, annotation noise, or a specific preprocessing step without separate evidence. Do not tune on these external labels.
| The cross-attention hybrid costs more CPU latency than CoAtNet-0 on the measured machine. | `docs/SUPPLEMENTARY_RESULTS.md`: cross-attention/CORAL 26.63M parameters, 101.84 ms p50; CoAtNet-0 26.67M, 23.11 ms p50; same Apple ARM CPU, batch 1, 224×224, 50 warmups and 500 timed forwards. | Report as a device-specific model-only latency comparison; the hybrid is about 4.4× slower on this device despite similar parameter count. | Do not call this hardware-independent efficiency; do not report partial profiler FLOPs as complete.

## Limitations that must remain attached to interpretation

- APTOS partitions are image-level; patient-level independence is not established because patient identifiers are unavailable.
- IDRiD external test is n=103, including five grade-1 images.
- Messidor-2 has 1,740 images after duplicate controls. The Kaggle v2 label rows match the Google Brain adjudicated-label CSV on shared IDs, but the Kaggle package license snapshot and original access receipt remain missing. Label-value correspondence does not resolve image rights or access permission.
- EfficientNet-B0 seeds 42, 43, and 44 each have a resume event with RNG reseeding; they are not exact uninterrupted repetitions.
- DINOv2 is one seed; overlap between its web-curated pretraining data and retinal images cannot be excluded.
- All primary comparisons use one shared fixed recipe, not architecture-specific hyperparameter optimization.
- The retrospective external tests do not establish prospective clinical performance.

## Source artifacts for author verification

- Aggregate metrics: `results/continue_until_matrix_complete_20261225/aggregate_summary.json` and `aggregate_summary.csv`.
- Paired QWK contrasts: `results/continue_until_matrix_complete_20261225/paired_qwk_deltas.json`.
- Per-seed QWK and class-stratified image-bootstrap intervals: `docs/SUPPLEMENTARY_QWK_BOOTSTRAP.md`.
- Full secondary metrics and hardware cost: `docs/SUPPLEMENTARY_RESULTS.md`.
- Data selection/label and license notes: `docs/DATASET_PROVENANCE.md`, `docs/LABEL_AUDIT.md`, and `docs/DATA_LEAKAGE_AUDIT.md`.
- Resumed training records: each relevant run's `resume_events.json`; summary in `docs/EXPERIMENT_PROVENANCE.md`.

## Submission authorship reminder

Use this map to check facts and limits. Authors must compose the scientific manuscript text and take responsibility for each claim. The venue-policy note is in `docs/ICIP_2027_DRAFT.md` and `docs/MANUSCRIPT_DRAFT.md`.
