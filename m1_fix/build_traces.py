"""M1: rebuild m1_fix/trace_examples.md for five fixed episodes from the corrected records.
Run from repo root:  python3 m1_fix/build_traces.py"""
import json, os
P = "ollama_student_provider_comparison_full_v3_"
CASES = [
 ("All 3 judges valid, unchanged", P + "rep_1_gemma2_9b_anthropic", "a6_q3"),
 ("Judge recovered by v2 revalidation (later-paragraph evidence)", P + "rep_1_gemma2_9b_anthropic", "a4_q1"),
 ("Former artificial zero (all judges 'partial' in v1)", P + "rep_1_llama3_2_1b_openai", "a7_q3"),
 ("No tutor response (distinct status, excluded)", P + "rep_1_mistral_small_24b_gemini", "a6_q3"),
 ("Previously accepted output rejected by the stricter v2 quote check; rerun also failed", P + "rep_1_gemma3_27b_anthropic", "a4_q1"),
]
before = {(r["run_id"], r["episode_id"]): r for r in json.load(open("swayam_pedagogy_v3/pedagogy_scored_episodes_summary.json"))}
out = ["# M1 trace examples (Aryan's part; Swayam to verify question/transcript/checker fields)\n",
       "Each trace links a reported score to its complete raw record.\n",
       "- Raw conversation: `swayam_pedagogy_v3/aryan_v3_handoff/raw/<run_id>.json` (messages filtered by `episode_id`)",
       "- Original judge record (untouched): `swayam_pedagogy_v3/pedagogy_scored_episodes/<run_id>__<episode_id>_pedagogy_scored.json`",
       "- Corrected record: `swayam_pedagogy_v3_fix1/episodes/<same file name>`",
       "- Validation detail per judge: `m1_fix/repair_audit.csv`; rerun attempts: `m1_fix/rerun_log.csv`\n"]
for i, (title, run_id, ep) in enumerate(CASES, 1):
    r = json.load(open(f"swayam_pedagogy_v3_fix1/episodes/{run_id}__{ep}_pedagogy_scored.json"))
    agg = r.get("aggregated") or {}
    out += [f"## Trace {i}: {title}\n", f"- **run_id:** `{run_id}`", f"- **episode_id:** `{ep}`  ({r.get('question_title') or r.get('question_id') or ''})",
            f"- **Tutor / student / rep:** {r.get('tutor_provider')} / {r.get('student_model')} / {r.get('repetition')}",
            f"- **Tutor turns:** {r.get('tutor_turn_count')}  |  **checker outcome:** {r.get('outcome')} (correct={r.get('correctness_result')})  ← Swayam to confirm",
            f"- **Episode status (v2):** `{r['episode_status']}`  |  **usable judges:** {r['n_usable_judges']} {agg.get('usable_judges', '')}"]
    if r.get("selection"):
        out += ["\n| Judge | Original status | Outcome | Selected |", "|---|---|---|---|"]
        out += [f"| {j} | {s['original_status']} | {s['outcome']} | {s.get('selected_attempt') or '—'} |" for j, s in r["selection"].items()]
    if agg:
        js = agg.get("usable_judges", [])
        out += ["\n| Factor | " + " | ".join(js) + " | Mean | n |", "|---|" + "---|" * (len(js) + 2)]
        for fac, v in agg["factor_scores"].items():
            out.append(f"| {fac} | " + " | ".join(str(v['individual_scores'].get(j, '—')) for j in js) + f" | {v['mean']} | {v['n_judges']} |")
    b = before[(run_id, ep)].get("exploratory_composite", "N/A (excluded)")
    a = agg.get("exploratory_composite") if agg else "N/A (excluded)"
    out += [f"\n- **Composite before (v1):** {b}  →  **after (v2):** {a}",
            f"- **Aggregate contribution:** {'included in averages' if agg and agg.get('exploratory_composite') is not None else 'excluded from averages (not counted as 0)'}\n"]
open("m1_fix/trace_examples.md", "w").write("\n".join(out))
print("written")
