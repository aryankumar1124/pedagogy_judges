"""
Builds the machine-readable validation report (doc-required deliverable):
complete/partial/failed counts for every judge, at both the episode and
judge level, across the full v3 dataset run.
"""

import json
import glob

SUMMARY_PATH = "swayam_pedagogy_v3/pedagogy_scored_episodes_summary.json"
OUT_PATH = "validation_report.json"


def main():
    with open(SUMMARY_PATH) as f:
        summary = json.load(f)

    judge_counts = {"mistral": {"complete": 0, "partial": 0, "failed": 0},
                    "groq": {"complete": 0, "partial": 0, "failed": 0},
                    "cohere": {"complete": 0, "partial": 0, "failed": 0}}

    na_count = 0
    hard_fail_count = 0
    scored_count = 0

    for row in summary:
        if row.get("pedagogy") == "N/A - no tutor behavior observed":
            na_count += 1
            continue
        if "error" in row:
            hard_fail_count += 1
            continue
        scored_count += 1
        status = row.get("judge_status", {})
        for judge_name in judge_counts:
            s = status.get(judge_name)
            if s == "complete":
                judge_counts[judge_name]["complete"] += 1
            elif s == "partial":
                judge_counts[judge_name]["partial"] += 1
            else:
                judge_counts[judge_name]["failed"] += 1

    report = {
        "total_episode_records": len(summary),
        "scored_episodes": scored_count,
        "na_episodes_zero_tutor_turns": na_count,
        "hard_failed_episodes": hard_fail_count,
        "judge_status_counts": judge_counts,
    }

    with open(OUT_PATH, "w") as f:
        json.dump(report, f, indent=2)

    print(json.dumps(report, indent=2))
    print("\nSaved to", OUT_PATH)


if __name__ == "__main__":
    main()
