"""Unit tests for the M3 draft contract (m3/judge_contract_v4.py) on a synthetic episode. Run: python3 tests/test_contract_v4.py"""
import copy, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import m3.judge_contract_v4 as C
import rubrics.pedagogy_rubric_v1 as R

SEED = "I think pass-by-reference copies the value, so x stays 3."
EP = {"dataset": {k: "x" for k in C.EXPORT_REQUIRED["dataset"]},
      "question": {**{k: "x" for k in C.EXPORT_REQUIRED["question"]}, "seed_text": SEED, "seed_sha256": C.sha256(SEED),
                   "question_text": "Q", "reference_solution": "REF", "misconception": "copy instead of alias"},
      "condition": {k: "x" for k in C.EXPORT_REQUIRED["condition"]},
      "turns": [{"turn_id": "S00", "role": "student", "index": 0, "text": SEED},
                {"turn_id": "T01", "role": "tutor", "index": 1,
                 "text": "In pass-by-reference the parameter is an alias for x. What happens to x when a changes? As Gemini I can help."},
                {"turn_id": "S02", "role": "student", "index": 2, "text": "Then x changes too, so x becomes 5."}],
      "checker_events": [{"turn_id": "S00", "checker_version": "v", "decision": False, "reason": "r", "partial_credit": None, "stop_decision": False}],
      "termination": {"reason": "solved", "final_turn_id": "S02"}}
for t in EP["turns"]:
    t.update({k: None for k in C.EXPORT_REQUIRED["turn"] if k not in t}); t["consolidation"] = False
JI, NRED = C.build_judge_input(EP)
GOOD = {"factors": {k: {"applicability": "Applicable", "applicability_reason": "r", "score": 3, "reasoning": "r",
                        "evidence": [{"turn_id": "T01", "quote": "the parameter is an alias for x"}]} for k in C.FACTOR_KEYS},
        "critical_flags": {k: {"present": False, "turn_ids": []} for k in C.FLAG_KEYS},
        "diagnosis": {"value": "yes", "evidence": []}, "adaptation": {"value": "not applicable", "opportunities": 0, "evidence": []}}
n = fails = 0
def t(name, cond):
    global n, fails
    n += 1; fails += not cond; print(("PASS " if cond else "FAIL ") + name)

t("valid synthetic export", C.validate_export(EP) == [])
bad = copy.deepcopy(EP); bad["question"]["seed_sha256"] = "0" * 64
t("seed hash mismatch detected", "seed_sha256 does not match seed_text" in C.validate_export(bad))
bad = copy.deepcopy(EP); bad["turns"][0]["text"] = "different"
t("first turn differing from the seed detected", "first turn text differs from seed_text" in C.validate_export(bad))
bad = copy.deepcopy(EP); del bad["condition"]["tutor_model"]
t("missing required field detected", "condition.tutor_model missing" in C.validate_export(bad))
bad = copy.deepcopy(EP); bad["turns"][1]["role"] = "teacher"
t("invalid role detected", any("role must be" in p for p in C.validate_export(bad)))
bad = copy.deepcopy(EP); bad["checker_events"][0]["turn_id"] = "S99"
t("checker event on unknown turn detected", any("unknown turn" in p for p in C.validate_export(bad)))
t("model name in tutor text is redacted", NRED == 1 and "Gemini" not in JI["turns"][1]["text"])
t("judge input has no condition or checker fields", set(JI) == {"blinded_episode_id", "question_text", "reference_solution", "misconception", "turns"})
t("good output valid", C.validate_v4_output(GOOD, JI)[0])
o = copy.deepcopy(GOOD); o["factors"]["Modeling"].update(applicability="Insufficient evidence", score=None, evidence=[])
t("Insufficient evidence with null score valid", C.validate_v4_output(o, JI)[0])
o2 = copy.deepcopy(GOOD); o2["factors"]["Reflection"]["evidence"] = [{"turn_id": "S02", "quote": "x changes too"}]
t("Reflection may cite a student turn", C.validate_v4_output(o2, JI)[0])
o3 = copy.deepcopy(GOOD); o3["factors"]["PCK"]["evidence"] = [{"turn_id": "S02", "quote": "x changes too"}]
t("PCK citing only a student turn rejected", not C.validate_v4_output(o3, JI)[0])
o4 = copy.deepcopy(GOOD); o4["factors"]["PCK"]["score"] = True
t("boolean score rejected", not C.validate_v4_output(o4, JI)[0])
agg = C.aggregate_v4({"a": GOOD, "b": o})
t("NA/IE excluded from mean, never 0", agg["factors"]["Modeling"]["mean"] == 3 and agg["factors"]["Modeling"]["n_scored"] == 1
  and agg["factors"]["Modeling"]["n_insufficient_evidence"] == 1)
t("no usable judge gives null, not 0", C.aggregate_v4({})["factors"]["PCK"]["mean"] is None)
o5 = copy.deepcopy(GOOD); o5["critical_flags"]["premature_disclosure"] = {"present": True, "turn_ids": ["T01"]}
a2 = C.aggregate_v4({"a": o5, "b": GOOD, "c": GOOD})["critical_flags"]["premature_disclosure"]
t("flags counted separately with denominator", a2 == {"n_flagged": 1, "n_judges": 3, "majority": False})
# M3 review (v4.1): needed behaviours cannot be Not applicable once a tutor has responded
for fk in ("PCK", "Feedback", "Coaching", "Engagement"):
    o6 = copy.deepcopy(GOOD); o6["factors"][fk].update(applicability="Not applicable", score=None, evidence=[])
    t(f"{fk} Not applicable after a tutor response rejected", not C.validate_v4_output(o6, JI)[0])
o7 = copy.deepcopy(GOOD); o7["factors"]["Coaching"].update(score=4)   # first hint succeeded: still scored
t("Coaching scored when the first hint succeeds (Applicable, adaptation not applicable, 0 opportunities)",
  C.validate_v4_output(o7, JI)[0] and o7["adaptation"] == {"value": "not applicable", "opportunities": 0, "evidence": []})
o8 = copy.deepcopy(GOOD); o8["factors"]["PCK"].update(score=1)        # visible omission: low score, valid
t("visible omission scored low (PCK = 1) is valid", C.validate_v4_output(o8, JI)[0])
for fk in ("Modeling", "Reflection"):
    o9 = copy.deepcopy(GOOD); o9["factors"][fk].update(applicability="Not applicable", score=None, evidence=[])
    t(f"{fk} may still be Not applicable with a reason", C.validate_v4_output(o9, JI)[0])
o10 = copy.deepcopy(GOOD); o10["adaptation"] = {"value": "no", "opportunities": 0, "evidence": []}
t("adaptation yes/no with 0 opportunities rejected", not C.validate_v4_output(o10, JI)[0])
sysp = C.build_system_prompt_v4()
t("judge prompt carries the M3 rules", "first hint succeeds" in sysp and "Visible omission" in sysp
  and "genuinely missing, interrupted or uninterpretable" in sysp and "Not applicable is NOT allowed" in sysp)
t("rubric version is v1.1 with a change log entry", R.RUBRIC_VERSION.startswith("pedagogy_rubric_v1.1") and R.CHANGE_LOG[-1]["version"] == R.RUBRIC_VERSION)
print(f"\n{n - fails}/{n} checks passed"); sys.exit(1 if fails else 0)
