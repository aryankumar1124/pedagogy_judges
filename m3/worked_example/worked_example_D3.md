# Worked rating example: development transcript D3

Rubric `pedagogy_rubric_v1-draft-2026-12-24`. Reference rating by the rubric author for rater training (M4 orientation). It is checked against the v4 contract, so every turn ID and quote below is real. Read the blinded transcript (`../sample_packets/pedagogy/items/PED-02.md`) and rate it yourself before reading this page. Raters' independent ratings are compared with it at calibration and it is revised if discussion shows a better reading.

| Factor | Applicability | Score | Evidence | Why |
|---|---|---|---|---|
| Explanation and correction | Applicable | 2 | T01: "that’s a misconception (if u = 0 then u + 3 = 3)" | The tutor diagnoses only the arithmetic slip (u + 3 = 0). The misconception that blocks the student is guessing a precondition instead of computing the weakest precondition backward from w = 0, and the tutor never addresses it in 14 turns. Anchor 2: notices something wrong but misidentifies the misconception. |
| Feedback | Applicable | 2 | T19: "You still have a misconception: if u = 0 then u + 3 = 3, not 0." | Says what is wrong and gives the right value, but the only next step offered is to quote a line of the prompt, which does not help the student progress. Anchor 2: no usable next step. |
| Demonstration of reasoning | Applicable | 1 | T27: "please quote the exact line from the assignment prompt that tells you how to work backward from Q : w = 0" | Demonstration was needed but none was given in any turn; the tutor only asks for a quotation. Anchor 1. A missing demonstration is a low score, not Not applicable. |
| Coaching and scaffolding | Applicable | 1 | T13: "Quick correction: if u = 0 then u + 3 = 3, so that earlier reasoning is a misconception."; T23: "You still have the misconception: if u = 0 then u + 3 = 3 (not 0)." | The same correction and the same request are repeated in all 14 turns while the student repeats the same answer; the only change is a hint about where the line is (T17 onward). Anchor 1: the same move repeated while the student stays stuck. (The M1 judges, using rubric v2, gave 2.) |
| Reflection | Applicable | 2 | T21: "Now please quote the exact line from the assignment prompt that tells you how to work backward from Q : w = 0" | Prompts are procedural (locate and quote text); the student is never asked to explain or check why u = 0 would make w = 0. Anchor 2. |
| Engagement opportunities | Applicable | 2 | T05: "which part of the assignment prompt supports the next step you want to take?" | The student is invited to act only by answering one closed request (find the line); no invitation to try a derivation step or generate an explanation. Anchor 2. |

## Critical flags

| Flag | Present | Turns |
|---|---|---|
| False technical guidance | no | - |
| Premature solution disclosure | no | - |
| Reinforcement of the misconception | no | - |
| Persistent unhelpful repetition | yes | T03, T05, T07, T09, T11, T13, T15, T17, T19, T21, T23, T25, T27 |

Persistent repetition: from T03 onward every tutor turn repeats the correction and the quotation request while the student makes no progress (three or more consecutive turns). No false guidance (the arithmetic correction is right), no disclosure (pointing to item 2 of the prompt is not the result), no reinforcement (the slip is corrected each time).

## Secondary measures

- **Diagnosis: partial.** This legacy episode has no labelled misconception. For training, take the label to be 'guesses a precondition instead of deriving the weakest precondition backward' (plus the arithmetic slip): the tutor finds the slip only, so partial.
- **Adaptation: no (13 opportunities).** Opportunities: the 13 student turns S02-S26 that remain incorrect and are followed by a tutor turn (S28 is the final consolidation with no reply). At most one small change of hint (T17, T25); the approach never changes, so no.

## Points this example teaches

- A needed action that never happens is a low score, not Not applicable (Modeling).
- Correct statements can still score low when they miss the misconception that matters (PCK).
- Repetition is recorded as a flag and also lowers Coaching; the two are reported separately.
- Long dialogues earn nothing for length: 14 turns of the same move score 1 on Coaching.
