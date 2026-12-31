# M4 — Aryan's side (prepared before the live pilot)

No live API call or pilot episode has been run: Dr Saha's conditions (qualified M3 review, his M3 acceptance, scheduled
pilot raters) come first. Everything below is tested with simulated providers.

| Plan / Swayam item | Where | State |
|---|---|---|
| M3 rubric corrections (Dr Saha) | rubric v1.1, validator v4.1 (`m3/README.md`) | Done |
| Judges consume Swayam's exports without manual editing | `m3/judge_contract_v4.py` (export contract), runner validates every export and its `dataset_role` | Ready; **needs one real export from Swayam to confirm** |
| Exact models, token budgets, sampling, provider settings; Mistral Small vs Medium | `m4/frozen_judge_config.json` (built by `m4/build_judge_config.py`) | Draft: pinned `mistral-small-2603`, see pilot report §7 |
| Evidence checked against complete cited turns; quote validity separate from support | validator (cited-turn matching) + `m4/evidence_support_audit.py` | Ready |
| Full prompts, raw responses, repairs, selection, missingness | `attempts.jsonl` per run + judged records | Ready |
| Spending limits, retries, interruption recovery | runner ledger, cap, checkpoints, first-valid resume | Ready (31 tests) |
| Blinded pilot packets (correctness + pedagogy), forms with annotation time | `m4/build_pilot_packets.py` | Ready; runs on the 18 pilot exports |
| Calibration ratings, pre-discussion preserved, judge-human comparison | `m4/calibration.py`, `development/ratings/calibration_ratings.csv` | Ready (header only) |
| Independent inspection of parsing, selection, applicability, missingness, aggregation (plan M4 step 2) | `m4/independent_check_judged.py` (recomputes from `attempts.jsonl` with separate code; catches tampering) | Ready |
| Annotation time (plan M4 step 6) | `m4/calibration.py time` | Ready |
| Pilot kept separate from main and held-out data | `--expect-role development_pilot` in runner and packet builder; `development/` folder | Ready |
| Six-episode demonstration | commands below + `m4/demo_report.py` | Ready; rehearsed in `m4/mock_demo/` |
| Handover files | `m4/pilot_report_aryan_section.md`, `development/ratings/calibration_ratings.csv`, `m3/rubric_change_log.md`, `m4/frozen_judge_config.json` | Live-dependent fields PENDING |

## Smoke test (ONLY after Dr Saha authorizes live calls)
One real call per judge on one synthetic episode; capped at $0.15 (expected about $0.04). Confirms JSON output,
reasoning off and the pinned models are accepted, and records resolved model, tokens and cost.
```
mkdir -p development/raw/smoke_input && cp development/raw/swayam_synthetic/SYNTHETIC-A4-D01-openai-C0.json development/raw/smoke_input/
python3 -m pip show mistralai groq cohere | grep -E "^(Name|Version)" > development/reports/sdk_versions.txt
python3 m3/run_judges_v4.py --exports development/raw/smoke_input --out development/ratings/smoke_test --expect-role development_pilot --cap-usd 0.15
python3 m4/independent_check_judged.py --judged development/ratings/smoke_test --exports development/raw/smoke_input --expected 1
```
If a judge is rejected (for example an SDK too old for `reasoning_effort`), update that SDK, rerun into a new output
folder, and record the versions; do not change the frozen settings without recording it.

## Confirming Swayam's exports (joint handover)
One command, no API calls: contract, dataset role, unique IDs, identical starting text per seed, blinded judge input,
runner end to end with fake judges, independent recheck, blinded packets, and the demo report for the demo problem.
```
python3 m4/check_partner_exports.py --exports <folder with Swayam's 18 pilot exports> --expected 18 --demo-problem A4-D01
```

## Six-episode demonstration (after Swayam completes the first development problem)
Proposed first development problem: `A4-D01` (first in `m2/development_reservations.csv`); confirm with Swayam.
Exports must carry `dataset_role: development_pilot`.
```
python3 m3/run_judges_v4.py --exports development/raw/exports_demo --out development/ratings/judged_demo --expect-role development_pilot
python3 m4/independent_check_judged.py --judged development/ratings/judged_demo --exports development/raw/exports_demo --expected 6
python3 m4/evidence_support_audit.py build --judged development/ratings/judged_demo --exports development/raw/exports_demo --out development/derived/evidence_support_demo.csv
python3 m4/build_pilot_packets.py --exports development/raw/exports_demo --expected-count 6 --out development/ratings/demo_packets_v1 --protected development/ratings/_PROTECTED_demo_mapping
python3 m4/demo_report.py --judged development/ratings/judged_demo --exports development/raw/exports_demo --out development/reports/demo_report.md
```
Full pilot: same commands on all 18 exports (`--expected-count 18`, folders `exports_pilot`, `judged_pilot`,
`pilot_packets_v1`, `_PROTECTED_pilot_mapping`). After ratings:
```
python3 m4/calibration.py ingest --form <rater form.csv> --packet pedagogy --phase pre_discussion
python3 m4/calibration.py compare --mapping development/ratings/_PROTECTED_pilot_mapping/mapping.csv --judged development/ratings/judged_pilot --out development/reports/calibration_comparison.md
python3 m4/evidence_support_audit.py summarize --reviewed development/derived/evidence_support_pilot.csv --out development/reports/evidence_support_summary.md
python3 m4/calibration.py time --out development/reports/annotation_time.md
```

## Tests (no API calls)
```
python3 tests/test_run_judges_v4.py   # 31: runner, budget, crash recovery, prompt fingerprint, roles, usage, cost
python3 tests/test_m4_tools.py        # 35: calibration ingest/compare/time (kappa vs scikit-learn), evidence audit, pilot packets, independent check
python3 tests/test_contract_v4.py     # 27: contract and rubric v1.1 rules
python3 m3/dry_run.py && python3 m4/mock_demo_run.py
```

## Open items
- Swayam: one real export (ideally a pilot-format episode) to confirm the contract end to end; agree `dataset_role`
  value `development_pilot` and the first development problem.
- Dr Saha: authorization for a one-call smoke test per judge and for the pilot; spending cap; raters.
- Where the judges run (your machine or Westgate) decides where the API keys live; keys stay in `.env`, never in the repo.
