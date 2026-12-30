"""
Runnable judge pipeline for the matched study (M3 build, M4 live-readiness). Reads m4/frozen_judge_config.json.

For each exported episode: validate the export -> check its dataset role -> build the blinded judge input -> call each
judge with the rubric-v1.1 prompt -> validate (v4.1) -> up to three repairs -> select the FIRST valid attempt
(score-blind) -> aggregate (v4).

Safety and records (plan Appendix B; Swayam's M4 requirements):
  - Refuses to run if the judge system prompt does not match the fingerprint in the config (agreed prompts only).
  - Every attempt is appended to <out>/attempts.jsonl BEFORE the runner moves on: provider, requested and resolved model,
    settings, versions, full prompts, raw output, token usage, cost, validation result, API retries, selected flag.
  - Spending: <out>/spend_ledger.jsonl is persistent across restarts; a call is refused when its worst-case cost would
    push the total over the configured cap, and the run stops cleanly (status budget_stop).
  - Interruption recovery: per-episode checkpoints after each judge; on restart, completed judges are reused and an
    interrupted judge resumes from its logged attempts, keeping the first-valid rule (a valid attempt logged before a
    crash is selected, never re-paid).
  - Missing judges stay missing; too-long inputs -> input_too_long; nothing is scored 0; final records are written
    atomically and never overwritten.

Usage (repo root; keys in .env, never logged):
    python3 m3/run_judges_v4.py --exports <dir> --out <dir> --expect-role development_pilot [--judges mistral,groq,cohere]
"""
import argparse, datetime, glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import m3.judge_contract_v4 as C
import rubrics.pedagogy_rubric_v1 as R
from judges.api_retry import call_with_retry, InputTooLongError

RUNNER_VERSION = "run_judges_v4-2026-12-30"
DEFAULT_CONFIG = "m4/frozen_judge_config.json"


class BudgetExceeded(Exception):
    pass


def load_config(path=DEFAULT_CONFIG):
    cfg = json.load(open(path))
    cfg["_sha256"] = C.sha256(json.dumps({k: v for k, v in cfg.items() if not k.startswith("_")}, sort_keys=True))
    return cfg


def check_prompt(cfg):
    got = C.sha256(C.build_system_prompt_v4())
    if got != cfg["judge_system_prompt_sha256"]:
        raise SystemExit(f"Judge system prompt {got[:12]} does not match the configured {cfg['judge_system_prompt_sha256'][:12]}: "
                         "rebuild the config after any rubric/prompt change and record it in the change log.")


# ---------- provider adapters (imports are lazy so tests can substitute SDKs) ----------
def make_client(provider):
    if provider == "mistral":
        from mistralai.client import Mistral
        return Mistral(api_key=os.environ["MISTRAL_API_KEY"])
    if provider == "groq":
        from groq import Groq
        return Groq(api_key=os.environ["GROQ_API_KEY"])
    if provider == "cohere":
        import cohere
        return cohere.ClientV2(api_key=os.environ["COHERE_API_KEY"])
    raise ValueError(provider)


def _text(content):
    """Message content may be a string or a list of chunks (text / thinking); keep text chunks only."""
    if isinstance(content, str):
        return content
    parts = []
    for ch in content or []:
        kind = getattr(ch, "type", None) if not isinstance(ch, dict) else ch.get("type")
        txt = getattr(ch, "text", None) if not isinstance(ch, dict) else ch.get("text")
        if txt is not None and kind in (None, "text"):
            parts.append(txt)
    return "".join(parts)


def call_provider(provider, client, model, gen, system, user):
    """Returns (text, input_tokens, output_tokens, resolved_model)."""
    msgs = [{"role": "system", "content": system}, {"role": "user", "content": user}]
    if provider == "mistral":
        r = client.chat.complete(model=model, messages=msgs, **gen)
    elif provider == "groq":
        r = client.chat.completions.create(model=model, messages=msgs, **gen)
    elif provider == "cohere":
        r = client.chat(model=model, messages=msgs, **gen)
        u = getattr(getattr(r, "usage", None), "tokens", None) or getattr(getattr(r, "usage", None), "billed_units", None)
        return (_text(r.message.content), getattr(u, "input_tokens", None), getattr(u, "output_tokens", None), None)
    else:
        raise ValueError(provider)
    u = getattr(r, "usage", None)
    return (_text(r.choices[0].message.content), getattr(u, "prompt_tokens", None), getattr(u, "completion_tokens", None),
            getattr(r, "model", None))


# ---------- records ----------
def _append_jsonl(path, obj):
    with open(path, "a") as f:
        f.write(json.dumps(obj, ensure_ascii=False) + "\n"); f.flush(); os.fsync(f.fileno())


def _read_jsonl(path):
    if not os.path.exists(path):
        return []
    out = []
    for line in open(path):
        line = line.strip()
        if line:
            try:
                out.append(json.loads(line))
            except json.JSONDecodeError:
                pass  # a line cut off by a crash is ignored; complete lines are kept
    return out


def _atomic_json(path, obj):
    tmp = path + ".partial"
    with open(tmp, "w") as f:
        json.dump(obj, f, indent=1, ensure_ascii=False); f.flush(); os.fsync(f.fileno())
    os.replace(tmp, path)


class Ledger:
    def __init__(self, path, cap):
        self.path, self.cap = path, cap
        self.total = sum(float(x.get("cost_usd", 0)) for x in _read_jsonl(path))

    def check(self, worst_case):
        if self.total + worst_case > self.cap + 1e-12:
            raise BudgetExceeded(f"spent ${self.total:.4f}; next call could cost ${worst_case:.4f}; cap ${self.cap:.2f}")

    def add(self, entry):
        self.total += entry["cost_usd"]; _append_jsonl(self.path, entry)


def est_tokens(text):
    return len(text) // 3 + 1   # conservative (over-estimates) for English and code


def repair_note(problems):
    return ("\n\nYOUR PREVIOUS RESPONSE WAS REJECTED. Fix ALL of these problems and return the COMPLETE corrected JSON "
            "(all six factors, all four flags, diagnosis and adaptation):\n" + "\n".join(f"- {p}" for p in problems))


def parse_json(text):
    t = re.sub(r"^```(?:json)?\s*|\s*```$", "", (text or "").strip())
    try:
        obj = json.loads(t)
    except json.JSONDecodeError as e:
        return None, f"Response was not valid JSON: {e}"
    return (obj, None) if isinstance(obj, dict) else (None, "Response was not a JSON object")


def score_with_judge(name, cfg, judge_input, ids, out_dir, ledger, client=None):
    """Runs one judge with repairs, resuming from attempts already in attempts.jsonl. Returns (status, output, attempts)."""
    spec = cfg["judges"][name]
    system, base_user = C.build_system_prompt_v4(), C.build_user_prompt_v4(judge_input)
    att_path = os.path.join(out_dir, "attempts.jsonl")
    key = lambda e: (e.get("run_id"), e.get("episode_id"), e.get("judge"), e.get("config_sha256"))
    mine = (ids["run_id"], ids["episode_id"], name, cfg["_sha256"])
    prior = [e for e in _read_jsonl(att_path) if key(e) == mine]
    for e in prior:                                   # first-valid rule across a crash
        if e.get("valid"):
            e["selected"] = True
            return "valid", json.loads(e["parsed_output"]), prior
    if any(e.get("terminal") for e in prior):         # input_too_long / failed already recorded
        return prior[-1]["terminal"], None, prior
    attempts = list(prior)
    problems = prior[-1]["problems"] if prior else []
    for attempt in range(len(prior) + 1, cfg["max_attempts_per_judge"] + 1):
        user = base_user + (repair_note(problems) if problems else "")
        e = {**ids, "judge": name, "attempt": attempt, "type": "original" if attempt == 1 else "repair",
             "provider": spec["provider"], "model_requested": spec["model"], "model_resolved": None,
             "generation_config": spec["generation"], "runner_version": RUNNER_VERSION, "config_sha256": cfg["_sha256"],
             "config_version": cfg["config_version"], "contract_version": C.CONTRACT_VERSION,
             "validator_version": C.VALIDATOR_VERSION, "rubric_version": R.RUBRIC_VERSION,
             "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
             "system_prompt_sha256": C.sha256(system), "system_prompt": system, "user_prompt": user,
             "estimated_input_tokens": est_tokens(system + user), "over_planned_input_cap": False,
             "raw_output": None, "parsed_output": None, "input_tokens": None, "output_tokens": None, "cost_usd": 0.0,
             "cost_estimated": False, "valid": False, "problems": [], "api_retries": [], "selected": False, "terminal": None}
        if e["estimated_input_tokens"] > spec["context_window_tokens"]:
            e.update(problems=["Estimated input exceeds the judge's context window"], terminal="input_too_long")
            _append_jsonl(att_path, e); attempts.append(e); return "input_too_long", None, attempts
        e["over_planned_input_cap"] = e["estimated_input_tokens"] > cfg["judge_input_cap_tokens"]
        worst = (e["estimated_input_tokens"] * spec["usd_per_million_input"]
                 + spec["generation"]["max_tokens"] * spec["usd_per_million_output"]) / 1e6
        ledger.check(worst)                            # raises BudgetExceeded before any spend
        client = client or make_client(spec["provider"])
        try:
            text, tin, tout, resolved = call_with_retry(
                lambda: call_provider(spec["provider"], client, spec["model"], spec["generation"], system, user),
                retry_log=e["api_retries"])
        except InputTooLongError as ex:
            e.update(problems=[f"Input too long for model context: {ex}"], terminal="input_too_long")
            _append_jsonl(att_path, e); attempts.append(e); return "input_too_long", None, attempts
        except Exception as ex:
            e.update(problems=[f"API error: {type(ex).__name__}: {ex}"], terminal="failed")
            _append_jsonl(att_path, e); attempts.append(e); return "failed", None, attempts
        e.update(raw_output=text, model_resolved=resolved, input_tokens=tin, output_tokens=tout)
        if tin is None or tout is None:                # no usage reported: charge the worst case
            e["cost_usd"], e["cost_estimated"] = worst, True
        else:
            e["cost_usd"] = (tin * spec["usd_per_million_input"] + tout * spec["usd_per_million_output"]) / 1e6
        ledger.add({"timestamp": e["timestamp"], **ids, "judge": name, "attempt": attempt, "input_tokens": tin,
                    "output_tokens": tout, "cost_usd": e["cost_usd"], "cost_estimated": e["cost_estimated"]})
        obj, perr = parse_json(text)
        if perr:
            e["problems"] = problems = [perr]
        else:
            ok, problems = C.validate_v4_output(obj, judge_input)
            e.update(valid=ok, problems=problems, parsed_output=json.dumps(obj, ensure_ascii=False))
            if ok:
                e["selected"] = True
        _append_jsonl(att_path, e); attempts.append(e)
        if e["valid"]:
            return "valid", obj, attempts
    return "invalid_after_repairs", None, attempts


def run_episode(export, cfg, out_dir, ledger, judges=None, clients=None, expect_role=None):
    probs = C.validate_export(export)
    if probs:
        raise ValueError(f"export {export.get('dataset', {}).get('episode_id')} fails the contract: {probs}")
    role = export["dataset"]["dataset_role"]
    if expect_role and role != expect_role:
        raise ValueError(f"export {export['dataset']['episode_id']} has dataset_role {role!r}, expected {expect_role!r} "
                         "(pilot, main-study and held-out data are never mixed)")
    judges = judges or list(cfg["judges"])
    judge_input, n_red = C.build_judge_input(export)
    q, d = export["question"], export["dataset"]
    ids = {"run_id": d["run_id"], "episode_id": d["episode_id"], "dataset_role": role,
           "reference_version": q["reference_version"], "question_version": q["question_version"]}
    base = os.path.join(out_dir, f"{d['episode_id']}__{d['run_id']}")
    ckpt_path = base + ".checkpoint.json"
    ckpt = json.load(open(ckpt_path)) if os.path.exists(ckpt_path) else {"judges": {}, "selected_outputs": {}, "attempts": {}}
    rec = {**ids, "runner_version": RUNNER_VERSION, "config_version": cfg["config_version"], "config_sha256": cfg["_sha256"],
           "contract_version": C.CONTRACT_VERSION, "rubric_version": R.RUBRIC_VERSION, "selection_rule": cfg["selection_rule"],
           "redactions_in_judge_input": n_red,
           "judge_input_sha256": C.sha256(json.dumps(judge_input, sort_keys=True, ensure_ascii=False)),
           "judges": {}, "attempt_logs": [], "selected_outputs": {}}
    if not any(t["role"] == "tutor" for t in judge_input["turns"]):
        rec.update(episode_status="no_tutor_response", aggregated=None)
        return rec
    for name in judges:
        if name in ckpt["judges"]:                     # completed before an interruption
            status, out, logs = ckpt["judges"][name]["status"], ckpt["selected_outputs"].get(name), ckpt["attempts"][name]
        else:
            status, out, logs = score_with_judge(name, cfg, judge_input, ids, out_dir, ledger, client=(clients or {}).get(name))
            ckpt["judges"][name] = {"status": status}; ckpt["attempts"][name] = logs
            if out is not None:
                ckpt["selected_outputs"][name] = out
            _atomic_json(ckpt_path, ckpt)
        rec["attempt_logs"] += logs
        rec["judges"][name] = {"status": status, "n_attempts": len(logs),
                               "selected_attempt": next((e["attempt"] for e in logs if e.get("selected")), None),
                               "cost_usd": round(sum(e.get("cost_usd", 0) for e in logs), 6)}
        if out is not None:
            rec["selected_outputs"][name] = out
    rec["aggregated"] = C.aggregate_v4(rec["selected_outputs"])
    rec["episode_status"] = "scored" if rec["selected_outputs"] else "missing_eval"
    rec["_checkpoint"] = ckpt_path
    return rec


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--exports", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--expect-role", required=True, help="dataset_role every export must have, e.g. development_pilot")
    ap.add_argument("--config", default=DEFAULT_CONFIG); ap.add_argument("--judges", default="")
    ap.add_argument("--cap-usd", type=float, default=None, help="override the configured cap (lower only)")
    a = ap.parse_args(argv)
    try:
        from dotenv import load_dotenv
        load_dotenv()
    except ImportError:
        pass
    cfg = load_config(a.config); check_prompt(cfg)
    judges = [j.strip() for j in a.judges.split(",") if j.strip()] or list(cfg["judges"])
    unknown = set(judges) - set(cfg["judges"])
    if unknown:
        sys.exit(f"unknown judges: {sorted(unknown)}")
    cap = cfg["spending"]["pilot_judge_cap_usd"]
    if a.cap_usd is not None:
        if a.cap_usd > cap:
            sys.exit("--cap-usd can only lower the configured cap")
        cap = a.cap_usd
    os.makedirs(a.out, exist_ok=True)
    ledger = Ledger(os.path.join(a.out, "spend_ledger.jsonl"), cap)
    done = skipped = 0
    for path in sorted(glob.glob(os.path.join(a.exports, "*.json"))):
        export = json.load(open(path))
        d = export["dataset"]
        target = os.path.join(a.out, f"{d['episode_id']}__{d['run_id']}.judged.json")
        if os.path.exists(target):
            skipped += 1; continue                     # append-only
        try:
            rec = run_episode(export, cfg, a.out, ledger, judges, expect_role=a.expect_role)
        except BudgetExceeded as ex:
            print(f"budget_stop before {d['episode_id']}: {ex}. Progress is checkpointed; raise the cap only with approval.")
            break
        ckpt = rec.pop("_checkpoint", None)
        _atomic_json(target, rec)
        if ckpt and os.path.exists(ckpt):
            try:
                os.remove(ckpt)
            except OSError:
                pass
        done += 1
        print(f"{rec['episode_id']}: {rec['episode_status']} {({j: s['status'] for j, s in rec['judges'].items()})}")
    print(f"done {done}, skipped existing {skipped}, spent ${ledger.total:.4f} of ${cap:.2f}")


if __name__ == "__main__":
    main()
