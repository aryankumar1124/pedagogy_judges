# Milestone 1 — Part 2 (judge pipeline) repairs: how to reproduce

Owner: Aryan Kumar. All commands run from the repository root with Python 3.10+.
Originals in `swayam_pedagogy_v3/` are **read-only inputs** and are never modified.

## Inputs (unchanged originals)
| Path | What it is |
|---|---|
| `swayam_pedagogy_v3/aryan_v3_handoff/raw/*.json` | Complete v3 conversations (questions, ordered messages, checker results) |
| `swayam_pedagogy_v3/pedagogy_scored_episodes/*.json` | Original judge records (validator v1) incl. stored raw judge output |
| `swayam_pedagogy_v3/pedagogy_scored_episodes_summary.json` | Original episode summary (v1, failed evaluations scored 0) |

## Steps
```bash
# 1. Validator proof (later-paragraph quote accepted, fabricated and student quotes rejected,
#    corpus-wide student false-match rate v1 vs v2). No API calls.
python3 m1_fix/demo_validator_fix.py > m1_fix/demo_validator_fix_output.txt

# 2. Revalidate every saved judge output with validator v2 and apply the fixed
#    selection rule; write corrected episode records. No API calls.
python3 m1_fix/revalidate_saved_outputs.py        # refuses to run after reruns unless --force

# 3. Rerun ONLY the judge calls still unusable (needs .env with MISTRAL/GROQ/COHERE keys).
python3 m1_fix/rerun_missing_judges.py --dry-run  # list them
python3 m1_fix/rerun_missing_judges.py

# 4. Before/after aggregates with denominators, then the five traces.
python3 m1_fix/build_baseline_summary.py
python3 m1_fix/build_traces.py
```
To reproduce the pre-rerun baseline exactly, run steps 1, 2 and 4 only.

## Outputs
| Path | Contents |
|---|---|
| `m1_fix/demo_validator_fix_output.txt` | Step-3 evidence for Dr Saha |
| `m1_fix/repair_audit.csv` | One row per episode × judge: original status, v1 problems, v2 result, outcome, selected attempt |
| `m1_fix/rerun_needed.csv` | Judge calls still unusable after revalidation, with reason |
| `m1_fix/rerun_log.csv` + `swayam_pedagogy_v3_fix1/rerun_attempts/` | Every rerun attempt (original + repairs), raw text and validation result |
| `swayam_pedagogy_v3_fix1/episodes/*.json` | Corrected episode records; `source_record` links to the original; original aggregate kept as `original_aggregated` |
| `m1_fix/baseline_summary.csv` | Before/after composites and factor means by overall / tutor / student model / question, with n per average and usable-judge counts |
| `m1_fix/episode_status.csv` | Per-episode status, usable judges, before and after composite |
| `m1_fix/trace_examples.md` | Five end-to-end traces with record IDs |

## Rules applied
- **Evidence matching (validator v2):** quotes are checked against the *complete* tutor messages of the
  episode (student text excluded). A quote matches when ≥80% of its 4-word sequences occur in the tutor
  text; `...` splits a quote into separately matched parts; very short quotes must appear verbatim.
- **Selection rule (score-blind):** use the original output if valid, otherwise the earliest valid repair.
  The v3 run stored only one attempt per judge (the accepted output, or the last attempt for `partial`
  judges), so for existing data the rule is applied to that stored attempt (`attempts_retained=final_only`).
  Reruns store every attempt.
- **Missing values:** a judge with no usable output is missing, never 0. Factor means use usable judges
  only; the composite is null unless all six factors have ≥1 usable score.
- **Episode status:** `scored` (≥1 usable judge), `missing_eval` (tutor responded, no usable judge),
  `no_tutor_response` (0 tutor turns). Only `scored` episodes enter averages.

## Code changes (see git diff against commit "before M1 fixes")
`judges/validation.py`, `utils/transcript_converter.py`, `utils/aggregation.py` (new), `main.py`,
`batch_run_v3.py` (now writes to `swayam_pedagogy_v3_fix1/`, never the originals),
`judges/{mistral,groq,cohere}_judge.py` (optional `attempt_log` keeps every attempt).
