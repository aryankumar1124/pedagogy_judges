"""
M2 step 5: human-rating workload estimate from the M4, M6, M7 and M8 sample plans.
Minutes per item are ASSUMPTIONS (no timing data exists from the earlier ratings).
Edit ASSUME and rerun:  python3 m2/rater_hours_estimate.py
"""
import csv
# (low, mid, high) minutes per item for ONE rater
ASSUME = {
    "pedagogy_episode": (15, 20, 30),        # read full dialogue, 6 factors + applicability + 4 critical flags + evidence
    "correctness_response": (1, 2, 4),       # judge one initial/terminal response against the reference
    "intermediate_response": (2, 3, 5),      # audit one mid-dialogue response
    "adjudication_item": (5, 10, 15),        # adjudicator resolves one disagreeing item
    "sequence_episode": (20, 30, 45),        # M8 trajectory codebook, per episode, per coder
}
ADJ_SHARE = {"pedagogy": 0.30, "correctness": 0.15}  # assumed share of items needing adjudication
ROWS = [
  # milestone, task, who, items, raters, kind, adjudication_kind
  ("M4", "Pilot pedagogy calibration (18 dev episodes)", "pedagogy raters", 18, 2, "pedagogy_episode", "pedagogy"),
  ("M4", "Pilot correctness calibration (18 episodes x initial+terminal)", "content raters", 36, 2, "correctness_response", "correctness"),
  ("M6", "Initial + terminal responses, existing v3 + new (upper bound before dedup)", "content raters", 1674, 2, "correctness_response", "correctness"),
  ("M6", "Intermediate-response audit (stratified sample)", "content raters", 60, 2, "intermediate_response", None),
  ("M7", "Held-out pedagogy validation (main study)", "pedagogy raters", 120, 2, "pedagogy_episode", "pedagogy"),
  ("M7", "Bridge sample for existing v3 comparisons (only if v3 is reported)", "pedagogy raters", 45, 2, "pedagogy_episode", "pedagogy"),
  ("M8", "Sequence codebook on human-rated episodes (students, not raters)", "Aryan + Swayam", 36, 2, "sequence_episode", None),
]
out = []
for ms, task, who, n, r, kind, adj in ROWS:
    lo, mid, hi = (n * r * m / 60 for m in ASSUME[kind])
    a_lo = a_mid = a_hi = 0.0
    if adj:
        k = n * ADJ_SHARE[adj]
        a_lo, a_mid, a_hi = (k * m / 60 for m in ASSUME["adjudication_item"])
    out.append({"milestone": ms, "task": task, "who": who, "items": n, "raters": r,
                "min_per_item_low_mid_high": "/".join(map(str, ASSUME[kind])),
                "rating_hours_low": round(lo, 1), "rating_hours_mid": round(mid, 1), "rating_hours_high": round(hi, 1),
                "adjudicator_hours_mid": round(a_mid, 1),
                "hours_per_rater_mid": round(mid / r, 1)})
with open("m2/rater_hours_estimate.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
for o in out:
    print(f"{o['milestone']} | {o['task'][:55]:55} | per rater {o['hours_per_rater_mid']:>6} h (mid) | total {o['rating_hours_low']}-{o['rating_hours_high']} h | adj {o['adjudicator_hours_mid']} h")
core = [o for o in out if "Bridge" not in o["task"] and o["milestone"] != "M8"]
ped = [o for o in core if o["who"] == "pedagogy raters"]; con = [o for o in core if o["who"] == "content raters"]
print("pedagogy per rater mid:", round(sum(o["hours_per_rater_mid"] for o in ped), 1),
      "| content per rater mid:", round(sum(o["hours_per_rater_mid"] for o in con), 1),
      "| adjudicator mid:", round(sum(o["adjudicator_hours_mid"] for o in core), 1))
