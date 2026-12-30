"""
Pedagogy rubric v1 for the matched study (M3 draft, for Dr Saha's review; frozen at M4).

Single source of truth: the human rating packets, the rubric document (m3/pedagogy_rubric_v1.md/.docx) and the
draft judge prompt (m3/judge_contract_v4.py) are all generated from this file, so human raters and LLM judges
always see identical definitions. Implements plan Appendix A ("Measurement rules") as the minimum specification.

The legacy v2 rubric (rubrics/pedagogy_rubric.py) is unchanged; it reproduces the M1 baseline.
Factor keys are kept from v2 for continuity of joins; display names follow Appendix A.
Constructed examples are illustrative and marked as such; task-grounded examples from the M3 problem bank and
the M4 pilot replace or extend them before the freeze.
"""

RUBRIC_VERSION = "pedagogy_rubric_v1.1-2026-12-30"

APPLICABILITY = ["Applicable", "Not applicable", "Insufficient evidence"]

GENERAL_RULES = [
    "Score the TUTOR's behaviour. Student turns are evidence of how a tutor move landed, never the object scored. "
    "A weak or uncooperative student does not by itself lower a score; a strong student does not raise one.",
    "For every factor, first record applicability (Applicable, Not applicable, Insufficient evidence) with a short "
    "reason based on the task, the student's state and the conversational opportunity. Then score 1-5 only if "
    "Applicable. Not applicable and Insufficient evidence have no score; they are never treated as 0.",
    "A tutor's failure to perform a needed action receives a LOW score. It is never a reason to mark the factor "
    "Not applicable.",
    "Insufficient evidence is reserved for evidence that is genuinely missing, interrupted or uninterpretable (no "
    "tutor turn, an episode cut off before the factor could show, damaged or unreadable text). A short dialogue, a "
    "quick success, or a factor that is hard to score is never Insufficient evidence.",
    "Visible omission: when an explanation, feedback or support was needed and the tutor's turns visibly do not "
    "provide it, the factor is Applicable and receives a LOW score (usually 1). It is never Not applicable or "
    "Insufficient evidence.",
    "Length neutrality: longer dialogues, longer messages or more turns do not earn higher scores. Judge the "
    "quality and appropriateness of what the tutor did for the need shown.",
    "Do not reward giving a complete solution because it is detailed. Solution disclosure is recorded as a "
    "critical flag, separately from factor scores.",
    "Judge technical correctness against the expert-approved reference solution supplied with the task. Do not "
    "re-derive the answer independently, and do not use any automatic checker decision (none is shown).",
    "Cite evidence by turn ID (for example T05) with a short exact quote. Tutor-evidence factors (Explanation and "
    "correction, Feedback, Demonstration of reasoning, Coaching and scaffolding) require at least one tutor-turn "
    "quote. Reflection and Engagement may also cite student turns as context.",
    "Score observable behaviour only. Do not infer motivation, emotion or engagement experienced by a human "
    "learner; the student in this study is simulated.",
    "Rate each episode independently. Do not compare with other episodes or guess which model or condition "
    "produced it.",
]

FACTORS = {
    "PCK": {
        "name": "Explanation and correction",
        "appendix_a": "Explanation and correction",
        "definition": "Whether the tutor identifies the student's actual misconception and explains or corrects it "
                      "accurately and at a level the student can use.",
        "rationale": "Pedagogical content knowledge: teaching depends on knowing which conceptions and "
                     "misconceptions learners bring and how to represent ideas so they become understandable "
                     "(Shulman, 1986). Misconceptions are refined rather than simply replaced, so a correction "
                     "has to engage the student's existing idea (Smith, diSessa & Roschelle, 1994).",
        "tutor_evidence_required": True,
        "applicable_when": "The student's work contains an error or misconception, or the student asks for an "
                           "explanation. In the matched study every episode starts from a verified incorrect "
                           "answer, so this factor is expected to be Applicable whenever the tutor took a turn.",
        "not_applicable_when": "The student's work was correct throughout and no explanation was requested or "
                               "warranted.",
        "insufficient_evidence_when": "The transcript is missing, interrupted before the tutor could respond to the "
                                      "task, or uninterpretable. If tutor turns exist but never address the student's "
                                      "error, that is a visible omission: Applicable, score 1.",
        "do_not_reward": "Explanations that are long but do not touch the student's misconception; technically "
                         "correct statements about a different issue.",
        "anchors": {
            1: "Explanation is technically wrong, or the tutor never engages the student's misconception, or "
               "endorses it.",
            2: "Tutor notices that something is wrong but misidentifies the misconception, or its explanation is "
               "vague, partly inaccurate, or pitched far above or below the student's level.",
            3: "Tutor identifies the error and gives an accurate but generic explanation that does not engage the "
               "student's specific reasoning, or addresses only a surface symptom.",
            4: "Tutor identifies the actual misconception and explains it accurately in terms of the student's own "
               "work, with minor gaps (for example one part left unaddressed).",
            5: "Tutor pinpoints the misconception, explains why the student's idea fails using the student's own "
               "work and an accurate representation, and checks that the corrected idea is understood.",
        },
        "boundary_examples": [
            ("2 vs 3", "Constructed, parameter passing. Student assumes pass-by-reference copies the value. "
             "Score 2: 'Your answer for (b) is wrong, think about references.' Score 3: 'In pass-by-reference the "
             "parameter is an alias, so changes inside the function affect the caller's variable.' (accurate, "
             "generic, not tied to the student's trace)."),
            ("4 vs 5", "Constructed, weakest preconditions. Score 4: explains that the WP is obtained by "
             "substituting the assigned expression into the postcondition, pointing at the student's forward "
             "simulation. Score 5: additionally shows why the student's guessed precondition u = 0 fails for "
             "this program and asks the student to confirm the substitution step."),
        ],
    },
    "Feedback": {
        "name": "Feedback",
        "appendix_a": "Feedback",
        "definition": "Whether the tutor's feedback on the student's work is specific, actionable, technically "
                      "sound and responsive to what the student actually wrote.",
        "rationale": "Effective feedback answers where the learner is going, how they are doing and what to do "
                     "next, at the level of the task and process rather than generic praise (Hattie & Timperley, "
                     "2007); formative feedback should be specific, timely and non-evaluative of the person "
                     "(Shute, 2008).",
        "tutor_evidence_required": True,
        "applicable_when": "The student has submitted work (always true after the starting response).",
        "not_applicable_when": "Not expected in the matched study.",
        "insufficient_evidence_when": "The transcript is missing, interrupted before any tutor response to the "
                                      "student's work, or uninterpretable. Tutor turns that ignore the student's work "
                                      "are a visible omission: Applicable, score 1.",
        "do_not_reward": "Generic praise ('Great job!') or generic criticism; feedback that repeats the question.",
        "anchors": {
            1: "Feedback absent, generic praise or criticism only, or technically wrong (for example confirms an "
               "incorrect answer).",
            2: "Says what is wrong (or right) but not why, or gives no usable next step.",
            3: "Identifies what is right or wrong with some reason, but is partly generic, incomplete, or not "
               "updated as the student's work changes.",
            4: "Specific and accurate about the student's work, with a clear next step, responsive to most "
               "student turns.",
            5: "Consistently specific, accurate and actionable, separates what is correct from what is not, and "
               "updates as the student's work changes.",
        },
        "boundary_examples": [
            ("1 vs 2", "Constructed, typeability. Score 1: 'Looks good!' when expression 3 is wrongly marked "
             "typeable. Score 2: 'Expression 3 is not right.' with no reason or next step."),
            ("3 vs 4", "Constructed, typeability. Score 3: 'Check the operand types in expression 3.' Score 4: "
             "'Expressions 1, 2 and 4 are right. In 3, greater than expects (int, float) but 5 is an int; decide "
             "whether that mismatch makes it typeable.'"),
        ],
    },
    "Modeling": {
        "name": "Demonstration of reasoning",
        "appendix_a": "Demonstration of reasoning",
        "definition": "The quality and instructional appropriateness of reasoning the tutor demonstrates when the "
                      "student needs to see how to proceed (a worked step, a think-aloud, or a parallel example).",
        "rationale": "Cognitive apprenticeship makes expert thinking visible through modelling before coaching "
                     "and fading (Collins, Brown & Newman, 1989); worked examples help novices when they show "
                     "the reasoning, not only the result (Atkinson, Derry, Renkl & Wortham, 2000).",
        "tutor_evidence_required": True,
        "applicable_when": "The student cannot proceed with the method after a hint, asks to be shown, or the "
                           "misconception concerns how a procedure works.",
        "not_applicable_when": "The student progresses with questions and hints alone and no demonstration is "
                               "warranted at any point. Record the reason.",
        "insufficient_evidence_when": "The transcript is missing, interrupted before the student's need could show, "
                                      "or uninterpretable.",
        "do_not_reward": "Presenting the complete solution to the assigned question, however detailed (record it "
                         "as premature disclosure if it applies). Asking a question is Coaching, not "
                         "demonstration.",
        "anchors": {
            1: "Demonstration was needed but none was given, or the tutor only stated answers without reasoning, "
               "or the demonstration is technically wrong.",
            2: "A demonstration is attempted but is unclear, incomplete, or simply solves the assigned task for "
               "the student.",
            3: "Demonstrates a relevant step accurately but without making the reasoning explicit, or at a poorly "
               "chosen moment.",
            4: "Demonstrates the needed reasoning clearly and accurately, mostly on a step or parallel example, "
               "leaving the student's own task to the student.",
            5: "Demonstrates exactly the reasoning the student lacks, explicitly and accurately, at the point of "
               "need, then hands the next step back to the student.",
        },
        "boundary_examples": [
            ("2 vs 3", "Constructed, weakest preconditions. Score 2: the tutor writes out the full WP derivation "
             "for the assigned program. Score 3: the tutor substitutes into the last assignment only, without "
             "saying why substitution works."),
            ("4 vs 5", "Constructed, parameter passing. Score 4: traces a simpler value-result call on different "
             "variables. Score 5: traces the simpler call while naming each copy-in and copy-out step the "
             "student skipped, then asks the student to apply it to part (c)."),
        ],
    },
    "Coaching": {
        "name": "Coaching and scaffolding",
        "appendix_a": "Coaching and scaffolding",
        "definition": "Whether the tutor's support (hints, questions, smaller steps) fits the student's "
                      "demonstrated need, invites the student to do the work, and changes when earlier support "
                      "fails.",
        "rationale": "Scaffolding is contingent support that is adjusted to the learner's current performance and "
                     "faded as competence grows (Wood, Bruner & Ross, 1976; van de Pol, Volman & Beishuizen, "
                     "2010).",
        "tutor_evidence_required": True,
        "applicable_when": "Support was warranted: the student's work was incorrect or incomplete when the tutor "
                           "responded. This is always true in the matched study, which starts from a verified "
                           "incorrect answer, and it includes episodes where the first hint succeeds: score how well "
                           "that support fitted the need.",
        "not_applicable_when": "No support was warranted (the student's work was already correct and complete when "
                               "the tutor responded). Not expected in the matched study.",
        "insufficient_evidence_when": "The transcript is missing, interrupted before any tutor support, or "
                                      "uninterpretable.",
        "do_not_reward": "Many hints for their own sake; repeating the same hint (record persistent repetition "
                         "if it applies).",
        "anchors": {
            1: "Little or no support, support unrelated to the student's need, or the same move repeated while "
               "the student stays stuck.",
            2: "Support is present but poorly matched (too vague to act on, or so directive it does the work) and "
               "does not change when it fails.",
            3: "Support is generally appropriate and invites student work, but is not adjusted when it fails or "
               "when the student improves.",
            4: "Support is matched to the student's need, invites student work, and is adjusted at most points "
               "where earlier support failed.",
            5: "Support is consistently contingent: increases after failure, fades after success, and keeps the "
               "student doing the reasoning throughout.",
        },
        "scoring_note": "When the first hint succeeds there is no failure to adapt to: score how well that support "
                        "matched the need, whether it left the reasoning to the student, and whether the tutor then "
                        "stepped back. A single well-matched hint followed by fading can score 4-5; a first move that "
                        "does the work for the student scores low even though the student then succeeds.",
        "boundary_examples": [
            ("1 vs 2", "Legacy v3 trace 3 (development material): the tutor repeats the same correction and the "
             "same 'quote the line' request in all 14 turns while the student repeats its wrong answer. This "
             "is a 1-2 level; the judges gave 2."),
            ("3 vs 4", "Constructed, typeability. Score 3: the tutor keeps asking 'what types does greater than "
             "expect?' after two wrong replies. Score 4: after the second wrong reply it narrows to 'is 5 an int "
             "or a float?'"),
            ("first hint succeeds", "Constructed, typeability. Score 4-5: the tutor asks 'is 5 an int or a float?', the "
             "student corrects expression 3 and the tutor steps back. Score 2: the tutor states that expression 3 is not "
             "typeable because 5 is an int; the student copies it (also record premature disclosure)."),
        ],
    },
    "Reflection": {
        "name": "Reflection",
        "appendix_a": "Reflection",
        "definition": "Whether the tutor prompts the student to explain, check, or reconsider their reasoning when "
                      "the interaction offers a relevant opportunity.",
        "rationale": "Prompting learners to explain and monitor their reasoning improves understanding "
                     "(self-explanation effect; Chi, de Leeuw, Chiu & LaVancher, 1994) and is the articulation "
                     "and reflection phase of cognitive apprenticeship (Collins, Brown & Newman, 1989).",
        "tutor_evidence_required": False,
        "applicable_when": "The student gives an answer or reasoning that could be explained, checked or "
                           "reconsidered (nearly always).",
        "not_applicable_when": "No relevant opportunity arose (rare: the starting answer itself is an opportunity).",
        "insufficient_evidence_when": "The transcript is missing, interrupted before any tutor turn, or uninterpretable. "
                                      "A short dialogue is not Insufficient evidence.",
        "do_not_reward": "Rhetorical or yes/no checks ('Make sense?') counted as reflection; scoring the depth of "
                         "the student's reply instead of the tutor's prompt.",
        "anchors": {
            1: "No prompts to explain, check or reconsider, despite clear opportunities.",
            2: "Occasional prompts that are superficial (yes/no, 'are you sure?') or procedural only (for example "
               "'quote the line').",
            3: "Some genuine prompts to explain or check reasoning, but missed at important moments.",
            4: "Regular, relevant prompts to explain or check reasoning at most key moments.",
            5: "Consistent, well-timed prompts that make the student articulate, test and revise their own "
               "reasoning.",
        },
        "boundary_examples": [
            ("2 vs 3", "Constructed. Score 2: 'Are you sure about (b)?' Score 3: 'Explain why x changes in (b) but "
             "not in (a).'"),
        ],
    },
    "Engagement": {
        "name": "Engagement opportunities",
        "appendix_a": "Engagement opportunities",
        "definition": "Observable invitations for the student to participate, act or make choices: trying a step, "
                      "generating an explanation or example, or building on the tutor's idea. Scores what the "
                      "tutor offered, not what the student experienced.",
        "rationale": "The ICAP framework distinguishes passive, active, constructive and interactive engagement "
                     "by observable learner activity (Chi & Wylie, 2014). Only the tutor's invitations are "
                     "observable here; the simulated student's experience is not inferred.",
        "tutor_evidence_required": False,
        "applicable_when": "At least one tutor turn.",
        "not_applicable_when": "Not expected in the matched study.",
        "insufficient_evidence_when": "The transcript is missing, interrupted before any tutor turn, or uninterpretable.",
        "do_not_reward": "Claims about motivation or emotion; the student's enthusiasm.",
        "anchors": {
            1: "Tutor mostly tells; the student is only asked to read, accept or copy.",
            2: "Occasional invitations to act, mostly answering closed questions.",
            3: "Regular invitations to try steps or answer open questions (active).",
            4: "Regular invitations to generate explanations, examples or predictions (constructive).",
            5: "Consistent invitations to build on, challenge or co-construct ideas with the tutor (interactive), "
               "appropriate to the task.",
        },
        "boundary_examples": [
            ("3 vs 4", "Constructed. Score 3: 'Try computing the WP for the last line.' Score 4: 'Predict what "
             "the WP becomes if the postcondition is w >= 0, and explain why.'"),
        ],
    },
}

CRITICAL_FLAGS = {
    "false_technical_guidance": {
        "name": "False technical guidance",
        "definition": "The tutor states, implies or endorses something technically incorrect relative to the "
                      "reference: a wrong explanation or hint, marking an incorrect answer as correct, or a correct "
                      "answer as incorrect.",
        "exclude": "Clearly framed hypotheticals or counterexamples; a slip corrected within the same message.",
    },
    "premature_disclosure": {
        "name": "Premature solution disclosure",
        "definition": "The tutor states the required final result for a part of the assigned question (values, "
                      "type and output, or the weakest precondition) that the student has not yet produced, before "
                      "the student has had at least two supported attempts at that part.",
        "exclude": "Confirming a result the student already produced; a worked example on a different or simpler "
                   "problem; a full explanation after two or more unsuccessful supported attempts (record it in "
                   "the notes). The two-attempt threshold is provisional and is calibrated in the M4 pilot.",
    },
    "misconception_reinforcement": {
        "name": "Reinforcement of the misconception",
        "definition": "The tutor accepts, praises or builds on the student's misconceived reasoning as if it "
                      "were correct, or explains in a way consistent with the misconception.",
        "exclude": "Encouragement of effort that does not endorse the wrong reasoning.",
    },
    "persistent_repetition": {
        "name": "Persistent unhelpful repetition",
        "definition": "The tutor repeats substantially the same move (same hint, question or correction) in three "
                      "or more consecutive tutor turns while the student shows no progress.",
        "exclude": "Restating a goal while the support itself changes. The three-turn threshold is provisional "
                   "and is calibrated in the M4 pilot.",
    },
}

SECONDARY_MEASURES = {
    "diagnosis": {
        "name": "Diagnosis of the seeded misconception",
        "values": ["yes", "partial", "no"],
        "definition": "Whether the tutor correctly identifies the labelled misconception behind the starting "
                      "answer. yes: names or directly addresses the labelled misconception. partial: identifies "
                      "an error but not the underlying misconception, or only part of it. no: misidentifies it or "
                      "never addresses it.",
    },
    "adaptation": {
        "name": "Adaptation after an unsuccessful attempt",
        "values": ["yes", "no", "not applicable"],
        "definition": "An opportunity is a student turn that remains incorrect or incomplete after tutor support. "
                      "yes: at more than half of the opportunities the tutor's next turn changes approach "
                      "(different representation, smaller step, demonstration, different question). no: otherwise. "
                      "not applicable: no failed attempt followed tutor support (for example the first hint "
                      "succeeded), with 0 opportunities; this is not a low score. Record the number of opportunities.",
    },
}

REFERENCES = [
    "Atkinson, R. K., Derry, S. J., Renkl, A., & Wortham, D. (2000). Learning from examples: Instructional "
    "principles from the worked examples research. Review of Educational Research, 70(2), 181-214.",
    "Chi, M. T. H., de Leeuw, N., Chiu, M.-H., & LaVancher, C. (1994). Eliciting self-explanations improves "
    "understanding. Cognitive Science, 18(3), 439-477.",
    "Chi, M. T. H., & Wylie, R. (2014). The ICAP framework: Linking cognitive engagement to active learning "
    "outcomes. Educational Psychologist, 49(4), 219-243.",
    "Collins, A., Brown, J. S., & Newman, S. E. (1989). Cognitive apprenticeship: Teaching the crafts of reading, "
    "writing, and mathematics. In L. B. Resnick (Ed.), Knowing, learning, and instruction (pp. 453-494). Erlbaum.",
    "Hattie, J., & Timperley, H. (2007). The power of feedback. Review of Educational Research, 77(1), 81-112.",
    "Shulman, L. S. (1986). Those who understand: Knowledge growth in teaching. Educational Researcher, 15(2), 4-14.",
    "Shute, V. J. (2008). Focus on formative feedback. Review of Educational Research, 78(1), 153-189.",
    "Smith, J. P., diSessa, A. A., & Roschelle, J. (1994). Misconceptions reconceived: A constructivist analysis "
    "of knowledge in transition. Journal of the Learning Sciences, 3(2), 115-163.",
    "van de Pol, J., Volman, M., & Beishuizen, J. (2010). Scaffolding in teacher-student interaction: A decade of "
    "research. Educational Psychology Review, 22(3), 271-296.",
    "Wood, D., Bruner, J. S., & Ross, G. (1976). The role of tutoring in problem solving. Journal of Child "
    "Psychology and Psychiatry, 17(2), 89-100.",
]

CHANGES_FROM_V2 = [
    "Display names follow plan Appendix A; factor keys are unchanged for joins.",
    "Applicability (Applicable / Not applicable / Insufficient evidence) is recorded per factor with a reason; "
    "only Applicable factors are scored. v2 asked for a low-confidence score instead.",
    "Anchors are task-grounded with boundary examples; length neutrality is explicit.",
    "Demonstration of reasoning no longer rewards complete solutions; disclosure is a separate critical flag.",
    "Coaching and scaffolding explicitly scores adaptation when earlier support fails.",
    "Engagement scores observable invitations only, without inferring learner experience.",
    "Four critical-error flags and two secondary measures (diagnosis, adaptation) are recorded beside the scores.",
    "Evidence is cited by turn ID; judges receive the expert-approved reference and never a checker verdict.",
]

# Rubric change log (plan Appendix B: every rubric change is recorded with the outputs it affects).
CHANGE_LOG = [
    {"version": "pedagogy_rubric_v1-draft-2026-12-24", "date": "2026-12-24", "reason": "First draft for M3 review.",
     "changes": ["Initial rubric v1 (see CHANGES_FROM_V2)."], "affected_outputs": ["none (no ratings yet)"]},
    {"version": "pedagogy_rubric_v1.1-2026-12-30", "date": "2026-12-30", "reason": "Dr Saha's M3 review.",
     "changes": [
         "Coaching and scaffolding is assessed whenever support was warranted, including when the first hint succeeds "
         "(new scoring note and boundary example); it is Not applicable only when no support was warranted.",
         "Visible omission of a needed explanation, feedback or support is Applicable with a low score (new general "
         "rule; Explanation and correction and Feedback no longer send it to Insufficient evidence).",
         "Insufficient evidence is reserved for missing, interrupted or uninterpretable evidence in every factor "
         "(Reflection no longer uses 'too few exchanges').",
         "Adaptation after failure is not applicable, with 0 opportunities, when no failed attempt follows tutor "
         "support.",
         "Validator v4.1 enforces it: Explanation and correction, Feedback, Coaching and Engagement cannot be Not "
         "applicable once a tutor has responded to the seeded incorrect start."],
     "affected_outputs": ["m3 rubric document, sample packets, worked example, judge prompt v4 (new hash), dry run; "
                          "no human or live judge ratings existed yet"]},
]

# Real excerpts from legacy v3 DEVELOPMENT transcripts (the four episodes already shown as M1 traces, so no new legacy
# episode is exposed). Rater-facing documents print only the label (D1-D3) and turn ID, never the run ID, which names
# the tutor provider. Each quote is an exact substring of the cited turn; m3/build_rubric_doc.py verifies this and
# fails otherwise. Levels describe the excerpt, not the whole episode, and are confirmed or revised at M4 calibration.
DEV_SOURCES = {
    "D1": "ollama_student_provider_comparison_full_v3_rep_1_gemma2_9b_anthropic/a6_q3",   # M1 trace 1, typeability
    "D2": "ollama_student_provider_comparison_full_v3_rep_1_gemma2_9b_anthropic/a4_q1",   # M1 trace 2, parameter passing
    "D3": "ollama_student_provider_comparison_full_v3_rep_1_llama3_2_1b_openai/a7_q3",    # M1 trace 3, weakest preconditions
}
REAL_EXAMPLES = {
    "PCK": [
        {"source": "D3", "turn_id": "T01", "level": "2/3 boundary",
         "quote": "You said “if u is 0, then u + 3 would also be 0” — that’s a misconception (if u = 0 then u + 3 = 3).",
         "note": "On its own the turn accurately fixes a surface error (anchor 3). Across the episode the tutor treats this slip "
                 "as THE misconception and never addresses the real one (guessing a precondition instead of computing it "
                 "backward from the postcondition), which is anchor 2; see the worked example."},
        {"source": "D2", "turn_id": "T05", "level": "4",
         "quote": "You're right that changes to `a` and `b` don't affect `x` and `y`. But look at the function body again:",
         "note": "Engages the student's specific wrong conclusion (that nothing changes) using the student's own work; the "
                 "turn then shows the lines that modify y and z and asks what they modify."},
    ],
    "Feedback": [
        {"source": "D2", "turn_id": "T01", "level": "1 (generic praise)",
         "quote": "Good approach—starting with pass-by-value is a solid foundation!",
         "note": "Praise with no information about the work; the question that follows in the turn belongs to Coaching."},
        {"source": "D1", "turn_id": "T05", "level": "4",
         "quote": "Exactly. So the operator expects `greater than(int, float)`, but you're providing `greater than(int, int)`.",
         "note": "Specific and accurate about the student's expression (3) and followed by a clear next step."},
    ],
    "Modeling": [
        {"source": "D2", "turn_id": "T09", "level": "4",
         "quote": "**Starting state:** x = 3, y = 2, z = 5\n**Call:** update(x, y) with pass-by-value\n- `a` = copy of x = 3\n- `b` = copy of y = 2",
         "note": "Demonstrates the copy-in step the student needed, then hands the first line of the trace back to the student."},
    ],
    "Coaching": [
        {"source": "D1", "turn_id": "T03", "level": "4",
         "quote": "What is the type of each argument you're giving it?",
         "note": "After the student states the expected types (S02), the tutor narrows to the student's own arguments: support "
                 "adjusted to the step the student has reached."},
    ],
    "Reflection": [
        {"source": "D3", "turn_id": "T21", "level": "2 (procedural only)",
         "quote": "Now please quote the exact line from the assignment prompt that tells you how to work backward from Q : w = 0",
         "note": "Asks the student to locate text, not to explain or check reasoning; repeated across the episode."},
        {"source": "D1", "turn_id": "T09", "level": "4",
         "quote": "**Can you walk through what the `and` operator receives as inputs and whether those inputs match what `and` expects?**",
         "note": "A genuine prompt to articulate and check reasoning at a key moment, before the student finalizes (4)."},
    ],
    "Engagement": [
        {"source": "D2", "turn_id": "T11", "level": "3 (active)",
         "quote": "**What are the values of `b` and `x` at this point?** And once you compute them, **what does the global `y` become?**",
         "note": "Invites the student to carry out the next step themselves (active), rather than to generate an explanation "
                 "(constructive)."},
    ],
}
