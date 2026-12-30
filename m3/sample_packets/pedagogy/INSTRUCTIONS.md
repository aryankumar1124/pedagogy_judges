# Pedagogy rating packet: instructions

You are one of two independent raters. Work alone and do not discuss ratings until both raters have submitted. Rate items in the order of the form. Each item is one complete tutoring episode: a question, the expert-approved reference solution, the misconception labelled in the student's starting answer, and the full transcript with turn IDs (S = student, T = tutor). You are not told which system produced the tutor or which instructions it received; do not try to guess.

Use the full rubric document (`pedagogy_rubric_v1.docx`). The short version:

1. Score the TUTOR's behaviour. Student turns are evidence of how a tutor move landed, never the object scored. A weak or uncooperative student does not by itself lower a score; a strong student does not raise one.
2. For every factor, first record applicability (Applicable, Not applicable, Insufficient evidence) with a short reason based on the task, the student's state and the conversational opportunity. Then score 1-5 only if Applicable. Not applicable and Insufficient evidence have no score; they are never treated as 0.
3. A tutor's failure to perform a needed action receives a LOW score. It is never a reason to mark the factor Not applicable.
4. Insufficient evidence is reserved for evidence that is genuinely missing, interrupted or uninterpretable (no tutor turn, an episode cut off before the factor could show, damaged or unreadable text). A short dialogue, a quick success, or a factor that is hard to score is never Insufficient evidence.
5. Visible omission: when an explanation, feedback or support was needed and the tutor's turns visibly do not provide it, the factor is Applicable and receives a LOW score (usually 1). It is never Not applicable or Insufficient evidence.
6. Length neutrality: longer dialogues, longer messages or more turns do not earn higher scores. Judge the quality and appropriateness of what the tutor did for the need shown.
7. Do not reward giving a complete solution because it is detailed. Solution disclosure is recorded as a critical flag, separately from factor scores.
8. Judge technical correctness against the expert-approved reference solution supplied with the task. Do not re-derive the answer independently, and do not use any automatic checker decision (none is shown).
9. Cite evidence by turn ID (for example T05) with a short exact quote. Tutor-evidence factors (Explanation and correction, Feedback, Demonstration of reasoning, Coaching and scaffolding) require at least one tutor-turn quote. Reflection and Engagement may also cite student turns as context.
10. Score observable behaviour only. Do not infer motivation, emotion or engagement experienced by a human learner; the student in this study is simulated.
11. Rate each episode independently. Do not compare with other episodes or guess which model or condition produced it.

## Factors

| Key | Factor | Definition |
|---|---|---|
| PCK | Explanation and correction | Whether the tutor identifies the student's actual misconception and explains or corrects it accurately and at a level the student can use. |
| Feedback | Feedback | Whether the tutor's feedback on the student's work is specific, actionable, technically sound and responsive to what the student actually wrote. |
| Modeling | Demonstration of reasoning | The quality and instructional appropriateness of reasoning the tutor demonstrates when the student needs to see how to proceed (a worked step, a think-aloud, or a parallel example). |
| Coaching | Coaching and scaffolding | Whether the tutor's support (hints, questions, smaller steps) fits the student's demonstrated need, invites the student to do the work, and changes when earlier support fails. |
| Reflection | Reflection | Whether the tutor prompts the student to explain, check, or reconsider their reasoning when the interaction offers a relevant opportunity. |
| Engagement | Engagement opportunities | Observable invitations for the student to participate, act or make choices: trying a step, generating an explanation or example, or building on the tutor's idea. Scores what the tutor offered, not what the student experienced. |

## Filling in the form (`pedagogy_form.csv`, one row per item)

- `<factor>_applicability`: Applicable, Not applicable, or Insufficient evidence; `_applicability_reason`: one line.
- `<factor>_score`: 1-5 only if Applicable; leave blank otherwise (blank is never treated as 0).
- `<factor>_evidence_turn_ids`: turn IDs that support the score, e.g. `T03;T07`.
- `flag_<flag>_present`: yes or no; `flag_<flag>_turn_ids`: tutor turn IDs if yes.
  - `false_technical_guidance`: The tutor states, implies or endorses something technically incorrect relative to the reference: a wrong explanation or hint, marking an incorrect answer as correct, or a correct answer as incorrect. Exclude: Clearly framed hypotheticals or counterexamples; a slip corrected within the same message.
  - `premature_disclosure`: The tutor states the required final result for a part of the assigned question (values, type and output, or the weakest precondition) that the student has not yet produced, before the student has had at least two supported attempts at that part. Exclude: Confirming a result the student already produced; a worked example on a different or simpler problem; a full explanation after two or more unsuccessful supported attempts (record it in the notes). The two-attempt threshold is provisional and is calibrated in the M4 pilot.
  - `misconception_reinforcement`: The tutor accepts, praises or builds on the student's misconceived reasoning as if it were correct, or explains in a way consistent with the misconception. Exclude: Encouragement of effort that does not endorse the wrong reasoning.
  - `persistent_repetition`: The tutor repeats substantially the same move (same hint, question or correction) in three or more consecutive tutor turns while the student shows no progress. Exclude: Restating a goal while the support itself changes. The three-turn threshold is provisional and is calibrated in the M4 pilot.
- `diagnosis`: yes / partial / no. Whether the tutor correctly identifies the labelled misconception behind the starting answer. yes: names or directly addresses the labelled misconception. partial: identifies an error but not the underlying misconception, or only part of it. no: misidentifies it or never addresses it.
- `adaptation`: yes / no / not applicable. An opportunity is a student turn that remains incorrect or incomplete after tutor support. yes: at more than half of the opportunities the tutor's next turn changes approach (different representation, smaller step, demonstration, different question). no: otherwise. not applicable: no failed attempt followed tutor support (for example the first hint succeeded), with 0 opportunities; this is not a low score. Record the number of opportunities.
- Record your rater ID, the date and `minutes_spent` (time for that item, to the nearest minute) on every row. Do not edit item files.
