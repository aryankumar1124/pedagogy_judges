"""
End-to-end check of the rerun -> rebuild path with simulated providers (no API calls, no keys).
Uses temporary folders only: the real rerun logs and corrected records are not touched.
Run from repo root:  python3 tests/test_rerun_script.py
"""
import csv, glob, json, os, shutil, sys, tempfile, types
sys.path.insert(0, os.getcwd())
sys.path.insert(0, os.path.join(os.getcwd(), "m1_fix"))

class _R: pass
def _resp(text):
    r = _R(); c = _R(); c.text = text; r.message = _R(); r.message.content = [c]; return r
SCRIPT = []
class _Cohere:
    def __init__(self, api_key=None): pass
    def chat(self, **kw):
        x = SCRIPT.pop(0)
        if isinstance(x, Exception): raise x
        return _resp(x)
sys.modules["cohere"] = types.SimpleNamespace(ClientV2=_Cohere)
sys.modules["groq"] = types.SimpleNamespace(Groq=object)
sys.modules["mistralai"] = types.ModuleType("mistralai")
sys.modules["mistralai.client"] = types.SimpleNamespace(Mistral=object)
sys.modules.setdefault("dotenv", types.SimpleNamespace(load_dotenv=lambda *a, **k: None))
os.environ["COHERE_API_KEY"] = "test"
import judges.api_retry as api_retry; api_retry.time.sleep = lambda s: None

import rerun_missing_judges as RR, rebuild_corrected_baseline as RB
tmp = tempfile.mkdtemp()
# pick a Cohere evaluation that is currently missing
target = next(r for r in csv.DictReader(open("m1_fix/rerun_needed.csv")) if r["judge"] == "cohere")
needed = os.path.join(tmp, "needed.csv")
with open(needed, "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=list(target)); w.writeheader(); w.writerow(target)
RR.RERUN_NEEDED = needed
RR.LOG_DIR = os.path.join(tmp, "rerun_attempts"); RR.LOG_CSV = os.path.join(tmp, "rerun_log.csv")
# a real output that validates for this episode is not available (it is missing), so build one from
# the episode's own tutor text: same structure as a real judge output, quotes taken from the tutor
from utils.transcript_converter import load_raw_transcript, iter_episode_contexts
from rubrics.pedagogy_rubric import FACTORS
ctx = next(c for c in iter_episode_contexts(load_raw_transcript(f"swayam_pedagogy_v3/aryan_v3_handoff/raw/{target['run_id']}.json"))
           if c["episode_id"] == target["episode_id"])
quote = " ".join(ctx["teacher_messages"][0].split()[:12])
good = json.dumps({f: {"score": 3, "confidence": 70, "evidence": [quote], "reasoning": "r", "strengths": ["s"],
                       "weaknesses": ["w"], "suggestions": ["x"]} for f in FACTORS})
SCRIPT[:] = [Exception("status_code: 422 NO_VALID_RESPONSE_GENERATED"), json.dumps({"PCK": {}}), good]
sys.argv = ["rerun_missing_judges.py"]
RR.main()

results = []
def check(name, cond):
    results.append(cond); print(("PASS  " if cond else "FAIL  ") + name)
logs = glob.glob(os.path.join(RR.LOG_DIR, "*.json"))
log = json.load(open(logs[0])) if logs else {}
check("one rerun log written", len(logs) == 1)
check("API 422 retried, invalid original rejected, repair attempt 2 selected",
      [a["selected"] for a in log.get("attempts", [])] == [False, True] and log["attempts"][0]["api_retries"] and log["selected_attempt"] == 2)
check("selected_attempt stored in the log file", log.get("selected_attempt") == 2)
row = list(csv.DictReader(open(RR.LOG_CSV)))[0]
check("rerun_log.csv row written with result 'recovered'", row["result"] == "recovered" and row["selected_attempt"] == "2")
check("real corrected records untouched by the rerun script",
      target["judge"] not in json.load(open(f"swayam_pedagogy_v3_fix2/episodes/{target['run_id']}__{target['episode_id']}_pedagogy_scored.json"))["judge_results_selected"])

# rebuild into a temporary folder using real saved reruns + the new one
rr_dir = os.path.join(tmp, "all_reruns"); shutil.copytree("swayam_pedagogy_v3_fix1/rerun_attempts", rr_dir)
shutil.copy(logs[0], rr_dir)
RB.RERUN_DIR, RB.OUT_DIR = rr_dir, os.path.join(tmp, "episodes")
cwd_files = {p: open(p, "rb").read() for p in ("m1_fix/repair_audit.csv", "m1_fix/rerun_needed.csv", "m1_fix/unmatched_evidence.csv")}
try:
    RB.main()
    rec = json.load(open(os.path.join(RB.OUT_DIR, f"{target['run_id']}__{target['episode_id']}_pedagogy_scored.json")))
    check("rebuild selects the new rerun attempt for that judge",
          rec["selection"]["cohere"]["selected_attempt"] == "rerun_attempt_2" and "cohere" in rec["judge_results_selected"])
finally:
    for p, b in cwd_files.items():                 # restore the real audit files
        open(p, "wb").write(b)
print(f"\n{sum(results)}/{len(results)} checks passed (temporary folder: {tmp})")
sys.exit(0 if all(results) else 1)
