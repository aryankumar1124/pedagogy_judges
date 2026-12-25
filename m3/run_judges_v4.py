"""
M3 runnable judge pipeline for the matched study (draft; frozen at M4 into frozen_judge_config.json).

For each exported episode: validate the export -> build the blinded judge input -> call each judge with the rubric-v1
prompt -> validate (v4) -> up to three repairs -> select the FIRST valid attempt (score-blind) -> aggregate (v4).
Every attempt is logged with provider, model, settings, contract/rubric/reference versions, full prompts, raw output,
validation result, API retries, original/repair type and a `selected` flag (plan Appendix B). Missing judges stay
missing; too-long inputs get status input_too_long; nothing is ever scored 0. Output is append-only: an episode whose
record already exists is skipped, never overwritten.

The production M1 judges (judges/*_judge.py) are unchanged. Model names below are the M1 judges; Swayam's resource
plan proposes a Mistral model change, which is applied only if approved, by editing JUDGES and recording it.

Usage (repo root; API keys in .env, never logged):
    python3 m3/run_judges_v4.py --exports <folder of export JSON> --out <output folder> [--judges mistral,groq,cohere]
"""
import argparse, datetime, glob, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import m3.judge_contract_v4 as C
import rubrics.pedagogy_rubric_v1 as R
from judges.api_retry import call_with_retry, InputTooLongError

RUNNER_VERSION = "run_judges_v4-draft-2026-12-25"
MAX_ATTEMPTS = 4          # original + up to three repairs (protocol §4)
SELECTION_RULE = "first valid attempt in order: original, repair 1, repair 2, repair 3 (score-blind)"


def _mistral_client():
    from mistralai.client import Mistral
    return Mistral(api_key=os.environ["MISTRAL_API_KEY"])


def _groq_client():
    from groq import Groq
    return Groq(api_key=os.environ["GROQ_API_KEY"])


def _cohere_client():
    import cohere
    return cohere.ClientV2(api_key=os.environ["COHERE_API_KEY"])


def _msgs(system, user):
    return [{"role": "system", "content": system}, {"role": "user", "content": user}]


JUDGES = {
    "mistral": {"model": "mistral-medium-latest", "config": {"response_format": {"type": "json_object"}, "temperature": 0},
                "client": _mistral_client,
                "call": lambda c, m, cfg, s, u: c.chat.complete(model=m, **cfg, messages=_msgs(s, u)).choices[0].message.content},
    "groq": {"model": "qwen/qwen3.8-27b", "config": {"response_format": {"type": "json_object"}, "max_tokens": 8000, "temperature": 0},
             "client": _groq_client,
             "call": lambda c, m, cfg, s, u: c.chat.completions.create(model=m, **cfg, messages=_msgs(s, u)).choices[0].message.content},
    "cohere": {"model": "command-a-03-2025", "config": {"response_format": {"type": "json_object"}, "temperature": 0},
               "client": _cohere_client,
               "call": lambda c, m, cfg, s, u: c.chat(model=m, **cfg, messages=_msgs(s, u)).message.content[0].text},
}


def repair_note(problems):
    return ("\n\nYOUR PREVIOUS RESPONSE WAS REJECTED. Fix ALL of these problems and return the COMPLETE corrected JSON "
            "(all six factors, all four flags, diagnosis and adaptation):\n" + "\n".join(f"- {p}" for p in problems))


def parse_json(text):
    """Accepts a JSON object, optionally wrapped in a markdown fence. Returns (obj, problem)."""
    t = re.sub(r"^```(?:json)?\s*|\s*```$", "", (text or "").strip())
    try:
        obj = json.loads(t)
    except json.JSONDecodeError as e:
        return None, f"Response was not valid JSON: {e}"
    return (obj, None) if isinstance(obj, dict) else (None, "Response was not a JSON object")


def score_with_judge(name, judge_input, episode_versions, attempt_log, client=None):
    """Runs one judge with repairs. Appends every attempt to attempt_log. Returns (status, selected_output_or_None)."""
    spec = JUDGES[name]
    system, base_user = C.build_system_prompt_v4(), C.build_user_prompt_v4(judge_input)
    client = client or spec["client"]()
    problems = []
    for attempt in range(1, MAX_ATTEMPTS + 1):
        user = base_user + (repair_note(problems) if problems else "")
        entry = {"judge": name, "attempt": attempt, "type": "original" if attempt == 1 else "repair",
                 "model": spec["model"], "generation_config": spec["config"], "runner_version": RUNNER_VERSION,
                 "contract_version": C.CONTRACT_VERSION, "validator_version": C.VALIDATOR_VERSION,
                 "rubric_version": R.RUBRIC_VERSION, **episode_versions,
                 "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
                 "system_prompt_sha256": C.sha256(system), "system_prompt": system, "user_prompt": user,
                 "raw_output": None, "valid": False, "problems": [], "api_retries": [], "selected": False}
        attempt_log.append(entry)
        try:
            raw = call_with_retry(lambda: spec["call"](client, spec["model"], spec["config"], system, user),
                                  retry_log=entry["api_retries"])
        except InputTooLongError as e:
            entry["problems"] = [f"Input too long for model context: {e}"]
            return "input_too_long", None
        except Exception as e:  # permanent API error: no repair can help
            entry["problems"] = [f"API error: {type(e).__name__}: {e}"]
            return "failed", None
        entry["raw_output"] = raw
        obj, perr = parse_json(raw)
        if perr:
            entry["problems"] = problems = [perr]
            continue
        ok, problems = C.validate_v4_output(obj, judge_input)
        entry["valid"], entry["problems"] = ok, problems
        if ok:
            entry["selected"] = True
            return "valid", obj
    return "invalid_after_repairs", None


def run_episode(export, judges=("mistral", "groq", "cohere"), clients=None):
    probs = C.validate_export(export)
    if probs:
        raise ValueError(f"export {export.get('dataset', {}).get('episode_id')} fails the contract: {probs}")
    judge_input, n_redacted = C.build_judge_input(export)
    q = export["question"]
    versions = {"episode_id": export["dataset"]["episode_id"], "run_id": export["dataset"]["run_id"],
                "reference_version": q["reference_version"], "question_version": q["question_version"]}
    rec = {**versions, "runner_version": RUNNER_VERSION, "contract_version": C.CONTRACT_VERSION,
           "rubric_version": R.RUBRIC_VERSION, "selection_rule": SELECTION_RULE, "redactions_in_judge_input": n_redacted,
           "judge_input_sha256": C.sha256(json.dumps(judge_input, sort_keys=True, ensure_ascii=False)),
           "judges": {}, "attempt_logs": [], "selected_outputs": {}}
    if not any(t["role"] == "tutor" for t in judge_input["turns"]):
        rec.update(episode_status="no_tutor_response", aggregated=None)
        return rec
    for name in judges:
        log = []
        status, out = score_with_judge(name, judge_input, versions, log, client=(clients or {}).get(name))
        rec["attempt_logs"] += log
        rec["judges"][name] = {"status": status, "n_attempts": len(log),
                               "selected_attempt": next((e["attempt"] for e in log if e["selected"]), None)}
        if out is not None:
            rec["selected_outputs"][name] = out
    rec["aggregated"] = C.aggregate_v4(rec["selected_outputs"])
    rec["episode_status"] = "scored" if rec["selected_outputs"] else "missing_eval"
    return rec


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--exports", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--judges", default="mistral,groq,cohere")
    a = ap.parse_args(argv)
    try:
        from dotenv import load_dotenv
        load_dotenv()
    except ImportError:
        pass
    os.makedirs(a.out, exist_ok=True)
    judges = [j.strip() for j in a.judges.split(",") if j.strip()]
    unknown = set(judges) - set(JUDGES)
    if unknown:
        sys.exit(f"unknown judges: {sorted(unknown)}")
    done = skipped = 0
    for path in sorted(glob.glob(os.path.join(a.exports, "*.json"))):
        export = json.load(open(path))
        target = os.path.join(a.out, f"{export['dataset']['episode_id']}__{export['dataset']['run_id']}.judged.json")
        if os.path.exists(target):
            skipped += 1; continue       # append-only: never overwrite an existing record
        rec = run_episode(export, judges)
        tmp = target + ".partial"
        with open(tmp, "w") as f:
            json.dump(rec, f, indent=1, ensure_ascii=False)
        os.replace(tmp, target)          # atomic: a crash never leaves a half-written record
        done += 1
        print(f"{rec['episode_id']}: {rec['episode_status']} {({j: s['status'] for j, s in rec['judges'].items()})}")
    print(f"done {done}, skipped existing {skipped}")


if __name__ == "__main__":
    main()
