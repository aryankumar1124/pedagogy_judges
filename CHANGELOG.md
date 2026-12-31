# CHANGELOG — Pedagogy Judge Pipeline Remediation

This documents every change made in response to the prof's Work 2 Remediation
Guide, mapped to the specific issue it addresses.

## Issue 1 — Rubric was confounded by student behavior
**Changed:** `rubrics/pedagogy_rubric.py` — every factor definition rewritten so
the unit of judgment is the TUTOR's behavior. Reflection changed from "students
explain reasoning" to "the tutor elicits reflection." Engagement changed from
scoring the student's ICAP activity level to scoring whether the tutor
*structured opportunities* for that activity level.
**Why:** Original wording measured student outcomes, not tutor behavior — the
prof's own variance analysis found student-model identity explained ~84% of
score variance vs ~1% for tutor provider.

## Issue 2 — Judges had no problem statement or reference answer
**Changed:** `utils/transcript_converter.py` — `get_episode_context()` now pulls
the assignment `prompt` and a formatted reference block from the episode's
`checker`/`checker_results` fields. `prompts/judge_prompt.py`'s
`build_user_prompt()` now takes the full episode context (problem + reference +
transcript) instead of raw transcript text alone.
**Why:** Judges previously had no way to verify technical correctness. Verified
working: a judge caught a real numeric discrepancy in a tutor's final answer by
comparing against the reference.

## Issue 3 — Whole conversations scored as one blob
**Changed:** `utils/transcript_converter.py` — added `get_episode_context()` /
`iter_episode_contexts()`, filtering strictly by each message's `episode_id` so
no cross-episode leakage. `batch_run_v3.py` / `run_on_peer_data.py` now produce
one record per episode (student model, tutor provider, repetition, question ID,
tutor turn count), and mark `"N/A - no tutor behavior observed"` when
`tutor_turn_count == 0` instead of forcing a score.
**Why:** Each parent conversation covers 3 different assignment questions;
scoring them as one number hid per-question differences in tutor behavior.
Verified: message counts sum correctly to the raw total, no leakage between
episodes for a spot-checked conversation.

## Issue 4 — Judges sometimes evaluated the student instead of the tutor
**Changed:** `prompts/judge_prompt.py` adds an explicit rule that
PCK/Feedback/Modeling/Coaching must cite only Teacher-turn evidence.
`judges/validation.py` (`validate_judge_output`) programmatically checks this:
evidence for those factors is compared against the episode's Teacher-only text
via a word-overlap heuristic (tolerant of paraphrasing, resistant to markdown
formatting artifacts); if no Teacher-turn evidence is found, the factor fails
validation and the judge is asked to retry.
**Why:** An audit found 52/135 Cohere PCK justifications citing student
competence instead of tutor teaching. Verified with both real data and
synthetic positive/negative test cases.

## Issue 5 — "Judge succeeded" check was too weak
**Changed:** `judges/validation.py` defines a full schema check: exactly 6
factors, each with score (1-5), confidence, non-empty evidence, non-empty
reasoning, and list-typed strengths/weaknesses/suggestions. All 3 judge
modules (`judges/mistral_judge.py`, `groq_judge.py`, `cohere_judge.py`) retry
up to 3 attempts with a repair-prompt addendum listing the specific validation
failures, before returning an explicit `{"status": "partial"|"failed", ...}`.
**Why:** The old check (`"error" not in result`) let malformed output through
silently — including a real case of a Groq response coming back as a list
instead of a dict. Verified: validator catches the list-not-dict bug, missing
factors, and non-Teacher evidence in synthetic tests; passes real good output
without false positives.

## Issue 6 — Unvalidated 0-100 composite and qualitative bands
**Changed:** `rubrics/pedagogy_rubric.py` — removed `INTERPRETATION_BANDS` and
`interpret_score()` entirely. `main.py`'s `aggregate()` renames the blended
score from `pedagogy_score` to `exploratory_composite`, with output text
explicitly stating factor-level scores are the primary result and the
composite is "equal-weight, unvalidated."
**Why:** The bands ("Good/Very Good/Excellent") were never checked against
human judgment; presenting one blended number as authoritative overstated what
the pipeline could support.

## Issue 7 — Modeling calibration
**Changed:** Built a 14-episode calibration set (`human_rating_packet/calibration/`)
spanning Modeling scores 2-4 (via a Groq pre-scan used only for sample
selection), with two independent human raters (see Issue 9 packet details).
Computed judge-vs-human agreement: see `agreement_analysis_report.txt`.
**Result:** Groq tracks human Modeling judgment well (validation set:
Spearman=0.627, 93.3% within 1 point); Cohere does not (Spearman≈-0.04, 50%
within 1 point). Per the guide's own fallback ("if one judge remains poorly
aligned... remove it from the ensemble for that construct"), this is flagged
as a known limitation rather than silently averaged away.
**Not yet done:** No prompt revision has been applied based on this finding -
decision on whether to drop Cohere from Modeling specifically is left open,
given the time constraint on this round.

## Issue 8 — Repeatability/independence not demonstrated
**Changed:** All 3 judges (`judges/mistral_judge.py`, `groq_judge.py`,
`cohere_judge.py`) now call their API with `temperature=0`.
`utils/experiment_manifest.py` freezes exact model IDs, temperature, and a
prompt-fingerprint hash. `run_repeatability_test.py` runs each judge 3x on a
validation subset and reports within-judge score stdev per factor.
**Result:** Mistral was perfectly repeatable (0.0 stdev) across the sample.
Groq and Cohere occasionally (~24% of calls in the sample) produced a
different-enough response to fail schema validation even after retries -
documented as genuine provider-side inconsistency, not a code bug. Per the
guide's own wording, these are now described as "provider-diverse judges with
no direct tutor-provider overlap," not "independent judges."

## Issue 9 — Human validation
**Changed:** Built a 36-episode stratified validation set
(`human_rating_packet/validation/`), stratified by tutor provider, student
model, question type, and outcome. Two independent human raters scored it
blind (tutor/student identity stripped from the packet).
**Result:** See `agreement_analysis_report.txt` for full factor-level MAE and
Spearman correlation, human-human first per the guide's ordering. Headline:
PCK is solid (human-human 86% exact match; AI judges track reasonably well).
Feedback and Coaching show poor HUMAN-human agreement (rubric wording likely
still ambiguous for these two, independent of the AI judges). Engagement shows
strong human-human agreement but weak/negative AI-vs-human correlation across
all 3 judges - the clearest remaining blind spot.

## Final production run
`batch_run_v3.py` runs the complete fixed pipeline on the peer's corrected v3
dataset (135 parent runs / 405 episodes) - this supersedes the v1
(conversation-level) and v2 (episode-level dry-run on pre-fix trajectories)
results entirely. Output: `swayam_pedagogy_v3/pedagogy_scored_episodes/`.

## Milestone 1 (Dec 2026) — validator v2, missing-score handling
- `judges/validation.py`: evidence checked against complete tutor messages (v1 dropped later paragraphs);
  word-overlap matching replaced by 4-gram quote matching (student false-match rate 45.1% → 3.1%).
- `utils/aggregation.py` (new), `main.py`: unusable judges are missing (null), never 0; composite null unless
  all factors have a usable score; per-factor and per-episode judge counts reported.
- `batch_run_v3.py`: episode_status (`scored` / `missing_eval` / `no_tutor_response`); writes only to
  `swayam_pedagogy_v3_fix1/`.
- Judges: optional `attempt_log` retains every attempt.
- `m1_fix/`: revalidation, rerun, summary scripts and Milestone 1 outputs. See `m1_fix/README.md`.

## Milestone 1 final review (20 Dec 2026)
- `utils/aggregation.py` (v3): composite from unrounded factor means (v2 moved 56 of 384 composites by 0.1).
- `judges/api_retry.py` (new) + judges: retry temporary API errors with backoff; label context-length errors `input_too_long`.
- `main.py`, `batch_run_v3.py`: every judge attempt is logged with a `selected` flag on all run paths.
- `m1_fix/rebuild_corrected_baseline.py`: lists quotes in selected outputs not found in tutor text (`unmatched_evidence.csv`).
- `tests/` (new): validator edge cases and run-logging checks; `m1_fix/independent_check.py` recomputes the baseline independently.

## M1 acceptance corrections (23 Dec 2026)
**Changed:** `m1_fix/M1_review_Part2_section.md` (version 3) — tutor comparisons can also be affected by judges'
different sensitivity to the supplied verdict, not only by different checker-error rates; full attempt logging is
described as applying to the documented project batch and rerun paths; Dr Saha's acceptance decisions recorded.
`m1_fix/README.md` aligned. New hand-filled `m1_fix/trace_review_record.md` for the personal trace review
(`build_traces.py` now points to it instead of unticked boxes). Snapshot manifest regenerated; no data changed.

## M2 study design (23 Dec 2026)
**Changed:** `m2/study_protocol_v1.md` (matched settings incl. response limits, judge inputs without checker
verdict, too-long-input rule, analysis plan), `m2/related_work.csv` (14 papers, columns as requested, figures checked
against full texts), `m2/related_work_summary.md` (narrowed novelty), `m2/rater_hours_estimate.py` (two raters +
adjudicator, three scenarios), new `m2/rater_schedule.md` (schedule and milestone timeline), `m2/M2_review.md`.

## M3 preparation (24 Dec 2026, draft while M2 is under review)
**Added:** `rubrics/pedagogy_rubric_v1.py` (rubric v1 source, plan Appendix A); `m3/` with the rubric document
(.md/.json/.docx), blinded sample rating packets with a separate protected mapping, the draft export/judge contract
(`judge_contract_v4.py`: export validation, blinded judge input, v4 prompt, v4 validator, v4 aggregation), an offline
end-to-end dry run, `schema_example.json`, `prompt_versions.json`; `tests/test_contract_v4.py`.
**Unchanged:** all production judge code and the M1 baseline (independent check and snapshot manifest still pass).

## M3 completion, Aryan's side (25 Dec 2026)
**Added:** `m3/run_judges_v4.py` (runnable judge pipeline: blinded input, rubric-v1 prompt, original + 3 repairs,
API retries, too-long status, full attempt logs with selected flag, append-only atomic writes) and
`tests/test_run_judges_v4.py`; nine verified excerpts from development transcripts D1-D3 in the rubric (quotes checked
verbatim at build time); `m3/build_worked_example.py` and `m3/worked_example/` (reference rating of D3 for rater
training, validated against the v4 contract). Production judges and the M1 baseline unchanged.

## M3 review corrections (30 Dec 2026)
**Changed:** rubric v1.1 per Dr Saha's M3 review (Coaching scored whenever support was warranted, including first-hint
success; visible omission scored low; Insufficient evidence reserved for missing/interrupted/uninterpretable evidence;
adaptation not applicable when no failed attempt follows), with `m3/rubric_change_log.md`. Validator v4.1 rejects Not
applicable for PCK, Feedback, Coaching and Engagement after a tutor response; judge prompt, packets, worked example,
dry run and prompt hashes regenerated; 11 new regression checks in `tests/test_contract_v4.py`.

## M4 preparation, Aryan's side (30 Dec 2026, no live calls)
**Added:** `m4/frozen_judge_config.json` (draft; built by `m4/build_judge_config.py`): pinned judges `mistral-small-2603`
(reasoning off; replaces the moving alias `mistral-medium-latest`), `qwen/qwen3.8-27b` (instruct mode), `command-a-03-2025`;
temperature 0, JSON, 4,096 output tokens, $15 pilot judge cap. Runner upgraded: refuses a prompt that does not match the
config fingerprint, dataset-role check (pilot never mixed with main/held-out), persistent spend ledger and cap,
per-attempt log appended before moving on (resolved model, token usage, cost), per-judge checkpoints and first-valid
resume after a crash. `m4/evidence_support_audit.py` (quote validity separate from support for the score),
`m4/build_pilot_packets.py`, `m4/calibration.py` (immutable pre-discussion ratings; judge-human comparison),
`m4/demo_report.py`, `m4/mock_demo_run.py` (end-to-end rehearsal, labelled MOCK), `m4/pilot_report_aryan_section.md`,
`m4/README.md`, `development/ratings/calibration_ratings.csv` (header), rating forms gain `minutes_spent`;
`m4/independent_check_judged.py` (independent recomputation of judged records), `m4/calibration.py time` (annotation time); tests `tests/test_run_judges_v4.py` (31) and `tests/test_m4_tools.py` (35). Shared mock conversion moved to
`m3/legacy_mock_export.py`. Production M1 judges unchanged.

## Partner-export compatibility check (30 Dec 2026)
**Added:** `m4/check_partner_exports.py`: one-command, no-API check that Swayam's pilot exports run through Aryan's side
unchanged (contract, role, IDs, seed hashes, blinding, runner with fake judges, independent recheck, packets, demo
report). Verified on the mock exports (11/11) and on deliberately broken copies (each planted problem detected).
Ran on Swayam's 18 R3 synthetic pilot exports (his commit 64669694; copies in `development/raw/swayam_synthetic/`):
13/13 checks passed twice, 54/54 judge evaluations selected, exports use the approved C0/C1 prompt hashes; report in
`m4/partner_compatibility_check.md`.
