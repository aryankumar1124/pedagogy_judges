# M1_review.md — Part 2 section (Aryan Kumar), for Swayam to merge

## Status of M1 steps 3–6 (Part 2 and joint)
| Step | Owner | Status | Evidence |
|---|---|---|---|
| 3. Evidence matching uses complete tutor messages; each ellipsis segment checked independently, including short segments | Aryan | **Complete** (validator v3) | `m1_fix/demo_validator_fix_output.txt`: cases A–F incl. valid quote + `... answer is 42` (rejected; v2 accepted it) |
| 4. Revalidate saved outputs with a fixed, score-blind rule; retain originals and attempts | Aryan | **Complete**, with stated limitation | `repair_audit.csv`, `v2_to_v3_changes.csv`; originals untouched |
| 5. Missing stays missing; distinct no-tutor status; denominators; remaining calls listed | Aryan | **Complete** | `baseline_summary.csv`, `episode_status.csv`, `rerun_needed.csv`, `missingness_by_group.csv` |
| 6. Five traces + reproduction commands without API calls | Aryan + Swayam | **Reproduction complete; traces awaiting Swayam's verification** | `trace_examples.md`, `traces/`, `README.md`, `baseline_snapshot_manifest.csv` |

## What changed with validator v3 (requested 11 Dec)
- Ellipsis-separated segments are now checked independently; segments under 4 words must appear verbatim; no segment
  may contain 2+ consecutive words absent from tutor text. Student sentences accepted as tutor evidence: v1 45.1%,
  v2 3.1%, v3 2.9%; genuine judge quotes accepted 96.2% (v2: 96.7%).
- Rebuilding from the original records and saved rerun attempts (no API calls) changed **1 of 1,152** selections:
  Groq on `rep_3_phi3_mini_gemini / a4_q1` is now missing. Its Modeling quote copied tutor working damaged by a JSON
  escape artifact (`\rightarrow` → `ightarrow`) plus list renumbering, which v3 rejects. The rule was not relaxed after
  seeing this case. The episode keeps 2 usable judges; composite 60.0 → 58.3.
- Final counts: **1,142 usable of 1,152** judge evaluations (923 original, 192 recovered by revalidation, 27 by rerun);
  10 missing. Coverage: 375 episodes with 3 judges, 8 with 2, 1 with 1; 21 no tutor response; 0 with no usable judge.
- Composite (n = 384): overall 68.9 → 72.0; Anthropic 70.1 → 76.3; Gemini 67.8 → 69.8; OpenAI 68.8 → 69.8.
  Variance explained by student model 48.4% → 56.7%; by tutor provider 0.2% → 5.0%. Earlier figures are withdrawn.

## Checker-verdict issue: affected records, implications, remedy
- **Issue:** the judge input included the checker's final verdict ("Final outcome: correct/incorrect"). Judges saw
  "incorrect" for 370 of 384 scored episodes and "correct" for 14.
- **Affected records** (`checker_verdict_affected.csv`): 23 interrupted episodes (18 parse errors, 4 timeouts, 1
  provider error) were labelled incorrect although the conversation was cut off; 347 attempt-limit episodes, of which
  those the checker wrongly rejected (e.g. `rep_1_gemma2_9b_anthropic / a6_q3`, five correct responses rejected) told
  judges a correct student was wrong.
- **Implications for the existing scores:**
  1. Factors that involve technical judgement (PCK, Feedback) may be biased downward where the checker was wrong;
     the size and direction are unknown.
  2. Episodes shown "correct" average 81.2 vs 71.7 for "incorrect", but this cannot be attributed to the verdict,
     because accepted episodes also differ in tutoring. Existing v3 scores should be treated as descriptive only.
  3. Tutor comparisons are affected only if checker errors differ by tutor; Swayam's audit is needed to judge this.
  4. Scores for the 23 interrupted episodes should be flagged or excluded in any analysis.
- **Remedy:** (a) new study: judges receive the expert reference only, never the checker's verdict, and interruptions
  are recorded as such; (b) existing v3: after M6 relabelling, rescore affected episodes with the verdict removed
  (Swayam's proposed sensitivity analysis), scheduled with Dr Saha's approval — not part of this handover.

## Unresolved limitations
1. The original v3 run kept one attempt per judge; earlier attempts cannot be recovered. All new attempts are fully
   logged; the 36 rerun logs of 5 Dec have reconstructed prompts, flagged as reconstructed.
2. 10 judge evaluations remain missing (4 Cohere empty evidence, 2 Groq over context limit, 4 quotes not found in tutor
   text). No further reruns were made.
3. Quote matching cannot detect a single substituted word, and a match shows the text exists, not that it supports
   the score (to be checked in the M4 pilot).

## Open items
| Item | Owner | Blocker | Proposed date |
|---|---|---|---|
| Joint verification of the five traces | Swayam (question/transcript/checker), Aryan (judge side) | Swayam needs branch `m1-fixes` | [DATE] |
| Merge this section into `M1_review.md` and send the coordinated package | Swayam | Trace verification | [DATE] |

## Decisions requested
1. Accept validator v3 and the 1 changed selection as reported.
2. Minimum usable judges per episode (currently ≥ 1).
3. Approve the checker-verdict remedy and its timing.
