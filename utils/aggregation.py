"""
Aggregation v2 (M1 fix). A judge that produced no usable evaluation is
MISSING, never zero. Factor means use only usable judges; the composite is
null unless every factor has at least one usable score.
"""
import statistics
from rubrics.pedagogy_rubric import FACTORS

AGGREGATION_VERSION = "v3"


def is_usable(judge_output) -> bool:
    return isinstance(judge_output, dict) and "error" not in judge_output and all(
        isinstance(judge_output.get(f), dict) and isinstance(judge_output[f].get("score"), (int, float))
        for f in FACTORS)


def aggregate(results: dict) -> dict:
    usable = {name: out for name, out in results.items() if is_usable(out)}
    factor_scores, exact_means = {}, {}
    for factor in FACTORS:
        scores = [out[factor]["score"] for out in usable.values()]
        exact_means[factor] = statistics.mean(scores) if scores else None
        factor_scores[factor] = {
            "mean": round(statistics.mean(scores), 2) if scores else None,
            "individual_scores": {name: out[factor]["score"] for name, out in usable.items()},
            "n_judges": len(scores),
            "agreement_stdev": round(statistics.pstdev(scores), 2) if len(scores) > 1 else None,
        }
    complete = all(v["mean"] is not None for v in factor_scores.values())
    # v3: the composite uses the UNROUNDED factor means (v2 summed means already rounded to 2 decimals,
    # which moved 56 of 384 composites by 0.1).
    composite = round(sum(exact_means.values()) / (5 * len(FACTORS)) * 100, 1) if complete else None
    return {
        "aggregation_version": AGGREGATION_VERSION,
        "usable_judges": sorted(usable),
        "n_usable_judges": len(usable),
        "factor_scores": factor_scores,
        "exploratory_composite": composite,
    }
