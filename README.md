# Diabetic Retinopathy Grading Research

**Status: Experiment matrix complete; manuscript and submission checks in progress.**

This project compares ImageNet-initialized models for five-grade diabetic retinopathy grading. The frozen 19-run matrix is complete: six primary model conditions × three seeds, plus one supplementary DINOv2 linear probe. Each run was evaluated on the same four fixed partitions, producing 76 frozen evaluations.

## Models and primary finding

- EfficientNet-B0, DeiT-S, and CoAtNet-0
- EfficientNet-B0/DeiT-S cross-attention + CORAL hybrid
- Matched late-fusion + CORAL and cross-attention + unweighted-CE ablations
- One-seed frozen DINOv2 linear probe (supplementary only)

CoAtNet-0 had the highest mean QWK on APTOS internal test, Messidor-2, and IDRiD. Late-fusion + CORAL had the highest mean QWK on DDR. The cross-attention + CORAL model did not lead on any dataset, so the results do not support a general hybrid-superiority claim. Full metrics, paired contrasts, and limitations are documented in the manuscript and supplementary tables.

- [Conference manuscript draft](docs/MANUSCRIPT_DRAFT.md)
- [Supplementary metrics and model cost](docs/SUPPLEMENTARY_RESULTS.md)
- [Per-seed QWK and bootstrap intervals](docs/SUPPLEMENTARY_QWK_BOOTSTRAP.md)
- [Experiment progress and artifacts](docs/RUN_PROGRESS.md)
- [Paper completion checklist](docs/PAPER_COMPLETION_CHECKLIST.md)
- [Advisor presentation (PDF)](docs/figures/DR_Advisor_Presentation_2026-12-28.pdf) and [speaker notes](docs/ADVISOR_PRESENTATION_NOTES.md)
- [Plain-language literature comparison](docs/LITERATURE_COMPARISON_PLAIN_TURKISH.md)

## Data and evaluation

Training and checkpoint selection use APTOS only. The fixed image-level partitions are APTOS train/validation/test 2,794/350/350; Messidor-2 1,740; IDRiD official test 103; and DDR test 3,725. External datasets are evaluated without fine-tuning, target-based threshold selection, calibration, or target normalization statistics. Patient identifiers are unavailable, so patient-level independence is not established.

The Messidor-2 labels in the local version-2 Kaggle package match all 1,744 shared gradable rows in the Google Brain adjudicated-grade CSV by normalized image identifier, grade, DME, and gradability. Four ungradable rows are absent from the Kaggle package and four exact duplicate images were collapsed, leaving 1,740 evaluation images. The local Kaggle package's license snapshot and team access receipt remain unresolved. See [dataset provenance](docs/DATASET_PROVENANCE.md) before redistributing any artifact.

**Historical results in the earlier README are not current-protocol results.** They were removed from this overview because they use old partitions affected by exact duplicate leakage and conflicting labels. The current aggregate is [`aggregate_summary.csv`](results/continue_until_matrix_complete_20261225/aggregate_summary.csv); do not mix old and current results.

## Reproducibility

The shared protocol and configuration are in [`docs/EXPERIMENT_PROTOCOL_DRAFT.md`](docs/EXPERIMENT_PROTOCOL_DRAFT.md) and `configs/aptos_baselines.json`. Training, frozen evaluation, aggregation, paired QWK comparison, and cost benchmarking are implemented in `scripts/`. Machine-readable run artifacts include checkpoint/config fingerprints, predictions, metrics, and evaluation metadata.

The experiments ran on an Apple ARM CPU/MPS environment. Cost benchmarks are model-forward-only batch-1 measurements on that machine; profiler FLOPs are partial and must not be presented as complete FLOP counts. DINOv2 is supplementary because retinal overlap in its web-curated pretraining data cannot be excluded.

## Remaining publication work

The scientific results draft is ready for advisor review. Before submission, resolve dataset access/provenance records, select a conference and apply its current template, add author and funding/conflict/ethics statements, and complete final reference and Methods checks. Track these in [`docs/PAPER_COMPLETION_CHECKLIST.md`](docs/PAPER_COMPLETION_CHECKLIST.md).

## Environment

Python, PyTorch, torchvision, timm, NumPy, pandas, scikit-learn, and Pillow. Data files are not included; obtain datasets through their providers and follow their access terms.

## Disclaimer

Academic research only. This project is not a medical device and is not intended for clinical decision-making.
