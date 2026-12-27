# Per-seed QWK and Image-bootstrap Intervals

Each interval is a 2,000-replicate class-stratified image bootstrap, conditional on the observed grade counts. It does not quantify patient-level sampling or training-seed uncertainty. DINOv2 has one exploratory seed.

| Model | Dataset | Seed | n | QWK | 95% bootstrap interval |
|---|---|---:|---:|---:|---:|
| CoAtNet-0 | APTOS | 42 | 350 | 0.900 | [0.868, 0.926] |
| CoAtNet-0 | APTOS | 43 | 350 | 0.899 | [0.857, 0.935] |
| CoAtNet-0 | APTOS | 44 | 350 | 0.879 | [0.836, 0.915] |
| CoAtNet-0 | DDR | 42 | 3725 | 0.265 | [0.235, 0.294] |
| CoAtNet-0 | DDR | 43 | 3725 | 0.403 | [0.376, 0.429] |
| CoAtNet-0 | DDR | 44 | 3725 | 0.241 | [0.213, 0.267] |
| CoAtNet-0 | IDRiD | 42 | 103 | 0.676 | [0.592, 0.752] |
| CoAtNet-0 | IDRiD | 43 | 103 | 0.520 | [0.372, 0.648] |
| CoAtNet-0 | IDRiD | 44 | 103 | 0.602 | [0.487, 0.696] |
| CoAtNet-0 | Messidor-2 | 42 | 1740 | 0.459 | [0.420, 0.499] |
| CoAtNet-0 | Messidor-2 | 43 | 1740 | 0.555 | [0.517, 0.592] |
| CoAtNet-0 | Messidor-2 | 44 | 1740 | 0.464 | [0.423, 0.503] |
| DeiT-S | APTOS | 42 | 350 | 0.858 | [0.812, 0.901] |
| DeiT-S | APTOS | 43 | 350 | 0.816 | [0.765, 0.866] |
| DeiT-S | APTOS | 44 | 350 | 0.844 | [0.799, 0.883] |
| DeiT-S | DDR | 42 | 3725 | 0.350 | [0.321, 0.378] |
| DeiT-S | DDR | 43 | 3725 | 0.239 | [0.210, 0.270] |
| DeiT-S | DDR | 44 | 3725 | 0.150 | [0.123, 0.178] |
| DeiT-S | IDRiD | 42 | 103 | 0.563 | [0.439, 0.669] |
| DeiT-S | IDRiD | 43 | 103 | 0.265 | [0.125, 0.398] |
| DeiT-S | IDRiD | 44 | 103 | 0.447 | [0.282, 0.590] |
| DeiT-S | Messidor-2 | 42 | 1740 | 0.360 | [0.314, 0.406] |
| DeiT-S | Messidor-2 | 43 | 1740 | 0.345 | [0.295, 0.393] |
| DeiT-S | Messidor-2 | 44 | 1740 | 0.265 | [0.209, 0.315] |
| DINOv2 linear probe | APTOS | 42 | 350 | 0.809 | [0.762, 0.852] |
| DINOv2 linear probe | DDR | 42 | 3725 | 0.413 | [0.387, 0.438] |
| DINOv2 linear probe | IDRiD | 42 | 103 | 0.681 | [0.578, 0.766] |
| DINOv2 linear probe | Messidor-2 | 42 | 1740 | 0.360 | [0.313, 0.408] |
| EfficientNet-B0 | APTOS | 42 | 350 | 0.858 | [0.818, 0.895] |
| EfficientNet-B0 | APTOS | 43 | 350 | 0.825 | [0.778, 0.868] |
| EfficientNet-B0 | APTOS | 44 | 350 | 0.858 | [0.820, 0.894] |
| EfficientNet-B0 | DDR | 42 | 3725 | 0.280 | [0.251, 0.306] |
| EfficientNet-B0 | DDR | 43 | 3725 | 0.260 | [0.231, 0.290] |
| EfficientNet-B0 | DDR | 44 | 3725 | 0.334 | [0.305, 0.363] |
| EfficientNet-B0 | IDRiD | 42 | 103 | 0.487 | [0.334, 0.618] |
| EfficientNet-B0 | IDRiD | 43 | 103 | 0.528 | [0.392, 0.647] |
| EfficientNet-B0 | IDRiD | 44 | 103 | 0.460 | [0.301, 0.606] |
| EfficientNet-B0 | Messidor-2 | 42 | 1740 | 0.434 | [0.391, 0.475] |
| EfficientNet-B0 | Messidor-2 | 43 | 1740 | 0.378 | [0.332, 0.424] |
| EfficientNet-B0 | Messidor-2 | 44 | 1740 | 0.514 | [0.477, 0.550] |
| Cross-attention + CORAL | APTOS | 42 | 350 | 0.894 | [0.866, 0.920] |
| Cross-attention + CORAL | APTOS | 43 | 350 | 0.850 | [0.816, 0.881] |
| Cross-attention + CORAL | APTOS | 44 | 350 | 0.867 | [0.831, 0.899] |
| Cross-attention + CORAL | DDR | 42 | 3725 | 0.241 | [0.214, 0.268] |
| Cross-attention + CORAL | DDR | 43 | 3725 | 0.262 | [0.235, 0.288] |
| Cross-attention + CORAL | DDR | 44 | 3725 | 0.229 | [0.202, 0.256] |
| Cross-attention + CORAL | IDRiD | 42 | 103 | 0.535 | [0.407, 0.644] |
| Cross-attention + CORAL | IDRiD | 43 | 103 | 0.590 | [0.469, 0.699] |
| Cross-attention + CORAL | IDRiD | 44 | 103 | 0.435 | [0.292, 0.562] |
| Cross-attention + CORAL | Messidor-2 | 42 | 1740 | 0.265 | [0.220, 0.308] |
| Cross-attention + CORAL | Messidor-2 | 43 | 1740 | 0.491 | [0.453, 0.526] |
| Cross-attention + CORAL | Messidor-2 | 44 | 1740 | 0.394 | [0.349, 0.437] |
| Cross-attention + unweighted CE | APTOS | 42 | 350 | 0.879 | [0.838, 0.915] |
| Cross-attention + unweighted CE | APTOS | 43 | 350 | 0.886 | [0.852, 0.916] |
| Cross-attention + unweighted CE | APTOS | 44 | 350 | 0.887 | [0.850, 0.920] |
| Cross-attention + unweighted CE | DDR | 42 | 3725 | 0.315 | [0.285, 0.342] |
| Cross-attention + unweighted CE | DDR | 43 | 3725 | 0.217 | [0.189, 0.245] |
| Cross-attention + unweighted CE | DDR | 44 | 3725 | 0.138 | [0.113, 0.162] |
| Cross-attention + unweighted CE | IDRiD | 42 | 103 | 0.506 | [0.385, 0.617] |
| Cross-attention + unweighted CE | IDRiD | 43 | 103 | 0.508 | [0.380, 0.622] |
| Cross-attention + unweighted CE | IDRiD | 44 | 103 | 0.487 | [0.349, 0.606] |
| Cross-attention + unweighted CE | Messidor-2 | 42 | 1740 | 0.407 | [0.365, 0.450] |
| Cross-attention + unweighted CE | Messidor-2 | 43 | 1740 | 0.434 | [0.391, 0.475] |
| Cross-attention + unweighted CE | Messidor-2 | 44 | 1740 | 0.348 | [0.302, 0.390] |
| Late fusion + CORAL | APTOS | 42 | 350 | 0.890 | [0.866, 0.916] |
| Late fusion + CORAL | APTOS | 43 | 350 | 0.865 | [0.832, 0.898] |
| Late fusion + CORAL | APTOS | 44 | 350 | 0.878 | [0.847, 0.906] |
| Late fusion + CORAL | DDR | 42 | 3725 | 0.289 | [0.262, 0.316] |
| Late fusion + CORAL | DDR | 43 | 3725 | 0.390 | [0.365, 0.414] |
| Late fusion + CORAL | DDR | 44 | 3725 | 0.262 | [0.235, 0.288] |
| Late fusion + CORAL | IDRiD | 42 | 103 | 0.660 | [0.540, 0.757] |
| Late fusion + CORAL | IDRiD | 43 | 103 | 0.488 | [0.357, 0.603] |
| Late fusion + CORAL | IDRiD | 44 | 103 | 0.431 | [0.300, 0.549] |
| Late fusion + CORAL | Messidor-2 | 42 | 1740 | 0.391 | [0.347, 0.434] |
| Late fusion + CORAL | Messidor-2 | 43 | 1740 | 0.512 | [0.476, 0.546] |
| Late fusion + CORAL | Messidor-2 | 44 | 1740 | 0.415 | [0.371, 0.457] |
