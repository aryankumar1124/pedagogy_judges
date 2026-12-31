# pilot_report.md: Aryan's sections (judges, pedagogy calibration, rubric changes)

Status: prepared 30 Dec 2026 before the live pilot. Every field marked PENDING is filled from live records and human
ratings only; nothing here is estimated where a measurement is required.

## 1. Judge pipeline used for the pilot
| Item | Value |
|---|---|
| Runner | `m3/run_judges_v4.py` (version `run_judges_v4-2026-12-30`) |
| Configuration | `m4/frozen_judge_config.json` (DRAFT until freeze); the runner refuses to start if the judge prompt does not match the fingerprint recorded there |
| Judges | Mistral `mistral-small-2603` (reasoning off), Groq `qwen/qwen3.8-27b` (instruct mode), Cohere `command-a-03-2025`; temperature 0, JSON output, max 4,096 output tokens |
| Rubric / contract / validator | `pedagogy_rubric_v1.1-2026-12-30` / `contract-v4.1-2026-12-30` / `v4.1` |
| Selection rule | first valid attempt: original, then up to three repairs (score-blind) |
| Spending cap (judges, pilot) | $15 across all judges and restarts (persistent ledger); expected judge cost for 18 episodes about $1.65, conservative about $4.94 (resource_estimate.csv) |
| Measured judge cost | PENDING |
| SDK versions and one-call smoke test per judge | PENDING (needs Dr Saha's authorization; command in `m4/README.md`) |

## 2. Parsing, evidence matching, applicability, missingness, aggregation (plan M4 step 2)
| Check | Result |
|---|---|
| Valid on first attempt / after repair / missing, per judge | PENDING (from `attempts.jsonl` and the judged records) |
| Missing judge evaluations and reasons | PENDING |
| Applicability use (Not applicable / Insufficient evidence counts by factor and judge) | PENDING |
| Evidence supports the score (human review of `evidence_support_review.csv`; quote validity reported separately) | PENDING |
| Selection, validation, aggregation and missingness recomputed independently (`m4/independent_check_judged.py`) | PENDING |

## 3. Pedagogy calibration (plan M4 step 3)
| Item | Value |
|---|---|
| Raters (qualified) and dates | PENDING (to be confirmed with Dr Saha) |
| Pre-discussion ratings recorded before any discussion | PENDING (`development/ratings/calibration_ratings.csv`, immutable pre-discussion rows) |
| Human-human agreement by factor, judges vs humans | PENDING (`m4/calibration.py compare`) |
| Annotation time per item (`m4/calibration.py time`, from the forms) | PENDING |
| Disagreements discussed and outcome | PENDING |

## 4. Representative traces
PENDING: one clear case, one disagreement case and one missing-judge case from the pilot, with turn IDs.

## 5. Proposed changes from pilot evidence (plan M4 step 4)
PENDING. Each change goes into `rubrics/pedagogy_rubric_v1.py` CHANGE_LOG (rendered to `m3/rubric_change_log.md`) with its
reason and affected outputs; the pilot is re-judged after any consequential change. If raters still disagree on a factor
after discussion, that claim is simplified or removed before production.

## 6. Rehearsal already completed (no API calls)
- Swayam's 18 R3 synthetic pilot exports (his commit 64669694) run through this side unchanged: 13/13 checks, 54/54
  evaluations selected, approved C0/C1 prompt hashes (`m4/partner_compatibility_check.md`).
- `python3 m4/mock_demo_run.py`: the real runner on five legacy episodes relabelled as pilot copies, with replayed judge
  outputs: 18 simulated calls, 2 missing evaluations (both expected), 3 episodes reproduce the accepted M1 means exactly;
  evidence sheet and demonstration report produced (`m4/mock_demo/`, labelled MOCK, not pilot data).
- Independent check of the mock run: 8/8 (and it fails on tampered records, see tests).
- Tests: runner 31/31, contract 27/27, M4 tools 35/35, dry run all checks; M1 baseline unchanged.

## 7. Risks and decisions for Dr Saha
1. Groq lists `qwen/qwen3.8-27b` as a Preview model; Preview models can be withdrawn. If it disappears, a replacement
   needs approval and a re-run of the pilot judging.
2. Mistral moves from the M1 alias `mistral-medium-latest` to the pinned `mistral-small-2603` (approved M2 resource plan).
   Aliases change silently, so the runner now records the model each provider reports for every call.
3. `reasoning_effort="none"` requires recent SDKs; a one-call smoke test per judge (expected about $0.04, capped at
   $0.15) confirms the settings are accepted before the pilot. Needs authorization because it is a live call.
4. Spending cap for pilot judging: $15 (requested).
