# Six-Page Conference Paper Compression Plan

Working plan for a possible IEEE ICIP 2027 submission. This is an editorial map, not a final venue commitment or a rewrite of the manuscript. The official call currently allows up to five technical pages and an optional sixth page for references; confirm the template and rules again before editing.

## Current draft versus target

- The manuscript draft is about 6,260 words and has 38 numbered references.
- ICIP's regular-paper limit is five technical pages plus an optional references-only sixth page.
- This requires a substantial reduction. Do not try to shrink fonts or violate the template; reduce repeated literature and prose, and keep the protocol limitations visible.

## Suggested page map

| Page | Content | Keep in the main paper |
|---|---|---|
| 1 | Title/authors, abstract, introduction | One clear research question; contribution limited to leakage-audited, matched multi-seed model/fusion/loss comparisons across fixed targets. State directly that prior work already covers hybrid fusion, ordinal losses, and cross-dataset DR testing. |
| 2 | Focused prior work and study design | Only the closest APTOS-source, external-test, and hybrid/ordinal precedents. Define the six primary conditions and three seeds; separate one-seed DINOv2 from primary analysis. |
| 3 | Data and methods | Compact dataset/count/role table; label mapping; duplicate/conflict controls; image-level split limitation; fixed training/checkpoint rule; frozen external evaluation; metrics and bootstrap/paired comparison interpretation. |
| 4 | Main results | Preserve the six-condition × four-dataset QWK table (mean ± SD). Explain CoAtNet's lead on three datasets and late fusion's lead on DDR. State that cross-attention/CORAL does not lead and avoid a general hybrid superiority claim. If space allows, include a compact parameter/CPU-latency comparison. |
| 5 | Controlled contrasts, interpretation, limitations, conclusion | Give the fusion and loss deltas briefly, with the seed variability caveat. Interpret the measured latency alongside QWK, clearly labeling the single-device CPU benchmark. Retain the key limits: no patient IDs, IDRiD n=103, Messidor-2 package provenance, resumed EfficientNet runs, one-seed DINOv2, fixed recipe, no prospective evaluation. Close with a narrow conclusion. |
| 6 (optional) | References | Apply exact IEEE style and include only sources cited in the submitted version. |

## What to move out of the main text

- Long paper-by-paper literature summaries and protocol details that do not alter the novelty boundary; retain a few closest works and one concise contrast paragraph.
- Full secondary-metric listings, all per-seed values/bootstrap intervals, complete paired-bootstrap outputs, detailed runtime tables, and DINOv2 interpretation. Use a permitted supplement if the final venue accepts it; otherwise keep only the most decision-relevant values in the five pages.
- Repeated restatements of the same ranking and caveat across abstract, results, discussion, conclusion, and limitations. State each key point once in the most suitable section.
- Full dataset file lineage and long acquisition descriptions. Keep counts, label sources, partition roles, and all material provenance limitations in the paper; preserve the detailed record in the project supplement.

## Non-negotiable reporting points

1. Say this is an image-level evaluation; patient-level independence is unknown.
2. Keep target datasets frozen: no target fine-tuning, threshold selection, calibration, or normalization-statistic estimation.
3. Explain how conflicting APTOS labels and duplicate images were handled.
4. State that identical training settings are a matched-recipe comparison, not independent per-model optimization.
5. Report QWK as primary and avoid significance language for descriptive paired contrasts.
6. If reporting compute, distinguish the single Apple ARM CPU latency measurement from hardware-independent efficiency and omit incomplete profiler FLOPs.
7. Identify DINOv2 as one-seed supplementary evidence with possible retinal pretraining overlap.
8. Keep the third-party Messidor-2 package and terms caveat explicit until resolved.
9. Avoid “first,” “state of the art,” clinical-readiness, or universal-superiority claims.

## Editing order after venue selection

1. Freeze the target venue and read its current template, anonymity, supplementary-material, AI-disclosure, ethics, and reference rules.
2. Rewrite the abstract and introduction around the actual evidence boundary.
3. Condense Methods while retaining dataset counts, leakage controls, training recipe, and evaluation protocol.
4. A LaTeX table fragment is generated from the frozen aggregate at `docs/figures/ICIP_primary_QWK_table.tex`; its script is `scripts/export_primary_qwk_table.py`. The plot is `docs/figures/ICIP_primary_QWK_by_dataset.pdf` (PNG preview alongside it). The plot repeats the table, so use either the numeric table or plot in the five-page paper unless layout testing shows room and a clear reason to include both.
5. Shorten Related Work and remove repeated results prose; retain every limitation that changes interpretation.
6. Rebuild references from the citations left in the final paper, then have the author team check every reference and number against its source.
7. Run author, data-access, ethics, funding/conflict, and AI-use disclosure checks against the selected venue's official instructions.
