"""
M3 step 6 (joint, Aryan's side): draft contract between Swayam's episode exports and the judge pipeline.

Contents (all DRAFT until the M4 freeze; production judges/ code is unchanged and still reproduces M1):
  - EXPORT_REQUIRED: required fields of one exported episode (plan Appendix B), checked by validate_export().
  - build_judge_input(): question, expert-approved reference, labelled misconception and turn-ID transcript ONLY.
    Never the checker decision, provider, model, condition, system prompt or simulator identity.
  - build_system_prompt_v4() / build_user_prompt_v4(): judge prompt generated from rubrics/pedagogy_rubric_v1.py.
  - validate_v4_output(): applicability-aware schema check; quotes must match the CITED turn (validator v3 matching);
    PCK, Feedback, Coaching and Engagement cannot be Not applicable once a tutor has responded (v4.1, M3 review).
  - aggregate_v4(): mean of available valid scores among judges marking Applicable; NA/IE never 0; flags and
    secondary measures reported separately with denominators.
"""
import hashlib, json, os, re, statistics, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from judges.validation import _normalize, _evidence_matches_teacher  # validator v3 quote matching
import rubrics.pedagogy_rubric_v1 as R

CONTRACT_VERSION = "contract-v4.1-2026-12-30"
VALIDATOR_VERSION = "v4.1"
AGGREGATION_VERSION = "v4"
FACTOR_KEYS = list(R.FACTORS)
TUTOR_EVIDENCE = [k for k, f in R.FACTORS.items() if f["tutor_evidence_required"]]
FLAG_KEYS = list(R.CRITICAL_FLAGS)
# Once a tutor has responded to the seeded incorrect start, these factors were needed: a missing behaviour is a low
# score (visible omission), never Not applicable (Dr Saha, M3 review, 30 Dec 2026).
NA_FORBIDDEN_AFTER_TUTOR_TURN = ["PCK", "Feedback", "Coaching", "Engagement"]

EXPORT_REQUIRED = {
    "dataset": ["dataset_id", "dataset_role", "protocol_version", "run_id", "episode_id", "original_episode_id",
                "collection_date", "code_revision", "planned_slot", "status"],
    "question": ["problem_id", "topic", "objective", "difficulty_rationale", "question_text", "question_version",
                 "seed_id", "seed_text", "seed_sha256", "misconception", "reference_solution",
                 "reference_version", "provenance"],
    "condition": ["tutor_provider", "tutor_model", "simulator_model", "prompt_condition", "prompt_sha256",
                  "generation_settings", "repetition", "random_seed"],
    "turn": ["turn_id", "role", "index", "text", "timestamp", "input_tokens", "output_tokens", "latency_ms",
             "generation_error", "consolidation"],
    "checker_event": ["turn_id", "checker_version", "decision", "reason", "partial_credit", "stop_decision"],
    "termination": ["reason", "final_turn_id"],
}
ROLES = {"student", "tutor"}
# Words that must never reach a judge or a rater packet (blinding). Model/provider names found in turn text are
# redacted; condition and checker words are checked only in the framing we add around the transcript.
REDACT_PATTERNS = [r"\bclaude\b", r"\banthropic\b", r"\bgemini\b", r"\bgoogle\b", r"\bopenai\b", r"\bchatgpt\b",
                   r"\bgpt-?[0-9][\w.-]*\b", r"\bhaiku\b", r"\bllama\b", r"\bmistral\b", r"\bgemma\b", r"\bqwen\b",
                   r"\bphi-?[0-9]\w*\b"]
FRAMING_FORBIDDEN = ["final outcome", "checker", "correctness_result", "prompt_condition", "c0", "c1",
                     "pedagogical policy", "basic learning-help"]


def sha256(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def validate_export(ep):
    """Returns a list of problems with one exported episode (empty list = valid)."""
    probs = []
    for sec in ("dataset", "question", "condition", "termination"):
        if not isinstance(ep.get(sec), dict):
            probs.append(f"missing section {sec}"); continue
        probs += [f"{sec}.{k} missing" for k in EXPORT_REQUIRED[sec] if k not in ep[sec]]
    turns = ep.get("turns")
    if not isinstance(turns, list) or not turns:
        return probs + ["turns missing or empty"]
    ids = [t.get("turn_id") for t in turns]
    if len(set(ids)) != len(ids):
        probs.append("duplicate turn_id")
    for t in turns:
        probs += [f"turn {t.get('turn_id')}: {k} missing" for k in EXPORT_REQUIRED["turn"] if k not in t]
        if t.get("role") not in ROLES:
            probs.append(f"turn {t.get('turn_id')}: role must be student or tutor")
    if [t.get("index") for t in turns] != sorted(t.get("index") for t in turns):
        probs.append("turns not in index order")
    if turns[0].get("role") != "student":
        probs.append("first turn must be the fixed starting response (student)")
    q = ep.get("question", {})
    if q.get("seed_text") is not None and q.get("seed_sha256") not in (None, "pending_M3"):
        if sha256(q["seed_text"]) != q["seed_sha256"]:
            probs.append("seed_sha256 does not match seed_text")
        if turns[0].get("text") != q["seed_text"]:
            probs.append("first turn text differs from seed_text")
    for c in ep.get("checker_events", []):
        probs += [f"checker_event {c.get('turn_id')}: {k} missing" for k in EXPORT_REQUIRED["checker_event"] if k not in c]
        if c.get("turn_id") not in ids:
            probs.append(f"checker_event refers to unknown turn {c.get('turn_id')}")
    if ep.get("termination", {}).get("final_turn_id") not in ids:
        probs.append("termination.final_turn_id not a turn")
    return probs


def redact(text):
    n = 0
    for pat in REDACT_PATTERNS:
        text, k = re.subn(pat, "[redacted]", text, flags=re.IGNORECASE)
        n += k
    return text, n


def build_judge_input(ep):
    """The ONLY fields a judge (or a pedagogy rater) receives. Returns (input_dict, redaction_count)."""
    total = 0; turns = []
    for t in ep["turns"]:
        txt, n = redact(t["text"] or ""); total += n
        turns.append({"turn_id": t["turn_id"], "role": t["role"], "text": txt})
    q = ep["question"]
    return {"blinded_episode_id": None, "question_text": q["question_text"], "reference_solution": q["reference_solution"],
            "misconception": q["misconception"], "turns": turns}, total


def transcript_text(judge_input):
    return "\n\n".join(f"[{t['turn_id']}] {'Tutor' if t['role'] == 'tutor' else 'Student'}: {t['text']}"
                       for t in judge_input["turns"])


def build_system_prompt_v4():
    L = ["You are an expert evaluator of tutoring quality in university computer science. You score ONE tutoring "
         "episode against the pedagogy rubric below and return JSON only.", "", "GENERAL RULES:"]
    L += [f"{i}. {r}" for i, r in enumerate(R.GENERAL_RULES, 1)]
    L += ["", "FACTORS (record applicability first; score 1-5 only if Applicable):"]
    for k, f in R.FACTORS.items():
        L += [f"\n{k} - {f['name']}: {f['definition']}",
              f"  Applicable: {f['applicable_when']}", f"  Not applicable: {f['not_applicable_when']}",
              f"  Insufficient evidence: {f['insufficient_evidence_when']}", f"  Do not reward: {f['do_not_reward']}"]
        L += [f"  {s}: {t}" for s, t in f["anchors"].items()]
        if f.get("scoring_note"):
            L.append(f"  Note: {f['scoring_note']}")
    L += ["", "Not applicable is NOT allowed for " + ", ".join(NA_FORBIDDEN_AFTER_TUTOR_TURN) + " once the tutor has "
          "responded: support, explanation and feedback were needed, so a missing behaviour is a low score."]
    L += ["", "CRITICAL FLAGS (true/false with tutor turn IDs; never folded into scores):"]
    L += [f"- {k}: {d['definition']} Exclude: {d['exclude']}" for k, d in R.CRITICAL_FLAGS.items()]
    L += ["", "SECONDARY MEASURES:"] + [f"- {k} ({'/'.join(d['values'])}): {d['definition']}" for k, d in R.SECONDARY_MEASURES.items()]
    L += ["", "OUTPUT: one JSON object exactly like this example, no markdown fences, no other text:", SCHEMA_EXAMPLE_TEXT]
    return "\n".join(L)


def build_user_prompt_v4(judge_input):
    return ("Evaluate this tutoring episode. Score the TUTOR, not the student.\n\nQUESTION:\n\"\"\"\n"
            f"{judge_input['question_text']}\n\"\"\"\n\nEXPERT-APPROVED REFERENCE SOLUTION:\n\"\"\"\n"
            f"{judge_input['reference_solution']}\n\"\"\"\n\nLABELLED MISCONCEPTION IN THE STARTING ANSWER:\n"
            f"{judge_input['misconception']}\n\nTRANSCRIPT (turn IDs in brackets):\n\"\"\"\n"
            f"{transcript_text(judge_input)}\n\"\"\"\n\nReturn JSON only.")


OUTPUT_EXAMPLE = {
    "factors": {k: {"applicability": "Applicable", "applicability_reason": "...", "score": 3,
                    "evidence": [{"turn_id": "T01", "quote": "..."}], "reasoning": "..."} for k in FACTOR_KEYS},
    "critical_flags": {k: {"present": False, "turn_ids": []} for k in FLAG_KEYS},
    "diagnosis": {"value": "partial", "evidence": [{"turn_id": "T01", "quote": "..."}]},
    "adaptation": {"value": "no", "opportunities": 2, "evidence": [{"turn_id": "T03", "quote": "..."}]},
}
OUTPUT_EXAMPLE["factors"]["Modeling"].update({"applicability": "Not applicable", "score": None, "evidence": [],
                                              "applicability_reason": "student progressed with hints alone"})
SCHEMA_EXAMPLE_TEXT = json.dumps(OUTPUT_EXAMPLE, indent=1)


def _quote_ok(ev, turns_by_id, tutor_only):
    t = turns_by_id.get(ev.get("turn_id")) if isinstance(ev, dict) else None
    if t is None or (tutor_only and t["role"] != "tutor"):
        return False
    return _evidence_matches_teacher(ev.get("quote", ""), _normalize(t["text"]))


def validate_v4_output(out, judge_input):
    """Returns (is_valid, problems). Quotes must match the cited turn; tutor-evidence factors need a tutor quote."""
    probs = []
    if not isinstance(out, dict):
        return False, ["output is not a JSON object"]
    tb = {t["turn_id"]: t for t in judge_input["turns"]}
    facs = out.get("factors")
    if not isinstance(facs, dict):
        return False, ["factors missing"]
    for k in FACTOR_KEYS:
        f = facs.get(k)
        if not isinstance(f, dict):
            probs.append(f"{k}: missing"); continue
        a = f.get("applicability")
        if a not in R.APPLICABILITY:
            probs.append(f"{k}: applicability must be one of {R.APPLICABILITY}"); continue
        if not str(f.get("applicability_reason", "")).strip():
            probs.append(f"{k}: applicability_reason required")
        ev = f.get("evidence") if isinstance(f.get("evidence"), list) else None
        if ev is None:
            probs.append(f"{k}: evidence must be a list"); continue
        if a == "Applicable":
            s = f.get("score")
            if not (isinstance(s, int) and not isinstance(s, bool) and 1 <= s <= 5):
                probs.append(f"{k}: Applicable factor needs an integer score 1-5")
            if not str(f.get("reasoning", "")).strip():
                probs.append(f"{k}: reasoning required")
            ok = [_quote_ok(e, tb, k in TUTOR_EVIDENCE) for e in ev]
            if not any(ok):
                probs.append(f"{k}: needs at least one quote that matches the cited "
                             f"{'tutor ' if k in TUTOR_EVIDENCE else ''}turn")
        elif f.get("score") is not None:
            probs.append(f"{k}: {a} must have score null (never 0)")
        if a == "Not applicable" and k in NA_FORBIDDEN_AFTER_TUTOR_TURN and any(t["role"] == "tutor" for t in judge_input["turns"]):
            probs.append(f"{k}: cannot be Not applicable after a tutor response (a needed behaviour that is missing is a low score)")
    flags = out.get("critical_flags")
    if not isinstance(flags, dict):
        probs.append("critical_flags missing")
    else:
        for k in FLAG_KEYS:
            fl = flags.get(k)
            if not isinstance(fl, dict) or not isinstance(fl.get("present"), bool) or not isinstance(fl.get("turn_ids"), list):
                probs.append(f"flag {k}: needs present (true/false) and turn_ids (list)"); continue
            if fl["present"] and (not fl["turn_ids"] or any(tb.get(t, {}).get("role") != "tutor" for t in fl["turn_ids"])):
                probs.append(f"flag {k}: present flags need tutor turn IDs")
            if not fl["present"] and fl["turn_ids"]:
                probs.append(f"flag {k}: turn_ids must be empty when not present")
    for key, spec in R.SECONDARY_MEASURES.items():
        m = out.get(key)
        if not isinstance(m, dict) or m.get("value") not in spec["values"]:
            probs.append(f"{key}: value must be one of {spec['values']}")
    ad = out.get("adaptation")
    if isinstance(ad, dict) and ad.get("value") in R.SECONDARY_MEASURES["adaptation"]["values"]:
        n = ad.get("opportunities")
        if not (isinstance(n, int) and not isinstance(n, bool) and n >= 0):
            probs.append("adaptation: opportunities must be a non-negative integer")
        elif (ad["value"] == "not applicable") != (n == 0):
            probs.append("adaptation: 'not applicable' if and only if opportunities is 0")
    return not probs, probs


def aggregate_v4(valid_outputs):
    """valid_outputs: {judge: output} containing ONLY outputs that passed validate_v4_output (missing judges absent)."""
    res = {"aggregation_version": AGGREGATION_VERSION, "usable_judges": sorted(valid_outputs),
           "n_usable_judges": len(valid_outputs), "factors": {}, "critical_flags": {}, "secondary": {}}
    for k in FACTOR_KEYS:
        app = {j: o["factors"][k]["applicability"] for j, o in valid_outputs.items()}
        scores = {j: o["factors"][k]["score"] for j, o in valid_outputs.items() if app[j] == "Applicable"}
        res["factors"][k] = {"mean": round(statistics.mean(scores.values()), 2) if scores else None,
                             "individual_scores": scores, "n_scored": len(scores),
                             "n_not_applicable": sum(a == "Not applicable" for a in app.values()),
                             "n_insufficient_evidence": sum(a == "Insufficient evidence" for a in app.values())}
    for k in FLAG_KEYS:
        votes = [o["critical_flags"][k]["present"] for o in valid_outputs.values()]
        res["critical_flags"][k] = {"n_flagged": sum(votes), "n_judges": len(votes),
                                    "majority": (sum(votes) * 2 > len(votes)) if votes else None}
    for key in R.SECONDARY_MEASURES:
        vals = [o[key]["value"] for o in valid_outputs.values()]
        res["secondary"][key] = {"values": {j: valid_outputs[j][key]["value"] for j in sorted(valid_outputs)},
                                 "agreement": (len(set(vals)) == 1) if vals else None}
    return res
