"""
Converts a raw transcript JSON (from the teacher-student simulation experiment)
into per-EPISODE judge inputs. Each parent conversation spans multiple episodes
(assignment questions); every episode is scored independently, and every judge
input carries the problem statement and a reference/checking rubric alongside
the transcript - a judge should never have to guess the task from dialogue
fragments alone.
"""

import json


def load_raw_transcript(path: str) -> dict:
    with open(path, "r") as f:
        return json.load(f)


def _format_reference(episode: dict) -> str:
    """Builds a concise reference block from the episode's deterministic checker,
    so judges have something authoritative to compare the tutor's explanation
    against instead of reconstructing correctness themselves."""
    checker = episode.get("checker") or {}
    results = episode.get("checker_results") or []

    lines = [f"Checker: {checker.get('name', 'unknown')}"]
    if results:
        last = results[-1]  # final attempt's checker result for this episode
        if last.get("reason"):
            lines.append(f"Grading rationale: {last['reason']}")
        if last.get("matched_elements"):
            lines.append("Required elements correctly addressed: " + "; ".join(last["matched_elements"]))
        if last.get("missing_elements"):
            lines.append("Required elements missing or incorrect: " + "; ".join(last["missing_elements"]))
    if episode.get("correctness_result") is not None:
        lines.append(f"Final outcome: {'correct' if episode['correctness_result'] else 'incorrect'} "
                      f"({episode.get('outcome', 'unknown')})")

    return "\n".join(lines)


def get_episode_context(data: dict, episode_id: str) -> dict:
    """Returns the problem statement, reference/checking rubric, and transcript
    text for exactly ONE episode - filtered strictly by episode_id so no
    messages from neighboring episodes leak in."""
    episode = next((e for e in data["episodes"] if e["episode_id"] == episode_id), None)
    if episode is None:
        raise ValueError(f"episode_id {episode_id!r} not found")

    messages = [m for m in data["messages"] if m.get("episode_id") == episode_id]
    messages.sort(key=lambda m: m["episode_message_index"])

    lines = []
    for m in messages:
        speaker = "Teacher" if m.get("role") == "teacher" else "Student"
        content = (m.get("content") or "").strip()
        if content:
            lines.append(f"{speaker}: {content}")

    tutor_turn_count = sum(1 for m in messages if m.get("role") == "teacher")
    # Full, unsplit tutor messages (M1 fix): the evidence validator must check
    # quotes against COMPLETE tutor messages, including later paragraphs.
    teacher_messages = [(m.get("content") or "").strip() for m in messages
                        if m.get("role") == "teacher" and (m.get("content") or "").strip()]
    student_messages = [(m.get("content") or "").strip() for m in messages
                        if m.get("role") != "teacher" and (m.get("content") or "").strip()]

    return {
        "episode_id": episode_id,
        "assignment_id": episode.get("assignment_id"),
        "question_id": episode.get("question_id"),
        "question_title": episode.get("question_title"),
        "problem_statement": (episode.get("prompt") or "").strip(),
        "reference": _format_reference(episode),
        "transcript_text": "\n\n".join(lines),
        "teacher_messages": teacher_messages,
        "student_messages": student_messages,
        "tutor_turn_count": tutor_turn_count,
        "message_count": len(messages),
        "outcome": episode.get("outcome"),
        "correctness_result": episode.get("correctness_result"),
    }


def iter_episode_contexts(data: dict):
    """Yields get_episode_context(...) for every episode in the conversation, in order."""
    for episode in data["episodes"]:
        yield get_episode_context(data, episode["episode_id"])


def build_metadata_summary(data: dict) -> dict:
    """Pulls the ground-truth context worth cross-checking judge scores against."""
    return {
        "run_id": data.get("run_id"),
        "repetition": data.get("repetition"),
        "student_model": data.get("student_model"),
        "tutor_provider": data.get("tutor_provider"),
        "tutor_model": data.get("tutor_model"),
        "episode_count": data.get("episode_count"),
        "termination_reason": data.get("termination_reason"),
        "questions": [
            {
                "assignment_id": e.get("assignment_id"),
                "question_id": e.get("question_id"),
                "question_title": e.get("question_title"),
            }
            for e in data.get("episodes", [])
        ],
    }


if __name__ == "__main__":
    import sys
    path = sys.argv[1]
    data = load_raw_transcript(path)
    print("=== METADATA ===")
    print(json.dumps(build_metadata_summary(data), indent=2))
    for ctx in iter_episode_contexts(data):
        print(f"\n=== EPISODE {ctx['episode_id']} — {ctx['question_title']} ===")
        print(f"tutor turns: {ctx['tutor_turn_count']} | outcome: {ctx['outcome']}")
        print("--- problem statement ---")
        print(ctx["problem_statement"][:300])
        print("--- reference ---")
        print(ctx["reference"])
        print("--- transcript (first 300 chars) ---")
        print(ctx["transcript_text"][:300])
