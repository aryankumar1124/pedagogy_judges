"""
Batch-runs the pedagogy judges on real teacher-student transcripts from the
Swayam dataset, scoring each EPISODE (assignment question) separately rather
than collapsing all episodes in a conversation into one score (Issue 3 in
the prof's remediation guide).

v2 change (Issue 3): previously this scored one whole conversation as a
single transcript, hiding differences in tutor behavior across the 3
assignment questions in each conversation. It now produces one record per
episode, tagged with student model, tutor provider, repetition, question ID,
and tutor turn count. Episodes with zero tutor turns are marked
"N/A - no tutor behavior observed" instead of being scored (there is nothing
to judge, and forcing a score would be meaningless/misleading).

Output goes to a NEW directory (pedagogy_scored_episodes/) rather than
overwriting the old v1 conversation-level results in pedagogy_scored/ -
keeping both lets us show a clear before/after comparison later.
"""

import glob
import json
import os
import time

from dotenv import load_dotenv
load_dotenv(dotenv_path=".env")

from utils.transcript_converter import load_raw_transcript, iter_episode_contexts, build_metadata_summary
from main import run_all_judges, aggregate

RAW_DIR = "swayam_pedagogy_final_v2_results/results/raw/ollama_student_provider_comparison_full_v2"
OUT_DIR = "swayam_pedagogy_final_v2_results/results/pedagogy_scored_episodes"
SUMMARY_PATH = "swayam_pedagogy_final_v2_results/results/pedagogy_scored_episodes_summary.json"

os.makedirs(OUT_DIR, exist_ok=True)

files = sorted(glob.glob(os.path.join(RAW_DIR, "*.json")))
files = [f for f in files if "failed_runs" not in f]

print(f"Found {len(files)} conversations to score (episode-level).")

summary = []
if os.path.exists(SUMMARY_PATH):
    with open(SUMMARY_PATH) as f:
        summary = json.load(f)
already_done = {(row["run_id"], row["episode_id"]) for row in summary}

start_time = time.time()
episode_count = 0

for i, path in enumerate(files, 1):
    run_id = os.path.basename(path).replace(".json", "")

    try:
        data = load_raw_transcript(path)
        metadata = build_metadata_summary(data)
    except Exception as e:
        print(f"[{i}/{len(files)}] {run_id} - FAILED TO LOAD: {e}")
        continue

    for episode_context in iter_episode_contexts(data):
        episode_count += 1
        episode_id = episode_context["episode_id"]
        out_path = os.path.join(OUT_DIR, f"{run_id}__{episode_id}_pedagogy_scored.json")

        if (run_id, episode_id) in already_done and os.path.exists(out_path):
            print(f"[{i}/{len(files)}] {run_id} / {episode_id} - already done, skipping")
            continue

        t0 = time.time()

        if episode_context["tutor_turn_count"] == 0:
            record = {
                "run_id": run_id,
                "episode_id": episode_id,
                "question_id": episode_context["question_id"],
                "student_model": metadata.get("student_model"),
                "tutor_provider": metadata.get("tutor_provider"),
                "repetition": metadata.get("repetition"),
                "tutor_turn_count": 0,
                "pedagogy": "N/A - no tutor behavior observed",
                "judge_results": {},
                "aggregated": None,
            }
            row = {
                "run_id": run_id, "episode_id": episode_id,
                "student_model": metadata.get("student_model"),
                "tutor_provider": metadata.get("tutor_provider"),
                "pedagogy": "N/A - no tutor behavior observed",
                "judge_status": {},
            }
            print(f"[{i}/{len(files)}] {run_id} / {episode_id} - N/A (0 tutor turns)")
        else:
            try:
                results = run_all_judges(episode_context)
                agg = aggregate(results)
                record = {
                    "run_id": run_id,
                    "episode_id": episode_id,
                    "question_id": episode_context["question_id"],
                    "question_title": episode_context["question_title"],
                    "student_model": metadata.get("student_model"),
                    "tutor_provider": metadata.get("tutor_provider"),
                    "repetition": metadata.get("repetition"),
                    "tutor_turn_count": episode_context["tutor_turn_count"],
                    "outcome": episode_context.get("outcome"),
                    "correctness_result": episode_context.get("correctness_result"),
                    "judge_results": results,
                    "aggregated": agg,
                }
                judge_status = {name: ("complete" if "error" not in r else r.get("status", "failed")) for name, r in results.items()}
                row = {
                    "run_id": run_id, "episode_id": episode_id,
                    "student_model": metadata.get("student_model"),
                    "tutor_provider": metadata.get("tutor_provider"),
                    "exploratory_composite": agg["exploratory_composite"],
                    "judge_status": judge_status,
                }
                elapsed = round(time.time() - t0, 1)
                print(f"[{i}/{len(files)}] {run_id} / {episode_id} - composite={agg['exploratory_composite']} judges={judge_status} ({elapsed}s)")
            except Exception as e:
                record = {"run_id": run_id, "episode_id": episode_id, "error": str(e)}
                row = {"run_id": run_id, "episode_id": episode_id, "error": str(e)}
                print(f"[{i}/{len(files)}] {run_id} / {episode_id} - FAILED: {e}")

        with open(out_path, "w") as f:
            json.dump(record, f, indent=2)

        summary = [r for r in summary if not (r["run_id"] == run_id and r["episode_id"] == episode_id)]
        summary.append(row)
        with open(SUMMARY_PATH, "w") as f:
            json.dump(summary, f, indent=2)

total_elapsed = round((time.time() - start_time) / 60, 1)
print(f"\nDone. {len(summary)} episode records on file ({episode_count} episodes seen this run) in {total_elapsed} minutes.")
print(f"Per-episode results: {OUT_DIR}/")
print(f"Summary file: {SUMMARY_PATH}")
