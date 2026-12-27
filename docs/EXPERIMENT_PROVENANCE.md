# Baseline Experiment Provenance

Updated: 2026-12-23

This file distinguishes directly checked artifacts from settings that still need source-code or run-log confirmation. Checkpoints are local/ignored artifacts and are not committed to Git.

## Run mapping

| Run | Checkpoint metadata | Matching result artifact | Status |
|---|---|---|---|
| EfficientNet-B0 run 2 | epoch 10, best validation QWK 0.8930607512; checkpoint has no seed field | `results/controlled_run2/controlled_run2_results.json` | Checkpoint and history agree. The evaluation script points to this checkpoint, but the result JSON does not store its hash. Seed and exact training implementation are not recorded in the checkpoint/repository script. |
| DeiT-S weighted run 2 | epoch 7, best validation QWK 0.8860430486, seed 42; weighted class weights stored | `results/controlled_run2/controlled_run2_results.json` | Checkpoint and history agree. The evaluation script points to this checkpoint, but the result JSON does not store its hash. Training script is present at `scripts/train_deit_weighted.py`. |
| DeiT-S run 1 | epoch 10, best validation QWK 0.8828974873, seed 42 | `experiments/deit_small_run1/final_results.json` and `experiments/model_comparison.json` | Exactly matches the DeiT-S values in `methodsdata.docx` (accuracy 0.800546, QWK 0.863475, macro-F1 0.561784). |

## Checkpoint fingerprints

- EfficientNet-B0 run 2: `e9cda508534cc44570489894d395103b0e08bdb32a49e532c62c8beb52b923ca`
- DeiT-S weighted run 2: `fd63a053e276171ca5762308bac43c465177858937b038c2073462b53195522e`
- DeiT-S run 1: `16578ccc168cfec3cc9a088097bfcb0462fa29207ba68e5e0add7e2c6c3b3b56`

## Confirmed discrepancies and limits

- An exact-content audit found 22 APTOS duplicate groups crossing the old train/test split (along with cross-train/validation and validation/test repeats) and 30 identical-image groups with conflicting grades. Historical APTOS internal test metrics are not independent-holdout estimates. See `docs/DATA_LEAKAGE_AUDIT.md`; new experiments use separate deduplicated metadata.

- `models/efficientnet_b0_config.json` previously reported epoch 8/QWK 0.8895, which did not match the run-2 checkpoint or `experiments/efficientnet_b0_run2/training_history.csv`. It now records the verified run-2 checkpoint metadata and fingerprint.
- The EfficientNet checkpoint does not store a seed. The original EfficientNet training script is absent, so its seed and implementation details cannot be reconstructed from this repository alone.
- The saved controlled-evaluation result does not contain checkpoint fingerprints. The evaluation script points to the run-2 checkpoint paths, but the historical result artifact alone cannot prove which checkpoint bytes produced it.
- `methodsdata.docx` describes DeiT-S run 1, while the current controlled comparison uses DeiT-S weighted run 2. Keep these as separate experiments. The controlled comparison's EfficientNet result maps to the run-2 checkpoint and history.
- Run-2 DeiT is class-weighted. Run-1 DeiT is unweighted. This difference must be stated whenever results from the two runs appear together.
- The shared controlled evaluation script records evaluation settings, but does not prove every training setting was identical. Do not describe the historical comparison as fully controlled beyond what the training artifacts support.

## Closest published benchmark located

A 2026 Diagnostics paper reports APTOS partition sizes of 2,930/366/366, an EfficientNet-B0 grader, four seeds, and zero-shot evaluation on 1,744 Messidor-2 images from the same likely `mariaherrerot/messidor2preprocess` distribution. Its primary-seed QWK is 0.873 on APTOS and 0.455 on Messidor-2. Repository values 0.867/0.468 came from the old duplicate-contaminated metadata and are not clean comparison points. This paper remains a close prior-art match; compare only with new deduplicated runs and disclose protocol differences. Source: https://www.mdpi.com/2075-4418/16/21/3596

## Still unresolved

- [ ] Recover or document the EfficientNet-B0 run-2 seed and original training code/log, if available.
- [ ] Recover the exact ImageNet weight identifiers and software versions used by historical runs where their records are incomplete.
- [x] Decide the canonical loss-weighting policy for the new three-seed comparison; see frozen protocol v1.0 and `configs/aptos_baselines.json`.
- [x] Establish and statically review the complete shared training protocol before new runs; see frozen protocol v1.0. Runtime behavior is still unverified.
