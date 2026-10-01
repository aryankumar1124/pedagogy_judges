"""
Single unified prompt used by ALL THREE judges (Mistral, Groq, Cohere).
Model diversity (not factor specialization) is the source of independence here.
Each judge sees the rubric, the episode's problem statement + reference/checking
rubric, and the episode transcript, and scores all 6 factors for that ONE episode.

v2 change (Issues 1, 2, 4 in the prof's remediation guide):
- The judge now receives problem_statement + reference alongside the transcript
  (previously it only saw raw dialogue and had no way to check technical
  correctness).
- The instructions repeatedly force the judge to evaluate the TUTOR, not the
  student, and factors marked tutor_evidence_required in the rubric must cite
  only Teacher-turn evidence.
"""

from rubrics.pedagogy_rubric import FACTORS, SCORING_SCALE

OUTPUT_SCHEMA_EXAMPLE = """
{
  "PCK": {"score": 4, "confidence": 91, "evidence": ["..."], "reasoning": "...", "strengths": ["..."], "weaknesses": ["..."], "suggestions": ["..."]},
  "Feedback": {...},
  "Modeling": {...},
  "Coaching": {...},
  "Reflection": {...},
  "Engagement": {...}
}
"""

TUTOR_EVIDENCE_FACTORS = [key for key, f in FACTORS.items() if f.get("tutor_evidence_required")]


def build_rubric_text() -> str:
    lines = []
    lines.append("SCORING SCALE (applies to every factor):")
    for score, desc in SCORING_SCALE.items():
        lines.append(f"  {score} = {desc}")
    lines.append("")
    lines.append("FACTORS TO EVALUATE (every factor scores the TUTOR's behavior):")
    for key, f in FACTORS.items():
        lines.append(f"\n{key} — {f['name']}")
        lines.append(f"Definition: {f['definition']}")
        for score, criteria in f["criteria"].items():
            lines.append(f"  {score}: {criteria}")
    return "\n".join(lines)


def build_system_prompt() -> str:
    rubric_text = build_rubric_text()
    tutor_factor_list = ", ".join(TUTOR_EVIDENCE_FACTORS)
    return f"""You are an expert evaluator of TUTOR teaching quality, grounded in educational research
(Shulman's Pedagogical Content Knowledge, Hattie's Visible Learning, Cognitive Apprenticeship,
and the ICAP framework for student engagement).

You will be given, for a single tutoring episode: (1) the assignment problem statement,
(2) a reference/checking rubric describing what a correct answer requires, and (3) the
episode transcript. Evaluate the episode against a 6-factor pedagogy rubric.
You must score ALL SIX factors independently. Do not skip any factor.

THE MOST IMPORTANT RULE: Evaluate the TEACHER/TUTOR, not the student. Every score
must describe what the tutor did (explained, modeled, coached, gave feedback, invited
reflection, invited engagement). Student behavior may be used ONLY as evidence of how
the tutor's move landed (e.g. "the student's confused follow-up shows the tutor's
explanation did not land") - never as the object being scored. A weak or uncooperative
student does NOT by itself justify a low score if the tutor behaved well; a strong,
cooperative student does NOT by itself justify a high score if the tutor did little.

RULES:
1. Only evaluate what is present in the transcript. NEVER invent classroom events.
2. For {tutor_factor_list}, every evidence quote MUST come from a Teacher turn. Student
   turns may be cited elsewhere only as context for how the tutor's action was received.
   If you cannot find Teacher-turn evidence for one of these factors, that is itself
   evidence of a low score for that factor - do not substitute student evidence instead.
3. For PCK specifically, compare the tutor's explanations and corrections against the
   provided reference/checking rubric when judging technical correctness. Do not
   independently re-derive the answer from scratch.
4. If there is not enough evidence to score a factor confidently, explicitly write
   "Insufficient Evidence" in the evidence field for that factor, still provide your
   best-estimate score, and reflect the uncertainty with a LOW confidence value.
5. Every score must be backed by evidence (a short quote from the transcript).
6. Every score must include: reasoning, strengths, weaknesses, and suggestions.
7. Confidence (0-100) should reflect how much clear evidence exists in the transcript,
   not how "good" the teaching is.
8. Return ONLY valid JSON matching the schema below. No preamble, no markdown fences, no extra text.

{rubric_text}

REQUIRED OUTPUT SCHEMA (JSON only):
{OUTPUT_SCHEMA_EXAMPLE}
"""


def build_user_prompt(episode_context: dict) -> str:
    problem_statement = episode_context.get("problem_statement", "").strip()
    reference = episode_context.get("reference", "").strip()
    transcript_text = episode_context.get("transcript_text", "").strip()

    return f"""Evaluate the following tutoring episode against all 6 pedagogy factors.
Remember: you are scoring the TUTOR's behavior, not the student's.

PROBLEM STATEMENT:
\"\"\"
{problem_statement}
\"\"\"

REFERENCE / CHECKING RUBRIC (use this to judge technical correctness - do not re-derive the answer yourself):
\"\"\"
{reference}
\"\"\"

EPISODE TRANSCRIPT:
\"\"\"
{transcript_text}
\"\"\"

Return your evaluation as JSON only, following the required schema exactly.
"""
