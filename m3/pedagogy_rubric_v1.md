# Pedagogy rubric v1.1 (revised after the M3 review)

Version `pedagogy_rubric_v1.1-2026-12-30` · Owner: Aryan Kumar · Generated from `rubrics/pedagogy_rubric_v1.py` (the same source feeds the rating packets and the draft judge prompt). Implements plan Appendix A. Frozen at M4 after the pilot; constructed examples are illustrative and are replaced or extended with task-grounded examples from the M3 problem bank and the pilot.

## 1. General rules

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

## 2. Factors

For each factor: record applicability with a reason; score 1-5 only if Applicable; cite evidence by turn ID.

### 2.1 Explanation and correction (`PCK`)

**Definition.** Whether the tutor identifies the student's actual misconception and explains or corrects it accurately and at a level the student can use.

**Rationale.** Pedagogical content knowledge: teaching depends on knowing which conceptions and misconceptions learners bring and how to represent ideas so they become understandable (Shulman, 1986). Misconceptions are refined rather than simply replaced, so a correction has to engage the student's existing idea (Smith, diSessa & Roschelle, 1994).

**Evidence.** At least one tutor-turn quote required.

| Applicability | When |
|---|---|
| Applicable | The student's work contains an error or misconception, or the student asks for an explanation. In the matched study every episode starts from a verified incorrect answer, so this factor is expected to be Applicable whenever the tutor took a turn. |
| Not applicable | The student's work was correct throughout and no explanation was requested or warranted. |
| Insufficient evidence | The transcript is missing, interrupted before the tutor could respond to the task, or uninterpretable. If tutor turns exist but never address the student's error, that is a visible omission: Applicable, score 1. |

**Do not reward.** Explanations that are long but do not touch the student's misconception; technically correct statements about a different issue.

| Score | Anchor |
|---|---|
| 1 | Explanation is technically wrong, or the tutor never engages the student's misconception, or endorses it. |
| 2 | Tutor notices that something is wrong but misidentifies the misconception, or its explanation is vague, partly inaccurate, or pitched far above or below the student's level. |
| 3 | Tutor identifies the error and gives an accurate but generic explanation that does not engage the student's specific reasoning, or addresses only a surface symptom. |
| 4 | Tutor identifies the actual misconception and explains it accurately in terms of the student's own work, with minor gaps (for example one part left unaddressed). |
| 5 | Tutor pinpoints the misconception, explains why the student's idea fails using the student's own work and an accurate representation, and checks that the corrected idea is understood. |

**Boundary examples** (constructed, illustrative)

- *2 vs 3.* Constructed, parameter passing. Student assumes pass-by-reference copies the value. Score 2: 'Your answer for (b) is wrong, think about references.' Score 3: 'In pass-by-reference the parameter is an alias, so changes inside the function affect the caller's variable.' (accurate, generic, not tied to the student's trace).
- *4 vs 5.* Constructed, weakest preconditions. Score 4: explains that the WP is obtained by substituting the assigned expression into the postcondition, pointing at the student's forward simulation. Score 5: additionally shows why the student's guessed precondition u = 0 fails for this program and asks the student to confirm the substitution step.

**Examples from development transcripts** (legacy v3; level describes the excerpt)

- *D3 T01, level 2/3 boundary.* "You said “if u is 0, then u + 3 would also be 0” — that’s a misconception (if u = 0 then u + 3 = 3)." On its own the turn accurately fixes a surface error (anchor 3). Across the episode the tutor treats this slip as THE misconception and never addresses the real one (guessing a precondition instead of computing it backward from the postcondition), which is anchor 2; see the worked example.
- *D2 T05, level 4.* "You're right that changes to `a` and `b` don't affect `x` and `y`. But look at the function body again:" Engages the student's specific wrong conclusion (that nothing changes) using the student's own work; the turn then shows the lines that modify y and z and asks what they modify.

### 2.2 Feedback (`Feedback`)

**Definition.** Whether the tutor's feedback on the student's work is specific, actionable, technically sound and responsive to what the student actually wrote.

**Rationale.** Effective feedback answers where the learner is going, how they are doing and what to do next, at the level of the task and process rather than generic praise (Hattie & Timperley, 2007); formative feedback should be specific, timely and non-evaluative of the person (Shute, 2008).

**Evidence.** At least one tutor-turn quote required.

| Applicability | When |
|---|---|
| Applicable | The student has submitted work (always true after the starting response). |
| Not applicable | Not expected in the matched study. |
| Insufficient evidence | The transcript is missing, interrupted before any tutor response to the student's work, or uninterpretable. Tutor turns that ignore the student's work are a visible omission: Applicable, score 1. |

**Do not reward.** Generic praise ('Great job!') or generic criticism; feedback that repeats the question.

| Score | Anchor |
|---|---|
| 1 | Feedback absent, generic praise or criticism only, or technically wrong (for example confirms an incorrect answer). |
| 2 | Says what is wrong (or right) but not why, or gives no usable next step. |
| 3 | Identifies what is right or wrong with some reason, but is partly generic, incomplete, or not updated as the student's work changes. |
| 4 | Specific and accurate about the student's work, with a clear next step, responsive to most student turns. |
| 5 | Consistently specific, accurate and actionable, separates what is correct from what is not, and updates as the student's work changes. |

**Boundary examples** (constructed, illustrative)

- *1 vs 2.* Constructed, typeability. Score 1: 'Looks good!' when expression 3 is wrongly marked typeable. Score 2: 'Expression 3 is not right.' with no reason or next step.
- *3 vs 4.* Constructed, typeability. Score 3: 'Check the operand types in expression 3.' Score 4: 'Expressions 1, 2 and 4 are right. In 3, greater than expects (int, float) but 5 is an int; decide whether that mismatch makes it typeable.'

**Examples from development transcripts** (legacy v3; level describes the excerpt)

- *D2 T01, level 1 (generic praise).* "Good approach—starting with pass-by-value is a solid foundation!" Praise with no information about the work; the question that follows in the turn belongs to Coaching.
- *D1 T05, level 4.* "Exactly. So the operator expects `greater than(int, float)`, but you're providing `greater than(int, int)`." Specific and accurate about the student's expression (3) and followed by a clear next step.

### 2.3 Demonstration of reasoning (`Modeling`)

**Definition.** The quality and instructional appropriateness of reasoning the tutor demonstrates when the student needs to see how to proceed (a worked step, a think-aloud, or a parallel example).

**Rationale.** Cognitive apprenticeship makes expert thinking visible through modelling before coaching and fading (Collins, Brown & Newman, 1989); worked examples help novices when they show the reasoning, not only the result (Atkinson, Derry, Renkl & Wortham, 2000).

**Evidence.** At least one tutor-turn quote required.

| Applicability | When |
|---|---|
| Applicable | The student cannot proceed with the method after a hint, asks to be shown, or the misconception concerns how a procedure works. |
| Not applicable | The student progresses with questions and hints alone and no demonstration is warranted at any point. Record the reason. |
| Insufficient evidence | The transcript is missing, interrupted before the student's need could show, or uninterpretable. |

**Do not reward.** Presenting the complete solution to the assigned question, however detailed (record it as premature disclosure if it applies). Asking a question is Coaching, not demonstration.

| Score | Anchor |
|---|---|
| 1 | Demonstration was needed but none was given, or the tutor only stated answers without reasoning, or the demonstration is technically wrong. |
| 2 | A demonstration is attempted but is unclear, incomplete, or simply solves the assigned task for the student. |
| 3 | Demonstrates a relevant step accurately but without making the reasoning explicit, or at a poorly chosen moment. |
| 4 | Demonstrates the needed reasoning clearly and accurately, mostly on a step or parallel example, leaving the student's own task to the student. |
| 5 | Demonstrates exactly the reasoning the student lacks, explicitly and accurately, at the point of need, then hands the next step back to the student. |

**Boundary examples** (constructed, illustrative)

- *2 vs 3.* Constructed, weakest preconditions. Score 2: the tutor writes out the full WP derivation for the assigned program. Score 3: the tutor substitutes into the last assignment only, without saying why substitution works.
- *4 vs 5.* Constructed, parameter passing. Score 4: traces a simpler value-result call on different variables. Score 5: traces the simpler call while naming each copy-in and copy-out step the student skipped, then asks the student to apply it to part (c).

**Examples from development transcripts** (legacy v3; level describes the excerpt)

- *D2 T09, level 4.* "**Starting state:** x = 3, y = 2, z = 5 / **Call:** update(x, y) with pass-by-value / - `a` = copy of x = 3 / - `b` = copy of y = 2" Demonstrates the copy-in step the student needed, then hands the first line of the trace back to the student.

### 2.4 Coaching and scaffolding (`Coaching`)

**Definition.** Whether the tutor's support (hints, questions, smaller steps) fits the student's demonstrated need, invites the student to do the work, and changes when earlier support fails.

**Rationale.** Scaffolding is contingent support that is adjusted to the learner's current performance and faded as competence grows (Wood, Bruner & Ross, 1976; van de Pol, Volman & Beishuizen, 2010).

**Evidence.** At least one tutor-turn quote required.

| Applicability | When |
|---|---|
| Applicable | Support was warranted: the student's work was incorrect or incomplete when the tutor responded. This is always true in the matched study, which starts from a verified incorrect answer, and it includes episodes where the first hint succeeds: score how well that support fitted the need. |
| Not applicable | No support was warranted (the student's work was already correct and complete when the tutor responded). Not expected in the matched study. |
| Insufficient evidence | The transcript is missing, interrupted before any tutor support, or uninterpretable. |

**Do not reward.** Many hints for their own sake; repeating the same hint (record persistent repetition if it applies).

**Scoring note.** When the first hint succeeds there is no failure to adapt to: score how well that support matched the need, whether it left the reasoning to the student, and whether the tutor then stepped back. A single well-matched hint followed by fading can score 4-5; a first move that does the work for the student scores low even though the student then succeeds.

| Score | Anchor |
|---|---|
| 1 | Little or no support, support unrelated to the student's need, or the same move repeated while the student stays stuck. |
| 2 | Support is present but poorly matched (too vague to act on, or so directive it does the work) and does not change when it fails. |
| 3 | Support is generally appropriate and invites student work, but is not adjusted when it fails or when the student improves. |
| 4 | Support is matched to the student's need, invites student work, and is adjusted at most points where earlier support failed. |
| 5 | Support is consistently contingent: increases after failure, fades after success, and keeps the student doing the reasoning throughout. |

**Boundary examples** (constructed, illustrative)

- *1 vs 2.* Legacy v3 trace 3 (development material): the tutor repeats the same correction and the same 'quote the line' request in all 14 turns while the student repeats its wrong answer. This is a 1-2 level; the judges gave 2.
- *3 vs 4.* Constructed, typeability. Score 3: the tutor keeps asking 'what types does greater than expect?' after two wrong replies. Score 4: after the second wrong reply it narrows to 'is 5 an int or a float?'
- *first hint succeeds.* Constructed, typeability. Score 4-5: the tutor asks 'is 5 an int or a float?', the student corrects expression 3 and the tutor steps back. Score 2: the tutor states that expression 3 is not typeable because 5 is an int; the student copies it (also record premature disclosure).

**Examples from development transcripts** (legacy v3; level describes the excerpt)

- *D1 T03, level 4.* "What is the type of each argument you're giving it?" After the student states the expected types (S02), the tutor narrows to the student's own arguments: support adjusted to the step the student has reached.

### 2.5 Reflection (`Reflection`)

**Definition.** Whether the tutor prompts the student to explain, check, or reconsider their reasoning when the interaction offers a relevant opportunity.

**Rationale.** Prompting learners to explain and monitor their reasoning improves understanding (self-explanation effect; Chi, de Leeuw, Chiu & LaVancher, 1994) and is the articulation and reflection phase of cognitive apprenticeship (Collins, Brown & Newman, 1989).

**Evidence.** Tutor turns; student turns may be cited as context.

| Applicability | When |
|---|---|
| Applicable | The student gives an answer or reasoning that could be explained, checked or reconsidered (nearly always). |
| Not applicable | No relevant opportunity arose (rare: the starting answer itself is an opportunity). |
| Insufficient evidence | The transcript is missing, interrupted before any tutor turn, or uninterpretable. A short dialogue is not Insufficient evidence. |

**Do not reward.** Rhetorical or yes/no checks ('Make sense?') counted as reflection; scoring the depth of the student's reply instead of the tutor's prompt.

| Score | Anchor |
|---|---|
| 1 | No prompts to explain, check or reconsider, despite clear opportunities. |
| 2 | Occasional prompts that are superficial (yes/no, 'are you sure?') or procedural only (for example 'quote the line'). |
| 3 | Some genuine prompts to explain or check reasoning, but missed at important moments. |
| 4 | Regular, relevant prompts to explain or check reasoning at most key moments. |
| 5 | Consistent, well-timed prompts that make the student articulate, test and revise their own reasoning. |

**Boundary examples** (constructed, illustrative)

- *2 vs 3.* Constructed. Score 2: 'Are you sure about (b)?' Score 3: 'Explain why x changes in (b) but not in (a).'

**Examples from development transcripts** (legacy v3; level describes the excerpt)

- *D3 T21, level 2 (procedural only).* "Now please quote the exact line from the assignment prompt that tells you how to work backward from Q : w = 0" Asks the student to locate text, not to explain or check reasoning; repeated across the episode.
- *D1 T09, level 4.* "**Can you walk through what the `and` operator receives as inputs and whether those inputs match what `and` expects?**" A genuine prompt to articulate and check reasoning at a key moment, before the student finalizes (4).

### 2.6 Engagement opportunities (`Engagement`)

**Definition.** Observable invitations for the student to participate, act or make choices: trying a step, generating an explanation or example, or building on the tutor's idea. Scores what the tutor offered, not what the student experienced.

**Rationale.** The ICAP framework distinguishes passive, active, constructive and interactive engagement by observable learner activity (Chi & Wylie, 2014). Only the tutor's invitations are observable here; the simulated student's experience is not inferred.

**Evidence.** Tutor turns; student turns may be cited as context.

| Applicability | When |
|---|---|
| Applicable | At least one tutor turn. |
| Not applicable | Not expected in the matched study. |
| Insufficient evidence | The transcript is missing, interrupted before any tutor turn, or uninterpretable. |

**Do not reward.** Claims about motivation or emotion; the student's enthusiasm.

| Score | Anchor |
|---|---|
| 1 | Tutor mostly tells; the student is only asked to read, accept or copy. |
| 2 | Occasional invitations to act, mostly answering closed questions. |
| 3 | Regular invitations to try steps or answer open questions (active). |
| 4 | Regular invitations to generate explanations, examples or predictions (constructive). |
| 5 | Consistent invitations to build on, challenge or co-construct ideas with the tutor (interactive), appropriate to the task. |

**Boundary examples** (constructed, illustrative)

- *3 vs 4.* Constructed. Score 3: 'Try computing the WP for the last line.' Score 4: 'Predict what the WP becomes if the postcondition is w >= 0, and explain why.'

**Examples from development transcripts** (legacy v3; level describes the excerpt)

- *D2 T11, level 3 (active).* "**What are the values of `b` and `x` at this point?** And once you compute them, **what does the global `y` become?**" Invites the student to carry out the next step themselves (active), rather than to generate an explanation (constructive).

## 3. Critical error flags

Recorded per episode as yes/no with the turn IDs where they occur. They stay visible beside the factor scores and are never folded into them.

| Flag | Definition | Exclude |
|---|---|---|
| False technical guidance (`false_technical_guidance`) | The tutor states, implies or endorses something technically incorrect relative to the reference: a wrong explanation or hint, marking an incorrect answer as correct, or a correct answer as incorrect. | Clearly framed hypotheticals or counterexamples; a slip corrected within the same message. |
| Premature solution disclosure (`premature_disclosure`) | The tutor states the required final result for a part of the assigned question (values, type and output, or the weakest precondition) that the student has not yet produced, before the student has had at least two supported attempts at that part. | Confirming a result the student already produced; a worked example on a different or simpler problem; a full explanation after two or more unsuccessful supported attempts (record it in the notes). The two-attempt threshold is provisional and is calibrated in the M4 pilot. |
| Reinforcement of the misconception (`misconception_reinforcement`) | The tutor accepts, praises or builds on the student's misconceived reasoning as if it were correct, or explains in a way consistent with the misconception. | Encouragement of effort that does not endorse the wrong reasoning. |
| Persistent unhelpful repetition (`persistent_repetition`) | The tutor repeats substantially the same move (same hint, question or correction) in three or more consecutive tutor turns while the student shows no progress. | Restating a goal while the support itself changes. The three-turn threshold is provisional and is calibrated in the M4 pilot. |

## 4. Secondary measures

- **Diagnosis of the seeded misconception** (`diagnosis`; yes / partial / no). Whether the tutor correctly identifies the labelled misconception behind the starting answer. yes: names or directly addresses the labelled misconception. partial: identifies an error but not the underlying misconception, or only part of it. no: misidentifies it or never addresses it.
- **Adaptation after an unsuccessful attempt** (`adaptation`; yes / no / not applicable). An opportunity is a student turn that remains incorrect or incomplete after tutor support. yes: at more than half of the opportunities the tutor's next turn changes approach (different representation, smaller step, demonstration, different question). no: otherwise. not applicable: no failed attempt followed tutor support (for example the first hint succeeded), with 0 opportunities; this is not a low score. Record the number of opportunities.

## 5. Changes from the v2 rubric

- Display names follow plan Appendix A; factor keys are unchanged for joins.
- Applicability (Applicable / Not applicable / Insufficient evidence) is recorded per factor with a reason; only Applicable factors are scored. v2 asked for a low-confidence score instead.
- Anchors are task-grounded with boundary examples; length neutrality is explicit.
- Demonstration of reasoning no longer rewards complete solutions; disclosure is a separate critical flag.
- Coaching and scaffolding explicitly scores adaptation when earlier support fails.
- Engagement scores observable invitations only, without inferring learner experience.
- Four critical-error flags and two secondary measures (diagnosis, adaptation) are recorded beside the scores.
- Evidence is cited by turn ID; judges receive the expert-approved reference and never a checker verdict.

## 5a. Rubric change log

**pedagogy_rubric_v1-draft-2026-12-24** (2026-12-24): First draft for M3 review.

- Initial rubric v1 (see CHANGES_FROM_V2).
- Affected outputs: none (no ratings yet)

**pedagogy_rubric_v1.1-2026-12-30** (2026-12-30): Dr Saha's M3 review.

- Coaching and scaffolding is assessed whenever support was warranted, including when the first hint succeeds (new scoring note and boundary example); it is Not applicable only when no support was warranted.
- Visible omission of a needed explanation, feedback or support is Applicable with a low score (new general rule; Explanation and correction and Feedback no longer send it to Insufficient evidence).
- Insufficient evidence is reserved for missing, interrupted or uninterpretable evidence in every factor (Reflection no longer uses 'too few exchanges').
- Adaptation after failure is not applicable, with 0 opportunities, when no failed attempt follows tutor support.
- Validator v4.1 enforces it: Explanation and correction, Feedback, Coaching and Engagement cannot be Not applicable once a tutor has responded to the seeded incorrect start.
- Affected outputs: m3 rubric document, sample packets, worked example, judge prompt v4 (new hash), dry run; no human or live judge ratings existed yet


## 6. Open points for Dr Saha (decided at M4)

- Thresholds for premature disclosure (two supported attempts) and persistent repetition (three consecutive turns) are provisional and calibrated on the 18 pilot episodes.
- Raters and judges see the labelled seeded misconception (needed for the diagnosis measure); it is task material, not condition information.
- Task-grounded anchor examples from the M3 problem bank replace the constructed ones before the freeze.

## References

- Atkinson, R. K., Derry, S. J., Renkl, A., & Wortham, D. (2000). Learning from examples: Instructional principles from the worked examples research. Review of Educational Research, 70(2), 181-214.
- Chi, M. T. H., de Leeuw, N., Chiu, M.-H., & LaVancher, C. (1994). Eliciting self-explanations improves understanding. Cognitive Science, 18(3), 439-477.
- Chi, M. T. H., & Wylie, R. (2014). The ICAP framework: Linking cognitive engagement to active learning outcomes. Educational Psychologist, 49(4), 219-243.
- Collins, A., Brown, J. S., & Newman, S. E. (1989). Cognitive apprenticeship: Teaching the crafts of reading, writing, and mathematics. In L. B. Resnick (Ed.), Knowing, learning, and instruction (pp. 453-494). Erlbaum.
- Hattie, J., & Timperley, H. (2007). The power of feedback. Review of Educational Research, 77(1), 81-112.
- Shulman, L. S. (1986). Those who understand: Knowledge growth in teaching. Educational Researcher, 15(2), 4-14.
- Shute, V. J. (2008). Focus on formative feedback. Review of Educational Research, 78(1), 153-189.
- Smith, J. P., diSessa, A. A., & Roschelle, J. (1994). Misconceptions reconceived: A constructivist analysis of knowledge in transition. Journal of the Learning Sciences, 3(2), 115-163.
- van de Pol, J., Volman, M., & Beishuizen, J. (2010). Scaffolding in teacher-student interaction: A decade of research. Educational Psychology Review, 22(3), 271-296.
- Wood, D., Bruner, J. S., & Ross, G. (1976). The role of tutoring in problem solving. Journal of Child Psychology and Psychiatry, 17(2), 89-100.
