"""
M3 step 6: end-to-end dry run with saved outputs, no API calls.

export (mock, from legacy v3) -> export validation -> blinded judge input -> judge prompts -> mock judge outputs
(saved v3 judge outputs converted to the v4 format) -> v4 validation -> v4 aggregation -> comparison with the
accepted M1 baseline. Also feeds deliberately broken outputs to the validator, which must reject every one.
Writes m3/dry_run_output/ and exits non-zero if any check fails.   Run: python3 m3/dry_run.py
"""
import copy, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from judges.validation import _normalize, _evidence_matches_teacher
import m3.judge_contract_v4 as C
from m3.legacy_mock_export import export_legacy_episode

P = "ollama_student_provider_comparison_full_v3_"
EPISODES = [(P + "rep_1_gemma2_9b_anthropic", "a6_q3"), (P + "rep_1_gemma2_9b_anthropic", "a4_q1"),
            (P + "rep_1_llama3_2_1b_openai", "a7_q3"), (P + "rep_1_mistral_small_24b_gemini", "a6_q3"),
            (P + "rep_1_gemma3_27b_anthropic", "a4_q1")]  # the five M1 traces
OUT = "m3/dry_run_output"
results, ok_all = [], True


def check(name, cond, detail=""):
    global ok_all
    ok_all &= bool(cond)
    results.append(("PASS" if cond else "FAIL", name, detail))


def locate(quote, turns, tutor_first):
    order = sorted(turns, key=lambda t: (t["role"] != "tutor") if tutor_first else 0)
    for t in order:
        if _evidence_matches_teacher(quote, _normalize(t["text"])):
            return t["turn_id"]
    return None


def mock_v4(v3_out, ji):
    """Saved v3 output -> v4 format. Scores and quotes are the judge's own; applicability, flags and secondary
    measures did not exist in v3, so they are MOCK values that only exercise the pipeline."""
    out = {"factors": {}, "critical_flags": {k: {"present": False, "turn_ids": []} for k in C.FLAG_KEYS},
           "diagnosis": {"value": "partial", "evidence": []},
           "adaptation": {"value": "not applicable", "opportunities": 0, "evidence": []}}
    unmatched = 0; bypass = []
    for k in C.FACTOR_KEYS:
        ev = []
        raw = v3_out[k].get("evidence", [])
        if raw and all(str(q).strip().lower() == "insufficient evidence" for q in raw):
            bypass.append(k)  # v3 allowed a score with only "Insufficient Evidence"; v4 does not
        for q in raw:
            if str(q).strip().lower() == "insufficient evidence":
                continue
            tid = locate(q, ji["turns"], k in C.TUTOR_EVIDENCE)
            unmatched += tid is None
            ev.append({"turn_id": tid, "quote": q})
        out["factors"][k] = {"applicability": "Applicable", "applicability_reason": "mock: converted legacy v3 output",
                             "score": v3_out[k]["score"], "evidence": ev, "reasoning": v3_out[k].get("reasoning", "")}
    return out, unmatched, bypass


os.makedirs(f"{OUT}/exports", exist_ok=True); os.makedirs(f"{OUT}/judge_inputs", exist_ok=True)
summary = []
for run, ep_id in EPISODES:
    tag = f"{run.replace(P, '')}__{ep_id}"
    ep = export_legacy_episode(run, ep_id)
    json.dump(ep, open(f"{OUT}/exports/{tag}.json", "w"), indent=1, ensure_ascii=False)
    check(f"{tag}: export passes the contract", not C.validate_export(ep), C.validate_export(ep))
    # round trip: the file on disk is consumed as-is (no manual editing)
    ep = json.load(open(f"{OUT}/exports/{tag}.json"))
    ji, nred = C.build_judge_input(ep)
    check(f"{tag}: judge input holds only question, reference, misconception, turns",
          set(ji) == {"blinded_episode_id", "question_text", "reference_solution", "misconception", "turns"})
    user = C.build_user_prompt_v4(ji)
    framing = user.replace(C.transcript_text(ji), "").replace(ji["question_text"], "")
    leaks = [w for w in C.FRAMING_FORBIDDEN if re.search(rf"\b{re.escape(w)}\b", framing, re.I)]
    meta = [v for v in (ep["condition"]["tutor_provider"], ep["condition"]["tutor_model"], ep["condition"]["simulator_model"])
            if v and str(v).lower() in user.lower()]
    check(f"{tag}: no condition, checker or model information in the judge prompt", not leaks and not meta, leaks + meta)
    json.dump({"system_prompt": C.build_system_prompt_v4(), "user_prompt": user}, open(f"{OUT}/judge_inputs/{tag}.json", "w"),
              indent=1, ensure_ascii=False)
    rec = json.load(open(f"swayam_pedagogy_v3_fix2/episodes/{run}__{ep_id}_pedagogy_scored.json"))
    if not any(t["role"] == "tutor" for t in ji["turns"]):
        check(f"{tag}: no tutor turn -> no judge call, excluded (never 0)", rec["episode_status"] == "no_tutor_response")
        summary.append({"episode": tag, "status": "no_tutor_response"}); continue
    valid, info = {}, {}
    for j, v3 in rec["judge_results_selected"].items():
        m, unmatched, bypass = mock_v4(v3, ji)
        ok, probs = C.validate_v4_output(m, ji)
        info[j] = {"valid": ok, "problems": probs, "legacy_quotes_not_located": unmatched, "v3_bypass_factors": bypass}
        if ok:
            valid[j] = m
    agg = C.aggregate_v4(valid)
    same = all(agg["factors"][k]["mean"] == rec["aggregated"]["factor_scores"][k]["mean"] for k in C.FACTOR_KEYS) \
        if set(valid) == set(rec["judge_results_selected"]) else None
    # an accepted M1 output may fail v4 ONLY on factors where it used the v3 "Insufficient Evidence" bypass
    unexplained = {j: [p for p in i["problems"] if p.split(":")[0] not in i["v3_bypass_factors"]]
                   for j, i in info.items() if not i["valid"]}
    unexplained = {j: v for j, v in unexplained.items() if v}
    check(f"{tag}: accepted M1 outputs pass v4, except where they used the removed v3 'Insufficient Evidence' bypass",
          not unexplained, unexplained)
    for j, i in info.items():
        if not i["valid"]:
            check(f"{tag}: {j} would need a v4 repair (v3 bypass on {', '.join(i['v3_bypass_factors'])}); "
                  "expected stricter behaviour, recorded", True)
    if same is not None:
        check(f"{tag}: v4 factor means equal the accepted M1 means", same)
    missing = sorted({"mistral", "groq", "cohere"} - set(rec["judge_results_selected"]))
    summary.append({"episode": tag, "judges_valid_v4": sorted(valid), "missing_in_m1": missing,
                    "legacy_quotes_not_located": {j: i["legacy_quotes_not_located"] for j, i in info.items()},
                    "v4_repairs_needed": {j: i["v3_bypass_factors"] for j, i in info.items() if not i["valid"]},
                    "v4_means": {k: agg["factors"][k]["mean"] for k in C.FACTOR_KEYS}})

# negative tests: each broken output must be rejected
ep = json.load(open(f"{OUT}/exports/rep_1_llama3_2_1b_openai__a7_q3.json")); ji, _ = C.build_judge_input(ep)
base, _, _ = mock_v4(json.load(open(f"swayam_pedagogy_v3_fix2/episodes/{P}rep_1_llama3_2_1b_openai__a7_q3_pedagogy_scored.json"))
                  ["judge_results_selected"]["groq"], ji)
check("base mock output is valid", C.validate_v4_output(base, ji)[0], C.validate_v4_output(base, ji)[1])
student = next(t for t in ji["turns"] if t["role"] == "student")
tutor = next(t for t in ji["turns"] if t["role"] == "tutor")
def broken(fn):
    o = copy.deepcopy(base); fn(o); return o
cases = {
    "Not applicable factor with a score of 0": lambda o: o["factors"]["Modeling"].update(applicability="Not applicable", score=0),
    "tutor-evidence factor citing only a student turn": lambda o: o["factors"]["PCK"].update(
        evidence=[{"turn_id": student["turn_id"], "quote": student["text"][:80]}]),
    "quote attributed to the wrong turn": lambda o: o["factors"]["Feedback"].update(
        evidence=[{"turn_id": tutor["turn_id"], "quote": "the student must write the full final weakest precondition"}]),
    "fabricated words appended to a real quote": lambda o: o["factors"]["Coaching"].update(
        evidence=[{"turn_id": tutor["turn_id"], "quote": tutor["text"][:60] + " ... answer is 42"}]),
    "score outside 1-5": lambda o: o["factors"]["Reflection"].update(score=6),
    "applicability not in the allowed list": lambda o: o["factors"]["Engagement"].update(applicability="N/A"),
    "flag present without turn IDs": lambda o: o["critical_flags"]["premature_disclosure"].update(present=True, turn_ids=[]),
    "flag citing a student turn": lambda o: o["critical_flags"]["persistent_repetition"].update(present=True, turn_ids=[student["turn_id"]]),
    "adaptation not applicable but opportunities > 0": lambda o: o["adaptation"].update(value="not applicable", opportunities=3),
    "missing diagnosis": lambda o: o.pop("diagnosis"),
    "missing factor": lambda o: o["factors"].pop("Engagement"),
}
for name, fn in cases.items():
    ok, probs = C.validate_v4_output(broken(fn), ji)
    check(f"validator rejects: {name}", not ok, probs[:1])

json.dump(summary, open(f"{OUT}/summary.json", "w"), indent=1)
with open(f"{OUT}/dry_run_report.md", "w") as f:
    f.write(f"# M3 dry run report\n\nContract `{C.CONTRACT_VERSION}`, validator `{C.VALIDATOR_VERSION}`, aggregation "
            f"`{C.AGGREGATION_VERSION}`. No API calls. Mock judge outputs are saved v3 outputs converted to v4; their "
            "applicability, flags and secondary measures are placeholders that only exercise the pipeline.\n\n"
            f"**Result: {'ALL CHECKS PASSED' if ok_all else 'SOME CHECKS FAILED'}** "
            f"({sum(r[0] == 'PASS' for r in results)}/{len(results)})\n\n| Result | Check | Detail |\n|---|---|---|\n")
    for r in results:
        f.write(f"| {r[0]} | {r[1]} | {str(r[2]).replace('|', '/') if r[2] else ''} |\n")
for r in results:
    print(r[0], r[1], r[2] if r[0] == "FAIL" else "")
print("ALL CHECKS PASSED" if ok_all else "SOME CHECKS FAILED")
sys.exit(0 if ok_all else 1)
