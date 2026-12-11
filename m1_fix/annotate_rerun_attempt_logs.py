"""
M1 record-keeping: the 36 rerun logs of 5 Dec 2026 were written before prompts, model and
settings were added to attempt logs. This script writes ANNOTATED COPIES (originals untouched)
to swayam_pedagogy_v3_fix1/rerun_attempts_annotated/, adding for every attempt:
  - system_prompt / user_prompt RECONSTRUCTED deterministically from the unchanged prompt code
    (prompts/judge_prompt.py is identical to commit b07e63b): attempt 1 = base prompt;
    attempt k = base prompt + repair note built from attempt k-1's logged problems
  - provider, model, generation_config (as in judge code at the time of the reruns)
  - original/repair type and the selected flag (earliest valid attempt, as at run time)
Every reconstructed field is marked in 'reconstructed_fields'.
Run from repo root:  python3 m1_fix/annotate_rerun_attempt_logs.py
"""
import glob, json, os, sys
sys.path.insert(0, os.getcwd())
from utils.transcript_converter import load_raw_transcript, iter_episode_contexts
from prompts.judge_prompt import build_system_prompt, build_user_prompt
from judges.validation import build_repair_note

SRC = "swayam_pedagogy_v3_fix1/rerun_attempts"
DST = "swayam_pedagogy_v3_fix1/rerun_attempts_annotated"
AT_RUN_TIME = {  # judge code as committed in b07e63b (used for the 5 Dec reruns)
    "mistral": ("mistral-medium-latest", {"response_format": {"type": "json_object"}, "temperature": 0}),
    "groq": ("qwen/qwen3.8-27b", {"response_format": {"type": "json_object"}, "max_tokens": 8000, "temperature": 0}),
    "cohere": ("command-a-03-2025", {"response_format": {"type": "json_object"}, "temperature": 0}),
}
ctx = {}
for p in glob.glob("swayam_pedagogy_v3/aryan_v3_handoff/raw/*.json"):
    if "failed_runs" in p: continue
    d = load_raw_transcript(p)
    for c in iter_episode_contexts(d): ctx[(d["run_id"], c["episode_id"])] = c
os.makedirs(DST, exist_ok=True)
system_prompt = build_system_prompt()
n = 0
for f in sorted(glob.glob(os.path.join(SRC, "*.json"))):
    log = json.load(open(f))
    c = ctx[(log["run_id"], log["episode_id"])]
    base = build_user_prompt(c)
    model, cfg = AT_RUN_TIME[log["judge"]]
    sel = next((a["attempt"] for a in log["attempts"] if a.get("valid")), None)
    prev_problems = []
    for a in log["attempts"]:
        added = []
        if "user_prompt" not in a:
            a["system_prompt"] = system_prompt
            a["user_prompt"] = base + (build_repair_note(prev_problems) if prev_problems else "")
            added += ["system_prompt", "user_prompt"]
        for k, v in (("provider", log["judge"]), ("model", model), ("generation_config", cfg),
                     ("type", "original" if a["attempt"] == 1 else "repair")):
            if k not in a:
                a[k] = v; added.append(k)
        a["selected"] = (a["attempt"] == sel)
        a["reconstructed_fields"] = added
        prev_problems = a.get("problems") or []
    log.update({"source_log": f, "selected_attempt": sel,
                "selection_rule": "first attempt if valid, else earliest valid repair; scores never consulted",
                "annotation_note": "Prompts and settings reconstructed from unchanged code; raw outputs and "
                                   "validation results are the original logged values."})
    json.dump(log, open(os.path.join(DST, os.path.basename(f)), "w"), indent=2)
    n += 1
print(n, "annotated logs written to", DST)
