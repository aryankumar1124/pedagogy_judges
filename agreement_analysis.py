"""
Computes the actual human-vs-AI agreement analysis for Issues 7 and 9:
human-human agreement first (per the prof's guide, this is reported before
anything else), then each AI judge vs. the human average, then the 3-judge
ensemble vs. the human average - all at the factor level, using MAE and
Spearman rank correlation (not Pearson alone, per the guide's own caution).
"""

import csv
import json
import statistics

FACTORS = ["PCK", "Feedback", "Modeling", "Coaching", "Reflection", "Engagement"]


def load_human_csv(path):
    with open(path) as f:
        rows = list(csv.DictReader(f))
    return {r["episode_code"]: {f: int(r[f"{f}_score"]) for f in FACTORS} for r in rows}


def spearman(xs, ys):
    """Simple Spearman rank correlation, no scipy dependency."""
    n = len(xs)
    if n < 2:
        return None

    def rank(values):
        sorted_idx = sorted(range(len(values)), key=lambda i: values[i])
        ranks = [0] * len(values)
        i = 0
        while i < len(values):
            j = i
            while j + 1 < len(values) and values[sorted_idx[j + 1]] == values[sorted_idx[i]]:
                j += 1
            avg_rank = (i + j) / 2 + 1
            for k in range(i, j + 1):
                ranks[sorted_idx[k]] = avg_rank
            i = j + 1
        return ranks

    rx, ry = rank(xs), rank(ys)
    mean_rx, mean_ry = statistics.mean(rx), statistics.mean(ry)
    num = sum((a - mean_rx) * (b - mean_ry) for a, b in zip(rx, ry))
    den_x = sum((a - mean_rx) ** 2 for a in rx) ** 0.5
    den_y = sum((b - mean_ry) ** 2 for b in ry) ** 0.5
    if den_x == 0 or den_y == 0:
        return None
    return round(num / (den_x * den_y), 3)


def mae(xs, ys):
    return round(sum(abs(a - b) for a, b in zip(xs, ys)) / len(xs), 3)


def pct_within(xs, ys, tolerance):
    matches = sum(1 for a, b in zip(xs, ys) if abs(a - b) <= tolerance)
    return round(100 * matches / len(xs), 1)


def analyze_group(group_name, human1, human2, judge_scores, codes):
    print(f"\n{'='*70}\n{group_name} ({len(codes)} episodes)\n{'='*70}")

    for factor in FACTORS:
        h1 = [human1[c][factor] for c in codes]
        h2 = [human2[c][factor] for c in codes]
        h_avg = [(a + b) / 2 for a, b in zip(h1, h2)]

        print(f"\n--- {factor} ---")
        print(f"Human-human:      MAE={mae(h1, h2):<6} Spearman={spearman(h1, h2)} "
              f"exact={pct_within(h1, h2, 0)}%  within-1={pct_within(h1, h2, 1)}%")

        for judge_name in ["mistral", "groq", "cohere"]:
            judge_vals, human_vals = [], []
            for c, hv in zip(codes, h_avg):
                jr = judge_scores.get(c, {}).get("judge_results", {}).get(judge_name, {})
                score = jr.get(factor, {}).get("score") if isinstance(jr, dict) else None
                if isinstance(score, (int, float)):
                    judge_vals.append(score)
                    human_vals.append(hv)
            if len(judge_vals) >= 2:
                print(f"{judge_name:<10} vs human:  MAE={mae(judge_vals, human_vals):<6} "
                      f"Spearman={spearman(judge_vals, human_vals)} n={len(judge_vals)} "
                      f"within-1={pct_within(judge_vals, human_vals, 1)}%")
            else:
                print(f"{judge_name:<10} vs human:  insufficient valid scores (n={len(judge_vals)})")

        ensemble_vals, human_vals_e = [], []
        for c, hv in zip(codes, h_avg):
            agg = judge_scores.get(c, {}).get("aggregated", {})
            fs = agg.get("factor_scores", {}).get(factor, {}) if agg else {}
            mean_score = fs.get("mean")
            if isinstance(mean_score, (int, float)):
                ensemble_vals.append(mean_score)
                human_vals_e.append(hv)
        if len(ensemble_vals) >= 2:
            print(f"{'ensemble':<10} vs human:  MAE={mae(ensemble_vals, human_vals_e):<6} "
                  f"Spearman={spearman(ensemble_vals, human_vals_e)} n={len(ensemble_vals)} "
                  f"within-1={pct_within(ensemble_vals, human_vals_e, 1)}%")


def main():
    friend_cal = load_human_csv("/Users/mac/.claude/uploads/588649d2-253c-4aa9-8f2f-fb386bf12b51/6ba6d6cb-rating_sheet_calibration_friend_FINAL.csv")
    friend_val = load_human_csv("/Users/mac/.claude/uploads/588649d2-253c-4aa9-8f2f-fb386bf12b51/1e6ac5a8-rating_sheet_validation_friend_FINAL.csv")
    prof_cal = load_human_csv("/Users/mac/.claude/uploads/588649d2-253c-4aa9-8f2f-fb386bf12b51/9f915810-rating_sheet_calibration_REVISED.csv")
    prof_val = load_human_csv("/Users/mac/.claude/uploads/588649d2-253c-4aa9-8f2f-fb386bf12b51/f2b95f4b-rating_sheet_validation_REVISED.csv")

    with open("human_validation_judge_scores.json") as f:
        judge_scores = json.load(f)

    cal_codes = sorted(friend_cal.keys())
    val_codes = sorted(friend_val.keys())

    analyze_group("CALIBRATION SET (Issue 7 - Modeling focus)", friend_cal, prof_cal, judge_scores, cal_codes)
    analyze_group("VALIDATION SET (Issue 9 - full validity check)", friend_val, prof_val, judge_scores, val_codes)


if __name__ == "__main__":
    main()
