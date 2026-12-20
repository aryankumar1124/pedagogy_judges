"""
M1 step 6: rebuild the corrected baseline WITHOUT API calls, from
  (1) the original judge records   swayam_pedagogy_v3/pedagogy_scored_episodes/   (read-only)
  (2) the original conversations    swayam_pedagogy_v3/aryan_v3_handoff/raw/        (read-only)
  (3) the saved rerun attempts      swayam_pedagogy_v3_fix1/rerun_attempts/         (read-only)
using the CURRENT validator (judges/validation.py, v3) for every candidate.

Selection rule (score-blind), per episode x judge, candidates in this order:
  stored v3 attempt (the only attempt the original run kept), then rerun attempts 1, 2, 3.
  The first candidate that validates is selected. Scores are never consulted.
Output (new version, previous versions kept):
  swayam_pedagogy_v3_fix2/episodes/*.json   corrected episode records (validator v3)
  m1_fix/repair_audit.csv                   per episode x judge outcome
  m1_fix/rerun_needed.csv                   judge evaluations still missing
  m1_fix/unmatched_evidence.csv             quotes in SELECTED outputs (tutor-evidence factors) that are
                                            not found in tutor text; reported, selection unchanged
                                            (the validator requires at least one matching quote per factor)
Run from repo root:  python3 m1_fix/rebuild_corrected_baseline.py
"""
import csv, glob, json, os, re, sys
from collections import Counter
sys.path.insert(0, os.getcwd())
from utils.transcript_converter import load_raw_transcript, iter_episode_contexts
from judges.validation import validate_judge_output, VALIDATOR_VERSION, _evidence_matches_teacher, _extract_teacher_text
from rubrics.pedagogy_rubric import FACTORS
from utils.aggregation import aggregate, is_usable

SRC_DIR = "swayam_pedagogy_v3/pedagogy_scored_episodes"
RAW_DIR = "swayam_pedagogy_v3/aryan_v3_handoff/raw"
RERUN_DIR = "swayam_pedagogy_v3_fix1/rerun_attempts"
OUT_DIR = "swayam_pedagogy_v3_fix2/episodes"
VERSION = "v3_fix2"
JUDGES = ["mistral", "groq", "cohere"]


def parse(text):
    if not text:
        return None, "no output stored"
    t = re.sub(r"^```(?:json)?\s*|\s*```$", "", text.strip())
    try:
        return json.loads(t), None
    except json.JSONDecodeError as e:
        return None, f"not valid JSON: {e}"


def main():
    os.makedirs(OUT_DIR, exist_ok=True)
    ctx = {}
    for p in glob.glob(os.path.join(RAW_DIR, "*.json")):
        if "failed_runs" in p: continue
        d = load_raw_transcript(p)
        for c in iter_episode_contexts(d): ctx[(d["run_id"], c["episode_id"])] = c
    reruns = {}
    for f in sorted(glob.glob(os.path.join(RERUN_DIR, "*.json"))):
        log = json.load(open(f))
        reruns.setdefault((log["run_id"], log["episode_id"], log["judge"]), []).append((f, log))

    audit, missing, unmatched = [], [], []
    TUTOR_FACTORS = [f for f, d in FACTORS.items() if d.get("tutor_evidence_required")]
    for src in sorted(glob.glob(os.path.join(SRC_DIR, "*_pedagogy_scored.json"))):
        rec = json.load(open(src))
        key = (rec["run_id"], rec["episode_id"])
        new = {k: v for k, v in rec.items() if k not in ("judge_results", "aggregated")}
        new.update({"version": VERSION, "source_record": src, "validator_version": VALIDATOR_VERSION,
                    "original_aggregated": rec.get("aggregated")})
        if rec.get("tutor_turn_count", 0) == 0:
            new.update({"episode_status": "no_tutor_response", "judge_results_selected": {}, "selection": {},
                        "aggregated": None, "n_usable_judges": 0})
            json.dump(new, open(os.path.join(OUT_DIR, os.path.basename(src)), "w"), indent=2)
            continue
        c = ctx[key]
        selected, selection = {}, {}
        for j in JUDGES:
            out = (rec.get("judge_results") or {}).get(j)
            orig_status = "missing" if out is None else ("complete" if "error" not in out else out.get("status", "failed"))
            cands = []
            if out is not None:
                obj, err = (out, None) if "error" not in out else parse(out.get("raw_output"))
                cands.append(("stored_v3_attempt", src, obj, err))
            for f, log in reruns.get((key[0], key[1], j), []):
                for a in log["attempts"]:
                    obj, err = parse(a.get("raw_output"))
                    cands.append((f"rerun_attempt_{a['attempt']}", f, obj, err))
            chosen, tried = None, []
            for label, origin, obj, err in cands:
                if obj is None:
                    tried.append(f"{label}: {err}"); continue
                ok, probs = validate_judge_output(obj, c)
                if ok and is_usable(obj):
                    chosen = (label, origin, obj); break
                tried.append(f"{label}: {'; '.join(probs)[:300]}")
            n_unmatched = 0
            if chosen:
                selected[j] = chosen[2]
                teacher_text = _extract_teacher_text(c)
                for fac in TUTOR_FACTORS:
                    for q in chosen[2][fac]["evidence"]:
                        if "insufficient evidence" in str(q).lower():
                            continue
                        if not _evidence_matches_teacher(str(q), teacher_text):
                            n_unmatched += 1
                            unmatched.append({"run_id": key[0], "episode_id": key[1], "judge": j, "factor": fac,
                                              "quote": str(q)})
                outcome = ("valid_unchanged" if orig_status == "complete" and chosen[0] == "stored_v3_attempt"
                           else "recovered_by_revalidation" if chosen[0] == "stored_v3_attempt"
                           else "recovered_by_rerun")
            else:
                outcome = "missing"
                missing.append({"run_id": key[0], "episode_id": key[1], "judge": j,
                                "candidates_tried": len(cands), "reasons": " | ".join(tried)})
            selection[j] = {"original_status": orig_status, "outcome": outcome,
                            "selected_attempt": chosen[0] if chosen else None,
                            "selected_from": chosen[1] if chosen else None, "candidates_tried": len(cands),
                            "unmatched_tutor_quotes": n_unmatched}
            audit.append({"run_id": key[0], "episode_id": key[1], "judge": j,
                          "tutor_provider": rec.get("tutor_provider"), "student_model": rec.get("student_model"),
                          "question_id": rec.get("question_id"), "original_status": orig_status,
                          "candidates": len(cands), "selected_attempt": chosen[0] if chosen else "",
                          "outcome": outcome, "unmatched_tutor_quotes_in_selected": n_unmatched,
                          "rejected_candidates": " | ".join(tried),
                          "attempts_retained_in_v3": "final_only", "source_record": src})
        agg = aggregate(selected)
        new.update({"judge_results_selected": selected, "selection": selection, "aggregated": agg,
                    "n_usable_judges": agg["n_usable_judges"],
                    "episode_status": "scored" if agg["n_usable_judges"] else "missing_eval"})
        json.dump(new, open(os.path.join(OUT_DIR, os.path.basename(src)), "w"), indent=2)

    with open("m1_fix/unmatched_evidence.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["run_id", "episode_id", "judge", "factor", "quote"])
        w.writeheader(); w.writerows(unmatched)
    for path, rows in (("m1_fix/repair_audit.csv", audit), ("m1_fix/rerun_needed.csv", missing)):
        with open(path, "w", newline="") as f:
            if rows:
                w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
            else:
                f.write("run_id,episode_id,judge,candidates_tried,reasons\n")
    print("outcomes:", dict(Counter((r["judge"], r["outcome"]) for r in audit)))
    print("missing judge evaluations:", len(missing))
    print("unmatched quotes in selected outputs:", len(unmatched), "in",
          sum(1 for r in audit if r["unmatched_tutor_quotes_in_selected"]), "outputs")


if __name__ == "__main__":
    main()
