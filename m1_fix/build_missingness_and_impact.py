"""
M1: (a) missing judge evaluations by tutor, question and judge (Appendix C,
"Unexpected missingness"); (b) episodes whose judge input contained the
checker's verdict (newly found defect, with affected IDs).
Run from repo root:  python3 m1_fix/build_missingness_and_impact.py
"""
import csv, glob, json, os, sys
from collections import Counter
sys.path.insert(0, os.getcwd())
from utils.transcript_converter import load_raw_transcript, iter_episode_contexts

eps = [json.load(open(f)) for f in sorted(glob.glob("swayam_pedagogy_v3_fix2/episodes/*.json"))]
JUDGES = ["mistral", "groq", "cohere"]
rows = []
for dim in ("tutor_provider", "question_id", "student_model"):
    keys = sorted({str(e.get(dim) or e.get("episode_id")) for e in eps})
    for k in keys:
        sub = [e for e in eps if str(e.get(dim) or e.get("episode_id")) == k and e["episode_status"] != "no_tutor_response"]
        for j in JUDGES:
            missing = sum(1 for e in sub if j not in e.get("judge_results_selected", {}))
            rows.append({"group_by": dim, "group": k, "judge": j, "episodes_with_tutoring": len(sub),
                         "missing_evaluations": missing})
with open("m1_fix/missingness_by_group.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

ctx, term = {}, {}
for p in glob.glob("swayam_pedagogy_v3/aryan_v3_handoff/raw/*.json"):
    if "failed_runs" in p: continue
    d = load_raw_transcript(p)
    for c in iter_episode_contexts(d): ctx[(d["run_id"], c["episode_id"])] = c
    for ep in d["episodes"]: term[(d["run_id"], ep["episode_id"])] = ep.get("termination_reason")

# Count reconciliation: termination reason (Swayam's records) x episode status (Part 2)
recon = Counter((term[(e["run_id"], e["episode_id"])], e["episode_status"]) for e in eps)
with open("m1_fix/count_reconciliation.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["termination_reason", "part2_episode_status", "episodes"])
    for (t, s), n in sorted(recon.items()): w.writerow([t, s, n])
    w.writerow(["TOTAL", "", sum(recon.values())])
imp = []
for e in eps:
    if e["episode_status"] == "no_tutor_response": continue
    c = ctx[(e["run_id"], e["episode_id"])]
    ref = c["reference"]
    verdict = "incorrect" if "Final outcome: incorrect" in ref else ("correct" if "Final outcome: correct" in ref else "none")
    tr = term[(e["run_id"], e["episode_id"])]
    if verdict == "incorrect" and tr in ("parse_error", "timeout", "provider_error"):
        status = "affected_interrupted_episode_labelled_incorrect"
    elif verdict == "incorrect":
        status = "potentially_affected_pending_M6_relabel"
    else:
        status = "verdict_matches_checker_acceptance"
    imp.append({"run_id": e["run_id"], "episode_id": e["episode_id"], "termination_reason": tr,
                "tutor_provider": e.get("tutor_provider"),
                "student_model": e.get("student_model"), "checker_verdict_shown_to_judges": verdict,
                "checker_outcome": e.get("outcome"), "n_usable_judges": e["n_usable_judges"], "status": status})
with open("m1_fix/checker_verdict_affected.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(imp[0])); w.writeheader(); w.writerows(imp)

print("missing by tutor:", {r["group"]+"/"+r["judge"]: r["missing_evaluations"] for r in rows if r["group_by"]=="tutor_provider" and r["missing_evaluations"]})
print("missing by question:", {r["group"]+"/"+r["judge"]: r["missing_evaluations"] for r in rows if r["group_by"]=="question_id" and r["missing_evaluations"]})
print("missing by student:", {r["group"]+"/"+r["judge"]: r["missing_evaluations"] for r in rows if r["group_by"]=="student_model" and r["missing_evaluations"]})
print("impact:", Counter(r["status"] for r in imp)); print("recon:", dict(recon)); print("verdict shown:", Counter(r["checker_verdict_shown_to_judges"] for r in imp), Counter(r["checker_outcome"] for r in imp))
