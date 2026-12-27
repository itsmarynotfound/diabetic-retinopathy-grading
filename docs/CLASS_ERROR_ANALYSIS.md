# Primary-model class-error summary

Generated from the three frozen per-seed confusion matrices for each listed model/dataset. This is descriptive error analysis, not a model-selection or target-tuning step.

Recall is the diagonal count divided by that true-grade row, after summing the same fixed test set across three seeds. The last column is the largest off-diagonal cell, expressed as its average count per seed. Predicted-grade counts are also averaged per seed.

| Dataset | Model | Recall grade 0 | Grade 1 | Grade 2 | Grade 3 | Grade 4 | Largest confusion | Predicted counts 0/1/2/3/4 (mean per seed) |
|---|---|---:|---:|---:|---:|---:|---|---|
| APTOS | CoAtNet-0 | 96.9% | 67.6% | 75.4% | 51.0% | 46.9% | 1→2 (mean 10.3 images/run) | 175.7/38.3/90.3/25.3/20.3 |
| Messidor-2 | CoAtNet-0 | 97.1% | 3.5% | 14.3% | 10.2% | 37.1% | 1→0 (mean 254.7 images/run) | 1473.3/99.3/120.0/14.0/33.3 |
| IDRiD | CoAtNet-0 | 14.7% | 73.3% | 65.6% | 17.5% | 35.9% | 0→1 (mean 22.7 images/run) | 5.3/37.3/45.7/5.3/9.3 |
| DDR | Late fusion + CORAL | 99.7% | 0.4% | 5.0% | 4.7% | 23.4% | 2→0 (mean 1213.7 images/run) | 3393.0/35.7/149.7/50.0/96.7 |
| Messidor-2 | Cross-attention + CORAL | 99.0% | 0.1% | 8.2% | 10.7% | 31.4% | 2→0 (mean 301.7 images/run) | 1606.3/19.3/74.3/14.0/26.0 |
| IDRiD | Cross-attention + CORAL | 21.6% | 40.0% | 71.9% | 31.6% | 35.9% | 0→2 (mean 14.3 images/run) | 10.0/17.0/53.7/13.0/9.3 |
| DDR | Cross-attention + CORAL | 99.2% | 0.7% | 3.8% | 5.2% | 19.8% | 2→0 (mean 1248.7 images/run) | 3458.7/34.7/114.3/35.7/81.7 |

## Grade 1 and grade 2 recall across all primary models

These ranges show whether low mild/moderate-grade recall is isolated to the highlighted model or appears across the full six-condition comparison.

| Dataset | Grade 1 recall range | Grade 2 recall range |
|---|---:|---:|
| APTOS | 14.7%–67.6% | 56.9%–87.3% |
| Messidor-2 | 0.1%–3.5% | 6.8%–17.2% |
| IDRiD | 33.3%–80.0% | 40.6%–75.0% |
| DDR | 0.0%–1.8% | 1.5%–6.0% |

For the dataset-specific QWK leaders, the predicted grade-0 share is 84.7% on Messidor-2 (CoAtNet-0; observed grade-0 prevalence 58.4%) and 91.1% on DDR (late fusion; observed grade-0 prevalence 49.6%). This quantifies the visible under-calling pattern; it does not identify why it occurs.

## Reading limits

- The static evaluator path decodes CORAL grades by counting exceeded cumulative thresholds and categorical models by softmax argmax; the confusion-matrix rows match the audited grade counts for seeds 42, 43, and 44 in all primary model/dataset combinations. This check supports the row/grade alignment, but does not prove that every third-party reference annotation is clinically error-free.
- The QWK-leading model is identified separately within each dataset only to summarize its errors; this must not be interpreted as a deployable model-selection rule.
- The proposed cross-attention/CORAL rows are shown on external targets to expose its class-wise behavior; they do not imply that target results were used for tuning.
- A low grade-1 recall can be unstable on IDRiD because only five grade-1 images are present. Per-grade recall is descriptive and no patient-level uncertainty is available.
- Do not infer a cause such as camera shift from these confusion matrices alone. They show where errors occur, not why.

Source: `results/continue_until_matrix_complete_20261225/aggregate_summary.json` and the corresponding `experiments/aptos_baseline_runs/*/evaluation/*_confusion_matrix.csv` files.
