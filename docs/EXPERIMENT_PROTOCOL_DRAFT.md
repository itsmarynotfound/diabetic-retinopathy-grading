# APTOS-to-Multi-Dataset DR Study: Experiment Protocol Draft

Version: 0.9 — 2026-12-23
Status: Proposed protocol; no new runs have been launched.

This protocol is intended to replace undocumented historical settings for all new experiments. Historical checkpoints remain preliminary and are not evidence that this protocol has already been followed.

## Research questions

1. How well do APTOS-trained models grade DR on untouched external datasets?
2. Does a CNN–ViT hybrid improve the overall grading system relative to single-backbone and off-the-shelf hybrid baselines?
3. Within the same hybrid, what changes when the fusion block or classification objective changes?
4. How does calibration change from the APTOS test set to external datasets?

## Data and split policy

- Use `data/experiment_metadata_leakage_controlled.csv`. The earlier metadata contained exact duplicates across APTOS splits and conflicting grades for identical pixels; the full audit is in `docs/DATA_LEAKAGE_AUDIT.md`.
- The clean metadata excludes 62 APTOS rows from 30 conflicting-label exact-image groups, excludes five manually confirmed near-duplicate APTOS groups (11 listed source rows; one already counted among conflicting exact-image exclusions), and collapses consistent exact duplicates. APTOS is stratified into train 2,794, validation 350, and test 350; the test split uses random state 20261219 and the validation split uses 20261220. This split is image-content-disjoint for exact matches plus the reviewed near-duplicate groups, not patient-level; patient IDs are unavailable and comprehensive near-duplicate exclusion is not established.
- Train on APTOS train only; select checkpoints using APTOS validation only; use this new APTOS test split once for final internal reporting. Historical internal APTOS metrics based on the old partition are exploratory and must not be presented as independent-test results.
- New external evaluation uses unique-image partitions: Messidor-2 1,740, IDRiD official test 103, and DDR test 3,725 grade-0–4 images. The local Messidor-2 images/labels came from Kaggle `mariaherrerot/messidor2preprocess`, version 2, as recorded in notebook output; the label CSV's byte-level identity to the original adjudication file remains unverified. Exact duplicates are collapsed within each dataset; no exact pixel duplicates were found across datasets.
- Do not fine-tune, calibrate, select thresholds, or estimate normalization statistics on an external dataset.
- Keep the same fixed APTOS partitions for every seed. Record a manifest of image IDs and labels; do not regenerate splits per seed.
- Report that patient-level grouping is unavailable. The exact-content audit does not exclude resized, cropped, rotated, or otherwise near-duplicate images.

## Inputs and training settings for new runs

- Input: RGB, resize to 224 × 224. Use the recorded normalization associated with each exact pretrained checkpoint, held fixed across train/validation/test/external images for that model. For example, the configured DeiT-S uses ImageNet mean/std (0.485/0.456/0.406; 0.229/0.224/0.225), while the configured CoAtNet-0 `sw_in1k` weights specify 0.5/0.5/0.5. The runner records these values in the run metadata. This avoids feeding a checkpoint inputs normalized differently from its documented pretraining transform.
- Training augmentation: random horizontal flip (p=0.5), random rotation (±10°). No random validation/test transform.
- Initialization: record the exact ImageNet checkpoint identifier and library version for every backbone.
- Optimizer: AdamW; learning rate 1e-4; weight decay 1e-4; batch size 16; 10 epochs.
- Seeds: 42, 43, 44. Seed Python, NumPy, PyTorch, CUDA when present, and the data-loader generator. Record device and determinism limits (MPS may not be bitwise deterministic).
- Checkpoint selection: maximum APTOS validation QWK. Break ties by lower validation loss. No test or external metric may influence selection.
- AMP: fixed off (`false`) for the first controlled comparison. Enable only in a separately versioned protocol after validating every model/device path; do not mix precision modes in one comparison.
- Save config, software versions, split manifest hash, checkpoint hash, and training history for every run. The training runner exports predictions/probabilities on the selected best checkpoint's validation split; the separate frozen evaluation stage must export APTOS test and external predictions after protocol freeze.
- The shared trainer is `scripts/train_aptos_baseline.py`, configured by `configs/aptos_baselines.json`. It covers EfficientNet-B0, DeiT-S, CoAtNet-0, three EfficientNet-B0/DeiT-S hybrid conditions (cross-attention/CORAL, late-fusion/CORAL, and cross-attention/categorical CE), and one secondary DINOv2 linear-probe seed. The DINOv2 model is the official `dinov2_vits14` backbone loaded from the `facebookresearch/dinov2` Hub repository at code revision `7764ea0`; a new five-class linear head is trained on APTOS only. It uses the frozen CLS token, 224 × 224 input, and ImageNet mean/std. The exact loaded backbone state is fingerprinted in run metadata. The DINOv2 Hub API and CLS feature interface are documented in the [official repository](https://github.com/facebookresearch/dinov2); its LVD-142M pretraining overlap cannot be audited, so the result remains supplementary. The CoAtNet-0 checkpoint is `coatnet_0_rw_224.sw_in1k`.
- Frozen evaluation is `scripts/evaluate_aptos_run.py --run-dir <run-directory>`. It reads fixed dataset/split/counts from the shared config, checks training checkpoint/config fingerprints, does not update parameters or tune thresholds, saves predictions and confusion matrices by dataset, and reports class-stratified image-bootstrap intervals. Referable sensitivity/specificity use the prespecified 0.5 threshold. CORAL logits are converted to a rank-monotone five-grade distribution for calibration and referable metrics.
- `scripts/aggregate_experiment_results.py` reads only completed frozen evaluations, checks run/checkpoint/config identity and unique seeds, then writes a cross-seed CSV and JSON with per-seed metrics, mean, and sample standard deviation. Single-seed conditions have no standard deviation estimate.

## Loss and comparison policy

- Hybrid fusion definition: take EfficientNet-B0's final spatial map (1280 channels) as CNN queries; use DeiT-S patch tokens (384 dimensions, excluding the class token) as keys/values. Project both to 256 dimensions and apply one 8-head, batch-first cross-attention block, residual layer normalization, and a 2-layer 256→512→256 GELU feed-forward block. Mean-pool the fused CNN query tokens before the output head. Matched late fusion uses global average pooled CNN features and the DeiT class token, projects each to 256, concatenates, and maps 512→256 before the same output objective.
- Train the CNN, ViT, and CoAtNet categorical baselines with the same weighted cross-entropy policy. Compute class weights from APTOS training labels only.
- Train the proposed cross-attention hybrid with the CORAL formulation: one shared scalar score and four explicitly ordered threshold biases, with equal importance (λ=1) across cumulative BCE tasks. Initialize threshold biases from APTOS training grade frequencies only; do not apply per-class or positive-threshold weights. The ordered-bias parameterization enforces rank-monotone threshold probabilities throughout finite training. Record the initialization counts. [CORAL reference](https://arxiv.org/abs/1901.07884)
- Interpret the main table as a comparison of complete model systems (architecture plus objective), not a pure architecture-only causal comparison.
- For the ordinal-loss ablation, compare the same cross-attention hybrid with unweighted categorical cross-entropy versus equally weighted CORAL, holding seed, data, optimization, and checkpoint policy fixed. This isolates the output objective; main-table single-backbone CE baselines remain inverse-frequency weighted.
- For the fusion ablation, compare cross-attention with late fusion under the same hybrid branches, loss, seed, and training settings.
- DINOv2: keep as a secondary/exploratory frozen-feature linear probe; fit the classifier on APTOS train only. State clearly that only the classifier is trained. The LVD-142M web-curated pretraining data are unreleased, so overlap with these retinal datasets cannot be ruled out. Do not place this result in the primary ImageNet-controlled comparison or claim zero pretraining exposure. Pin the exact checkpoint and document this limitation.

## Endpoints and reporting

- **Single primary outcome:** five-grade quadratic weighted kappa (QWK), reported separately on the APTOS internal test set and each external dataset. No pooled external score is a primary endpoint.
- Five-grade secondary metrics: macro-F1, macro one-vs-rest AUC, ECE, and confusion matrix.
- **Secondary clinical endpoint:** referable DR, with grade 0–1 negative and grades 2–4 positive. Derive probability as the sum of grade probabilities 2–4. Report ROC-AUC, PR-AUC, sensitivity, and specificity at the fixed 0.5 probability threshold; do not tune this threshold on test/external labels. Because DME labels are not harmonized across target datasets, omit DME-inclusive labeling from cross-dataset headline comparisons; if retained, present it only as a clearly labeled Messidor-2 sensitivity analysis (8 grade-1 images change label). See `docs/LABEL_AUDIT.md`.
- Report each dataset separately. Never pool external datasets into one headline score.
- Main 3-seed results: mean ± standard deviation across seeds. Add class-stratified image-bootstrap confidence intervals for each seed's test metrics; these intervals are conditional on the observed class counts and do not capture patient-level sampling uncertainty. Call out the small IDRiD test size and lack of patient identifiers.
- Report prespecified paired QWK deltas for the cross-attention/CORAL hybrid versus each single-backbone baseline, and for the two matched hybrid ablations. Use the same seed and exact image IDs/labels for both members of each contrast. Baseline-versus-hybrid differences compare complete systems and do not isolate architecture because their objectives differ. `scripts/compare_paired_qwk.py` verifies run identity, checkpoint/config and prediction hashes, matching dataset-manifest hashes, image IDs and labels; it resamples the same grade-stratified image indices for both prediction sets and reports the per-seed QWK difference with a percentile interval, plus the mean and sample SD of seed-level differences. Treat these as descriptive paired contrasts: the image-bootstrap interval is conditional on the observed class counts, does not capture patient-level or training-seed uncertainty, and is not a multiplicity-adjusted hypothesis test. Report effect sizes and intervals without claiming statistical significance from interval overlap.
- ECE: fixed 15 equal-width bins with edges `0, 1/15, …, 1`; bins are left-closed/right-open except the last, which includes confidence 1. For categorical models, the predicted grade is argmax and confidence is its class probability. For CORAL, the predicted grade is decoded by counting cumulative threshold probabilities ≥0.5, and confidence is the five-grade distribution's probability for that decoded grade. Within each bin, compare mean confidence with observed accuracy for that same prediction rule and weight by the fraction of all examples in the bin. The bootstrap uses the same decoding and confidence definition.
- Inference cost: benchmark one checkpoint for each of the seven unique model conditions on the same available device, batch size 1 and 224 × 224 input, with 50 warm-up iterations and 5 × 100 timed iterations; synchronize CUDA/MPS after every timed forward and report median/p95 latency. `scripts/benchmark_model_cost.py` records parameter counts and timing. Its PyTorch-profiler FLOP field counts only supported 2D-convolution/matrix-multiplication operators and omits unsupported operators; do not report it as a complete FLOP count. Use a validated analyzer with documented operator coverage before publishing total FLOPs. Latency measures model forward only (dummy preprocessed tensor), excluding image decode and transforms.

## Run count

- Existing plan: 4 main systems × 3 seeds = 12; one DINOv2 linear probe = 1; two ablation conditions at one seed each = 2; total = 15.
- Selected plan: 12 main runs + 1 DINOv2 probe + 3 seeds for the late-fusion condition + 3 seeds for the hybrid cross-entropy loss condition = 19 total. The main cross-attention/CORAL hybrid supplies the matched reference runs for both ablations.
- If resource limits force 15 runs, label one-seed ablations exploratory and avoid claims that the ablation effect is stable.

## Decisions to close before implementation

- [x] Audit current external metadata and document the observed grade-only mapping, class counts, likely Messidor-2 Kaggle distribution, and local CSV fingerprints. Exact source/version remains unverified.
- [x] Keep grade-only referable DR as the harmonized primary endpoint; omit DME-inclusive labeling from cross-dataset headline metrics and reserve it for a Messidor-2-only sensitivity analysis.
- [x] Verify the chosen CoAtNet checkpoint (`coatnet_0_rw_224.sw_in1k`) is ImageNet-1k pretrained. Keep DINOv2 secondary because its LVD-142M pretraining overlap cannot be audited; pin its exact checkpoint before any probe.
- [x] Select the 19-run plan so the two ablations each have three seeds and uncertainty can be estimated.
- [ ] Freeze this protocol/configuration before training; code and configuration are assembled, but not yet executed or independently validated.
