# Structured literature search log

Search date: 23 December 2026
Status: focused scoping search; not a systematic review or exhaustive novelty search.

## Scope

The search targeted five-class diabetic-retinopathy grading from color fundus photographs, APTOS source training, external evaluation on Messidor-2/IDRiD/DDR, CNN/ViT/hybrid comparisons, ordinal learning, and calibration or uncertainty under dataset shift.

## Search strings

Queries were run in the web search index and checked against primary publisher, PubMed/PMC, conference-proceedings, or official project pages where available.

1. `diabetic retinopathy grading external validation APTOS Messidor IDRiD DDR CNN transformer ordinal`
2. `diabetic retinopathy APTOS zero-shot Messidor-2 DDR IDRiD external dataset grading`
3. `diabetic retinopathy grading CNN Transformer APTOS multi-seed benchmark external validation`
4. `diabetic retinopathy grading CORAL ordinal CNN transformer APTOS cross-dataset`

Follow-up queries included exact titles and terms for newly surfaced papers, including `ORDER-DR`, `ordinal conformal prediction`, and `CNN Transformer APTOS five runs`.

## Eligibility and screening

- Include primary studies on fundus-image DR severity grading or referable-DR prediction that report an empirical model, source data, and evaluation protocol.
- Prioritize five-grade studies and external validation. Include binary, conformal, domain-generalization, and pooled-source work as adjacent evidence when it directly affects a project claim.
- Extract source/development datasets, target datasets, target adaptation or threshold calibration, model family/initialization when reported, seed/fold count, target sample counts, and label/split caveats.
- Exclude segmentation-only work unless it directly changes the grading or external-validation framing. Do not compare headline metrics across unmatched labels, splits, or target partitions.
- Treat arXiv-only work as preprint evidence and distinguish it from peer-reviewed publications.

## New close studies confirmed

| Study | Protocol details verified | Relevance / limitation |
|---|---|---|
| ORDER-DR, *Frontiers in Endocrinology* (2026), DOI 10.3389/fendo.2026.1923216 | APTOS-only development; 70/15/15 image splits for three seeds; validation-selected ordinal and referable thresholds; external Messidor-2 n=1,744. Two EfficientNet-B0 branches and an ImageNet Swin-Tiny comparator. | Direct overlap for ordinal grading, referable grade≥2 risk, calibration, multi-seed reporting, and APTOS→Messidor-2. Thresholds are selected only on APTOS validation; no target labels are used for selection. It does not evaluate IDRiD or DDR. |
| Hasan et al., *Diagnostics* (2026), DOI 10.3390/diagnostics16162645 | APTOS-trained EfficientNet-B0, ResNet-50, and ViT-Base; conformal calibration uses held-out APTOS. External evaluation uses IDRiD for CNNs and an independent five-seed ViT replication on Messidor-2. | Direct prior art for ordinal uncertainty and calibration under external shift on two planned targets. It studies prediction-set coverage/coherence rather than the present point-grade QWK comparison, and does not include DDR. |
| Maayah et al., *Computers in Biology and Medicine* (2026), DOI 10.1016/j.compbiomed.2026.111891 | APTOS-based binary screener plus a five-grade/DME grader trained on IDRiD n=413; shared EfficientNet-B4 and progressive curriculum. | The binary screener is tested on Messidor-2; a sensitivity analysis calibrates its threshold using 50 target images. Adjacent prior art for clinical grade≥2 screening and target threshold shift. Do not present the binary screener result as external five-grade grading: the grader is IDRiD-trained, and target-sample calibration is not frozen zero-shot evaluation. [Primary paper](https://doi.org/10.1016/j.compbiomed.2026.111891) |
| Emam et al., *Computer Modeling in Engineering & Sciences* (online 26 Oct 2026), DOI 10.32604/cmes.2026.090570 | OptiDR-HybridNeXt pools APTOS, DDR, IDRiD, Messidor-2 and RETINO. Its LODO protocol withholds each of those five datasets in turn; each fold uses the other four for development. Five seeds are reported; mean LODO macro-F1 81.1%, macro-AUC 0.927 and QWK 0.811. | Direct precedent for bidirectional CNN–Transformer cross-attention and unseen-dataset evaluation on all four datasets in our plan. Development differs materially: four sources per LODO fold rather than APTOS-only source training. No direct score comparison is justified across differing source composition and partitions. [Primary paper](https://doi.org/10.32604/cmes.2026.090570) |
| Kirubakaran & Vijayarajan, EviProto-DR, *Frontiers in Artificial Intelligence* (2026), DOI 10.3389/frai.2026.1941228 | APTOS + DDR development; 70/15/15 image-level splits; ImageNet EfficientNet-B4; five seeds, fixed partitions, 100 epochs. | Messidor-2 n=1,744 held out from training/tuning/fine-tuning. Direct precedent for joint APTOS/DDR development, ordinal evidential learning, five-seed reporting and Messidor-2 zero-shot grading. It differs from the APTOS-only source and three-target protocol; scores are not directly comparable, and patient-level independence could not be verified. [Primary paper](https://doi.org/10.3389/frai.2026.1941228) |
| Liu et al., systematic review/meta-analysis of deep-learning DR grading, *Frontiers in Endocrinology* (2026), DOI 10.3389/fendo.2026.1853785 | PRISMA review included 41 studies; 37 used public fundus datasets and 37 used five-grade labels. | External or multicenter evaluation appeared in 5/41 studies (12.2%), but only two used independent external datasets. Useful field-level context for why external validation matters, not evidence that this project is novel; review scope differs from this focused search. [Review](https://doi.org/10.3389/fendo.2026.1853785) |
| Resolution sensitivity: MAFNet (*Scientific Reports*, 2025), DOI 10.1038/s41598-025-17158-z; Tran & Tran (*Procedia Computer Science*, 2026), DOI 10.1016/j.procs.2026.05.127 | MAFNet compares 128, 256 and 512 pixel inputs on DDR and reports the highest grading performance at 512; a five-grade ViT resolution sweep from 64 to 512 reports 256 as its selected accuracy/computation operating point. | Resolution effects depend on architecture and task. The present 224 × 224 plan fits the selected ImageNet checkpoint configurations and compute budget, but may reduce small-lesion detail; describe findings as resolution-specific. Published headline values are not directly comparable to this planned split/model matrix. |
| Hashmi, dual-resolution ordinal study (arXiv:2604.17341v2, 2026) | Full text confirms development combines APTOS n=2,929 and Messidor-2 n=1,220; APTOS validation n=733; Messidor-2 n=524 is held out of training/model selection but the domain itself appears in development. Three-seed held-out QWK is 0.689±0.021. | Two EfficientNet branches at 224/300px with distinct Ben Graham/CLAHE preprocessing and attention gate; OR-CNN with independent task weights, not CORAL. Close dual-resolution attention/ordinal architecture precedent, but not APTOS-only or unseen-domain Messidor-2 validation. Remains a preprint and not directly score-comparable. [arXiv v2](https://arxiv.org/abs/2604.17341) |
| Chilukoti et al., BMC Med Inform Decis Mak 2024, DOI 10.1186/s12911-024-02446-x | Publisher full text: reduced EyePACS, APTOS-2019 and Messidor-2; additionally fine-tunes an EyePACS-trained model on APTOS and Messidor-2. | Messidor-2 is used for training/fine-tuning in the transfer experiment, so that setting is not an unseen-domain test. | Transfer-learned EfficientNet/VGG/ResNet, an EfficientNet-B3 model/ensemble, and QWK as a metric. No CORAL-style ordinal loss is established by QWK reporting. | Relevant QWK and transfer-learning precedent, but not directly comparable to APTOS-only frozen-target evaluation. [Publisher full text](https://doi.org/10.1186/s12911-024-02446-x) |

## Current evidence boundary

The scan has now identified close precedents for APTOS→Messidor-2 grading, QWK-based EfficientNet transfer experiments, repeated ImageNet CNN/Transformer benchmarks, CNN–Transformer fusion, ordinal learning, calibration/uncertainty, APTOS-only evaluation on all three planned external targets, and pooled APTOS+DDR development with external Messidor-2. A candidate contribution can only be framed as the completed, audited multi-target evaluation with its specific factor-matched comparisons; the literature does not establish that this is novel. This scoping search cannot support “first” or exhaustive-absence claims.

## Remaining review work

- Search forward citations and reference lists of PRISM-DR, ORDER-DR, the Diagnostics APTOS benchmark, and the forthcoming ESWA study.
- Verify remaining target sample counts and label mappings in the closest hybrid and multi-target papers before quoting any comparative result.
- Re-run the search near submission because 2026–2027 publication records are changing rapidly.
