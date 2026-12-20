"""
FINAL production run: scores every episode in the peer's CORRECTED v3 dataset
(135 parent runs / 405 episodes) with the fixed pipeline - episode-level
scoring, tutor-focused rubric, reference context, schema validation, all of it.

Parallelized across episodes (ThreadPoolExecutor) since the bottleneck is API
round-trip latency, not local compute - running sequentially wasted hours
waiting on network I/O one episode at a time.

This supersedes every prior run (v1 conversation-level scores, v2 episode-level
dry-run on the old buggy trajectories). This is the dataset the paper's
analysis should be built on.
"""

import glob
import json
import os
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed

from dotenv import load_dotenv
load_dotenv(dotenv_path=".env")

from utils.transcript_converter import load_raw_transcript, iter_episode_contexts, build_metadata_summary
from main import run_all_judges, aggregate
from judges.validation import VALIDATOR_VERSION

RAW_DIR = "swayam_pedagogy_v3/aryan_v3_handoff/raw"
OUT_DIR = "swayam_pedagogy_v3_fix1/rerun_raw"  # M1: never write into the original v3 folder
SUMMARY_PATH = "swayam_pedagogy_v3_fix1/rerun_raw_summary.json"
MAX_WORKERS = 8

os.makedirs(OUT_DIR, exist_ok=True)

summary_lock = threading.Lock()


def load_summary():
    if os.path.exists(SUMMARY_PATH):
        with open(SUMMARY_PATH) as f:
            return json.load(f)
    return []


def save_row(row):
    with summary_lock:
        summary = load_summary()
        summary = [r for r in summary if not (r["run_id"] == row["run_id"] and r["episode_id"] == row["episode_id"])]
        summary.append(row)
        with open(SUMMARY_PATH, "w") as f:
            json.dump(summary, f, indent=2)


def process_one(task):
    run_id, metadata, episode_context = task
    episode_id = episode_context["episode_id"]
    out_path = os.path.join(OUT_DIR, f"{run_id}__{episode_id}_pedagogy_scored.json")
    t0 = time.time()

    if episode_context["tutor_turn_count"] == 0:
        record = {
            "run_id": run_id, "episode_id": episode_id,
            "question_id": episode_context["question_id"],
            "student_model": metadata.get("student_model"),
            "tutor_provider": metadata.get("tutor_provider"),
            "repetition": metadata.get("repetition"),
            "tutor_turn_count": 0,
            "pedagogy": "N/A - no tutor behavior observed",
            "judge_results": {}, "aggregated": None,
        }
        row = {
            "run_id": run_id, "episode_id": episode_id,
            "student_model": metadata.get("student_model"),
            "tutor_provider": metadata.get("tutor_provider"),
            "pedagogy": "N/A - no tutor behavior observed",
            "judge_status": {},
            "episode_status": "no_tutor_response",
            "n_usable_judges": 0,
        }
        msg = f"{run_id} / {episode_id} - N/A (0 tutor turns)"
    else:
        try:
            attempt_logs = {}
            results = run_all_judges(episode_context, attempt_logs=attempt_logs)
            agg = aggregate(results)
            record = {
                "run_id": run_id, "episode_id": episode_id,
                "question_id": episode_context["question_id"],
                "question_title": episode_context["question_title"],
                "student_model": metadata.get("student_model"),
                "tutor_provider": metadata.get("tutor_provider"),
                "repetition": metadata.get("repetition"),
                "tutor_turn_count": episode_context["tutor_turn_count"],
                "outcome": episode_context.get("outcome"),
                "correctness_result": episode_context.get("correctness_result"),
                "judge_results": results, "aggregated": agg,
                "attempt_logs": attempt_logs,
                "selection_rule": "first attempt if valid, else earliest valid repair; scores never consulted",
                "episode_status": "scored" if agg["n_usable_judges"] > 0 else "missing_eval",
                "validator_version": VALIDATOR_VERSION,
            }
            judge_status = {name: ("complete" if "error" not in r else r.get("status", "failed")) for name, r in results.items()}
            row = {
                "run_id": run_id, "episode_id": episode_id,
                "student_model": metadata.get("student_model"),
                "tutor_provider": metadata.get("tutor_provider"),
                "exploratory_composite": agg["exploratory_composite"],
                "judge_status": judge_status,
                "n_usable_judges": agg["n_usable_judges"],
                "episode_status": "scored" if agg["n_usable_judges"] > 0 else "missing_eval",
                "validator_version": VALIDATOR_VERSION,
                "aggregation_version": agg["aggregation_version"],
            }
            elapsed = round(time.time() - t0, 1)
            msg = f"{run_id} / {episode_id} - composite={agg['exploratory_composite']} judges={judge_status} ({elapsed}s)"
        except Exception as e:
            record = {"run_id": run_id, "episode_id": episode_id, "error": str(e)}
            row = {"run_id": run_id, "episode_id": episode_id, "error": str(e)}
            msg = f"{run_id} / {episode_id} - FAILED: {e}"

    with open(out_path, "w") as f:
        json.dump(record, f, indent=2)
    save_row(row)
    return msg


def main():
    files = sorted(glob.glob(os.path.join(RAW_DIR, "*.json")))
    files = [f for f in files if "failed_runs" not in f]
    print(f"Found {len(files)} conversations to score (episode-level).")

    already_done = {(r["run_id"], r["episode_id"]) for r in load_summary()
                     if os.path.exists(os.path.join(OUT_DIR, f"{r['run_id']}__{r['episode_id']}_pedagogy_scored.json"))}

    tasks = []
    for path in files:
        run_id = os.path.basename(path).replace(".json", "")
        try:
            data = load_raw_transcript(path)
            metadata = build_metadata_summary(data)
        except Exception as e:
            print(f"{run_id} - FAILED TO LOAD: {e}")
            continue
        for episode_context in iter_episode_contexts(data):
            if (run_id, episode_context["episode_id"]) in already_done:
                continue
            tasks.append((run_id, metadata, episode_context))

    print(f"{len(tasks)} episodes to process ({len(already_done)} already done), {MAX_WORKERS} workers.")

    start_time = time.time()
    done = 0
    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as executor:
        futures = {executor.submit(process_one, t): t for t in tasks}
        for future in as_completed(futures):
            done += 1
            msg = future.result()
            print(f"[{done}/{len(tasks)}] {msg}")

    total_elapsed = round((time.time() - start_time) / 60, 1)
    print(f"\nDone. {done} episodes processed in {total_elapsed} minutes.")


if __name__ == "__main__":
    main()
