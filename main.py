"""
Runs all 3 judges (Mistral, Groq, Cohere) on ONE episode's context
(problem statement + reference + transcript), using the identical unified
prompt. Prints each judge's scores, a naive mean-aggregated composite, and
basic agreement info.

v2 change (Issue 6 in the prof's remediation guide): the qualitative
"Good/Very Good/Excellent" interpretation bands have been removed - they
were never validated against human judgment. The single blended number is
now called `exploratory_composite`, not "pedagogy_score", and factor-level
scores are the primary result.

This is intentionally simple - aggregation strategy (mean vs weighted vs
median vs outlier-detection) is the NEXT thing to build once you can see
real disagreement patterns.

Usage (ad-hoc demo on a plain-text transcript with no problem/reference context):
    Put MISTRAL_API_KEY, GROQ_API_KEY, COHERE_API_KEY in a .env file
    (see .env.example), or export them in your shell, then:
    python main.py path/to/transcript.txt

For real episodes with full problem/reference context, use run_on_peer_data.py
or batch_run_all.py instead - they build a proper episode_context per episode.
"""

import os
import sys
import json
import statistics

from dotenv import load_dotenv

load_dotenv()

from judges import mistral_judge, groq_judge, cohere_judge
from rubrics.pedagogy_rubric import FACTORS

EM_DASH = chr(0x2014)

JUDGES = {
    "mistral": mistral_judge.score_episode,
    "groq": groq_judge.score_episode,
    "cohere": cohere_judge.score_episode,
}


def run_all_judges(episode_context: dict) -> dict:
    results = {}
    for name, judge_fn in JUDGES.items():
        print(f"Running {name} judge...")
        try:
            results[name] = judge_fn(episode_context)
        except Exception as e:
            results[name] = {"error": str(e)}
    return results


def aggregate(results: dict) -> dict:
    """Naive mean aggregation per factor. Replace with your chosen consensus
    strategy (weighted, median, confidence-weighted, outlier detection) later."""
    factor_scores = {}
    for factor in FACTORS:
        scores = []
        for judge_name, judge_output in results.items():
            if isinstance(judge_output, dict) and factor in judge_output:
                score = judge_output[factor].get("score")
                if isinstance(score, (int, float)):
                    scores.append(score)
        if scores:
            factor_scores[factor] = {
                "mean": round(statistics.mean(scores), 2),
                "individual_scores": scores,
                "agreement_stdev": round(statistics.pstdev(scores), 2) if len(scores) > 1 else 0.0,
            }
    total = sum(v["mean"] for v in factor_scores.values())
    exploratory_composite = round((total / 30) * 100, 1) if factor_scores else 0.0

    return {
        "factor_scores": factor_scores,
        "exploratory_composite": exploratory_composite,
    }


def print_score_table(results: dict, summary: dict) -> None:
    judge_names = list(results.keys())
    col_width = 10

    header = f"{'Factor':<12}" + "".join(f"{j:<{col_width}}" for j in judge_names) + f"{'Mean':<8}{'Stdev':<8}"
    print(header)
    print("-" * len(header))

    for factor in FACTORS:
        row = f"{factor:<12}"
        for judge in judge_names:
            judge_output = results.get(judge)
            score = judge_output.get(factor, {}).get("score") if isinstance(judge_output, dict) else None
            row += f"{score if score is not None else EM_DASH:<{col_width}}"
        factor_summary = summary["factor_scores"].get(factor, {})
        row += f"{factor_summary.get('mean', EM_DASH):<8}{factor_summary.get('agreement_stdev', EM_DASH):<8}"
        print(row)

    print("-" * len(header))
    print(f"Exploratory composite (equal-weight, unvalidated): {summary['exploratory_composite']} / 100")
    print("Factor-level scores above are the primary result - do not treat this single number as a validated pedagogy measurement.")


def _print_list(label: str, items) -> None:
    if not items:
        return
    print(f"    {label}:")
    for item in items:
        print(f"      - {item}")


def print_full_detail(results: dict, summary: dict) -> None:
    judge_names = list(results.keys())

    for factor, factor_def in FACTORS.items():
        print(f"\n{factor} \u2014 {factor_def['name']}")
        factor_summary = summary["factor_scores"].get(factor, {})
        print(f"  Mean: {factor_summary.get('mean', EM_DASH)}   Agreement stdev: {factor_summary.get('agreement_stdev', EM_DASH)}")

        for judge in judge_names:
            judge_output = results.get(judge)
            factor_output = judge_output.get(factor) if isinstance(judge_output, dict) else None
            if not factor_output:
                print(f"  {judge}: no output")
                continue

            score = factor_output.get("score", EM_DASH)
            confidence = factor_output.get("confidence", EM_DASH)
            print(f"  {judge} [score {score}, confidence {confidence}]:")
            print(f"    reasoning: {factor_output.get('reasoning', EM_DASH)}")
            _print_list("evidence", factor_output.get("evidence"))
            _print_list("strengths", factor_output.get("strengths"))
            _print_list("weaknesses", factor_output.get("weaknesses"))
            _print_list("suggestions", factor_output.get("suggestions"))


def save_result(source_path: str, results: dict, summary: dict) -> str:
    out = {"source_path": source_path, "judge_results": results, "aggregated": summary}
    stem = os.path.splitext(os.path.basename(source_path))[0]
    out_path = f"{stem}_pedagogy_scored.json"
    with open(out_path, "w") as f:
        json.dump(out, f, indent=2)
    return out_path


def main():
    if len(sys.argv) < 2:
        print("Usage: python main.py path/to/transcript.txt")
        sys.exit(1)

    transcript_path = sys.argv[1]
    with open(transcript_path, "r") as f:
        transcript = f.read()

    # Ad-hoc demo path: no real problem statement/reference exists for a plain
    # .txt file, so this episode_context is intentionally thin. Real episodes
    # (with full context) go through run_on_peer_data.py / batch_run_all.py.
    episode_context = {
        "problem_statement": "(No problem statement available for this ad-hoc transcript.)",
        "reference": "(No reference/checking rubric available for this ad-hoc transcript.)",
        "transcript_text": transcript,
    }

    results = run_all_judges(episode_context)
    summary = aggregate(results)

    print("\n=== PEDAGOGY SCORES BY FACTOR ===")
    print_score_table(results, summary)

    print("\n=== FULL DETAIL PER FACTOR ===")
    print_full_detail(results, summary)

    out_path = save_result(transcript_path, results, summary)
    print(f"\nFull result (raw judge outputs + aggregated scores) saved to {out_path}")


if __name__ == "__main__":
    main()
