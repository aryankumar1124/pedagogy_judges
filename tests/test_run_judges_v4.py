"""
Tests the judge runner (m3/run_judges_v4.py) with simulated provider SDKs: no API calls, no keys, temp folders only.
Run from repo root:  python3 tests/test_run_judges_v4.py
"""
import copy, json, os, sys, tempfile, types
sys.path.insert(0, os.getcwd())

class _R: pass
def _usage(i, o):
    u = _R(); u.prompt_tokens = i; u.completion_tokens = o; return u
def _oa(text, model, usage=True):
    r = _R(); r.choices = [_R()]; r.choices[0].message = _R(); r.choices[0].message.content = text
    r.model = model; r.usage = _usage(1000, 500) if usage else None; return r
def _co(text):
    r = _R(); c = _R(); c.type = "text"; c.text = text; r.message = _R(); r.message.content = [c]
    r.usage = _R(); r.usage.tokens = _R(); r.usage.tokens.input_tokens = 2000; r.usage.tokens.output_tokens = 400; return r
SCRIPTS = {"mistral": [], "groq": [], "cohere": []}
CALLS = {"mistral": 0, "groq": 0, "cohere": 0}
NO_USAGE = set()
def _next(name, wrap):
    CALLS[name] += 1
    x = SCRIPTS[name].pop(0)
    if isinstance(x, BaseException): raise x
    return wrap(x)
class _Mistral:
    def __init__(self, api_key=None): self.chat = self
    def complete(self, **kw):
        return _next("mistral", lambda x: _oa(x, "mistral-small-2603", "mistral" not in NO_USAGE))
class _Groq:
    def __init__(self, api_key=None): self.chat = self; self.completions = self
    def create(self, **kw): return _next("groq", lambda x: _oa(x, "qwen/qwen3.8-27b"))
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

CFG = RJ.load_config()
SEED = "I think pass-by-reference copies the value, so x stays 3."
def make_export(eid, tutor=True, role="development_pilot"):
    turns = [{"turn_id": "S00", "role": "student", "index": 0, "text": SEED}]
    if tutor:
        turns += [{"turn_id": "T01", "role": "tutor", "index": 1, "text": "In pass-by-reference the parameter is an alias for x. What happens to x when a changes?"},
                  {"turn_id": "S02", "role": "student", "index": 2, "text": "Then x changes too, so x becomes 5."}]
    for t in turns:
        t.update({k: None for k in C.EXPORT_REQUIRED["turn"] if k not in t}); t["consolidation"] = False
    return {"dataset": {**{k: "x" for k in C.EXPORT_REQUIRED["dataset"]}, "episode_id": eid, "run_id": "run1", "dataset_role": role},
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

with tempfile.TemporaryDirectory() as D:
    def fresh(name, cap=100.0):
        d = os.path.join(D, name); os.makedirs(d); return d, RJ.Ledger(os.path.join(d, "spend_ledger.jsonl"), cap)

    # 1. mixed outcomes
    out, L = fresh("mixed")
    SCRIPTS["mistral"] = [json.dumps(good(4))]
    SCRIPTS["groq"] = [Exception("429 rate limit, try again in 5ms"), json.dumps(bad), "```json\n" + json.dumps(good(2)) + "\n```"]
    SCRIPTS["cohere"] = ["not json", json.dumps(bad), json.dumps(bad), json.dumps(bad)]
    rec = RJ.run_episode(make_export("E1"), CFG, out, L)
    t("mistral valid first try", rec["judges"]["mistral"]["status"] == "valid" and rec["judges"]["mistral"]["selected_attempt"] == 1)
    t("groq: retry logged, repair accepted, fenced JSON parsed", rec["judges"]["groq"]["status"] == "valid" and rec["judges"]["groq"]["n_attempts"] == 2
      and len([e for e in rec["attempt_logs"] if e["judge"] == "groq"][0]["api_retries"]) == 1)
    t("cohere: original + 3 repairs, then missing", rec["judges"]["cohere"] == {**rec["judges"]["cohere"], "status": "invalid_after_repairs", "n_attempts": 4})
    t("missing judge excluded from aggregation (never 0)", rec["aggregated"]["n_usable_judges"] == 2 and rec["aggregated"]["factors"]["PCK"]["mean"] == 3)
    t("resolved model and token usage recorded", [e["model_resolved"] for e in rec["attempt_logs"] if e["judge"] == "mistral"] == ["mistral-small-2603"]
      and rec["attempt_logs"][0]["input_tokens"] == 1000 and rec["attempt_logs"][0]["output_tokens"] == 500)
    exp_cost = (1000 * 0.15 + 500 * 0.60) / 1e6
    t("cost computed from usage and config prices", abs(rec["attempt_logs"][0]["cost_usd"] - exp_cost) < 1e-12)
    led = RJ._read_jsonl(os.path.join(out, "spend_ledger.jsonl"))
    t("every paid call in the ledger (1 mistral + 2 groq + 4 cohere)", len(led) == 7 and abs(sum(x["cost_usd"] for x in led) - L.total) < 1e-12)
    att = RJ._read_jsonl(os.path.join(out, "attempts.jsonl"))
    need = {"judge", "attempt", "type", "provider", "model_requested", "model_resolved", "generation_config", "config_sha256",
            "contract_version", "validator_version", "rubric_version", "reference_version", "question_version", "episode_id",
            "dataset_role", "timestamp", "system_prompt", "user_prompt", "raw_output", "input_tokens", "output_tokens", "cost_usd",
            "valid", "problems", "api_retries", "selected"}
    t("attempts.jsonl holds all 7 attempts with all Appendix B fields", len(att) == 7 and all(need <= set(e) for e in att))
    t("API key never written", SECRET not in open(os.path.join(out, "attempts.jsonl")).read() and SECRET not in json.dumps(rec))
    t("judge prompts carry no tutor model, provider or condition", all(w not in e["user_prompt"] for e in att for w in ("gpt-5-mini", "openai", "C1")))

    # 2. too long (provider) and permanent error
    out, L = fresh("errors")
    SCRIPTS["mistral"] = [Exception("400 Please reduce the length of the messages")]
    SCRIPTS["groq"] = [Exception("401 invalid api key")]
    SCRIPTS["cohere"] = [json.dumps(good(5))]
    rec2 = RJ.run_episode(make_export("E2"), CFG, out, L)
    t("provider context error -> input_too_long, not retried or repaired", rec2["judges"]["mistral"]["status"] == "input_too_long" and rec2["judges"]["mistral"]["n_attempts"] == 1)
    t("permanent API error -> failed, not repaired", rec2["judges"]["groq"]["status"] == "failed" and rec2["judges"]["groq"]["n_attempts"] == 1)
    t("one usable judge still aggregates", rec2["aggregated"]["n_usable_judges"] == 1)

    # 3. estimated input over the context window -> no call
    out, L = fresh("toolong")
    small = copy.deepcopy(CFG); small["judges"]["mistral"]["context_window_tokens"] = 10
    before = dict(CALLS)
    rec3 = RJ.run_episode(make_export("E3"), small, out, L, judges=["mistral"])
    t("over-context input -> input_too_long without any call", rec3["judges"]["mistral"]["status"] == "input_too_long" and CALLS == before)
    t("no usable judge -> missing_eval with null means", rec3["episode_status"] == "missing_eval" and all(v["mean"] is None for v in rec3["aggregated"]["factors"].values()))

    # 4. no tutor turn, invalid export, wrong role
    out, L = fresh("refusals")
    before = dict(CALLS)
    t("no tutor turn -> no call, no_tutor_response", RJ.run_episode(make_export("E4", tutor=False), CFG, out, L)["episode_status"] == "no_tutor_response" and CALLS == before)
    broken = make_export("E5"); broken["question"]["seed_sha256"] = "0" * 64
    try:
        RJ.run_episode(broken, CFG, out, L); t("invalid export refused", False)
    except ValueError:
        t("invalid export refused", True)
    try:
        RJ.run_episode(make_export("E6", role="matched_main"), CFG, out, L, expect_role="development_pilot"); t("main-study export refused in a pilot run", False)
    except ValueError:
        t("main-study export refused in a pilot run", True)

    # 5. budget
    out, L = fresh("budget", cap=0.0005)
    before = dict(CALLS)
    try:
        RJ.run_episode(make_export("E7"), CFG, out, L, judges=["cohere"]); t("call refused when worst case exceeds the cap", False)
    except RJ.BudgetExceeded:
        t("call refused when worst case exceeds the cap (no call made)", CALLS == before and L.total == 0)
    out, L = fresh("noUsage")
    NO_USAGE.add("mistral"); SCRIPTS["mistral"] = [json.dumps(good(3))]
    r = RJ.run_episode(make_export("E8"), CFG, out, L, judges=["mistral"]); NO_USAGE.clear()
    worst = r["attempt_logs"][0]
    t("missing usage -> charged at worst case and marked estimated", worst["cost_estimated"] and worst["cost_usd"] > 0
      and abs(worst["cost_usd"] - (worst["estimated_input_tokens"] * 0.15 + 4096 * 0.60) / 1e6) < 1e-12)
    L2 = RJ.Ledger(os.path.join(out, "spend_ledger.jsonl"), 100)
    t("ledger total survives a restart", abs(L2.total - L.total) < 1e-12 and L2.total > 0)

    # 6. crash recovery
    out, L = fresh("crash")
    SCRIPTS["mistral"] = [json.dumps(good(4))]; SCRIPTS["groq"] = [KeyboardInterrupt()]
    try:
        RJ.run_episode(make_export("E9"), CFG, out, L); t("simulated crash interrupts the run", False)
    except KeyboardInterrupt:
        t("simulated crash interrupts the run", True)
    ck = os.path.join(out, "E9__run1.checkpoint.json")
    t("checkpoint keeps the completed judge", os.path.exists(ck) and "mistral" in json.load(open(ck))["judges"])
    before = dict(CALLS)
    SCRIPTS["groq"] = [json.dumps(good(2))]; SCRIPTS["cohere"] = [json.dumps(good(3))]
    rec9 = RJ.run_episode(make_export("E9"), CFG, out, L)
    t("resume reuses the completed judge (no new mistral call)", CALLS["mistral"] == before["mistral"] and rec9["judges"]["mistral"]["status"] == "valid")
    t("resume finishes the other judges", rec9["episode_status"] == "scored" and rec9["aggregated"]["n_usable_judges"] == 3)
    # crash after a valid attempt was logged but before the checkpoint: the logged valid attempt is selected, not re-paid
    out, L = fresh("crash2")
    ji, _ = C.build_judge_input(make_export("E10"))
    ids = {"run_id": "run1", "episode_id": "E10", "dataset_role": "development_pilot", "reference_version": "x", "question_version": "x"}
    SCRIPTS["cohere"] = [json.dumps(bad), json.dumps(good(5))]
    RJ.score_with_judge("cohere", CFG, ji, ids, out, L)          # logs 2 attempts, no checkpoint written
    before = dict(CALLS)
    SCRIPTS["mistral"] = [json.dumps(good(3))]; SCRIPTS["groq"] = [json.dumps(good(3))]
    rec10 = RJ.run_episode(make_export("E10"), CFG, out, L)
    t("logged valid attempt reused after a crash (first-valid rule, no re-pay)", CALLS["cohere"] == before["cohere"]
      and rec10["judges"]["cohere"]["selected_attempt"] == 2 and rec10["selected_outputs"]["cohere"]["factors"]["PCK"]["score"] == 5)

    # 7. prompt fingerprint and Mistral chunked content
    wrong = copy.deepcopy(CFG); wrong["judge_system_prompt_sha256"] = "0" * 64
    try:
        RJ.check_prompt(wrong); t("runner refuses a prompt that does not match the config", False)
    except SystemExit:
        t("runner refuses a prompt that does not match the config", True)
    ch1 = types.SimpleNamespace(type="thinking", text="secret reasoning"); ch2 = types.SimpleNamespace(type="text", text='{"a": 1}')
    t("chunked content: thinking dropped, text kept", RJ._text([ch1, ch2]) == '{"a": 1}' and RJ._text("plain") == "plain")

    # 8. CLI: role required, resume skips, cap can only be lowered, no partial files
    ex, out = os.path.join(D, "ex"), os.path.join(D, "cli"); os.makedirs(ex)
    json.dump(make_export("E11"), open(os.path.join(ex, "E11.json"), "w"))
    SCRIPTS["mistral"] = [json.dumps(good(3))]; SCRIPTS["groq"] = [json.dumps(good(3))]; SCRIPTS["cohere"] = [json.dumps(good(3))]
    RJ.main(["--exports", ex, "--out", out, "--expect-role", "development_pilot"])
    f = os.path.join(out, "E11__run1.judged.json"); first = open(f).read(); calls = dict(CALLS)
    RJ.main(["--exports", ex, "--out", out, "--expect-role", "development_pilot"])
    t("CLI writes one record; rerun skips it without calls", json.loads(first)["episode_status"] == "scored" and CALLS == calls and open(f).read() == first)
    t("no partial or checkpoint files left behind", not [x for x in os.listdir(out) if x.endswith((".partial", ".checkpoint.json"))])
    try:
        RJ.main(["--exports", ex, "--out", out, "--expect-role", "development_pilot", "--cap-usd", "1000"]); t("cap cannot be raised from the command line", False)
    except SystemExit:
        t("cap cannot be raised from the command line", True)

print(f"\n{n - fails}/{n} checks passed"); sys.exit(1 if fails else 0)
