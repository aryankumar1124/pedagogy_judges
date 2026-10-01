"""
Builds the calibration report for PCK and Modeling (a doc-required deliverable,
distinct from the raw agreement stats) - pulls actual example judge
explanations alongside the human rater's note, for both a well-aligned and a
poorly-aligned example, so a reader can see WHY judges agree or disagree, not
just the numbers.
"""

import csv
import json

FACTORS_OF_INTEREST = ["PCK", "Modeling"]


def load_human_csv(path):
    with open(path) as f:
        rows = list(csv.DictReader(f))
    return {r["episode_code"]: r for r in rows}


def main():
    friend_val = load_human_csv("/Users/mac/.claude/uploads/588649d2-253c-4aa9-8f2f-fb386bf12b51/1e6ac5a8-rating_sheet_validation_friend_FINAL.csv")
    prof_val = load_human_csv("/Users/mac/.claude/uploads/588649d2-253c-4aa9-8f2f-fb386bf12b51/f2b95f4b-rating_sheet_validation_REVISED.csv")

    with open("human_validation_judge_scores.json") as f:
        judge_scores = json.load(f)

    lines = []
    lines.append("# Calibration Report: PCK and Modeling")
    lines.append("")
    lines.append("For each factor: one example where an AI judge closely matched the human average, and one where it diverged sharply - actual judge reasoning quoted, not just the score gap.")

    for factor in FACTORS_OF_INTEREST:
        lines.append("")
        lines.append("## " + factor)
        lines.append("")

        gaps = []
        for code in sorted(friend_val.keys()):
            if code not in judge_scores:
                continue
            h1 = int(friend_val[code][factor + "_score"])
            h2 = int(prof_val[code][factor + "_score"])
            h_avg = (h1 + h2) / 2

            for judge_name in ["mistral", "groq", "cohere"]:
                jr = judge_scores[code].get("judge_results", {}).get(judge_name, {})
                block = jr.get(factor) if isinstance(jr, dict) else None
                if not block or "score" not in block:
                    continue
                gap = abs(block["score"] - h_avg)
                gaps.append((gap, code, judge_name, h1, h2, h_avg, block))

        gaps.sort(key=lambda x: x[0])

        lines.append("### Well-aligned example")
        gap, code, judge_name, h1, h2, h_avg, block = gaps[0]
        lines.append("Episode " + code + " | " + judge_name + " scored " + str(block["score"]) + " | humans scored " + str(h1) + " and " + str(h2) + " (avg " + str(h_avg) + ") | gap=" + str(gap))
        lines.append("Judge reasoning: " + str(block.get("reasoning", "N/A")))
        lines.append("Judge evidence: " + str(block.get("evidence", [])))

        lines.append("")
        lines.append("### Poorly-aligned example")
        gap, code, judge_name, h1, h2, h_avg, block = gaps[-1]
        lines.append("Episode " + code + " | " + judge_name + " scored " + str(block["score"]) + " | humans scored " + str(h1) + " and " + str(h2) + " (avg " + str(h_avg) + ") | gap=" + str(gap))
        lines.append("Judge reasoning: " + str(block.get("reasoning", "N/A")))
        lines.append("Judge evidence: " + str(block.get("evidence", [])))

    with open("calibration_report.md", "w") as f:
        f.write(chr(10).join(lines))
    print("Saved to calibration_report.md")


if __name__ == "__main__":
    main()
