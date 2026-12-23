# M1_review.md — Part 2 section (Aryan Kumar), for Swayam to merge

Version 3, 23 December 2026. Replaces the 20 December version and incorporates Dr Saha's acceptance of M1
(23 December 2026) and his three remaining corrections. Branch `m1-fixes`.

## Status of M1 steps 3–6 (Part 2 and joint)
| Step | Owner | Status | Evidence |
|---|---|---|---|
| 3. Evidence matching uses complete tutor messages; each ellipsis segment checked independently, including short segments | Aryan | **Complete** (validator v3) | `tests/test_validation.py` (25/25 pass); `m1_fix/demo_validator_fix_output.txt` (cases A–F, incl. valid quote + `... answer is 42`, rejected; v2 accepted it) |
| 4. Revalidate saved outputs with a fixed, score-blind rule; retain originals and attempts | Aryan | **Complete**, with stated limitation | `repair_audit.csv`, `v2_to_v3_changes.csv`, `m1_fix/independent_check.py` (13/13 pass) |
| 5. Missing stays missing; distinct no-tutor status; denominators; remaining calls listed | Aryan | **Complete** | `baseline_summary.csv`, `episode_status.csv`, `rerun_needed.csv`, `missingness_by_group.csv` |
| Record-keeping (plan Appendix B) | Aryan | **Complete** for the documented project batch and rerun paths | `tests/test_run_logging.py` (10/10 pass); `swayam_pedagogy_v3_fix1/rerun_attempts_annotated/` |
| 6. Five traces + reproduction commands without API calls | Aryan + Swayam | **Reproduction complete** (confirmed by the coordinator's offline replay). **Personal trace review: pending** until both reviewers record their names and dates in `trace_review_record.md` | `trace_examples.md`, `traces/`, `README.md`, `baseline_snapshot_manifest.csv` |

## Response to Dr Saha's 11 December remarks
1. **Ellipsis segments.** Each segment is checked on its own; segments under 4 words must appear verbatim; no segment may
   contain 2+ consecutive words absent from tutor text. A valid quote followed by `... answer is 42` is rejected (v2
   accepted it), with or without the ellipsis. Revalidation changed **1 of 1,152** selections: Groq on
   `rep_3_phi3_mini_gemini / a4_q1`, whose Modeling quote copied tutor working damaged by a JSON escape artifact
   (`\rightarrow` → `ightarrow`). The rule was not relaxed after seeing this case; the episode keeps 2 judges
   (composite 60.0 → 58.3).
2. **Four supporting files** are in `m1_fix/`: `baseline_snapshot_manifest.csv`, `missingness_by_group.csv`,
   `count_reconciliation.csv`, `checker_verdict_affected.csv`.
3. **Attempt logs.** Every new judge attempt stores provider, model, generation settings, validator version, timestamp,
   full system and user prompts, raw output, validation result, API retries, original/repair type and a `selected`
   flag. This applies to the documented project batch and rerun paths (`batch_run_v3.py` via `main.run_all_judges`,
   which saves the logs in each episode record, and `m1_fix/rerun_missing_judges.py`), verified by
   `tests/test_run_logging.py` and `tests/test_rerun_script.py`. Older historical scripts kept for inspection are not
   covered. **Limitation retained:** the original v3 run kept only one attempt per judge; earlier
   attempts cannot be recovered. The 36 rerun logs of 5 Dec predate prompt logging; their prompts were reconstructed
   from unchanged code and are flagged `reconstructed_fields`.
4. **Checker-verdict issue:** see below.

## Additional corrections found in the final review (20 Dec)
- **Composite rounding.** The composite was computed from factor means already rounded to 2 decimals, moving 56 of 384
  composites by 0.1. It now uses unrounded means (aggregation v3). Means at one decimal are unchanged.
- **API errors were never retried.** Rate limits, server errors, timeouts and Cohere `422` errors are now retried up to
  4 times with backoff; inputs longer than the model's context get their own status, `input_too_long`. Test-only;
  no new API calls were made for M1.
- **Unmatched quotes inside accepted outputs.** The validator requires at least one matching tutor quote per
  tutor-evidence factor. In the 1,142 selected outputs, 576 of 18,640 such quotes (3.1%) are not found in tutor text,
  in 247 outputs (21.6%). They are listed in `unmatched_evidence.csv` and flagged per output; selections are unchanged.
  Dr Saha decided to keep the selection rule and preserve these flags (decision 3 below).

## Final counts (validator v3, aggregation v3)
- **1,142 usable of 1,152** judge evaluations: 923 original, 192 recovered by revalidation, 27 by the 5 Dec reruns;
  10 missing: 2 Groq inputs over the context limit; 2 Groq outputs whose quotes were not found in tutor text on
  every attempt (one, changed by validator v3, was never rerun); 6 Cohere outputs that failed all 4 attempts (empty
  evidence lists in 5 of them, plus unmatched quotes and truncated JSON). Details: `rerun_needed.csv`.
- Coverage: 375 episodes with 3 judges, 8 with 2, 1 with 1; 21 no tutor response; 0 with no usable judge.
- Composite (n = 384): overall 68.87 → 71.96; Anthropic 70.08 → 76.25; Gemini 67.76 → 69.81; OpenAI 68.77 → 69.81.
  Variance explained by student model 48.4% → 56.7%; by tutor provider 0.2% → 5.0%. Earlier figures are withdrawn.
- Counts reconcile with Swayam's records: 347 attempt limit, 25 solved, 28 parse errors, 4 timeouts, 1 provider error.

## Checker-verdict issue: affected records, implications, remedy
- **Issue:** the judge input included the checker's verdict ("Final outcome: correct/incorrect"). Judges saw
  "incorrect" for 370 of 384 scored episodes and "correct" for 14.
- **Affected records** (`checker_verdict_affected.csv`): 23 interrupted episodes (18 parse errors, 4 timeouts,
  1 provider error) labelled incorrect although cut off; 347 attempt-limit episodes, of which those the checker wrongly
  rejected (e.g. `rep_1_gemma2_9b_anthropic / a6_q3`) told judges a correct student was wrong.
- **Implications for existing scores:** (1) technical-judgement factors (PCK, Feedback) may be biased where the checker
  was wrong; size and direction unknown. (2) Episodes shown "correct" average 81.2 vs 71.7 for "incorrect", but this
  cannot be attributed to the verdict because accepted episodes also differ in tutoring. Existing v3 scores are
  descriptive only. (3) Tutor comparisons can be
  affected in two ways: if checker-error rates differ across tutors (Swayam's audit), and if judges respond
  differently to the supplied verdict depending on the tutor's transcript, even at equal error rates. Neither effect
  has been measured.
  (4) The 23 interrupted episodes should be flagged or excluded in any analysis.
- **Remedy:** new study — judges get the expert reference only, never the checker's verdict; interruptions are recorded
  as such. Existing v3 — no rescoring with the verdict removed is required to close M1 (decision 5); checker
  conditioning stays an explicit limitation.

## Unresolved limitations
1. Earlier v3 judge attempts cannot be recovered (see remark 3).
2. 10 judge evaluations remain missing; no further reruns were made (one Groq evaluation, invalid only under v3, could still be rerun).
3. Quote matching cannot detect a single substituted word, and a match shows the text exists, not that it supports the
   score (to be checked in the M4 pilot).
4. 3.1% of tutor-factor quotes in accepted outputs are unmatched (above).

## Decisions recorded (Dr Saha, 23 December 2026)
M1 is accepted with its documented limitations, and work moves to M2.
1. **Validator v3 and its documented selection change** (1 of 1,152) are accepted for the existing baseline.
2. **Averaging:** keep the current rule, the mean of available valid judge scores (an episode is scored with one or
   more usable judges).
3. **Unmatched-quotation flags** (`unmatched_evidence.csv`, per-output counts) are preserved; the selection rule is
   unchanged.
4. **Explicit limitations retained:** historical provenance gaps, reconstructed rerun prompts, missing earlier
   attempts, and checker conditioning. The existing v3 scores remain descriptive.
5. **No further legacy rescoring** and no separate checker-verdict experiment are required to close M1.

## Pending entries
| Item | Owner | Status |
|---|---|---|
| Personal review and joint confirmation of the five traces | Aryan (judge side), Swayam (question, transcript, checker) | Pending: each reviewer adds name and date in `trace_review_record.md` |
| Replace the merged Part 2 text in `M1_review.md` with this version 3 | Swayam | Pending |
