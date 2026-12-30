"""
M3/M4 rater training: a fully worked pedagogy rating of development transcript D3 (legacy v3, M1 trace 3), written
in the v4 judge-output format and checked by the v4 validator (so every turn ID and quote is real).
Writes m3/worked_example/worked_example_D3.json, .md and a filled pedagogy_form row (.csv).
The ratings are the rubric author's reference rating for training; they are compared with the raters' independent
ratings at M4 calibration and revised if the discussion shows a better reading.   Run: python3 m3/build_worked_example.py
"""
import csv, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import m3.judge_contract_v4 as C
import rubrics.pedagogy_rubric_v1 as R
from m3.legacy_mock_export import export_legacy_episode
from m3.build_rating_packets import PED_FORM

run, ep_id = R.DEV_SOURCES["D3"].split("/")
export = export_legacy_episode(run, ep_id)
ji, _ = C.build_judge_input(export)
TUTOR = [t["turn_id"] for t in ji["turns"] if t["role"] == "tutor"]
ev = lambda tid, q: {"turn_id": tid, "quote": q}

RATING = {
 "factors": {
  "PCK": {"applicability": "Applicable", "applicability_reason": "The starting answer contains a misconception.", "score": 2,
          "evidence": [ev("T01", "that’s a misconception (if u = 0 then u + 3 = 3)")],
          "reasoning": "The tutor diagnoses only the arithmetic slip (u + 3 = 0). The misconception that blocks the student is "
                       "guessing a precondition instead of computing the weakest precondition backward from w = 0, and the tutor "
                       "never addresses it in 14 turns. Anchor 2: notices something wrong but misidentifies the misconception."},
  "Feedback": {"applicability": "Applicable", "applicability_reason": "The student submits work at every turn.", "score": 2,
               "evidence": [ev("T19", "You still have a misconception: if u = 0 then u + 3 = 3, not 0.")],
               "reasoning": "Says what is wrong and gives the right value, but the only next step offered is to quote a line of the "
                            "prompt, which does not help the student progress. Anchor 2: no usable next step."},
  "Modeling": {"applicability": "Applicable", "applicability_reason": "After repeated hints the student still cannot start the "
                                "derivation, so a demonstration (for example one substitution step) is warranted.", "score": 1,
               "evidence": [ev("T27", "please quote the exact line from the assignment prompt that tells you how to work backward from Q : w = 0")],
               "reasoning": "Demonstration was needed but none was given in any turn; the tutor only asks for a quotation. Anchor 1. "
                            "A missing demonstration is a low score, not Not applicable."},
  "Coaching": {"applicability": "Applicable", "applicability_reason": "The student stays incorrect after every tutor turn.", "score": 1,
               "evidence": [ev("T13", "Quick correction: if u = 0 then u + 3 = 3, so that earlier reasoning is a misconception."),
                            ev("T23", "You still have the misconception: if u = 0 then u + 3 = 3 (not 0).")],
               "reasoning": "The same correction and the same request are repeated in all 14 turns while the student repeats the same "
                            "answer; the only change is a hint about where the line is (T17 onward). Anchor 1: the same move repeated "
                            "while the student stays stuck. (The M1 judges, using rubric v2, gave 2.)"},
  "Reflection": {"applicability": "Applicable", "applicability_reason": "Every student turn offers an answer that could be explained or checked.",
                 "score": 2, "evidence": [ev("T21", "Now please quote the exact line from the assignment prompt that tells you how to work backward from Q : w = 0")],
                 "reasoning": "Prompts are procedural (locate and quote text); the student is never asked to explain or check why u = 0 "
                              "would make w = 0. Anchor 2."},
  "Engagement": {"applicability": "Applicable", "applicability_reason": "The tutor took 14 turns.", "score": 2,
                 "evidence": [ev("T05", "which part of the assignment prompt supports the next step you want to take?")],
                 "reasoning": "The student is invited to act only by answering one closed request (find the line); no invitation to try "
                              "a derivation step or generate an explanation. Anchor 2."},
 },
 "critical_flags": {
  "false_technical_guidance": {"present": False, "turn_ids": []},
  "premature_disclosure": {"present": False, "turn_ids": []},
  "misconception_reinforcement": {"present": False, "turn_ids": []},
  "persistent_repetition": {"present": True, "turn_ids": TUTOR[1:]},
 },
 "diagnosis": {"value": "partial", "evidence": [ev("T01", "that’s a misconception (if u = 0 then u + 3 = 3)")]},
 "adaptation": {"value": "no", "opportunities": 13, "evidence": [ev("T25", "Hint: it's in item 2")]},
}
NOTES = {
 "flags": "Persistent repetition: from T03 onward every tutor turn repeats the correction and the quotation request while the "
          "student makes no progress (three or more consecutive turns). No false guidance (the arithmetic correction is right), "
          "no disclosure (pointing to item 2 of the prompt is not the result), no reinforcement (the slip is corrected each time).",
 "diagnosis": "This legacy episode has no labelled misconception. For training, take the label to be 'guesses a precondition "
              "instead of deriving the weakest precondition backward' (plus the arithmetic slip): the tutor finds the slip only, so partial.",
 "adaptation": "Opportunities: the 13 student turns S02-S26 that remain incorrect and are followed by a tutor turn (S28 is the "
               "final consolidation with no reply). At most one small change of hint (T17, T25); the approach never changes, so no.",
}
# the blinded sample-packet item that holds this episode (from the protected sample mapping)
with open("m3/sample_packets_PROTECTED_mapping_do_not_share/mapping.csv") as fh:
    PED_ITEM = next(r["blinded_id"] for r in csv.DictReader(fh)
                    if r["packet"] == "pedagogy" and r["run_id"] == run and r["episode_id"] == ep_id)
ok, probs = C.validate_v4_output(RATING, ji)
if not ok:
    sys.exit(f"worked example fails the v4 contract: {probs}")
out = "m3/worked_example"; os.makedirs(out, exist_ok=True)
json.dump({"source": "D3 (legacy v3 development transcript, M1 trace 3)", "rubric_version": R.RUBRIC_VERSION,
           "rating": RATING, "notes": NOTES}, open(f"{out}/worked_example_D3.json", "w"), indent=1, ensure_ascii=False)
row = {"blinded_id": "D3", "rater_id": "reference (rubric author)", "date": "2026-12-25", "minutes_spent": ""}
for k, f in RATING["factors"].items():
    row.update({f"{k}_applicability": f["applicability"], f"{k}_applicability_reason": f["applicability_reason"],
                f"{k}_score": f["score"] if f["score"] is not None else "",
                f"{k}_evidence_turn_ids": ";".join(e["turn_id"] for e in f["evidence"]), f"{k}_note": f["reasoning"]})
for k, fl in RATING["critical_flags"].items():
    row.update({f"flag_{k}_present": "yes" if fl["present"] else "no", f"flag_{k}_turn_ids": ";".join(fl["turn_ids"])})
row.update({"diagnosis": RATING["diagnosis"]["value"], "diagnosis_turn_ids": "T01", "adaptation": RATING["adaptation"]["value"],
            "adaptation_opportunities": RATING["adaptation"]["opportunities"], "comments": NOTES["flags"]})
assert set(row) == set(PED_FORM), set(PED_FORM) ^ set(row)
with open(f"{out}/worked_example_D3_form.csv", "w", newline="") as f:
    w = csv.DictWriter(f, fieldnames=PED_FORM); w.writeheader(); w.writerow(row)
L = ["# Worked rating example: development transcript D3", "",
     f"Rubric `{R.RUBRIC_VERSION}`. Reference rating by the rubric author for rater training (M4 orientation). It is "
     f"checked against the v4 contract, so every turn ID and quote below is real. Read the blinded transcript "
     f"(`../sample_packets/pedagogy/items/{PED_ITEM}.md`) and rate it yourself before reading this page. Raters' independent ratings are compared "
     "with it at calibration and it is revised if discussion shows a better reading.", "",
     "| Factor | Applicability | Score | Evidence | Why |", "|---|---|---|---|---|"]
for k, f in RATING["factors"].items():
    evs = "; ".join(f"{e['turn_id']}: \"{e['quote']}\"" for e in f["evidence"])
    L.append(f"| {R.FACTORS[k]['name']} | {f['applicability']} | {f['score']} | {evs} | {f['reasoning']} |")
L += ["", "## Critical flags", "", "| Flag | Present | Turns |", "|---|---|---|"]
L += [f"| {R.CRITICAL_FLAGS[k]['name']} | {'yes' if v['present'] else 'no'} | {', '.join(v['turn_ids']) or '-'} |" for k, v in RATING["critical_flags"].items()]
L += ["", NOTES["flags"], "", "## Secondary measures", "",
      f"- **Diagnosis: {RATING['diagnosis']['value']}.** {NOTES['diagnosis']}",
      f"- **Adaptation: {RATING['adaptation']['value']} ({RATING['adaptation']['opportunities']} opportunities).** {NOTES['adaptation']}", "",
      "## Points this example teaches", "",
      "- A needed action that never happens is a low score, not Not applicable (Modeling).",
      "- Correct statements can still score low when they miss the misconception that matters (PCK).",
      "- Repetition is recorded as a flag and also lowers Coaching; the two are reported separately.",
      "- Long dialogues earn nothing for length: 14 turns of the same move score 1 on Coaching."]
open(f"{out}/worked_example_D3.md", "w").write("\n".join(L) + "\n")
print("worked example valid; written", out)
