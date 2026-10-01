"""
Runs the 3 AI judges on the exact 50 episodes (14 calibration + 36 validation)
that the human raters (friend + professor) already scored, so we can compute
real human-vs-AI agreement for Issues 7 and 9. Uses the private answer key to
map anonymized codes back to real episode data.
"""

import glob
import json
import os
import time

from dotenv import load_dotenv
load_dotenv(dotenv_path=".env")

from utils.transcript_converter import load_raw_transcript, get_episode_context
from main import run_all_judges, aggregate

RAW_DIR = "swayam_pedagogy_final_v2_results/results/raw/ollama_student_provider_comparison_full_v2"
ANSWER_KEY_PATH = "human_rating_packet/_ANSWER_KEY_DO_NOT_SHARE.json"
OUT_PATH = "human_validation_judge_scores.json"

with open(ANSWER_KEY_PATH) as f:
    answer_key = json.load(f)

all_codes = []
for group in ["calibration", "validation"]:
    for code, meta in answer_key[group].items():
        all_codes.append((group, code, meta))

print(f"Scoring {len(all_codes)} episodes with all 3 judges.")

results = {}
if os.path.exists(OUT_PATH):
    with open(OUT_PATH) as f:
        results = json.load(f)

start_time = time.time()
for i, (group, code, meta) in enumerate(all_codes, 1):
    if code in results:
        print(f"[{i}/{len(all_codes)}] {code} - already done, skipping")
        continue

    t0 = time.time()
    try:
        data = load_raw_transcript(f"{RAW_DIR}/{meta['run_id']}.json")
        ctx = get_episode_context(data, meta["episode_id"])
        judge_results = run_all_judges(ctx)
        agg = aggregate(judge_results)
        results[code] = {"group": group, "judge_results": judge_results, "aggregated": agg}
        judge_status = {name: ("ok" if "error" not in r else "error") for name, r in judge_results.items()}
        elapsed = round(time.time() - t0, 1)
        print(f"[{i}/{len(all_codes)}] {code} - judges={judge_status} ({elapsed}s)")
    except Exception as e:
        results[code] = {"group": group, "error": str(e)}
        print(f"[{i}/{len(all_codes)}] {code} - FAILED: {e}")

    with open(OUT_PATH, "w") as f:
        json.dump(results, f, indent=2)

total_elapsed = round((time.time() - start_time) / 60, 1)
print(f"\nDone. {len(results)} episodes scored in {total_elapsed} minutes.")
print(f"Saved to {OUT_PATH}")
