# Frozen Experiment Matrix Progress

Updated: 26 December 2026, experiment matrix complete

## Current count

- Fully trained and frozen-evaluated: **19 / 19**
- Training in progress: **0 / 19**
- Frozen evaluation in progress: **0 / 19**
- Not started or blocked: **0 / 19**

The unattended experiment queue has completed the full matrix and exited. No training or evaluation process needs the Mac to stay awake now.

## Time accounting

- Training-history logs contain 190 completed epoch records across the 19 conditions (10 each). Summed `epoch_seconds` is about **44 h 51 min**; this timer includes each epoch's training and validation pass, but excludes model startup, separate frozen-test evaluation, queue gaps, and the later paper work.
- The first recorded run started on 23 December at 13:11 UTC; the final queue finished on 26 December at 18:10 UTC, a calendar span of about **77 hours**. This includes shutdowns, pauses, and idle time, so it is not 77 hours of continuous computation.

## Paper status

The results draft, all secondary metrics, paired QWK contrasts, and seven-condition parameter/latency benchmarks are in `docs/MANUSCRIPT_DRAFT.md` and `docs/SUPPLEMENTARY_RESULTS.md`. Remaining before submission: resolve Messidor-2 package provenance/access terms, choose the conference and apply its template/page limit, verify final reference metadata and author declarations, and complete the venue-specific final review. See `docs/PAPER_COMPLETION_CHECKLIST.md`.

## Per-condition status

| Condition | Seed 42 | Seed 43 | Seed 44 |
|---|---|---|---|
| EfficientNet-B0 | Trained + evaluated; resumed after computer shutdown | Trained + evaluated; paused/resumed after 2 epochs | Trained + evaluated; resumed after epoch 1 |
| DeiT-S | Trained + evaluated | Trained + evaluated | Trained + evaluated |
| CoAtNet-0 | Trained + evaluated; best epoch 7 | Trained + evaluated | Trained + evaluated; best epoch 7 |
| Hybrid cross-attention + CORAL | Trained + evaluated | Trained + evaluated; best epoch 6 | Trained + evaluated; best epoch 6 |
| Hybrid late fusion + CORAL | Trained + evaluated | Trained + evaluated; best epoch 3 | Trained + evaluated; best epoch 7 |
| Hybrid cross-attention + unweighted CE | Trained + evaluated | Trained + evaluated; best epoch 7 | Trained + evaluated; best epoch 6 |
| Frozen DINOv2 linear probe | Trained + evaluated; best epoch 9 | — | — |

The frozen 19-run matrix is complete. The audited aggregate is in `results/continue_until_matrix_complete_20261225/aggregate_summary.csv` and `.json`; the JSON reports `complete_frozen_matrix: true` and no missing entries. Paired QWK contrasts are in `paired_qwk_deltas.json`. DINOv2 is supplementary because its web-curated pretraining may overlap with retinal images.

