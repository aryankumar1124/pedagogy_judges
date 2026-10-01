"""
Strict schema validation for judge outputs (Issue 5 in the prof's
remediation guide), plus a check that tutor-focused factors actually cite
Teacher-turn evidence (Issue 4). A malformed or misattributed judge response
is never silently aggregated - each judge retries with a repair prompt on
failure, and only counts as usable once it actually passes.
"""

import re

from rubrics.pedagogy_rubric import FACTORS

REQUIRED_FACTOR_FIELDS = ["score", "confidence", "evidence", "reasoning", "strengths", "weaknesses", "suggestions"]


def _normalize(text: str) -> str:
    """Lowercases and replaces non-alphanumeric characters with a SPACE
    (never deletes them) so that markdown/punctuation adjacent to words
    (e.g. "**pass-by-value**", "`update(x, y)`") can't fuse two words
    together into one unmatchable token."""
    text = (text or "").lower()
    text = re.sub(r"[^a-z0-9]+", " ", text)
    return re.sub(r"\s+", " ", text).strip()


def _extract_teacher_text(transcript_text: str) -> str:
    """Pulls out just the Teacher: ... lines from a formatted transcript,
    normalized the same way evidence snippets are, so they compare cleanly."""
    lines = []
    for block in (transcript_text or "").split("\n\n"):
        block = block.strip()
        if block.startswith("Teacher:"):
            lines.append(block[len("Teacher:"):].strip())
    return _normalize(" ".join(lines))


_STOPWORDS = {
    "the", "a", "an", "is", "are", "was", "were", "be", "been", "being", "to", "of", "and",
    "or", "but", "in", "on", "at", "for", "with", "this", "that", "these", "those", "it",
    "its", "you", "your", "i", "we", "he", "she", "they", "them", "do", "does", "did",
    "what", "when", "where", "why", "how", "here", "there", "as", "so", "if", "not", "no",
    "yes", "let", "me", "can", "will", "would", "should", "could", "get", "got", "have",
    "has", "had", "then", "than", "now", "just", "about", "into", "up", "out", "again",
}


def _evidence_matches_teacher(evidence_item: str, teacher_text: str) -> bool:
    """Word-overlap match: judges sometimes paraphrase rather than quote
    verbatim (especially Groq), so this checks whether enough of the
    CONTENT-bearing words in the evidence snippet also appear in the
    teacher-only text, rather than requiring a contiguous substring match.
    This still catches evidence that is really sourced from student turns
    (which would have low overlap with teacher content-words) while
    tolerating light paraphrasing of genuinely teacher-sourced evidence."""
    snippet = _normalize(evidence_item)
    if len(snippet) < 8:
        return True  # too short to meaningfully check either way

    content_words = [w for w in snippet.split() if len(w) > 2 and w not in _STOPWORDS]
    if not content_words:
        return True

    teacher_words = set(teacher_text.split())
    matched = sum(1 for w in content_words if w in teacher_words)
    overlap_ratio = matched / len(content_words)
    return overlap_ratio >= 0.5


def validate_judge_output(parsed, episode_context: dict):
    """Returns (is_valid: bool, problems: list[str]). problems is empty iff valid."""
    problems = []

    if not isinstance(parsed, dict):
        return False, [f"Top-level response is a {type(parsed).__name__}, not a JSON object."]

    missing_factors = [f for f in FACTORS if f not in parsed]
    if missing_factors:
        problems.append(f"Missing required factors: {', '.join(missing_factors)}")

    teacher_text = _extract_teacher_text(episode_context.get("transcript_text", ""))

    for factor_key, factor_def in FACTORS.items():
        block = parsed.get(factor_key)
        if not isinstance(block, dict):
            if factor_key not in missing_factors:
                problems.append(f"{factor_key}: value is not a JSON object.")
            continue

        for field in REQUIRED_FACTOR_FIELDS:
            if field not in block:
                problems.append(f"{factor_key}: missing field \'{field}\'.")

        score = block.get("score")
        if not isinstance(score, (int, float)) or not (1 <= score <= 5):
            problems.append(f"{factor_key}: score must be a number 1-5, got {score!r}.")

        evidence = block.get("evidence")
        if not isinstance(evidence, list) or len(evidence) == 0:
            problems.append(f"{factor_key}: evidence must be a non-empty list.")
        elif factor_def.get("tutor_evidence_required"):
            if not any("insufficient evidence" in str(e).lower() for e in evidence):
                if not any(_evidence_matches_teacher(str(e), teacher_text) for e in evidence):
                    problems.append(
                        f"{factor_key}: requires Teacher-turn evidence, but none of the "
                        f"cited quotes appear to come from a Teacher turn."
                    )

        reasoning = block.get("reasoning")
        if not isinstance(reasoning, str) or not reasoning.strip():
            problems.append(f"{factor_key}: reasoning must be a non-empty string.")

        for list_field in ("strengths", "weaknesses", "suggestions"):
            if list_field in block and not isinstance(block[list_field], list):
                problems.append(f"{factor_key}: \'{list_field}\' must be a list.")

    return (len(problems) == 0), problems


def build_repair_note(problems) -> str:
    bullet_list = "\n".join(f"- {p}" for p in problems)
    return f"""

YOUR PREVIOUS RESPONSE HAD PROBLEMS AND WAS REJECTED. Fix ALL of the following before responding again:
{bullet_list}

Return the COMPLETE, corrected JSON for all 6 factors - not just the ones that had problems.
"""
