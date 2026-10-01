"""
Repeatability test (Issue 8 in the prof's remediation guide, direction 24):
runs each judge REPEATS times (default 3) on the same frozen prompt against
a small validation subset of episodes, and reports within-judge score
variation per factor.

Why this matters: disagreement BETWEEN judges only means something if each
judge is internally stable. If a judge produces meaningfully different scores
on the exact same input just from run-to-run randomness, then between-judge
disagreement could just be noise, not a real signal about model differences.

Usage:
    python run_repeatability_test.py [N_EPISODES] [REPEATS]
    (defaults: 5 episodes, 3 repeats each - keep this small, it multiplies
    API cost by REPEATS x 3 judges x N_EPISODES. Scale up toward the doc's
    recommended 20-30 episodes only once you are ready to spend accordingly.)
"""

import glob
import json
import os
import statistics
import sys

from dotenv import load_dotenv
load_dotenv(dotenv_path=".env")

from utils.transcript_converter import load_raw_transcript, iter_episode_contexts
from utils.experiment_manifest import build_experiment_manifest
from judges import mistral_judge, groq_judge, cohere_judge
from rubrics.pedagogy_rubric import FACTORS

RAW_DIR = "swayam_pedagogy_final_v2_results/results/raw/ollama_student_provider_comparison_full_v2"
OUT_PATH = "repeatability_report.json"

JUDGES = {
    "mistral": mistral_judge.score_episode,
    "groq": groq_judge.score_episode,
    "cohere": cohere_judge.score_episode,
}


def pick_validation_episodes(n: int):
    """Deterministic sample: walks conversations in sorted order and takes
    the first N episodes that actually have tutor turns, spread across
    different conversations rather than all 3 episodes of just one."""
    files = sorted(glob.glob(os.path.join(RAW_DIR, "*.json")))
    files = [f for f in files if "failed_runs" not in f]

    episodes = []
    for path in files:
        data = load_raw_transcript(path)
        for ctx in iter_episode_contexts(data):
            if ctx["tutor_turn_count"] > 0:
                ctx["_source_run_id"] = data["run_id"]
                episodes.append(ctx)
                break  # one episode per conversation, for variety
        if len(episodes) >= n:
            break
    return episodes[:n]


def run_repeatability_test(n_episodes: int, repeats: int):
    manifest = build_experiment_manifest()
    episodes = pick_validation_episodes(n_episodes)
    print(f"Validation subset: {len(episodes)} episodes, {repeats} repeats per judge each.")

    per_judge_per_factor_stdevs = {name: {f: [] for f in FACTORS} for name in JUDGES}
    episode_reports = []

    for ep_i, ctx in enumerate(episodes, 1):
        print(f"\n[{ep_i}/{len(episodes)}] episode {ctx['episode_id']} from {ctx['_source_run_id']}")
        episode_report = {"run_id": ctx["_source_run_id"], "episode_id": ctx["episode_id"], "judges": {}}

        for judge_name, judge_fn in JUDGES.items():
            factor_scores_across_repeats = {f: [] for f in FACTORS}
            for rep in range(1, repeats + 1):
                result = judge_fn(ctx)
                status = "ok" if "error" not in result else result.get("status", "failed")
                print(f"  {judge_name} repeat {rep}/{repeats}: {status}")
                if "error" in result:
                    continue
                for factor in FACTORS:
                    score = result.get(factor, {}).get("score")
                    if isinstance(score, (int, float)):
                        factor_scores_across_repeats[factor].append(score)

            judge_factor_summary = {}
            for factor, scores in factor_scores_across_repeats.items():
                if len(scores) >= 2:
                    stdev = round(statistics.pstdev(scores), 3)
                    per_judge_per_factor_stdevs[judge_name][factor].append(stdev)
                else:
                    stdev = None
                judge_factor_summary[factor] = {"scores": scores, "within_judge_stdev": stdev}
            episode_report["judges"][judge_name] = judge_factor_summary

        episode_reports.append(episode_report)

    # roll up: average within-judge stdev per factor per judge across all episodes
    repeatability_summary = {}
    for judge_name, factor_map in per_judge_per_factor_stdevs.items():
        repeatability_summary[judge_name] = {}
        for factor, stdevs in factor_map.items():
            repeatability_summary[judge_name][factor] = (
                round(statistics.mean(stdevs), 3) if stdevs else None
            )

    report = {
        "manifest": manifest,
        "n_episodes": len(episodes),
        "repeats_per_judge": repeats,
        "avg_within_judge_stdev_by_factor": repeatability_summary,
        "episode_detail": episode_reports,
    }

    with open(OUT_PATH, "w") as f:
        json.dump(report, f, indent=2)

    print(f"\n=== AVERAGE WITHIN-JUDGE STDEV PER FACTOR (0 = perfectly repeatable) ===")
    header = f"{'Factor':<12}" + "".join(f"{j:<10}" for j in JUDGES)
    print(header)
    for factor in FACTORS:
        row = f"{factor:<12}"
        for judge_name in JUDGES:
            val = repeatability_summary[judge_name][factor]
            row += f"{val if val is not None else 'N/A':<10}"
        print(row)

    print(f"\nFull report saved to {OUT_PATH}")
    return report


if __name__ == "__main__":
    n_episodes = int(sys.argv[1]) if len(sys.argv) > 1 else 5
    repeats = int(sys.argv[2]) if len(sys.argv) > 2 else 3
    run_repeatability_test(n_episodes, repeats)
