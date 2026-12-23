"""
M2 step 5 (joint): human-rating workload from the M4, M6 and M7 sample plans, for two qualified raters who cover
both correctness and pedagogy (allowed by the plan) plus one adjudicator.
Minutes per item are ASSUMPTIONS: no timing data exists from earlier ratings. The M4 pilot measures real times.
Run:  python3 m2/rater_hours_estimate.py   (writes m2/rater_hours_estimate.csv)
"""
import csv

MIN = {  # (low, mid, high) minutes per item for ONE rater
    "pedagogy_episode": (15, 20, 30),     # full dialogue: 6 factors + applicability + critical flags + evidence
    "correctness_response": (1, 2, 4),    # one initial or terminal response against the reference
    "intermediate_response": (2, 3, 5),   # one mid-dialogue response (M6 audit)
    "adjudication_item": (5, 10, 15),     # adjudicator resolves one disagreeing item
}
ADJ_SHARE = {"pedagogy_episode": 0.30, "correctness_response": 0.15}  # assumed share needing adjudication

# Each task: (milestone, task, kind, items, share of items each rater scores)
# share 1.0 = both raters score every item (fully independent double rating, as the plan specifies).
SCENARIOS = {
  "A_plan_as_written": [
    ("M4", "Pilot pedagogy calibration (18 development episodes)", "pedagogy_episode", 18, 1.0),
    ("M4", "Pilot correctness calibration (18 episodes x initial + terminal)", "correctness_response", 36, 1.0),
    ("M6", "Initial + terminal responses, 405 existing + 432 new (plan upper bound)", "correctness_response", 1674, 1.0),
    ("M6", "Intermediate-response audit (stratified random sample)", "intermediate_response", 60, 1.0),
    ("M7", "Held-out pedagogy validation (20 blocks x 6 conditions)", "pedagogy_episode", 120, 1.0),
    ("M7", "Bridge sample for existing v3 comparisons", "pedagogy_episode", 45, 1.0),
  ],
  "B_plan_with_deduplication": [
    ("M4", "Pilot pedagogy calibration (18 development episodes)", "pedagogy_episode", 18, 1.0),
    ("M4", "Pilot correctness calibration (18 episodes x initial + terminal)", "correctness_response", 36, 1.0),
    # New episodes start from 24 seeded responses already verified by an expert in M3, so only terminal
    # responses of the 432 new episodes need rating; existing v3 keeps initial + terminal (810, upper bound).
    ("M6", "Terminal responses of 432 new episodes + 810 existing v3 initial/terminal", "correctness_response", 1242, 1.0),
    ("M6", "Intermediate-response audit (stratified random sample)", "intermediate_response", 60, 1.0),
    ("M7", "Held-out pedagogy validation (20 blocks x 6 conditions)", "pedagogy_episode", 120, 1.0),
    ("M7", "Bridge sample for existing v3 comparisons", "pedagogy_episode", 45, 1.0),
  ],
  "C_reduced_needs_approval": [
    ("M4", "Pilot pedagogy calibration (18 development episodes)", "pedagogy_episode", 18, 1.0),
    ("M4", "Pilot correctness calibration (18 episodes x initial + terminal)", "correctness_response", 36, 1.0),
    # Split the 432 new terminal responses + a stratified 120-response sample of existing v3 between the two raters,
    # with 30% double-rated for agreement: each rater scores 65% of items.
    ("M6", "432 new terminal + 120 sampled existing v3 responses; split, 30% double-rated", "correctness_response", 552, 0.65),
    ("M6", "Intermediate-response audit (stratified random sample)", "intermediate_response", 60, 1.0),
    ("M7", "Held-out pedagogy validation (20 blocks x 6 conditions); no bridge sample", "pedagogy_episode", 120, 1.0),
  ],
}

rows, totals = [], {}
for sc, tasks in SCENARIOS.items():
    per_rater = [0.0, 0.0, 0.0]; adj = [0.0, 0.0, 0.0]
    for ms, task, kind, n, share in tasks:
        r = [n * share * m / 60 for m in MIN[kind]]
        # adjudication applies only to double-rated items
        dbl = n if share == 1.0 else n * (2 * share - 1)
        a = [dbl * ADJ_SHARE.get(kind, 0) * m / 60 for m in MIN["adjudication_item"]]
        per_rater = [p + x for p, x in zip(per_rater, r)]; adj = [p + x for p, x in zip(adj, a)]
        rows.append({"scenario": sc, "milestone": ms, "task": task, "items": n,
                     "share_scored_by_each_rater": share, "min_per_item_low_mid_high": "/".join(map(str, MIN[kind])),
                     "hours_per_rater_low": round(r[0], 1), "hours_per_rater_mid": round(r[1], 1),
                     "hours_per_rater_high": round(r[2], 1), "adjudicator_hours_mid": round(a[1], 1)})
    totals[sc] = (per_rater, adj)
    rows.append({"scenario": sc, "milestone": "TOTAL", "task": "Per rater (2 raters) and adjudicator", "items": "",
                 "share_scored_by_each_rater": "", "min_per_item_low_mid_high": "",
                 "hours_per_rater_low": round(per_rater[0], 1), "hours_per_rater_mid": round(per_rater[1], 1),
                 "hours_per_rater_high": round(per_rater[2], 1), "adjudicator_hours_mid": round(adj[1], 1)})

with open("m2/rater_hours_estimate.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
for sc, (p, a) in totals.items():
    print(f"{sc:28} per rater {p[0]:.1f}-{p[2]:.1f} h (mid {p[1]:.1f}) | adjudicator {a[0]:.1f}-{a[2]:.1f} h (mid {a[1]:.1f})")
