# Supplementary Results Table

All metrics are from the fingerprint-verified frozen aggregate. Three-seed conditions are mean ± sample SD across seeds. DINOv2 has one seed and is exploratory. QWK is the prespecified primary metric; AUC is macro one-vs-rest. ECE uses 15 bins. Referable sensitivity/specificity use the fixed 0.5 probability threshold.

| Model | Dataset | n | Seeds | QWK | Macro-F1 | Macro-AUC OVR | ECE-15 | Referable AUC | Referable AP | Sensitivity | Specificity |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| CoAtNet-0 | APTOS | 350 | 3 | 0.893 ± 0.012 | 0.664 ± 0.032 | 0.946 ± 0.001 | 0.058 ± 0.007 | 0.981 ± 0.002 | 0.968 ± 0.006 | 0.924 ± 0.062 | 0.935 ± 0.019 |
| CoAtNet-0 | DDR | 3725 | 3 | 0.303 ± 0.088 | 0.244 ± 0.042 | 0.687 ± 0.035 | 0.410 ± 0.027 | 0.725 ± 0.057 | 0.741 ± 0.014 | 0.186 ± 0.049 | 0.986 ± 0.013 |
| CoAtNet-0 | IDRiD | 103 | 3 | 0.599 ± 0.078 | 0.324 ± 0.050 | 0.811 ± 0.017 | 0.282 ± 0.051 | 0.892 ± 0.022 | 0.948 ± 0.011 | 0.828 ± 0.056 | 0.744 ± 0.185 |
| CoAtNet-0 | Messidor-2 | 1740 | 3 | 0.493 ± 0.054 | 0.317 ± 0.028 | 0.762 ± 0.028 | 0.305 ± 0.019 | 0.822 ± 0.034 | 0.709 ± 0.063 | 0.316 ± 0.079 | 0.982 ± 0.013 |
| DeiT-S | APTOS | 350 | 3 | 0.839 ± 0.021 | 0.591 ± 0.032 | 0.924 ± 0.009 | 0.057 ± 0.031 | 0.975 ± 0.006 | 0.958 ± 0.012 | 0.900 ± 0.071 | 0.907 ± 0.045 |
| DeiT-S | DDR | 3725 | 3 | 0.246 ± 0.100 | 0.251 ± 0.048 | 0.682 ± 0.028 | 0.391 ± 0.044 | 0.718 ± 0.029 | 0.722 ± 0.026 | 0.150 ± 0.054 | 0.985 ± 0.006 |
| DeiT-S | IDRiD | 103 | 3 | 0.425 ± 0.150 | 0.286 ± 0.038 | 0.743 ± 0.025 | 0.249 ± 0.095 | 0.851 ± 0.021 | 0.918 ± 0.016 | 0.870 ± 0.110 | 0.479 ± 0.359 |
| DeiT-S | Messidor-2 | 1740 | 3 | 0.323 ± 0.051 | 0.284 ± 0.027 | 0.715 ± 0.011 | 0.270 ± 0.044 | 0.703 ± 0.013 | 0.549 ± 0.022 | 0.186 ± 0.061 | 0.987 ± 0.005 |
| DINOv2 linear probe | APTOS | 350 | 1 | 0.809 | 0.538 | 0.906 | 0.165 | 0.968 | 0.931 | 0.934 | 0.907 |
| DINOv2 linear probe | DDR | 3725 | 1 | 0.413 | 0.282 | 0.746 | 0.282 | 0.754 | 0.759 | 0.237 | 0.990 |
| DINOv2 linear probe | IDRiD | 103 | 1 | 0.681 | 0.366 | 0.796 | 0.093 | 0.903 | 0.949 | 0.766 | 0.846 |
| DINOv2 linear probe | Messidor-2 | 1740 | 1 | 0.360 | 0.329 | 0.718 | 0.045 | 0.737 | 0.554 | 0.385 | 0.893 |
| EfficientNet-B0 | APTOS | 350 | 3 | 0.847 ± 0.019 | 0.612 ± 0.018 | 0.922 ± 0.006 | 0.087 ± 0.013 | 0.975 ± 0.003 | 0.956 ± 0.005 | 0.892 ± 0.035 | 0.933 ± 0.015 |
| EfficientNet-B0 | DDR | 3725 | 3 | 0.291 ± 0.038 | 0.260 ± 0.016 | 0.720 ± 0.030 | 0.390 ± 0.026 | 0.715 ± 0.043 | 0.749 ± 0.034 | 0.166 ± 0.017 | 0.998 ± 0.000 |
| EfficientNet-B0 | IDRiD | 103 | 3 | 0.492 ± 0.034 | 0.339 ± 0.012 | 0.797 ± 0.019 | 0.364 ± 0.069 | 0.862 ± 0.007 | 0.926 ± 0.007 | 0.818 ± 0.018 | 0.718 ± 0.000 |
| EfficientNet-B0 | Messidor-2 | 1740 | 3 | 0.442 ± 0.068 | 0.347 ± 0.006 | 0.764 ± 0.017 | 0.277 ± 0.021 | 0.800 ± 0.029 | 0.680 ± 0.032 | 0.353 ± 0.059 | 0.977 ± 0.006 |
| Cross-attention + CORAL | APTOS | 350 | 3 | 0.870 ± 0.022 | 0.572 ± 0.065 | 0.913 ± 0.014 | 0.161 ± 0.013 | 0.971 ± 0.005 | 0.946 ± 0.011 | 0.936 ± 0.017 | 0.908 ± 0.003 |
| Cross-attention + CORAL | DDR | 3725 | 3 | 0.244 ± 0.017 | 0.229 ± 0.006 | 0.717 ± 0.021 | 0.425 ± 0.003 | 0.749 ± 0.026 | 0.755 ± 0.026 | 0.128 ± 0.004 | 0.992 ± 0.004 |
| Cross-attention + CORAL | IDRiD | 103 | 3 | 0.520 ± 0.079 | 0.364 ± 0.020 | 0.781 ± 0.022 | 0.126 ± 0.047 | 0.840 ± 0.014 | 0.895 ± 0.013 | 0.901 ± 0.024 | 0.530 ± 0.107 |
| Cross-attention + CORAL | Messidor-2 | 1740 | 3 | 0.383 ± 0.114 | 0.286 ± 0.040 | 0.770 ± 0.020 | 0.327 ± 0.020 | 0.834 ± 0.025 | 0.718 ± 0.033 | 0.235 ± 0.079 | 0.994 ± 0.002 |
| Cross-attention + unweighted CE | APTOS | 350 | 3 | 0.884 ± 0.004 | 0.648 ± 0.037 | 0.933 ± 0.008 | 0.087 ± 0.025 | 0.978 ± 0.002 | 0.959 ± 0.006 | 0.946 ± 0.033 | 0.916 ± 0.020 |
| Cross-attention + unweighted CE | DDR | 3725 | 3 | 0.223 ± 0.088 | 0.227 ± 0.033 | 0.747 ± 0.009 | 0.443 ± 0.022 | 0.735 ± 0.012 | 0.769 ± 0.006 | 0.110 ± 0.037 | 0.998 ± 0.001 |
| Cross-attention + unweighted CE | IDRiD | 103 | 3 | 0.500 ± 0.012 | 0.298 ± 0.011 | 0.806 ± 0.012 | 0.435 ± 0.057 | 0.875 ± 0.007 | 0.930 ± 0.004 | 0.870 ± 0.009 | 0.684 ± 0.039 |
| Cross-attention + unweighted CE | Messidor-2 | 1740 | 3 | 0.396 ± 0.044 | 0.298 ± 0.014 | 0.764 ± 0.014 | 0.338 ± 0.014 | 0.813 ± 0.022 | 0.696 ± 0.039 | 0.293 ± 0.034 | 0.988 ± 0.008 |
| Late fusion + CORAL | APTOS | 350 | 3 | 0.878 ± 0.013 | 0.561 ± 0.023 | 0.917 ± 0.007 | 0.159 ± 0.020 | 0.979 ± 0.001 | 0.960 ± 0.004 | 0.975 ± 0.004 | 0.893 ± 0.017 |
| Late fusion + CORAL | DDR | 3725 | 3 | 0.314 ± 0.067 | 0.239 ± 0.020 | 0.703 ± 0.017 | 0.406 ± 0.035 | 0.741 ± 0.030 | 0.768 ± 0.018 | 0.171 ± 0.056 | 0.997 ± 0.002 |
| Late fusion + CORAL | IDRiD | 103 | 3 | 0.526 ± 0.119 | 0.365 ± 0.077 | 0.786 ± 0.005 | 0.103 ± 0.035 | 0.870 ± 0.012 | 0.922 ± 0.013 | 0.891 ± 0.047 | 0.556 ± 0.284 |
| Late fusion + CORAL | Messidor-2 | 1740 | 3 | 0.439 ± 0.064 | 0.336 ± 0.025 | 0.758 ± 0.014 | 0.291 ± 0.045 | 0.820 ± 0.021 | 0.707 ± 0.026 | 0.300 ± 0.083 | 0.984 ± 0.016 |

## Model cost (single-image inference)

One representative checkpoint per condition was measured sequentially on the same Apple ARM CPU, macOS 26.7.3, and PyTorch 2.15.0. Input was one 224 × 224 RGB tensor; each run used 50 warmups and 5 × 100 timed forwards. Latency excludes image decode and preprocessing. These measurements describe this machine and software configuration; they are not cross-device benchmarks.

| Model | Parameters | Trainable parameters | Latency p50 (ms) | Latency p95 (ms) |
|---|---:|---:|---:|---:|
| EfficientNet-B0 | 4,013,953 | 4,013,953 | 88.44 | 89.80 |
| DeiT-S | 21,667,589 | 21,667,589 | 12.71 | 12.87 |
| CoAtNet-0 | 26,670,407 | 26,670,407 | 23.11 | 24.14 |
| Cross-attention + CORAL | 26,626,816 | 26,626,816 | 101.84 | 105.11 |
| Late fusion + CORAL | 26,231,552 | 26,231,552 | 101.14 | 102.15 |
| Cross-attention + unweighted CE | 26,627,841 | 26,627,841 | 101.45 | 102.77 |
| DINOv2 linear probe | 22,058,501 | 1,925 | 16.57 | 16.81 |

The profiler's operator FLOP values are omitted from this table because its coverage is partial (supported 2D convolutions and matrix multiplications only). Individual fingerprints, full timing summaries, and hardware fields are in each checkpoint's `benchmark/model_cost.json` artifact.
