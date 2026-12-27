# DR Grading Research: Action List

Updated: 2026-12-26

## Kısa durum özeti (26 Aralık 2026)

**Aşama: deneyler tamamlandı; bildiri ve yayın öncesi doğrulama sürüyor.** Dondurulmuş protokole göre 19/19 model-seed koşulu ve dört veri kümesindeki 76 değerlendirme tamamlandı. Sonuç tabloları, eşleştirilmiş QWK karşılaştırmaları, bootstrap belirsizlikleri ve çalışma maliyeti taslağa işlendi. Konferans şablonu, veri erişim/provenans kanıtları ve son literatür taraması kapanmadan gönderime hazır sayılmamalı.

| İş paketi | Durum | Ne yaptık / neden yaptık | Sıradaki somut iş |
|---|---|---|---|
| Veri ve etiketler | Büyük ölçüde denetlendi; lisans/provenans maddeleri açık | Yinelenen görselleri ve etiket uyumsuzluklarını kontrol ettik; aksi halde test puanları yapay biçimde yüksek veya etiket karşılaştırması hatalı olabilirdi. | Messidor-2 yerel kopyasının lisans/provenans kanıtını ve diğer indirme koşullarını tamamlamak. |
| Literatür | Güçlü bir başlangıç taraması var; sistematik tarama tamamlanmadı | Yakın çalışmaların veri bölmelerini ve hedef sete uyarlama yapıp yapmadığını ayırdık; böylece yenilik iddiasını abartmamak için. | Açık literatür görevlerini tamamlamak; özellikle kaynak-hedef, etiket ve bölme eşleşmelerini doğrulamak. |
| Yöntem ve kod | Protokol v1.0 donduruldu; 19 koşul ve frozen değerlendirmeler tamamlandı | Aynı bölme ve kurallarla modelleri kıyaslamak, sızıntıyı önlemek ve sonuçları loglardan üretmek için. | Son kaynak/provenans kontrolleri ve gönderilecek konferansın biçimine uyarlama. |
| Deney sonuçları | **Tamamlandı: 19 koşul, 76 değerlendirme** | Her modelin iç ve dış performansını aynı dondurulmuş veri ve metrik kurallarıyla ölçmek için. | Sonuçların hakem gözüyle tutarlılık ve sınırlılık kontrolünü sürdürmek. |
| Bildiri | Sonuçlu ana taslak, ek tablolar ve bootstrap/paired analizleri hazır | Bulguları ve belirsizlikleri izlenebilir biçimde raporlamak için. | Venue/şablon, veri erişim kanıtı, yazar beyanları ve son kaynakça denetimi. |

**Şu anki ana engeller:** Messidor-2 için kullanılan üçüncü taraf Kaggle kopyasının lisans/indirme kabul kanıtı ve bazı veri arşivlerinin erişim koşulları belgelenmeli; uygun konferans adı, son tarih, şablon ve sayfa sınırı da henüz kayıtlı değil. Bunlar netleşmeden nihai gönderim sürümü hazırlanamaz.

**Benim her devam güncellemem:** (1) yaptığım iş, (2) neden gerekli olduğu, (3) hangi dosyayı değiştirdiğim, (4) sıradaki adım ve engel. Böylece teknik değişiklikleri bildiri hedefiyle takip edebilirsin.

## Completed audit work

- [x] Read `methodsdata.docx` and compare its baseline table with repository results.
- [x] Inspect current external-evaluation metadata and record evaluated sample counts.
- [x] Inspect EfficientNet-B0 configuration and identify unverified checkpoint/history provenance.
- [x] Match DOCX DeiT-S metrics to the unweighted DeiT-S run 1 artifacts.
- [x] Read checkpoint metadata for EfficientNet-B0 run 2 and both DeiT-S runs; compute SHA-256 fingerprints.
- [x] Update EfficientNet-B0 run-2 config to match its verified checkpoint and training history.
- [x] Record unresolved run provenance in `docs/EXPERIMENT_PROVENANCE.md`.
- [x] Label the current README DeiT-S results as the weighted run.
- [x] Draft a shared protocol for new experiments; see `docs/EXPERIMENT_PROTOCOL_DRAFT.md`.
- [x] Audit stored grade-only binary mappings and Messidor-2 DME differences; see `docs/LABEL_AUDIT.md`.
- [x] Refresh the label-audit table against current leakage-controlled metadata after detecting stale pre-control evaluation counts; retain an explicit warning that historical result artifacts use old partitions.
- [x] Rejoin Messidor-2 DME labels by image ID to the 1,740 current external records and update the grade-only versus grade-or-DME positive counts.
- [x] Reconcile current evaluation counts across the label audit, manuscript dataset table, and README; make the historical README metric warning explicitly distinguish pre-control partitions.
- [x] Cite each dataset in the manuscript table and add the exact third-party Messidor-2 Kaggle package/version to the working references, while retaining its unresolved license-snapshot caveat.
- [x] Search ignored and tracked local data paths for Messidor-2 card/license/receipt evidence; only the separate IDRiD license file was found, so Messidor-2 access remains unresolved.
- [x] Check all numbered manuscript references against in-text citations after adding the dataset package; normalize multi-citation spacing. Every working reference (1–36) is cited, and no in-text reference number is missing.
- [x] Fingerprint local Messidor-2 label tables and identify the likely Kaggle distribution from image size, class counts, and published provenance.
- [x] Record the closest APTOS→Messidor-2 and hybrid CNN–Transformer studies in a candidate literature-gap matrix.
- [x] Confirm existing CORAL-based DR grading and identify a close APTOS-based CORAL hybrid with three external evaluations.
- [x] Add a shared APTOS trainer/config with run IDs, split fingerprints, checkpoint fingerprints, weighted-CE baselines, cross-attention/CORAL hybrid, matched fusion/loss ablations, and frozen DINOv2 linear-probe support.
- [x] Add cross-seed result aggregation with protocol-fingerprint and unique-seed checks; per-seed confidence intervals remain available in the source evaluation records.
- [x] Add and run a frozen evaluator for baseline and hybrid runs, including predictions, CORAL probability conversion, checkpoint/config fingerprint checks, fixed-threshold referable metrics, and class-stratified bootstrap intervals; all 76 run/dataset evaluations are present.
- [x] Extend training and evaluation manifest fingerprints to include each image file's SHA-256, so changing file contents while retaining filename and label changes the manifest.
- [x] Check whether a literature review/reference list is present in the repository; none was found.
- [x] Start a source list covering hybrid DR models, domain generalization, CORAL, and dataset terms.
- [x] Add the 2026 frozen-foundation/calibration benchmark and APTOS→IDRiD EfficientNet-B3 study to the literature matrix; revise the candidate novelty framing accordingly.
- [x] Add the 2026 APTOS→IDRiD/DeepDRiD evidential uncertainty study and clarify the WACV 2025 multi-source leave-one-domain-out comparison; the later PRISM-DR review resolved the APTOS-only→DDR and IDRiD together question.
- [x] Audit available source-provider access terms and attribution requirements for APTOS, IDRiD, DDR and Messidor-2; document unresolved local archive/version and third-party label provenance in `docs/DATASET_PROVENANCE.md`.
- [x] Add and run a read-only launch-readiness check for APTOS image availability, accelerators and cached weights; record the current blockers in `docs/RUN_PLAN.md`.
- [x] Make the final result aggregator require the complete planned seed × dataset matrix, with an explicit interim-only override.
- [x] Resolve endpoint hierarchy in the protocol: five-grade QWK is the single primary outcome; referable-DR metrics are secondary clinical endpoints, all reported by dataset.
- [x] Statically trace the CORAL evaluation path: monotone cumulative probabilities convert to a normalized five-grade distribution; decoded grades use the same 0.5 threshold rule; macro OvR AUC is guarded by requiring all five grades. This is a code review only, not runtime validation.
- [x] Review and execute paired QWK aggregation: matching seeds, manifest fingerprints, unique image IDs, equal labels, and shared bootstrap resamples; complete result is in `results/continue_until_matrix_complete_20261225/paired_qwk_deltas.json`.
- [x] Compare the written fixed-recipe training settings with trainer/config code for optimizer, seeds, class weighting, normalization, augmentation, validation selection, and checkpoint metadata; no static discrepancy found in this pass.
- [x] Strengthen the results-pending manuscript limitations so fixed-recipe comparisons, image-level split uncertainty, small IDRiD grade-1 support, released-label uncertainty, and the boundary between cross-dataset transfer and prospective clinical performance are stated explicitly.
- [x] Apply a focused CLAIM 2024 reporting-completeness review; record present, incomplete, and results-pending items without claiming checklist compliance or treating CLAIM as a study-quality score.
- [x] Reconcile the project README and CLAIM review with the completed experiment matrix; preserve unresolved conference, author, access-term, and artifact-sharing items as publication blockers.

## Study framing

Position the paper as a controlled, zero-shot external validation study of diabetic retinopathy grading, comparing fully fine-tuned ImageNet-initialized CNN, ViT, and hybrid models under matched protocols. Treat calibration as an evaluation dimension, not a novelty claim. Do not claim CNN–Transformer fusion, CORAL for DR, calibration analysis, APTOS→IDRiD evaluation, or multi-target cross-dataset evaluation is new by itself. Recent papers already cover these components; see `docs/LITERATURE_GAP.md`.

- [x] Draft and update the conference manuscript with verified methods, results, discussion, conclusion, and a restrained contribution statement; see `docs/MANUSCRIPT_DRAFT.md`.
- [x] Add a conference-style related-work draft that distinguishes source mixtures, target adaptation, IDRiD partition sizes, hybrid architectures, ordinal learning, and calibration claims; avoid “first” claims.

## Priority 0 — Resolve before the main experiment table

- [x] Freeze and review the implemented shared protocol/config. Training, frozen evaluation, and complete-matrix aggregation ran on model/seed definitions, splits/counts, normalization, losses, checkpoint selection, and external-data separation; all 19 conditions have fingerprinted frozen evaluations.
- [x] Clarify what the shared hyperparameter recipe does and does not establish: it supports a controlled fixed-recipe comparison, not per-architecture best performance; record checkpoint-specific normalization and objective-specific class weighting as intentional protocol rules.
- [x] Record the exact 19-run command plan and check accelerator/pretrained-weight availability; see `docs/RUN_PLAN.md`.
- [x] Reconcile old and current APTOS DeiT-S test results. Preserve each run as a separate experiment with its own checkpoint, loss, seed, and logs.
- [ ] Recover the EfficientNet-B0 seed and original training implementation. Checkpoint and run-2 history are now verified, but the training script/seed are absent.
- [x] Store checkpoint hashes, run IDs, seeds, and config snapshots with the completed result artifacts.
- [x] Fix inverse-frequency weighted cross-entropy for categorical backbones. Use standard equal-task CORAL for the hybrid; use unweighted categorical CE in the matched ordinal-loss ablation so its loss comparison is not confounded by class reweighting.
- [x] Document the observed grade-only mapping for every evaluated dataset and define referable DR consistently. Grade≥2 is the harmonized primary referable endpoint; DME-inclusive Messidor-2 labels are limited to a dataset-specific sensitivity analysis.
- [x] Recover the Messidor-2 Kaggle package identity/version from notebook output: `mariaherrerot/messidor2preprocess`, version 2; retain the unresolved label-file lineage separately.
- [x] Download the original Google Brain grade CSV and verify all shared Kaggle v2 annotations by image identifier; record the four ungradable source-only rows and zero label mismatches.
- [ ] Archive the version-2 preprocessed Kaggle card/license snapshot; a live page check returned no readable metadata, and the CC BY-NC-SA 4.0 claim is currently supported by a 2026 paper rather than a first-party snapshot. This is distinct from the original Google Brain label-file license.
- [x] Inspect the local KaggleHub v2 cache and notebook license-file context; the cache contains only the Messidor CSV, while the notebook's license files belong to the separate IDRiD folder.
- [x] Audit exact duplicates across study partitions; document the previous APTOS cross-split leakage and conflicting grades, then create deduplicated metadata with fixed image-content-disjoint APTOS splits.
- [x] Record new evaluation counts: APTOS test 350, Messidor-2 1,740, IDRiD test 103, DDR test 3,725. Distinguish these from total dataset size.
- [x] Trace APTOS and IDRiD local copies to the KaggleHub packages and versions recorded in notebook execution; verify local/cache byte identity for source images and label files. APTOS has two extra local checkpoint images beyond the 3,662 cached source images.
- [x] Trace DDR metadata to the notebook's OIA-DDR `DR_grading` source, five-class filter and 224×224 preprocessing; separate this from the unrelated mixed-domain KaggleHub package. Record pre-exclusion split counts and post-control test count.
- [x] Recheck first-party APTOS, IDRiD, DDR and ADCIS Messidor-2 access pages. Confirm APTOS academic non-commercial use/data-sharing restriction, IDRiD CC BY 4.0, DDR CC BY-NC-SA 4.0 (dataset; code separately MIT), and ADCIS Messidor-2 access/acknowledgment requirements. Clarify that official Messidor-2 has no official DR-grade ground truth.
- [x] Add source-reported acquisition context (APTOS, IDRiD, DDR, Messidor-2 extension) to the manuscript and explicitly limit camera-specific inference where package-level metadata are absent; update the CLAIM reporting review.
- [x] Re-audit the PRISM-DR FSMT-1 full text and record the unresolved target-count/partition mapping (including the IDRiD 413-vs-516 summary discrepancy) to prevent misleading numerical comparison.
- [x] Resolve the “PR-AUC” ambiguity: designate average precision as the primary referable precision-recall ranking summary and report trapezoidal PR area under a distinct name.
- [ ] Recover APTOS/IDRiD KaggleHub mirror terms and team download-acceptance receipts, DDR source archive checksum/receipt, and the first-party Messidor-2 v2 license snapshot; validate row-level metadata sharing terms before public release.

## Priority 1 — Main experiments and robustness

- [x] Run the main model comparison with three seeds and report mean ± standard deviation.
- [x] Evaluate all six primary conditions with the same shared training and checkpoint-selection rules.
- [x] Run the fusion and loss ablations with three seeds per condition.
- [x] Implement the DINOv2 linear probe so only its head is trainable on APTOS training data; pin the Hub code revision and record the loaded encoder-state fingerprint and pretraining limitation.
- [x] Keep external datasets completely out of training, model selection, and normalization-statistic estimation; frozen evaluation metadata records no target use during training.
- [x] Add class-stratified image-bootstrap confidence intervals for evaluation metrics, including IDRiD (n=103); report the small IDRiD size.
- [x] Implement QWK, macro-F1, multiclass AUC, ECE, confusion matrices, and referable-DR ROC-AUC, trapezoidal PR-AUC/AP, sensitivity, and specificity in the frozen evaluator.
- [x] Fix ECE to 15 equal-width bins and record the bin count in the result artifact.
- [x] Measure/report parameters and synchronized latency for one run per unique condition; see `docs/SUPPLEMENTARY_RESULTS.md` and per-checkpoint benchmark JSON files.
- [ ] Obtain a complete FLOP/MAC count from a validated analyzer with documented operator coverage. PyTorch profiler's current estimate is explicitly partial (2D convolution and matrix multiply only).

## Priority 2 — Leakage, reproducibility, and reporting

- [x] Describe new APTOS splits as image-content-disjoint after exact-pixel duplicate removal; do not claim patient-level separation.
- [x] State that patient-level grouping is unavailable in the study metadata.
- [x] Screen strict perceptual-hash candidates across APTOS split boundaries; visually confirm and exclude five high-confidence near-duplicate groups, including label conflicts. Repeated scans after split regeneration found two additional almost-identical pairs; both were excluded.
- [x] Rescan the final metadata after exclusions; no additional manual-review candidates reached SSIM ≥0.995.
- [x] Re-hash the current 9,062 study images and confirm they match the exact-duplicate audit byte hashes; zero missing records/files and zero mismatches.
- [x] Add a read-only `scripts/verify_image_hashes.py` command to reproduce the current-file integrity check.
- [x] Extend the read-only experiment preflight to check all configured evaluation datasets and metadata label/path integrity as well as APTOS train/validation.
- [ ] Complete a comprehensive near-duplicate audit for resized/cropped/rotated variants across all datasets; the broad perceptual-hash screen is low precision.
- [x] Preflight runtime availability before the run; initially this machine exposed CPU only and lacked cached transformer weights. The weights were subsequently cached and the complete matrix was launched and completed.
- [x] Save run configs, seeds, package versions, checkpoint hashes, validation probabilities, and logs with stable run identifiers in the shared trainer.
- [x] Add guarded checkpoint/optimizer resume for interrupted runs; record resume events and the RNG-continuity limitation.
- [x] Bind future training/evaluation manifests to image file bytes as well as IDs and labels; historical runs need reruns to obtain this fingerprint format.
- [x] Export held-out APTOS test and external predictions from the separate frozen evaluation stage after protocol freeze; all 76 dataset-run evaluations are present.
- [x] Generate and verify cross-run paper tables from the completed evaluation logs.
- [ ] Share code and permitted metadata only; do not include raw images or restricted label archives.
- [ ] Update `methodsdata.docx` from “planned evaluation” to completed methods/results only after the final runs are verified.

## Literature review sections to cover

- [x] Cover DR grading datasets and their reference-label protocols in the focused related-work draft; not an exhaustive review.
- [x] Cover CNN and ViT baselines for DR grading in the focused related-work draft; not an exhaustive review.
- [x] Cover ordinal learning for severity grades, including CORAL, in the focused related-work draft; not an exhaustive review.
- [x] Cover CNN–Transformer fusion for DR grading in the focused related-work draft; not an exhaustive review.
- [x] Cover cross-dataset external testing and domain shift/domain generalization in the focused related-work draft; not an exhaustive review.
- [x] Cover calibration and clinically relevant referable-DR endpoints in the focused related-work draft; not an exhaustive review.
- [x] Add an explicit primary-source comparison with recent APTOS→Messidor-2, calibration, multi-target and hybrid studies, with source/target/adaptation/partition distinctions; see the focused matrix in `docs/LITERATURE_GAP.md`.
- [ ] Complete remaining literature checks in `docs/LITERATURE_GAP.md`, including exact label/split alignment and cited-paper search. The full-text review now found PRISM-DR (2026) using APTOS as the sole source and IDRiD/Messidor-2/DDR as unadapted targets; the target combination is established prior art.
- [x] Verify PRISM-DR's APTOS-only FSMT-1 and its overlap with the three planned external targets; revise candidate novelty framing to focus on matched model/objective comparisons.
- [x] Disambiguate the Sensors 2026 PRISM-DR grading/domain-generalization paper from a separate arXiv lesion-detection paper with the same acronym; record the distinction to prevent citation/result mix-ups.
- [x] Recheck the Khokhar et al. ESWA record against its current publisher page: the article is online, with issue date 1 January 2027 (volume 333). Update the bibliography and literature-gap note, add its reported external QWK 0.5546, and retain the non-comparability caveat for its undocumented target sample/label alignment.

## Dataset use notes

- APTOS competition rules permit non-commercial academic research and education, while restricting redistribution/publication of the competition data: https://www.kaggle.com/c/aptos2019-blindness-detection/rules
- Messidor-2 is available for research and education; redistribution and unauthorized commercial use are restricted, and publications should acknowledge the dataset providers: https://www.adcis.net/en/third-party/messidor2/
- IDRiD is CC BY 4.0; cite the original dataset paper and follow attribution requirements: https://idrid.grand-challenge.org/Data/
- The DDR repository states CC BY-NC-SA 4.0; cite the original dataset paper and follow non-commercial/share-alike terms: https://github.com/nkicsl/DDR-dataset/blob/master/README.md

## Literature sources already checked

- Sekar and Raja, *Attention augmented feature fusion in a hybrid CNN–transformer for fine-grained diabetic retinopathy severity grading*, Scientific Reports (2026): https://www.nature.com/articles/s41598-026-59475-x
- Chokuwa et al., *Divergent Domains Convergent Grading: Enhancing Generalization in Diabetic Retinopathy Grading*, WACV (2025): https://openaccess.thecvf.com/content/WACV2025/papers/Chokuwa_Divergent_Domains_Convergent_Grading_Enhancing_Generalization_in_Diabetic_Retinopathy_Grading_WACV_2025_paper.pdf
- *A Modular Diabetic Retinopathy Analysis Framework: Cross-Dataset External Validation from APTOS to Messidor-2* (2026): https://pmc.ncbi.nlm.nih.gov/articles/PMC13761502/
- Kumar et al., *Cross-dataset diabetic retinopathy grading with a lesion-anchored multi-view transformer and ordinal-distance knowledge distillation*, ICT Express (2026): https://www.sciencedirect.com/science/article/pii/S2405959526001098
- Hashmi, *Robust Diabetic Retinopathy Grading Using Dual-Resolution Attention-Based Deep Learning with Ordinal Regression* (arXiv preprint, 2026): https://arxiv.org/abs/2604.17341
- *A Comparative Evaluation of Multi-Architecture Ordinal Learning for Five-Class Diabetic Retinopathy Grading* (2026): https://www.mdpi.com/2075-4418/16/23/4009
- Closest benchmark overlap to assess: the 2026 Diagnostics paper uses APTOS partition sizes 2,930/366/366, EfficientNet-B0, four seeds, zero-shot Messidor-2 evaluation, and the same likely Kaggle preprocessed distribution. It reports QWK 0.873 on APTOS and 0.455 on Messidor-2 for its primary seed. Previously reported repository values 0.867/0.468 came from the now-disqualified duplicate-contaminated split; do not compare them as clean estimates: https://www.mdpi.com/2075-4418/16/21/3596
- CORAL, *Rank consistent ordinal regression for neural networks with application to age estimation*: https://arxiv.org/abs/1901.07884


## Statistical comparison reporting

- [x] Define descriptive paired QWK contrasts for matched seed/image predictions; state that image-bootstrap intervals are conditional and not multiplicity-adjusted significance tests.
- [x] Add a paired class-stratified bootstrap report generator with same-image checks and a complete-matrix gate in scripts/compare_paired_qwk.py; run it on the complete frozen matrix and verify the report.
- [x] After the 19-run matrix and frozen evaluations completed, generate the paired contrast report and verify its run/seed/image alignment before drafting comparative conclusions.


## Literature search reproducibility

- [x] Record dated scoping-search strings, eligibility rules, and source-check policy in docs/LITERATURE_SEARCH_LOG.md. This is explicitly not claimed as a systematic review.
- [x] Add ORDER-DR (APTOS-only development, three seeds, validation-selected thresholds, Messidor-2 external) and ordinal conformal DR grading (APTOS calibration, IDRiD/Messidor-2 external) as close prior art.
- [x] Perform a first-pass forward-citation search around PRISM-DR, ORDER-DR, recent APTOS benchmarks, and the Khokhar et al. ESWA study; no distinct newer DR-grading study changed the comparison matrix in this pass. Repeat the search and inspect cited reference lists near submission; search-engine coverage is not exhaustive.
