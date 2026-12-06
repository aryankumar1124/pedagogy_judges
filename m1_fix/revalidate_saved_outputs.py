"""
M1 step 4/5: revalidate every SAVED judge output with validator v2, select a
usable output with a fixed rule, and rebuild episode records with missing
(null) handling. No API calls. Originals are read-only.

Selection rule (fixed, score-blind):
  original output if valid under v2, else earliest valid repair attempt.
  LIMITATION: the v3 run stored only ONE attempt per judge - the accepted
  output for 'complete' judges, the LAST attempt for 'partial' judges.
  Earlier attempts were not retained, so the rule is applied to the single
  stored attempt and this is recorded per row (attempts_retained=final_only).

Run from repo root:  python3 m1_fix/revalidate_saved_outputs.py
"""
import csv, glob, json, os, re, sys
sys.path.insert(0, os.getcwd())
from utils.transcript_converter import load_raw_transcript, iter_episode_contexts
from judges.validation import validate_judge_output, VALIDATOR_VERSION
from utils.aggregation import aggregate, is_usable

SRC_DIR = "swayam_pedagogy_v3/pedagogy_scored_episodes"
RAW_DIR = "swayam_pedagogy_v3/aryan_v3_handoff/raw"
OUT_DIR = "swayam_pedagogy_v3_fix1/episodes"
AUDIT = "m1_fix/repair_audit.csv"
RERUN = "m1_fix/rerun_needed.csv"
JUDGES = ["mistral", "groq", "cohere"]


def parse_raw(text):
    if not text:
        return None, "no raw output stored"
    t = text.strip()
    t = re.sub(r"^```(?:json)?\s*|\s*```$", "", t)
    try:
        return json.loads(t), None
    except json.JSONDecodeError as e:
        return None, f"not valid JSON: {e}"


def main():
    if os.path.exists("m1_fix/rerun_log.csv") and "--force" not in sys.argv:
        raise SystemExit("Reruns already merged into swayam_pedagogy_v3_fix1/episodes; re-running this "
                         "would overwrite them. Use --force only if you intend to redo the reruns too.")
    os.makedirs(OUT_DIR, exist_ok=True)
    contexts = {}
    for path in glob.glob(os.path.join(RAW_DIR, "*.json")):
        if "failed_runs" in path:
            continue
        data = load_raw_transcript(path)
        for ctx in iter_episode_contexts(data):
            contexts[(data["run_id"], ctx["episode_id"])] = ctx

    audit_rows, rerun_rows = [], []
    for src in sorted(glob.glob(os.path.join(SRC_DIR, "*_pedagogy_scored.json"))):
        rec = json.load(open(src))
        key = (rec["run_id"], rec["episode_id"])
        ctx = contexts.get(key)
        new = {k: v for k, v in rec.items() if k not in ("judge_results", "aggregated")}
        new.update({"source_record": src, "validator_version": VALIDATOR_VERSION,
                    "original_aggregated": rec.get("aggregated")})

        if rec.get("tutor_turn_count", 0) == 0:
            new.update({"episode_status": "no_tutor_response", "judge_results_selected": {},
                        "aggregated": None, "n_usable_judges": 0})
            json.dump(new, open(os.path.join(OUT_DIR, os.path.basename(src)), "w"), indent=2)
            continue
        if ctx is None:
            raise SystemExit(f"No raw transcript for {key}")

        selected, selection = {}, {}
        for j in JUDGES:
            out = (rec.get("judge_results") or {}).get(j)
            orig_status = "missing" if out is None else ("complete" if "error" not in out else out.get("status", "failed"))
            orig_problems = "" if not isinstance(out, dict) else "; ".join(out.get("problems", []) or [])
            if out is None:
                candidate, perr = None, "judge not present in record"
            elif "error" not in out:
                candidate, perr = out, None
            else:
                candidate, perr = parse_raw(out.get("raw_output"))
            if candidate is not None:
                ok, probs = validate_judge_output(candidate, ctx)
            else:
                ok, probs = False, [perr]
            usable = ok and is_usable(candidate)
            if usable:
                selected[j] = candidate
            if orig_status == "complete" and usable:
                outcome = "valid_unchanged"
            elif usable:
                outcome = "recovered_by_revalidation"
            else:
                outcome = "still_unusable_rerun_needed"
            selection[j] = {"original_status": orig_status, "v2_valid": usable, "outcome": outcome,
                            "selected_attempt": "stored_attempt" if usable else None}
            audit_rows.append({
                "run_id": rec["run_id"], "episode_id": rec["episode_id"], "judge": j,
                "tutor_provider": rec.get("tutor_provider"), "student_model": rec.get("student_model"),
                "original_status": orig_status, "original_problems_v1": orig_problems,
                "v2_valid": usable, "v2_problems": "; ".join(probs),
                "outcome": outcome, "selected_attempt": "stored_attempt" if usable else "",
                "attempts_retained": "final_only", "source_record": src})
            if not usable:
                rerun_rows.append({"run_id": rec["run_id"], "episode_id": rec["episode_id"], "judge": j,
                                   "reason": "; ".join(probs)})

        agg = aggregate(selected)
        new.update({"judge_results_selected": selected, "selection": selection, "aggregated": agg,
                    "n_usable_judges": agg["n_usable_judges"],
                    "episode_status": "scored" if agg["n_usable_judges"] else "missing_eval"})
        json.dump(new, open(os.path.join(OUT_DIR, os.path.basename(src)), "w"), indent=2)

    for path, rows in ((AUDIT, audit_rows), (RERUN, rerun_rows)):
        with open(path, "w", newline="") as f:
            if rows:
                w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
                w.writeheader(); w.writerows(rows)
    from collections import Counter
    print("judge outcomes:", Counter((r["judge"], r["outcome"]) for r in audit_rows))
    print("reruns needed:", len(rerun_rows))


if __name__ == "__main__":
    main()
