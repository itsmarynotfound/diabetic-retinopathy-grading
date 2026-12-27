# Frozen Experiment Run Plan

Updated: 2026-12-23

The shared config is `configs/aptos_baselines.json`; it points to the leakage-controlled metadata and fixes all training/evaluation settings. The complete matrix is 19 training runs:

| Condition | Seeds | Number |
|---|---|---:|
| EfficientNet-B0 | 42, 43, 44 | 3 |
| DeiT-S | 42, 43, 44 | 3 |
| CoAtNet-0 | 42, 43, 44 | 3 |
| EfficientNet-B0/DeiT-S cross-attention + CORAL | 42, 43, 44 | 3 |
| EfficientNet-B0/DeiT-S late fusion + CORAL | 42, 43, 44 | 3 |
| EfficientNet-B0/DeiT-S cross-attention + unweighted CE | 42, 43, 44 | 3 |
| Frozen DINOv2 ViT-S/14 + linear head | 42 | 1 |
| **Total** |  | **19** |

For each row, launch one training process:

```bash
python scripts/train_aptos_baseline.py --model efficientnet_b0 --seed 42
```

Replace the model and seed using the table. Each run writes a unique directory beneath `experiments/aptos_baseline_runs/`. Keep the logs and run metadata with the generated run directory.

After the protocol is frozen and training is complete, run the frozen evaluator exactly once for each completed run:

```bash
python scripts/evaluate_aptos_run.py --run-dir experiments/aptos_baseline_runs/<run_id>
```

Then generate cross-seed tables. The aggregator refuses to write the final aggregate unless all 19 runs and all four evaluation datasets are present. Use `--allow-incomplete` only for a clearly marked interim inspection:

```bash
python scripts/aggregate_experiment_results.py
# Interim only:
python scripts/aggregate_experiment_results.py --allow-incomplete
```

Run `scripts/benchmark_model_cost.py --run-dir ...` once for one checkpoint in each of the seven conditions. It records parameters and model-only latency; its profiler FLOPs value is partial and must not be called a complete count.

## Current environment preflight

- Run `python scripts/check_run_readiness.py` before launching the matrix. It checks APTOS train/validation and all configured evaluation split counts/file availability, metadata labels/duplicate paths, accelerator visibility, and whether required weight files are already cached. It is read-only and does not download or train.
- Checked 2026-12-23: PyTorch 2.15.0, torchvision 0.29.2, timm 1.0.31; 10 CPU cores and 24 GiB RAM; neither CUDA nor MPS is available.
- APTOS metadata and all 2,794 train / 350 validation image paths are present. EfficientNet-B0 weights are cached; DeiT-S, CoAtNet-0 and DINOv2 weights are not.
- The 19-run matrix is not launched from this environment. It would require downloading three weight sets and running the training workload on CPU. Use an accelerator-equipped environment with network access, then rerun the readiness check. No training or evaluation run was started.

Do not treat the previous preliminary results as the outputs of this run plan; they used the duplicate-contaminated metadata documented in `DATA_LEAKAGE_AUDIT.md`.

## Interruption and resume

The trainer accepts `--resume-run-dir <run-directory>` for an interrupted run. It restores the model and optimizer from the latest complete epoch checkpoint and appends to the existing history. New runs save `latest_checkpoint.pth` every epoch; older interrupted runs may fall back to `best_checkpoint.pth` only when its epoch exactly matches the last history row. Resume events are written to `resume_events.json` and copied into final run metadata. Because RNG state was not stored in the original interrupted checkpoint, the resumed run reseeds at restart; exact uninterrupted random-stream equivalence is not claimed. Such a run must disclose this limitation.
