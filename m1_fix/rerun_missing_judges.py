"""
M1: rerun ONLY the judge calls listed in m1_fix/rerun_needed.csv, on the
EXISTING v3 conversations (no new tutoring). Same models, prompt, temperature
as the v3 run. Every attempt (original + repairs) is saved. Selection rule:
first attempt if valid, else earliest valid repair - never chosen by score.

Needs API keys in .env (MISTRAL_API_KEY, GROQ_API_KEY, COHERE_API_KEY).
Run from repo root:
    python3 m1_fix/rerun_missing_judges.py            # do the reruns
    python3 m1_fix/rerun_missing_judges.py --dry-run  # just list them
Then rebuild the summary:  python3 m1_fix/build_baseline_summary.py
"""
import csv, glob, json, os, sys, time, datetime
sys.path.insert(0, os.getcwd())
from utils.transcript_converter import load_raw_transcript, iter_episode_contexts
from utils.aggregation import aggregate
from judges.validation import VALIDATOR_VERSION

RAW_DIR = "swayam_pedagogy_v3/aryan_v3_handoff/raw"
EP_DIR = "swayam_pedagogy_v3_fix1/episodes"
LOG_DIR = "swayam_pedagogy_v3_fix1/rerun_attempts"
LOG_CSV = "m1_fix/rerun_log.csv"

def main():
    dry = "--dry-run" in sys.argv
    todo = list(csv.DictReader(open("m1_fix/rerun_needed.csv")))
    print(f"{len(todo)} judge calls to rerun")
    if dry:
        for t in todo: print(t["run_id"], t["episode_id"], t["judge"])
        return
    from dotenv import load_dotenv; load_dotenv()
    from judges import mistral_judge, groq_judge, cohere_judge
    mods = {"mistral": mistral_judge, "groq": groq_judge, "cohere": cohere_judge}
    ctx = {}
    for p in glob.glob(os.path.join(RAW_DIR, "*.json")):
        if "failed_runs" in p: continue
        d = load_raw_transcript(p)
        for c in iter_episode_contexts(d): ctx[(d["run_id"], c["episode_id"])] = c
    os.makedirs(LOG_DIR, exist_ok=True)
    new_log = not os.path.exists(LOG_CSV)
    with open(LOG_CSV, "a", newline="") as lf:
        w = csv.DictWriter(lf, fieldnames=["timestamp", "run_id", "episode_id", "judge", "attempts",
                                           "selected_attempt", "result", "attempt_log_file"])
        if new_log: w.writeheader()
        for t in todo:
            key = (t["run_id"], t["episode_id"]); j = t["judge"]
            ep_path = os.path.join(EP_DIR, f"{key[0]}__{key[1]}_pedagogy_scored.json")
            rec = json.load(open(ep_path))
            if j in rec.get("judge_results_selected", {}):
                print("already usable, skipping", key, j); continue
            attempts = []
            result = mods[j].score_episode(ctx[key], attempt_log=attempts)
            stamp = datetime.datetime.now().isoformat(timespec="seconds")
            log_file = os.path.join(LOG_DIR, f"{key[0]}__{key[1]}__{j}__{stamp.replace(':','')}.json")
            json.dump({"run_id": key[0], "episode_id": key[1], "judge": j, "timestamp": stamp,
                       "validator_version": VALIDATOR_VERSION,
                       "selection_rule": "first attempt if valid, else earliest valid repair; scores never consulted",
                       "selected_attempt": sel, "attempts": attempts, "returned": result},
                      open(log_file, "w"), indent=2)
            sel = next((a["attempt"] for a in attempts if a["valid"]), None)
            for a in attempts:
                a["selected"] = (a["attempt"] == sel)
            if sel is not None and "error" not in result:
                rec["judge_results_selected"][j] = result
                rec["selection"][j].update({"outcome": "recovered_by_rerun", "v2_valid": True,
                                            "selected_attempt": f"rerun_attempt_{sel}", "rerun_log": log_file})
                rec["aggregated"] = aggregate(rec["judge_results_selected"])
                rec["n_usable_judges"] = rec["aggregated"]["n_usable_judges"]
                rec["episode_status"] = "scored" if rec["n_usable_judges"] else "missing_eval"
                json.dump(rec, open(ep_path, "w"), indent=2)
                outcome = "recovered"
            else:
                rec["selection"][j].update({"outcome": "rerun_failed", "rerun_log": log_file})
                json.dump(rec, open(ep_path, "w"), indent=2)
                outcome = "still_missing"
            w.writerow({"timestamp": stamp, "run_id": key[0], "episode_id": key[1], "judge": j,
                        "attempts": len(attempts), "selected_attempt": sel or "", "result": outcome,
                        "attempt_log_file": log_file}); lf.flush()
            print(key, j, outcome)
            if j == "groq": time.sleep(20)   # stay under Groq free-tier tokens/minute

if __name__ == "__main__":
    main()
