# Diabetic Retinopathy Grading Research

**Status: Research in Progress**

Multi-dataset study of deep learning methods for five-class diabetic retinopathy grading (0-4).

## Implemented Baselines
- EfficientNet-B0
- DeiT-S
- CoAtNet-0
- EfficientNet-B0/DeiT-S hybrid and matched ablation code (not yet trained)
- Frozen DINOv2 ViT-S/14 linear-probe code (supplementary; not yet trained)
- Cross-seed aggregation code (requires completed frozen evaluations)
- Cross-dataset external validation
- DDR preprocessing ablation

## Preliminary Results

**Historical results below use the previous metadata. An exact-image audit found duplicate content crossing APTOS train/test, conflicting grades for identical APTOS images, and repeated images within the old DDR and Messidor-2 test sets. These numbers are exploratory only; do not use them as clean held-out paper results.** New runs use deduplicated metadata; see [data leakage audit](docs/DATA_LEAKAGE_AUDIT.md).

### APTOS Internal Test
| Metric | EfficientNet-B0 | DeiT-S (weighted run 2) |
|---|---:|---:|
| Accuracy | 0.8251 | 0.8033 |
| QWK | 0.8674 | 0.8724 |
| Macro F1 | 0.6398 | 0.6299 |
| AUC | 0.9286 | 0.9214 |
| ECE | 0.1018 | 0.0508 |

### External Validation (QWK)
| Dataset | EfficientNet-B0 | DeiT-S (weighted run 2) |
|---|---:|---:|
| Messidor-2 | 0.4682 | 0.3440 |
| IDRiD | 0.5433 | 0.3149 |
| DDR | 0.3315 | 0.2400 |

## Proposed Architecture
An EfficientNet-B0/DeiT-S hybrid with CNN-to-ViT cross-attention and an ordered CORAL head is implemented in `models/hybrid_coral.py`, alongside matched late-fusion/CORAL and cross-attention/categorical-CE ablation variants. These new conditions are code only; they have not been trained or evaluated.

## Datasets
Source collections: APTOS (3,662 images), DDR (3,759), IDRiD (103), Messidor-2 (1,744). The current study metadata uses APTOS 2,794/350/350 train/validation/test, DDR 3,725, IDRiD 103, and Messidor-2 1,740 after duplicate and near-duplicate controls. Dataset images are not included; users must obtain them from their respective sources and comply with their terms.

## Limitations
- Preliminary baseline results; single reported seed.
- DeiT-S values use class-weighted cross-entropy. EfficientNet-B0 run-2 seed and original training script are not preserved in the repository.
- External domain shift affects performance.
- New hybrid, ablation, and DINOv2 probe conditions remain unevaluated.
- DINOv2 uses web-curated LVD-142M pretraining, so exact overlap with retinal evaluation images cannot be ruled out; interpret it as exploratory only.
- Not intended for clinical diagnosis.

## Research planning
- [Prioritized action list](docs/RESEARCH_ACTIONS.md)
- [Project worklog and audit findings](docs/PROJECT_WORKLOG.md)
- [Baseline experiment provenance](docs/EXPERIMENT_PROVENANCE.md)
- [Proposed experiment protocol](docs/EXPERIMENT_PROTOCOL_DRAFT.md)
- [Label mapping audit](docs/LABEL_AUDIT.md)
- [Dataset provenance and access terms](docs/DATASET_PROVENANCE.md)
- [Exact duplicate and split audit](docs/DATA_LEAKAGE_AUDIT.md)
- [19-run experiment plan and environment preflight](docs/RUN_PLAN.md)
- [Candidate literature gap and study positioning](docs/LITERATURE_GAP.md)

The reproducible trainer is `scripts/train_aptos_baseline.py`, with shared settings in `configs/aptos_baselines.json`. Run `scripts/check_run_readiness.py` before launching to check the metadata, accelerator, and cached pretrained weights. The trainer runs one APTOS model/seed per invocation and exports predictions on that checkpoint's validation split. Run `scripts/evaluate_aptos_run.py --run-dir <run-directory>` for frozen evaluation on APTOS test, Messidor-2, IDRiD and DDR. The runner supports hybrid/CORAL, ablations, and the supplementary DINOv2 probe. `scripts/benchmark_model_cost.py --run-dir <run-directory>` measures model-only latency and parameters; its FLOPs field is a partial PyTorch-profiler estimate, not a complete model count. After the planned runs are frozen and evaluated, `python scripts/aggregate_experiment_results.py` creates mean/standard-deviation tables and a per-seed audit JSON under `results/aptos_baseline_runs/`. It refuses to write the final aggregate until all 19 model/seed runs have all four dataset evaluations; `--allow-incomplete` is for interim inspection only.

## Environment
Python, PyTorch, torchvision, timm, NumPy, pandas, scikit-learn, Pillow. Experiments used Apple Silicon with MPS acceleration.

## Disclaimer
Academic research only. Not a medical device and not for clinical decision-making.
