# M3 — Aryan's materials

Status: **complete on Aryan's side for M3 review**, except the parts that need Swayam's problem bank (marked below).
Everything is frozen only at M4, after the pilot. Production judge code (`judges/`, `prompts/judge_prompt.py`,
`rubrics/pedagogy_rubric.py`) is unchanged, so the M1 baseline still reproduces exactly.

| Plan deliverable | File(s) | State |
|---|---|---|
| `pedagogy_rubric_v1.docx` (step 4) | `pedagogy_rubric_v1.docx`, `.md`, `.json`; source `rubrics/pedagogy_rubric_v1.py` | Complete for review: definitions, rationale, applicability, anchors, constructed boundary examples and 9 verified excerpts from development transcripts (D1-D3). Task-grounded examples from Swayam's problems are added when the bank exists |
| Rater training (supports step 5, used at M4) | `worked_example/` (rating of D3 with reasons, filled form) | Complete; checked against the v4 contract |
| Two sample rating packets (step 5) | `sample_packets/pedagogy/`, `sample_packets/correctness/`; mapping in `sample_packets_PROTECTED_mapping_do_not_share/` | Format samples from 4 legacy v3 episodes already shown as M1 traces (reference and misconception are placeholders) |
| `prompt_versions.json` (step 6, joint) | `prompt_versions.json` | Aryan's prompts hashed (C0/C1 approved with M2); simulator and consolidation prompts from Swayam |
| `schema_example.json` (step 6, joint) | `schema_example.json`; contract code `judge_contract_v4.py` | Draft for Swayam to confirm against his runner |
| Runnable judge pipeline (M3 goal) | `run_judges_v4.py` (real provider calls, 3 repairs, retries, full attempt logs, append-only) | Complete; tested with simulated providers (`tests/test_run_judges_v4.py`, 31 checks: budget, crash recovery, prompt fingerprint, roles). No API call has been made |
| End-to-end dry run (step 6, joint) | `dry_run.py` → `dry_run_output/` | Passes on saved outputs; rerun on Swayam's mock export when available |

## M3 review corrections (30 Dec 2026)

Dr Saha's four rubric decisions are in rubric v1.1 (`rubric_change_log.md`): Coaching is scored whenever support was
warranted, including when the first hint succeeds; visible omission of a needed explanation or feedback is a low score;
Insufficient evidence only for missing, interrupted or uninterpretable evidence; adaptation is not applicable when no
failed attempt follows. Validator v4.1 enforces the omission rule (PCK, Feedback, Coaching and Engagement cannot be Not
applicable after a tutor response), the judge prompt carries all four rules, and `tests/test_contract_v4.py` covers them.

## Regenerate everything (from the repo root, no API calls)
```
python3 m3/build_rubric_doc.py                                   # rubric .md/.json/.docx (calls node); verifies every excerpt verbatim
python3 m3/build_rating_packets.py                               # sample packets + protected mapping
python3 m3/build_worked_example.py                               # worked rating of D3 (validated)
python3 m3/dry_run.py                                            # 36 checks, writes m3/dry_run_output/
python3 m3/build_contract_files.py                               # schema_example.json, prompt_versions.json
python3 tests/test_contract_v4.py                                # 27 unit checks of the contract
python3 tests/test_run_judges_v4.py                              # 31 checks of the runner (simulated providers)
```

## What the dry run shows
- Exports pass the contract and are consumed as saved, without manual editing.
- Judge input holds only question, reference, labelled misconception and turn-ID transcript: no checker decision,
  provider, model, condition or system prompt; model names in turn text are redacted.
- The v4 validator rejects all 11 deliberately broken outputs (score 0 for Not applicable, student quote for a
  tutor factor, quote on the wrong turn, fabricated words, bad flags, and so on).
- v4 is stricter than v3 in two intended ways: quotes must match the turn they cite (quotes blended from several
  tutor turns no longer count), and the v3 "Insufficient Evidence" bypass is gone (a factor is either evidenced or
  marked Insufficient evidence with no score). One accepted M1 output (Cohere, Modeling, trace 3) would need a repair
  under v4. Where all judges pass, v4 means equal the accepted M1 means.

## Notes
- Legacy episodes used here (D1-D3 and the sample packets) are the four M1 traces, already exposed; they must be
  excluded from any M7 bridge sample. Rater-facing files name them only as D1-D3 or PED/COR IDs, never by run ID
  (run IDs contain the tutor provider).
- The runner keeps the M1 judge models; a model change (for example Swayam's Mistral proposal) is applied only after
  approval and recorded in `prompt_versions.json` and `frozen_judge_config.json` at M4.
- Real protected mappings stay out of the public repository; the sample mapping is committed only because it
  describes format samples.

## Waiting on others
- Swayam: problem bank, reference solutions, seeded misconceptions (to replace placeholders and constructed
  examples), simulator and consolidation prompts, confirmation of the export fields, a mock export for the dry run.
- M2 is approved; exact model versions and sampling settings are recorded at the M4 freeze.
