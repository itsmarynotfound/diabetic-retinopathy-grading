# Conference Paper Completion Checklist

Updated: 27 December 2026

## Completed

- [x] Finish all 18 primary model/seed runs and the supplementary DINOv2 run; frozen evaluations exist for APTOS, Messidor-2, IDRiD, and DDR.
- [x] Verify the final aggregate completeness gate: 19/19 runs, 28 model/dataset groups, no missing entries.
- [x] Produce the six-condition primary QWK table and a results-based abstract, discussion, and conclusion in `MANUSCRIPT_DRAFT.md`.
- [x] Run paired QWK contrasts for the five prespecified comparisons across four datasets and three seeds (2,000 class-stratified bootstrap replicates per seed); no comparison cells are missing.
- [x] Disclose interrupted/resumed EfficientNet seeds, one-seed DINOv2 and its possible pretraining overlap, IDRiD's small test size, and the lack of prospective/patient-level evidence.
- [x] Remove stale interim-only status/results from `RUN_PROGRESS.md`.
- [x] Add a compact initial-to-final dataset selection summary to Methods, including exclusions, duplicate collapses, and the fixed APTOS re-split.

## In progress

- [x] Measure parameter count and synchronized batch-1 latency for all seven unique model conditions using one checkpoint each, 50 warmups, and 5 × 100 timed forwards. Results are in `SUPPLEMENTARY_RESULTS.md` and individual `benchmark/model_cost.json` files. Keep profiler FLOPs labeled partial because the tool counts only supported operators.
- [x] Add final secondary-metric table (macro-F1, macro-AUC, ECE, and referable-DR outcomes) to `SUPPLEMENTARY_RESULTS.md` from the final aggregate CSV.
- [x] Add all 76 per-seed QWK values and 2,000-replicate class-stratified image-bootstrap intervals to `SUPPLEMENTARY_QWK_BOOTSTRAP.md`.
- [x] Cross-check all 24 primary QWK mean/SD cells against the aggregate; verify supplementary table has 28 rows; verify 19 run identities and all 76 dataset counts; confirm aggregate and paired-comparison completeness flags.
- [x] Verify that all 38 numbered references are cited and all citations resolve to an in-list reference. Full bibliographic metadata and final venue style still need checking.
- [ ] Finish the human review of every Methods sentence, references, and final venue-specific table/figure requirements.

## Blocked on team information or provider records

- [ ] Recover or document APTOS/IDRiD access acceptance and the original DDR archive receipt/checksum where available.
- [ ] Resolve Messidor-2 image-package lineage and terms: official ADCIS terms were rechecked 26 Dec 2026, but the Kaggle v2 card/license remains unreadable/unarchived and the team's access receipt is missing. Recover the Kaggle v2 card/license or obtain/confirm the applicable ADCIS access agreement and acknowledgment. Keep images and restricted derived artifacts out of public supplements.
- [ ] Confirm ICIP with the author team; then obtain the valid 2027 template, page limit, citation style, and submission checklist.
- [x] Compare current 2027 conference options and record a provisional recommendation; final venue choice remains with the author team (`CONFERENCE_OPTIONS_2027.md`).
- [x] Map the current 6,260-word, 38-reference draft to a five-page technical-paper structure without removing material limitations (`ICIP_COMPRESSION_PLAN.md`).
- [x] Recheck manuscript citation coverage and all 24 primary QWK mean/SD cells against the final aggregate; found no missing/undefined citations or numerical mismatches.
- [x] Verify the EfficientNet-B0 interruption caveat against each run's `resume_events.json`; update the manuscript to disclose all three resumed seeds.
- [x] Reconcile Methods dataset totals and grade counts with the current leakage-controlled metadata; all listed counts match.
- [x] Recheck Results ranking statements and the eight matched fusion/loss delta mean±SD values against the aggregate and paired-comparison JSON; they match.
- [x] Verify all 28 supplementary-results rows (224 metric means, dataset counts, seed counts) and seven model-cost rows against their source artifacts; no mismatches found.
- [x] Replace the stale 24 December advisor status note with a current results-complete summary, including the all-three-EfficientNet-resumed caveat and publication blockers.
- [x] Refresh the advisor meeting brief with current results, accurate caveats, and the decisions still needed.
- [x] Replace the ICIP prose draft with an author writing outline and verified content map. Keep measured facts and references as a working verification queue; authors must compose the scientific prose.
- [x] Record the IEEE SPS LLM policy constraint in the manuscript working draft and ICIP outline. Existing LLM-assisted prose must not be copied into the submission as-is.
- [x] Check the ICIP official publishing page and confirm its linked “submission instructions” currently contain stale 2023 ICASSP material; correct 2027 template/instructions still need to be located.
- [x] Recheck official ADCIS Messidor-2 terms and distinguish them from the third-party Kaggle package; access/license evidence for the project's actual package remains unresolved.
- [x] Verify the primary sources for PRISM-DR, Emam et al., and EviProto-DR; record source mixtures, LODO versus pooled protocol, and the IDRiD target-count caveat in the author writing plan.
- [x] Reconcile model costs with QWK findings: cross-attention/CORAL has about the same parameter count as CoAtNet-0 but ~4.4× its measured CPU latency; label this as single-device evidence and omit partial FLOPs.
- [x] Create a claim–evidence map linking the main result statements and limits to final aggregate, paired contrasts, provenance, and run records (`CLAIM_EVIDENCE_MAP.md`).
- [x] Reconcile secondary-metric winners and fixed-threshold referable sensitivity/specificity with the complete aggregate; record metric discordance and target-shift operating-point limits in the claim map.
- [x] Generate and visually inspect a four-panel primary-QWK plot from the frozen aggregate; keep it optional because it duplicates the numeric table.
- [x] Generate the primary QWK LaTeX table fragment directly from the frozen aggregate with a completeness check; retain it as a working fragment pending the official ICIP template.
- [x] Aggregate per-grade confusion matrices across the three primary seeds, verify the recurring external grade-1/grade-2 error pattern, check all seed IDs and row counts against audited labels, and record it without making a causal claim (`CLASS_ERROR_ANALYSIS.md`).
- [ ] Add author names/affiliations, funding, conflicts, ethics/data-access wording, and contribution statements from the team.
- [ ] Recheck the chosen venue's AI-use instructions and accurately report tool use if requested. Do not use LLM-generated substantial manuscript prose as a substitute for author writing; follow the SPS policy linked in `ICIP_2027_DRAFT.md`.
- [ ] Finalize reference metadata and run a last citation-to-reference check.

## Submission gate

Do not label the paper submission-ready until the provider/access issue is resolved, the venue template is applied, author declarations are supplied, authors have written the paper prose, and the final consistency review is signed off. The results and author writing outline are ready for advisor review.
