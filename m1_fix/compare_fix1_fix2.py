"""M1: what changed from validator v2 (swayam_pedagogy_v3_fix1) to v3 (swayam_pedagogy_v3_fix2).
Writes m1_fix/v2_to_v3_changes.csv. Run from repo root: python3 m1_fix/compare_fix1_fix2.py"""
import csv, glob, json, os
rows = []
for f2 in sorted(glob.glob("swayam_pedagogy_v3_fix2/episodes/*.json")):
    a = json.load(open(os.path.join("swayam_pedagogy_v3_fix1/episodes", os.path.basename(f2)))); b = json.load(open(f2))
    for j in ("mistral", "groq", "cohere"):
        s1 = (a.get("selection") or {}).get(j); s2 = (b.get("selection") or {}).get(j)
        if s1 is None and s2 is None: continue
        o1 = (a.get("judge_results_selected") or {}).get(j); o2 = (b.get("judge_results_selected") or {}).get(j)
        if (o1 is None) != (o2 is None) or (o1 and o2 and o1 != o2):
            c1 = (a.get("aggregated") or {}).get("exploratory_composite"); c2 = (b.get("aggregated") or {}).get("exploratory_composite")
            rows.append({"run_id": b["run_id"], "episode_id": b["episode_id"], "judge": j,
                         "v2_outcome": s1["outcome"] if s1 else "", "v2_selected": s1.get("selected_attempt") if s1 else "",
                         "v3_outcome": s2["outcome"] if s2 else "", "v3_selected": s2.get("selected_attempt") if s2 else "",
                         "v2_usable_judges": a.get("n_usable_judges"), "v3_usable_judges": b.get("n_usable_judges"),
                         "v2_composite": c1, "v3_composite": c2})
with open("m1_fix/v2_to_v3_changes.csv", "w", newline="") as f:
    cols = ["run_id", "episode_id", "judge", "v2_outcome", "v2_selected", "v3_outcome", "v3_selected",
            "v2_usable_judges", "v3_usable_judges", "v2_composite", "v3_composite"]
    w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(rows)
print(len(rows), "judge selections changed"); [print(r) for r in rows]
