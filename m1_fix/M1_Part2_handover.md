# Milestone 1 — Part 2 handover (judge pipeline repairs)

> **Superseded by `m1_fix/M1_Part2_Report_Aryan.docx` (6 Dec 2026)**, which adds coverage, quality checks, defect IDs, missingness breakdown and the schedule review.

**From:** Aryan Kumar · **To:** Dr Saha · **Version:** M1-Part2 v1 · **Date:** 5 December 2026
Sent early, as the plan allows, separately from Swayam's provenance/inventory package.

## 1. Completed
- **Evidence validator fixed (step 3).** v1 split the transcript on blank lines and kept only the first paragraph
  of each tutor message. In the demo episode it saw 188 of 992 tutor words. v2 checks quotes against the complete
  tutor messages. Demonstration: a real later-paragraph quote is now accepted, a fabricated quote is rejected, and
  a student quote is rejected (`demo_validator_fix_output.txt`).
- **Matching tightened.** v1's word-overlap rule accepted 45.1% of student sentences (8+ words) as tutor evidence,
  and 86% once full tutor messages were included. v2 requires the quote's wording to appear in tutor text (≥80%
  of its 4-word sequences): 3.1% of student sentences now match, and most of these are sentences the student
  copied from the tutor.
- **Revalidation of all saved outputs (step 4).** 1,152 judge records (384 episodes × 3 judges), no API calls,
  fixed score-blind selection rule.
- **Missing-score handling (step 5).** Unusable evaluations are null and excluded; zero-tutor-turn episodes have a
  distinct status; every average reports its n and per-episode usable-judge counts.
- **Targeted reruns (step 5).** The 36 judge calls still unusable after revalidation were rerun on the existing
  transcripts (same models, prompt, temperature 0). Every attempt was saved; 27 recovered, 9 remain missing.
- **Five trace examples** drafted (`trace_examples.md`); Swayam to confirm the checker/transcript columns.

## 2. Key findings
| Judge | Valid, unchanged | Recovered by v2 revalidation | Recovered by rerun | Still missing |
|---|---|---|---|---|
| Mistral | 346 | 35 | 3 | 0 |
| Groq | 269 | 110 | 2 | 3 |
| Cohere | 308 | 48 | 22 | 6 |
| **Total (1,152)** | **923** | **193** | **27** | **9** |

Four outputs that passed v1 failed the stricter v2 quote check (2 Groq, 2 Cohere) and were sent to rerun.

- All 193 recoveries were v1 rejections for "no Teacher-turn evidence", which was the paragraph bug.
- **All 16 artificial zeros are removed.** Each now has ≥1 usable judge. Final coverage: 376 episodes with 3
  judges, 7 with 2, 1 with 1; 21 `no_tutor_response`; 0 `missing_eval`.

| Composite (n = 384 scored episodes) | Before (v1, zeros) | After (v2, null) |
|---|---|---|
| Overall | 68.9 | 72.0 |
| Anthropic | 70.1 (10 zeros) | 76.3 |
| Gemini | 67.8 (4 zeros) | 69.8 |
| OpenAI | 68.8 (2 zeros) | 69.8 |
| Variance explained: student model | 48.4% | 56.6% |
| Variance explained: tutor provider | 0.2% | 5.0% |

- **This changes my earlier summary.** The zeros were concentrated in the weakest student models (phi3:mini 6,
  llama3.2:1b 4, qwen2.5:0.5b 3) and in Anthropic episodes. Tutor providers are no longer "nearly identical",
  and student-model confounding is larger than I previously reported. Earlier numbers should be withdrawn.

## 3. Unresolved issues / limitations
1. **Repair attempts not retained in v3.** The original run saved one attempt per judge (the accepted output, or
   the last attempt for `partial`). For existing data the selection rule is applied to that stored attempt
   (`attempts_retained=final_only`). The pipeline now saves every attempt for all future calls.
2. **9 judge evaluations remain missing after reruns** (`rerun_log.csv`, full attempts in
   `swayam_pedagogy_v3_fix1/rerun_attempts/`): 4 Cohere outputs with empty evidence lists (all on very weak
   student models: phi3:mini, qwen2.5:0.5b), 3 with quotes not found in tutor text (2 Cohere, 1 Groq), and 2 Groq
   requests rejected because the transcript exceeds Groq's context limit. These stay missing; no episode lost
   all judges. Further retries would not be score-blind improvements, so I have stopped here pending your view.
3. **Judges received the checker's verdict.** The judge prompt includes the checker's "Final outcome:
   correct/incorrect". Swayam's audit shows the checker rejects some correct answers, so some judges were told a
   correct answer was wrong. Any effect on pedagogy scores is untested. The plan's M3 design (expert-approved
   reference) addresses this going forward.
4. A quote match only shows the text exists in tutor turns, not that it supports the score (to be checked in M4).

## 4. Decisions requested
1. Accept validator v2 (4-gram quote match, full tutor messages) and the selection rule as applied, including the
   final-attempt-only limitation for existing v3 data.
2. Confirm that episodes with fewer than 3 usable judges stay in the averages (currently any ≥1 judge counts),
   or set a minimum.
3. Whether the 2 Groq context-limit cases should use a truncation rule or stay missing.
4. Whether to test the checker-verdict effect (item 3.3) now or defer it to the new matched study.

## 5. Files (`m1_fix/`, reproduce via `m1_fix/README.md`)
`repair_audit.csv` · `rerun_log.csv` · `baseline_summary.csv` · `episode_status.csv` · `rerun_needed.csv` ·
`demo_validator_fix_output.txt` · `trace_examples.md` · corrected records in `swayam_pedagogy_v3_fix1/episodes/`.
