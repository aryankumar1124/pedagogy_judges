"""
Tests the M3 judge runner (m3/run_judges_v4.py) with simulated provider SDKs: no API calls, no keys, temp folders only.
Run from repo root:  python3 tests/test_run_judges_v4.py
"""
import copy, json, os, sys, tempfile, types
sys.path.insert(0, os.getcwd())

class _R: pass
def _oa(text):
    r = _R(); r.choices = [_R()]; r.choices[0].message = _R(); r.choices[0].message.content = text; return r
def _co(text):
    r = _R(); c = _R(); c.text = text; r.message = _R(); r.message.content = [c]; return r
SCRIPTS = {"mistral": [], "groq": [], "cohere": []}
CALLS = {"mistral": 0, "groq": 0, "cohere": 0}
def _next(name, wrap):
    CALLS[name] += 1
    x = SCRIPTS[name].pop(0)
    if isinstance(x, Exception): raise x
    return wrap(x)
class _Mistral:
    def __init__(self, api_key=None): self.chat = self
    def complete(self, **kw): return _next("mistral", _oa)
class _Groq:
    def __init__(self, api_key=None): self.chat = self; self.completions = self
    def create(self, **kw): return _next("groq", _oa)
class _Cohere:
    def __init__(self, api_key=None): pass
    def chat(self, **kw): return _next("cohere", _co)
sys.modules["mistralai"] = types.ModuleType("mistralai")
sys.modules["mistralai.client"] = types.SimpleNamespace(Mistral=_Mistral)
sys.modules["groq"] = types.SimpleNamespace(Groq=_Groq)
sys.modules["cohere"] = types.SimpleNamespace(ClientV2=_Cohere)
SECRET = "sk-test-SECRET-should-never-appear"
for k in ("MISTRAL_API_KEY", "GROQ_API_KEY", "COHERE_API_KEY"):
    os.environ[k] = SECRET

import judges.api_retry as api_retry
api_retry.time.sleep = lambda s: None
import m3.judge_contract_v4 as C
import m3.run_judges_v4 as RJ

SEED = "I think pass-by-reference copies the value, so x stays 3."
def make_export(eid, tutor=True):
    turns = [{"turn_id": "S00", "role": "student", "index": 0, "text": SEED}]
    if tutor:
        turns += [{"turn_id": "T01", "role": "tutor", "index": 1, "text": "In pass-by-reference the parameter is an alias for x. What happens to x when a changes?"},
                  {"turn_id": "S02", "role": "student", "index": 2, "text": "Then x changes too, so x becomes 5."}]
    for t in turns:
        t.update({k: None for k in C.EXPORT_REQUIRED["turn"] if k not in t}); t["consolidation"] = False
    return {"dataset": {**{k: "x" for k in C.EXPORT_REQUIRED["dataset"]}, "episode_id": eid, "run_id": "run1"},
            "question": {**{k: "x" for k in C.EXPORT_REQUIRED["question"]}, "seed_text": SEED, "seed_sha256": C.sha256(SEED),
                         "question_text": "Q", "reference_solution": "REF", "misconception": "copy instead of alias"},
            "condition": {**{k: "x" for k in C.EXPORT_REQUIRED["condition"]}, "tutor_provider": "openai", "tutor_model": "gpt-5-mini",
                          "prompt_condition": "C1"},
            "turns": turns, "checker_events": [], "termination": {"reason": "solved", "final_turn_id": turns[-1]["turn_id"]}}

def good(score=3):
    return {"factors": {k: {"applicability": "Applicable", "applicability_reason": "r", "score": score, "reasoning": "r",
                            "evidence": [{"turn_id": "T01", "quote": "the parameter is an alias for x"}]} for k in C.FACTOR_KEYS},
            "critical_flags": {k: {"present": False, "turn_ids": []} for k in C.FLAG_KEYS},
            "diagnosis": {"value": "yes", "evidence": []}, "adaptation": {"value": "not applicable", "opportunities": 0, "evidence": []}}
bad = copy.deepcopy(good()); bad["factors"]["PCK"]["evidence"] = [{"turn_id": "T01", "quote": "invented words never said here"}]

n = fails = 0
def t(name, cond):
    global n, fails
    n += 1; fails += not cond; print(("PASS " if cond else "FAIL ") + name)

# 1. mixed outcomes in one episode
SCRIPTS["mistral"] = [json.dumps(good(4))]                                            # valid first try
SCRIPTS["groq"] = [Exception("429 rate limit, try again in 5ms"), json.dumps(bad), "```json\n" + json.dumps(good(2)) + "\n```"]  # retry, repair, fenced
SCRIPTS["cohere"] = ["not json", json.dumps(bad), json.dumps(bad), json.dumps(bad)]  # never valid
rec = RJ.run_episode(make_export("E1"))
t("mistral valid on first attempt", rec["judges"]["mistral"] == {"status": "valid", "n_attempts": 1, "selected_attempt": 1})
t("groq: API retry logged, repair accepted, fenced JSON parsed", rec["judges"]["groq"] == {"status": "valid", "n_attempts": 2, "selected_attempt": 2}
  and len([e for e in rec["attempt_logs"] if e["judge"] == "groq"][0]["api_retries"]) == 1)
t("cohere: 4 attempts (original + 3 repairs), then missing", rec["judges"]["cohere"] == {"status": "invalid_after_repairs", "n_attempts": 4, "selected_attempt": None})
t("missing judge excluded from aggregation (never 0)", rec["aggregated"]["n_usable_judges"] == 2 and rec["aggregated"]["factors"]["PCK"]["mean"] == 3
  and rec["aggregated"]["factors"]["PCK"]["individual_scores"] == {"mistral": 4, "groq": 2})
t("exactly one selected attempt per valid judge", sum(e["selected"] for e in rec["attempt_logs"]) == 2)
need = {"judge", "attempt", "type", "model", "generation_config", "contract_version", "validator_version", "rubric_version",
        "reference_version", "question_version", "episode_id", "timestamp", "system_prompt", "user_prompt", "raw_output",
        "valid", "problems", "api_retries", "selected"}
t("every attempt has all Appendix B fields", all(need <= set(e) for e in rec["attempt_logs"]) and len(rec["attempt_logs"]) == 7)
t("repair attempts carry the rejection reasons", all("YOUR PREVIOUS RESPONSE WAS REJECTED" in e["user_prompt"] for e in rec["attempt_logs"] if e["type"] == "repair"))
blob = json.dumps(rec)
t("API key never written", SECRET not in blob)
t("judge prompts carry no tutor model, provider or condition", all(w not in e["user_prompt"] for e in rec["attempt_logs"] for w in ("gpt-5-mini", "openai", "C1")))
t("episode status scored", rec["episode_status"] == "scored")

# 2. too-long input and permanent error
SCRIPTS["mistral"] = [Exception("400 Please reduce the length of the messages")]
SCRIPTS["groq"] = [Exception("401 invalid api key")]
SCRIPTS["cohere"] = [json.dumps(good(5))]
rec2 = RJ.run_episode(make_export("E2"))
t("too-long input labelled input_too_long, not retried", rec2["judges"]["mistral"]["status"] == "input_too_long" and rec2["judges"]["mistral"]["n_attempts"] == 1)
t("permanent API error labelled failed, not repaired", rec2["judges"]["groq"]["status"] == "failed" and rec2["judges"]["groq"]["n_attempts"] == 1)
t("one usable judge still aggregates", rec2["aggregated"]["n_usable_judges"] == 1 and rec2["aggregated"]["factors"]["Coaching"]["mean"] == 5)

# 3. all judges fail -> missing_eval, not 0
SCRIPTS["mistral"] = [Exception("400 context length exceeded")]
SCRIPTS["groq"] = [Exception("403 forbidden")]
SCRIPTS["cohere"] = [Exception("400 maximum context")]
rec3 = RJ.run_episode(make_export("E3"))
t("no usable judge -> missing_eval with null means", rec3["episode_status"] == "missing_eval" and all(v["mean"] is None for v in rec3["aggregated"]["factors"].values()))

# 4. no tutor turn -> no calls
before = dict(CALLS)
rec4 = RJ.run_episode(make_export("E4", tutor=False))
t("no tutor turn -> no judge call, status no_tutor_response", rec4["episode_status"] == "no_tutor_response" and CALLS == before)

# 5. invalid export is refused before any call
broken = make_export("E5"); broken["question"]["seed_sha256"] = "0" * 64
try:
    RJ.run_episode(broken); t("invalid export refused", False)
except ValueError:
    t("invalid export refused", True)

# 6. CLI: writes records, resume skips existing files and never overwrites
with tempfile.TemporaryDirectory() as d:
    ex, out = os.path.join(d, "ex"), os.path.join(d, "out"); os.makedirs(ex)
    json.dump(make_export("E6"), open(os.path.join(ex, "E6.json"), "w"))
    SCRIPTS["mistral"] = [json.dumps(good(3))]; SCRIPTS["groq"] = [json.dumps(good(3))]; SCRIPTS["cohere"] = [json.dumps(good(3))]
    RJ.main(["--exports", ex, "--out", out])
    f = os.path.join(out, "E6__run1.judged.json"); first = open(f).read()
    calls = dict(CALLS)
    RJ.main(["--exports", ex, "--out", out])
    t("CLI writes one record per episode", os.path.exists(f) and json.loads(first)["episode_status"] == "scored")
    t("rerun skips the existing record: no calls, file unchanged", CALLS == calls and open(f).read() == first)
    t("no partial files left behind", not [x for x in os.listdir(out) if x.endswith(".partial")])

print(f"\n{n - fails}/{n} checks passed"); sys.exit(1 if fails else 0)
