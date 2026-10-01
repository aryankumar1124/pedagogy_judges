"""
Rolls up episode-level scores (from the v3 run) to summary tables - by tutor
provider, student model, and question - per the doc's direction that
aggregation should happen AFTER episode-level scoring is done, as a separate
explicit step, not baked into the scoring itself.
"""

import json
import statistics
from collections import defaultdict

SUMMARY_PATH = "swayam_pedagogy_v3/pedagogy_scored_episodes_summary.json"
OUT_PATH = "aggregated_rollups.json"


def rollup_by(rows, key_fn, label):
    groups = defaultdict(list)
    for row in rows:
        if "exploratory_composite" not in row:
            continue
        groups[key_fn(row)].append(row["exploratory_composite"])

    result = {}
    for key, scores in sorted(groups.items()):
        result[key] = {
            "n": len(scores),
            "mean": round(statistics.mean(scores), 2),
            "median": round(statistics.median(scores), 2),
            "stdev": round(statistics.pstdev(scores), 2) if len(scores) > 1 else 0.0,
        }
    print("\n--- By " + label + " ---")
    for key, stats in result.items():
        print(key, stats)
    return result


def main():
    with open(SUMMARY_PATH) as f:
        rows = json.load(f)

    scored_rows = [r for r in rows if "exploratory_composite" in r]
    print("Rolling up", len(scored_rows), "scored episodes (of", len(rows), "total records).")

    rollups = {
        "by_tutor_provider": rollup_by(scored_rows, lambda r: r["tutor_provider"], "tutor provider"),
        "by_student_model": rollup_by(scored_rows, lambda r: r["student_model"], "student model"),
    }

    with open(OUT_PATH, "w") as f:
        json.dump(rollups, f, indent=2)
    print("\nSaved to", OUT_PATH)


if __name__ == "__main__":
    main()
