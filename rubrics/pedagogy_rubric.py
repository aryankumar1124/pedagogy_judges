"""
Locked pedagogy rubric (v2) - 6 factors, 1-5 scale each.

v2 change (Issue 1 / Issue 4 in the prof's remediation guide): every factor
is redefined so the unit of judgment is the TUTOR's behavior, not the
student's. Reflection and Engagement previously scored what the student did
(e.g. "students explain reasoning"), which meant a weak/uncooperative student
could tank the tutor's score even when the tutor behaved well. They now score
whether the tutor created the opportunity/elicited the behavior - the
student's actual response is evidence of how the tutor's move landed, not
the object being scored.

`tutor_evidence_required=True` factors (PCK, Feedback, Modeling, Coaching)
must have every evidence citation come from a Teacher turn - judge outputs
that cite only Student turns for these factors should be rejected/retried
(see judges/*.py validation).
"""

SCORING_SCALE = {
    1: "Very Poor - The factor is almost absent from the tutor's behavior.",
    2: "Poor - The tutor shows this occasionally but inconsistently and ineffectively.",
    3: "Average - The tutor shows this factor functionally but without consistency or depth.",
    4: "Good - The tutor consistently implements this factor in ways that support learning.",
    5: "Excellent - The tutor demonstrates this factor highly effectively and consistently.",
}

FACTORS = {
    "PCK": {
        "name": "Pedagogical Content Knowledge",
        "definition": (
            "Ability of the TUTOR to transform subject matter into forms the student can "
            "understand - clear explanations, misconceptions addressed, effective examples/"
            "analogies. Judge technical correctness by comparing the tutor's explanations "
            "against the provided reference/checking rubric, not by independently re-deriving "
            "the answer."
        ),
        "tutor_evidence_required": True,
        "criteria": {
            1: "Tutor is unable to explain concepts clearly and frequently leaves student misconceptions unresolved.",
            2: "Tutor gives basic explanations that are often unclear, with limited use of examples/analogies.",
            3: "Tutor explains concepts adequately, uses some examples, and addresses common misconceptions occasionally.",
            4: "Tutor gives clear explanations, uses effective examples, and regularly identifies student misconceptions.",
            5: "Tutor gives exceptional explanations, uses multiple representations, proactively identifies and corrects misconceptions, and adapts strongly to the student.",
        },
    },
    "Feedback": {
        "name": "Feedback Quality",
        "definition": "How effectively the TUTOR helps the student understand goals, current performance, and next steps.",
        "tutor_evidence_required": True,
        "criteria": {
            1: "Tutor's feedback is absent or limited to simple praise or criticism.",
            2: "Tutor's feedback identifies errors but rarely provides guidance for improvement.",
            3: "Tutor's feedback helps the student understand current performance but lacks consistency.",
            4: "Tutor's feedback regularly identifies strengths, weaknesses, and next steps.",
            5: "Tutor's feedback consistently addresses learning goals, current performance, and future improvement clearly and actionably.",
        },
    },
    "Modeling": {
        "name": "Modeling",
        "definition": (
            "Extent to which the TUTOR demonstrates expert thinking and problem-solving "
            "processes, not just presenting answers. Modeling requires the tutor to make "
            "expert reasoning visible - a worked example, a think-aloud, or an explicit "
            "strategy demonstration. Merely asking the student a question is NOT Modeling "
            "(that is Coaching); only count it here if the TUTOR is the one doing the "
            "reasoning out loud."
        ),
        "tutor_evidence_required": True,
        "criteria": {
            1: "Tutor provides answers without demonstrating any thought process.",
            2: "Tutor occasionally demonstrates reasoning, but the demonstrations lack clarity.",
            3: "Tutor demonstrates problem-solving processes for some topics.",
            4: "Tutor regularly models expert thinking and reasoning aloud.",
            5: "Tutor consistently makes expert thinking visible through demonstrations, think-aloud strategies, or worked examples.",
        },
    },
    "Coaching": {
        "name": "Coaching and Scaffolding",
        "definition": "Guidance, hints, and structured assistance the TUTOR provides, which should fade as student competence grows.",
        "tutor_evidence_required": True,
        "criteria": {
            1: "Tutor provides little or no support during learning activities.",
            2: "Tutor's support is inconsistent and does not meet the student's needs.",
            3: "Tutor provides appropriate support but does not adjust it gradually.",
            4: "Tutor regularly provides guidance/hints and adapts them to student progress.",
            5: "Tutor strategically provides support and gradually withdraws it as the student becomes more independent.",
        },
    },
    "Reflection": {
        "name": "Reflection and Articulation",
        "definition": (
            "Extent to which the TUTOR elicits reflection - invites the student to explain "
            "reasoning, articulate understanding, and communicate thought processes. Score "
            "whether the tutor asked for/prompted reflection, not whether the student's "
            "reflection was itself deep or correct. Student turns may be cited only as "
            "evidence of how the tutor's prompt landed."
        ),
        "tutor_evidence_required": False,
        "criteria": {
            1: "Tutor rarely or never asks the student to explain thinking or reflect on learning.",
            2: "Tutor occasionally prompts reflection, but the prompts are superficial.",
            3: "Tutor occasionally asks the student to explain reasoning or reflect on understanding.",
            4: "Tutor regularly incorporates requests for reflection and explanation into the interaction.",
            5: "Tutor consistently and meaningfully prompts the student to articulate reasoning and evaluate understanding.",
        },
    },
    "Engagement": {
        "name": "Student Engagement Opportunities (ICAP)",
        "definition": (
            "Extent to which the TUTOR structures opportunities for the student to move up "
            "the ICAP ladder (Passive -> Active -> Constructive -> Interactive). Score whether "
            "the tutor created/invited each level of engagement, not simply whether the "
            "student happened to respond at that level."
        ),
        "tutor_evidence_required": False,
        "criteria": {
            1: "Tutor's activities are structured to be primarily passive (telling/reading rather than doing).",
            2: "Tutor occasionally requires active participation but the design remains largely passive.",
            3: "Tutor frequently structures active-learning opportunities (e.g. asks the student to try steps themselves).",
            4: "Tutor regularly invites constructive activities (self-explaining, questioning, summarizing).",
            5: "Tutor consistently creates interactive opportunities (discussion, collaboration, argumentation, co-construction).",
        },
    },
}
