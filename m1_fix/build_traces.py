"""
M1 step 6: five end-to-end traces for JOINT verification (Aryan + Swayam), from the original
records to the corrected baseline (validator v3, swayam_pedagogy_v3_fix2). For each trace:
question -> full transcript (written to m1_fix/traces/) -> checker result -> candidate judge outputs
-> selected output -> factor scores -> aggregate contribution. No API calls.
Run from repo root:  python3 m1_fix/build_traces.py
"""
import hashlib, json, os, sys
sys.path.insert(0, os.getcwd())
from utils.transcript_converter import load_raw_transcript, iter_episode_contexts

P = "ollama_student_provider_comparison_full_v3_"
CASES = [
 ("All 3 judges valid, unchanged (also Swayam's checker false-negative example)", P + "rep_1_gemma2_9b_anthropic", "a6_q3"),
 ("Judge recovered by revalidation (later-paragraph evidence)", P + "rep_1_gemma2_9b_anthropic", "a4_q1"),
 ("Former artificial zero; all three recovery paths", P + "rep_1_llama3_2_1b_openai", "a7_q3"),
 ("No tutor response (distinct status, excluded)", P + "rep_1_mistral_small_24b_gemini", "a6_q3"),
 ("Accepted in v1, rejected by stricter quote check; rerun also failed", P + "rep_1_gemma3_27b_anthropic", "a4_q1"),
]
os.makedirs("m1_fix/traces", exist_ok=True)
summary = {(r["run_id"], r["episode_id"]): r for r in json.load(open("swayam_pedagogy_v3/pedagogy_scored_episodes_summary.json"))}
out = ["# M1 traces for joint verification (Aryan + Swayam)\n",
       "Corrected baseline: `swayam_pedagogy_v3_fix2` (validator v3). Original records are untouched.",
       "Each trace has a full transcript file in `m1_fix/traces/`. **Swayam:** please confirm the question, transcript,",
       "and checker fields; **Aryan:** judge selection, factor scores and aggregate contribution.\n",
       "Personal review (reviewer names and dates) is recorded by hand in `m1_fix/trace_review_record.md`.\n",
       "| # | run_id / episode |", "|---|---|"]
out += [f"| {i} | `{r.replace(P, '')}` / `{e}` |" for i, (_, r, e) in enumerate(CASES, 1)]
for i, (title, run_id, ep) in enumerate(CASES, 1):
    raw_path = f"swayam_pedagogy_v3/aryan_v3_handoff/raw/{run_id}.json"
    data = load_raw_transcript(raw_path)
    episode = next(e for e in data["episodes"] if e["episode_id"] == ep)
    ctx = next(c for c in iter_episode_contexts(data) if c["episode_id"] == ep)
    msgs = sorted((m for m in data["messages"] if m.get("episode_id") == ep), key=lambda m: m["episode_message_index"])
    tpath = f"m1_fix/traces/trace_{i}_{ep}_transcript.md"
    with open(tpath, "w") as f:
        f.write(f"# Trace {i} transcript: {run_id} / {ep}\n\n## Question\n\n{ctx['problem_statement']}\n\n## Conversation ({len(msgs)} messages)\n\n")
        for m in msgs:
            f.write(f"### [{m['episode_message_index']}] {m['role'].upper()} (attempt {m.get('attempt_number', '')})\n\n{(m.get('content') or '').strip()}\n\n")
    th = hashlib.sha256(ctx["transcript_text"].encode()).hexdigest()[:16]
    rec = json.load(open(f"swayam_pedagogy_v3_fix2/episodes/{run_id}__{ep}_pedagogy_scored.json"))
    agg = rec.get("aggregated") or {}
    cres = episode.get("checker_results") or []
    last = cres[-1] if cres else {}
    out += [f"\n## Trace {i}: {title}\n",
            f"- **Record:** `{run_id}` / `{ep}` · tutor {data.get('tutor_provider')} ({data.get('tutor_model')}) · student {data.get('student_model')} · rep {data.get('repetition')}",
            f"- **Question:** {ctx.get('question_title')} — full text and transcript in `{tpath}`",
            f"- **Transcript:** {len(msgs)} messages, {ctx['tutor_turn_count']} tutor turns, {len(ctx['transcript_text'].split())} words · sha256[:16] of judge input `{th}`",
            f"- **Checker:** {len(cres)} decisions recorded · termination `{episode.get('termination_reason')}` · outcome `{episode.get('outcome')}` · correct={episode.get('correctness_result')}",
            f"- **Last checker reason:** {str(last.get('reason', '—'))[:300]}",
            f"- **Episode status:** `{rec['episode_status']}` · usable judges {rec['n_usable_judges']} {agg.get('usable_judges', '')}"]
    if rec.get("selection"):
        out += ["\n| Judge | Original status | Candidates tried | Selected | Outcome |", "|---|---|---|---|---|"]
        out += [f"| {j} | {s['original_status']} | {s['candidates_tried']} | {s['selected_attempt'] or '—'} | {s['outcome']} |"
                for j, s in rec["selection"].items()]
    if agg:
        js = agg["usable_judges"]
        out += ["\n| Factor | " + " | ".join(js) + " | Mean | n |", "|---|" + "---|" * (len(js) + 2)]
        out += [f"| {fac} | " + " | ".join(str(v['individual_scores'].get(j, '—')) for j in js) + f" | {v['mean']} | {v['n_judges']} |"
                for fac, v in agg["factor_scores"].items()]
    b = summary[(run_id, ep)].get("exploratory_composite", "N/A (excluded)")
    a = agg.get("exploratory_composite") if agg else "N/A (excluded)"
    out += [f"\n- **Composite:** original (v1) {b} → corrected (v3) {a}",
            f"- **Aggregate contribution:** {'included in all averages that contain this episode' if a not in (None, 'N/A (excluded)') else 'excluded from averages (never counted as 0)'}"]
open("m1_fix/trace_examples.md", "w").write("\n".join(out) + "\n")
print("written; transcripts:", sorted(os.listdir("m1_fix/traces")))
