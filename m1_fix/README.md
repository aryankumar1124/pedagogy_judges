# Milestone 1 — Part 2 (judge pipeline): versions, files and reproduction

Owner: Aryan Kumar. Run everything from the repository root with Python 3.10+.

> `M1_Part2_Report_Aryan.docx` and `M1_Part2_handover.md` describe the 6 Dec state (validator v2) and are
> **superseded** by `M1_review_Part2_section.md` and the files below (validator v3, 11 Dec).

## Versions
| Version | Folder | Validator | Status |
|---|---|---|---|
| Original v3 (input) | `swayam_pedagogy_v3/` | v1 | **Read-only, never modified** |
| fix1 | `swayam_pedagogy_v3_fix1/episodes/` | v2 | Previous corrected version (kept for traceability) |
| **fix2 (current)** | `swayam_pedagogy_v3_fix2/episodes/` | **v3** | **Corrected baseline for M1** |
| Saved rerun attempts (input) | `swayam_pedagogy_v3_fix1/rerun_attempts/` | — | 36 logs from the 5 Dec reruns, read-only |
| Annotated rerun logs | `swayam_pedagogy_v3_fix1/rerun_attempts_annotated/` | — | Copies with reconstructed prompts/settings, flagged |

Every corrected record has `version`, `validator_version`, `source_record` (link to the original) and
`original_aggregated` (the original score) so any aggregation can be recomputed.

## Reproduce the corrected baseline (no API calls)
```bash
python3 tests/test_validation.py                 # 25 validator edge cases (must all pass)
python3 tests/test_run_logging.py                # 10 checks of attempt logging, retries, missing values (simulated APIs)
python3 tests/test_rerun_script.py               # 6 checks of the rerun -> rebuild path (simulated APIs, temp folders)
python3 m1_fix/demo_validator_fix.py > m1_fix/demo_validator_fix_output.txt   # step 3 proof (A-F) + corpus rates
python3 m1_fix/rebuild_corrected_baseline.py     # step 4/5: originals + saved reruns -> fix2, repair_audit, rerun_needed
python3 m1_fix/compare_fix1_fix2.py              # what changed from validator v2 to v3
python3 m1_fix/build_baseline_summary.py         # before/after aggregates with denominators
python3 m1_fix/build_missingness_and_impact.py   # missingness, count reconciliation, checker-verdict impact
python3 m1_fix/annotate_rerun_attempt_logs.py    # annotated copies of the 5 Dec rerun logs
python3 m1_fix/build_traces.py                   # five traces + full transcripts in m1_fix/traces/
python3 m1_fix/independent_check.py              # 13 independent recomputation checks (must all pass)
python3 m1_fix/export_snapshot_manifest.py       # SHA-256 of every input, output and code file (run last)
```
Running the sequence twice produces identical files (checked).

## History (not needed to reproduce)
`revalidate_saved_outputs.py` (validator v2 revalidation, produced fix1) and `rerun_missing_judges.py` (made the
36 API reruns on 5 Dec; **needs API keys; do not run to reproduce**; it now only saves attempt logs, and
`rebuild_corrected_baseline.py` applies them). No further reruns were made for M1.

## Outputs
| File | Contents |
|---|---|
| `demo_validator_fix_output.txt` | Step 3: later-paragraph quote accepted; fabricated, student, and quote+fabricated-short-phrase rejected (v1/v2/v3) |
| `repair_audit.csv` | Per episode × judge: original status, candidates tried, selected attempt, outcome, rejection reasons |
| `rerun_needed.csv` | The 10 judge evaluations still missing, with every candidate's rejection reason |
| `unmatched_evidence.csv` | Quotes in selected outputs (tutor-evidence factors) not found in tutor text (576 of 18,640); selections unchanged |
| `v2_to_v3_changes.csv` | Selections that changed between validator v2 and v3 (1) |
| `baseline_summary.csv`, `episode_status.csv` | Before/after composites and factor means with n; per-episode status and usable judges |
| `missingness_by_group.csv` | Missing evaluations by tutor, question, student model and judge |
| `count_reconciliation.csv` | Termination reason × episode status (405) |
| `checker_verdict_affected.csv` | Episodes whose judge input contained the checker's verdict, with impact status |
| `trace_examples.md`, `traces/` | Five traces for joint verification, with full transcripts |
| `trace_review_record.md` | Hand-filled personal review of the five traces (names, dates); not regenerated and not in the snapshot manifest |
| `baseline_snapshot_manifest.csv` | SHA-256 for every input, output and code file |

## Rules
- **Quote matching (validator v3):** quotes are checked against complete tutor messages only. Each `...`-separated
  segment is checked independently: segments under 4 words must appear verbatim; longer segments need ≥80% of their
  4-word sequences in tutor text and no run of 2+ consecutive words absent from it. Known limit: a single substituted
  word can still pass (tightening further rejects about a third of genuine quotes).
- **Selection (score-blind):** stored v3 attempt, then rerun attempts 1–3 in order; the first that validates is used.
- **Missing values:** never 0. Factor means use usable judges; composite null unless all six factors have a score.
  Aggregation v3 computes the composite from unrounded factor means (v2 used means rounded to 2 decimals).
- **Episode status:** `scored` / `missing_eval` / `no_tutor_response`; only `scored` enters averages.

## Record-keeping (plan Appendix B)
The documented project batch and rerun paths (`batch_run_v3.py` via `main.run_all_judges`, and
`m1_fix/rerun_missing_judges.py`) save attempt logs; older historical scripts kept for inspection do not. API errors that are temporary are retried with backoff (`judges/api_retry.py`); inputs over the
model's context are labelled `input_too_long`. New attempt logs store provider, model, generation settings, validator version, timestamp, full system and user
prompts, raw output, validation result, API retries, original/repair type and the selected flag.
**Limitation:** the original v3 run kept only one attempt per judge (the accepted output, or the last attempt for
partial judges); earlier attempts cannot be recovered. The 5 Dec rerun logs predate prompt logging; their prompts were
reconstructed from unchanged code and are flagged `reconstructed_fields`.
