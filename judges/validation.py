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


VALIDATOR_VERSION = "v3"

_SPEAKER_RE = re.compile(r"^(Teacher|Student):", re.MULTILINE)


def _split_transcript_by_speaker(transcript_text: str):
    """Splits a formatted transcript into (speaker, full_message) pairs.
    A message runs from its 'Teacher:'/'Student:' label to the NEXT speaker
    label, so multi-paragraph messages stay whole (v1 split on blank lines
    and silently dropped every paragraph after a tutor message's first)."""
    text = transcript_text or ""
    marks = list(_SPEAKER_RE.finditer(text))
    out = []
    for i, m in enumerate(marks):
        end = marks[i + 1].start() if i + 1 < len(marks) else len(text)
        out.append((m.group(1), text[m.end():end].strip()))
    return out


def _extract_teacher_text(episode_context: dict) -> str:
    """Returns ALL text from COMPLETE tutor messages, normalized for matching.
    Prefers the raw teacher_messages list (built straight from the source
    messages); falls back to speaker-aware parsing of transcript_text for
    older contexts. Student text is never included."""
    msgs = episode_context.get("teacher_messages")
    if msgs is None:
        msgs = [body for speaker, body in
                _split_transcript_by_speaker(episode_context.get("transcript_text", ""))
                if speaker == "Teacher"]
    return _normalize(" ".join(msgs))


_STOPWORDS = {
    "the", "a", "an", "is", "are", "was", "were", "be", "been", "being", "to", "of", "and",
    "or", "but", "in", "on", "at", "for", "with", "this", "that", "these", "those", "it",
    "its", "you", "your", "i", "we", "he", "she", "they", "them", "do", "does", "did",
    "what", "when", "where", "why", "how", "here", "there", "as", "so", "if", "not", "no",
    "yes", "let", "me", "can", "will", "would", "should", "could", "get", "got", "have",
    "has", "had", "then", "than", "now", "just", "about", "into", "up", "out", "again",
}


QUOTE_NGRAM = 4
QUOTE_COVERAGE_THRESHOLD = 0.8
QUOTE_MAX_UNMATCHED_RUN = 1


def _ngrams(tokens, n):
    return {tuple(tokens[i:i + n]) for i in range(len(tokens) - n + 1)}


def _split_quote_segments(evidence_item: str):
    """Splits a quote on '...' / '…' into normalized token lists (empty parts dropped)."""
    parts = [_normalize(seg).split() for seg in re.split(r"\.\.\.|\u2026", evidence_item or "")]
    return [p for p in parts if p]


def _segment_matches(seg, teacher_text: str, teacher_grams) -> bool:
    """One quote segment. Segments shorter than 4 words must appear verbatim.
    Longer segments need >= 80% of their 4-word sequences in the tutor text AND
    no run of 2+ consecutive words that no matching 4-word sequence covers, so a
    fabricated phrase appended to a real quote is rejected."""
    if len(seg) < QUOTE_NGRAM:
        return f" {' '.join(seg)} " in f" {teacher_text} "
    grams = [tuple(seg[i:i + QUOTE_NGRAM]) for i in range(len(seg) - QUOTE_NGRAM + 1)]
    hits = [g in teacher_grams for g in grams]
    if sum(hits) / len(hits) < QUOTE_COVERAGE_THRESHOLD:
        return False
    covered = [False] * len(seg)
    for i, h in enumerate(hits):
        if h:
            for k in range(i, i + QUOTE_NGRAM):
                covered[k] = True
    run = longest = 0
    for c in covered:
        run = 0 if c else run + 1
        longest = max(longest, run)
    return longest <= QUOTE_MAX_UNMATCHED_RUN


def _evidence_matches_teacher(evidence_item: str, teacher_text: str) -> bool:
    """Quote matching (validator v3).
    v1: bag-of-words overlap on first paragraphs only (accepted 45% of student sentences).
    v2: 4-gram coverage on complete tutor messages, but ellipsis segments were pooled,
        so a short fabricated segment ('real quote ... answer is 42') was never checked.
    v3: EVERY ellipsis-separated segment must match independently (short segments
        verbatim), and no segment may contain 2+ consecutive words absent from the
        tutor text. Known limit: a single substituted word can still pass."""
    segments = _split_quote_segments(evidence_item)
    if not segments:
        return False
    teacher_grams = _ngrams(teacher_text.split(), QUOTE_NGRAM)
    return all(_segment_matches(seg, teacher_text, teacher_grams) for seg in segments)


def validate_judge_output(parsed, episode_context: dict):
    """Returns (is_valid: bool, problems: list[str]). problems is empty iff valid."""
    problems = []

    if not isinstance(parsed, dict):
        return False, [f"Top-level response is a {type(parsed).__name__}, not a JSON object."]

    missing_factors = [f for f in FACTORS if f not in parsed]
    if missing_factors:
        problems.append(f"Missing required factors: {', '.join(missing_factors)}")

    teacher_text = _extract_teacher_text(episode_context)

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
