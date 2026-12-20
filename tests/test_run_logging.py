"""
End-to-end check of the batch judging path with simulated providers (no API calls, no keys):
every judge attempt must be logged with full prompts, model, settings, raw output, validation
result, API retries and a `selected` flag; transient API errors are retried; too-long inputs are
labelled; failed judges are missing (never 0). Writes only to a temporary folder.
Run from repo root:  python3 tests/test_run_logging.py
"""
import glob, json, os, sys, tempfile, types
sys.path.insert(0, os.getcwd())

# --- simulated provider SDKs -------------------------------------------------------
class _R: pass
def _openai_style(text):
    r = _R(); r.choices = [_R()]; r.choices[0].message = _R(); r.choices[0].message.content = text; return r
def _cohere_style(text):
    r = _R(); c = _R(); c.text = text; r.message = _R(); r.message.content = [c]; return r
SCRIPTS = {"mistral": [], "groq": [], "cohere": []}
def _next(name, wrap):
    x = SCRIPTS[name].pop(0)
    if isinstance(x, Exception): raise x
    return wrap(x)
class _Mistral:
    def __init__(self, api_key=None): self.chat = self
    def complete(self, **kw): return _next("mistral", _openai_style)
class _Groq:
    def __init__(self, api_key=None): self.chat = self; self.completions = self
    def create(self, **kw): return _next("groq", _openai_style)
class _Cohere:
    def __init__(self, api_key=None): pass
    def chat(self, **kw): return _next("cohere", _cohere_style)
sys.modules["mistralai"] = types.ModuleType("mistralai")
sys.modules["mistralai.client"] = types.SimpleNamespace(Mistral=_Mistral)
sys.modules["groq"] = types.SimpleNamespace(Groq=_Groq)
sys.modules["cohere"] = types.SimpleNamespace(ClientV2=_Cohere)
sys.modules.setdefault("dotenv", types.SimpleNamespace(load_dotenv=lambda *a, **k: None))
for k in ("MISTRAL_API_KEY", "GROQ_API_KEY", "COHERE_API_KEY"):
    os.environ[k] = "test"

import judges.api_retry as api_retry
api_retry.time.sleep = lambda s: None          # no real waiting
tmp = tempfile.mkdtemp()
import batch_run_v3 as B
B.OUT_DIR, B.SUMMARY_PATH = tmp, os.path.join(tmp, "summary.json")
from utils.transcript_converter import load_raw_transcript, iter_episode_contexts, build_metadata_summary

raw = sorted(p for p in glob.glob("swayam_pedagogy_v3/aryan_v3_handoff/raw/*.json") if "failed_runs" not in p)[0]
data = load_raw_transcript(raw); meta = build_metadata_summary(data)
ctx = next(c for c in iter_episode_contexts(data) if c["tutor_turn_count"] > 0)
rec = json.load(open(glob.glob(f"swayam_pedagogy_v3_fix2/episodes/{data['run_id']}__{ctx['episode_id']}_*.json")[0]))
good = json.dumps(rec["judge_results_selected"]["groq"])            # a real output that validates
bad = json.dumps({"PCK": {"score": 9}})                              # fails validation

# mistral: invalid then valid (repair selected); groq: rate limit then valid (API retry);
# cohere: input too long (no retry, labelled)
SCRIPTS["mistral"] = [bad, good]
SCRIPTS["groq"] = [Exception("Error code: 429 - Rate limit reached. Please try again in 500ms."), good]
SCRIPTS["cohere"] = [Exception("status_code: 400 prompt is too long")]
B.process_one((data["run_id"], meta, ctx))
out = json.load(open(os.path.join(tmp, f"{data['run_id']}__{ctx['episode_id']}_pedagogy_scored.json")))

results = []
def check(name, cond):
    results.append(cond); print(("PASS  " if cond else "FAIL  ") + name)
logs = out["attempt_logs"]
REQ = {"attempt", "type", "provider", "model", "generation_config", "validator_version", "timestamp",
       "system_prompt", "user_prompt", "raw_output", "valid", "problems", "api_retries", "selected"}
check("attempt logs saved for all three judges", set(logs) == {"mistral", "groq", "cohere"})
check("every attempt has all required fields", all(REQ <= set(a) for l in logs.values() for a in l))
check("full prompts are stored (not truncated)", all(len(a["user_prompt"]) > 1000 and len(a["system_prompt"]) > 1000 for l in logs.values() for a in l))
check("mistral: original rejected, repair attempt 2 selected", [a["selected"] for a in logs["mistral"]] == [False, True] and logs["mistral"][0]["type"] == "original" and logs["mistral"][1]["type"] == "repair")
check("groq: rate limit retried automatically and logged", logs["groq"][0]["api_retries"] and logs["groq"][0]["selected"])
check("cohere: too-long input labelled, not retried", out["judge_results"]["cohere"].get("status") == "input_too_long" and len(logs["cohere"]) == 1 and not logs["cohere"][0]["selected"])
check("generation settings recorded (temperature 0)", all(a["generation_config"]["temperature"] == 0 for l in logs.values() for a in l))
check("failed judge is missing, not scored", out["aggregated"]["n_usable_judges"] == 2 and "cohere" not in out["aggregated"]["usable_judges"])
check("no score of 0 anywhere", all(v["mean"] != 0 for v in out["aggregated"]["factor_scores"].values()))
check("selection rule recorded", "scores never consulted" in out["selection_rule"])
print(f"\n{sum(results)}/{len(results)} checks passed (temporary output: {tmp})")
sys.exit(0 if all(results) else 1)
