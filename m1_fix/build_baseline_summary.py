"""
M1: before/after aggregates with explicit denominators.
  before = original v3 summary (validator v1, failed evaluations scored 0)
  after  = swayam_pedagogy_v3_fix2 (validator v3, missing = null, excluded)
Writes m1_fix/baseline_summary.csv and m1_fix/episode_status.csv.
Run from repo root:  python3 m1_fix/build_baseline_summary.py
"""
import csv, glob, json, statistics
from collections import defaultdict, Counter

FACTORS = ["PCK", "Feedback", "Modeling", "Coaching", "Reflection", "Engagement"]
before = {(r["run_id"], r["episode_id"]): r for r in json.load(open("swayam_pedagogy_v3/pedagogy_scored_episodes_summary.json"))}
after = {}
for f in glob.glob("swayam_pedagogy_v3_fix2/episodes/*.json"):
    r = json.load(open(f)); after[(r["run_id"], r["episode_id"])] = r
assert set(before) == set(after), "episode sets differ between before and after"

def m(xs): return round(statistics.mean(xs), 2) if xs else None

rows = []
def add(group, key, keys):
    b = [before[k]["exploratory_composite"] for k in keys if "exploratory_composite" in before[k]]
    a_recs = [after[k] for k in keys]
    a = [r["aggregated"]["exploratory_composite"] for r in a_recs
         if r.get("aggregated") and r["aggregated"]["exploratory_composite"] is not None]
    st = Counter(r["episode_status"] for r in a_recs)
    nj = [r["n_usable_judges"] for r in a_recs if r["episode_status"] == "scored"]
    row = {"group_by": group, "group": key, "episodes_total": len(keys),
           "before_n_in_average": len(b), "before_zero_scores": sum(1 for x in b if x == 0),
           "before_mean_composite": m(b),
           "after_n_in_average": len(a), "after_mean_composite": m(a),
           "after_scored": st["scored"], "after_missing_eval": st["missing_eval"],
           "after_no_tutor_response": st["no_tutor_response"],
           "after_episodes_3_judges": nj.count(3), "after_episodes_2_judges": nj.count(2),
           "after_episodes_1_judge": nj.count(1)}
    for fac in FACTORS:
        vals = [r["aggregated"]["factor_scores"][fac]["mean"] for r in a_recs
                if r.get("aggregated") and r["aggregated"]["factor_scores"][fac]["mean"] is not None]
        row[f"after_{fac}_mean"] = m(vals); row[f"after_{fac}_n"] = len(vals)
    rows.append(row)

add("overall", "all", list(after))
for g, fn in (("tutor_provider", lambda r: r.get("tutor_provider")),
              ("student_model", lambda r: r.get("student_model")),
              ("question", lambda r: r.get("question_id") or r.get("episode_id"))):
    groups = defaultdict(list)
    for k, r in after.items(): groups[fn(r)].append(k)
    for key in sorted(groups, key=str): add(g, key, groups[key])

with open("m1_fix/baseline_summary.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
with open("m1_fix/episode_status.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["run_id", "episode_id", "tutor_provider", "student_model", "question_id",
        "episode_status", "n_usable_judges", "usable_judges", "before_composite", "after_composite"])
    for k in sorted(after):
        r = after[k]; agg = r.get("aggregated") or {}
        w.writerow([*k, r.get("tutor_provider"), r.get("student_model"), r.get("question_id"),
                    r["episode_status"], r["n_usable_judges"], "|".join(agg.get("usable_judges", [])),
                    before[k].get("exploratory_composite"), agg.get("exploratory_composite")])
for r in rows:
    if r["group_by"] in ("overall", "tutor_provider"):
        print({k: r[k] for k in ("group", "before_n_in_average", "before_zero_scores", "before_mean_composite",
              "after_n_in_average", "after_mean_composite", "after_missing_eval", "after_no_tutor_response",
              "after_episodes_3_judges", "after_episodes_2_judges", "after_episodes_1_judge")})
