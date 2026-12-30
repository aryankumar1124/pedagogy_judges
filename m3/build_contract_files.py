"""
M3 step 6 (joint): writes m3/schema_example.json and m3/prompt_versions.json from the draft contract.
Aryan's side is filled in; fields owned by Swayam or awaiting Dr Saha's M2 decisions are marked as such.
Run after m3/dry_run.py:   python3 m3/build_contract_files.py
"""
import copy, json, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import m3.judge_contract_v4 as C
import rubrics.pedagogy_rubric_v1 as R
from prompts.judge_prompt import build_system_prompt as legacy_system_prompt

ex = json.load(open("m3/dry_run_output/exports/rep_1_llama3_2_1b_openai__a7_q3.json"))
short = copy.deepcopy(ex); short["turns"] = ex["turns"][:3]
short["checker_events"] = [c for c in ex["checker_events"] if c["turn_id"] in {t["turn_id"] for t in short["turns"]}]
short["termination"]["final_turn_id"] = short["turns"][-1]["turn_id"]
ji, _ = C.build_judge_input(short)

schema = {
    "contract_version": C.CONTRACT_VERSION,
    "status": "Revised after the M3 review (30 Dec 2026); frozen at M4. Field names follow plan Appendix B.",
    "export_episode": {
        "required_fields": C.EXPORT_REQUIRED,
        "rules": ["One JSON object per episode; append-only; derived versions never overwrite originals.",
                  "Turn IDs: S<index> for student turns, T<index> for tutor turns, index = position in the episode (00 = fixed start).",
                  "turns[0] is the fixed starting response; its text must equal question.seed_text and hash to seed_sha256.",
                  "checker_events are stored for correctness analysis only and are never passed to judges or raters.",
                  "Missing values are null, never 0 or empty strings."],
        "example_note": "Truncated to 3 turns. Legacy v3 episode used only to show the format: reference_solution and "
                        "misconception are placeholders that the M3 problem bank replaces.",
        "example": short},
    "judge_input": {"rule": "Built by build_judge_input(): only these fields; model and provider names in turn text are redacted.",
                    "example": ji},
    "judge_output": {"validator": C.VALIDATOR_VERSION, "example": C.OUTPUT_EXAMPLE,
                     "rules": ["All six factors, each with applicability and a reason.",
                               "Applicable: integer score 1-5, reasoning, and at least one quote that matches the CITED turn "
                               "(tutor turn for PCK, Feedback, Modeling, Coaching).",
                               "Not applicable / Insufficient evidence: score null (never 0).",
                               "Four critical flags with present (true/false) and tutor turn IDs when present.",
                               "diagnosis (yes/partial/no); adaptation (yes/no/not applicable) with opportunities, "
                               "'not applicable' if and only if opportunities = 0."]},
    "factor_rating_record": {"fields": ["episode_id", "rater_type (judge|human)", "rater_id", "factor", "applicability",
                                        "applicability_reason", "score_or_null", "evidence_turn_ids", "evidence_text",
                                        "explanation", "rubric_version"],
                             "example": {"episode_id": ex["dataset"]["episode_id"], "rater_type": "judge", "rater_id": "groq",
                                         "factor": "Coaching", "applicability": "Applicable", "applicability_reason": "student stayed incorrect after support",
                                         "score_or_null": 2, "evidence_turn_ids": ["T03"], "evidence_text": ["..."],
                                         "explanation": "...", "rubric_version": R.RUBRIC_VERSION}},
    "human_validation_record": {"fields": ["blinded_id", "protected_mapping_ref", "sampling_stratum", "selection_probability",
                                           "rater_id", "rater_expertise", "independent_ratings", "adjudicated_label",
                                           "adjudicator", "disagreement_reason"]},
    "open_items": ["Swayam: confirm the export fields his runner can produce, and add question objective/difficulty fields from the problem bank.",
                   "Judges and raters see the labelled misconception (task material, not condition information)."],
}
json.dump(schema, open("m3/schema_example.json", "w"), indent=1, ensure_ascii=False)

proto = open("m2/study_protocol_v1.md").read()
blocks = re.findall(r"```\n(.*?)\n```", proto, re.S)
c0 = next(b for b in blocks if "Help the student learn." in b and "principles" not in b)
c1 = next(b for b in blocks if "following these principles" in b)
unwrap = lambda b: re.sub(r"\n(?!\d\.)\s*", " ", b)  # protocol display wraps -> exact text sent (numbered lines kept)
c0, c1 = unwrap(c0), unwrap(c1)
v4 = C.build_system_prompt_v4(); v3 = legacy_system_prompt()
pv = {
    "file_version": "prompt_versions-2026-12-30",
    "rule": "Every prompt used in a run is recorded here with its SHA-256 (UTF-8, exact text). Changing a prompt creates "
            "a new version; runs record the hash they used.",
    "prompts": [
        {"id": "judge_system_v3_legacy", "owner": "Aryan", "status": "frozen (M1 legacy baseline only)",
         "source": "prompts/judge_prompt.py::build_system_prompt", "sha256": C.sha256(v3), "chars": len(v3)},
        {"id": "judge_system_v4_draft", "owner": "Aryan", "status": "v4.1, revised after Dr Saha's M3 review (30 Dec 2026); frozen at M4",
         "source": "m3/judge_contract_v4.py::build_system_prompt_v4", "rubric_version": R.RUBRIC_VERSION,
         "sha256": C.sha256(v4), "chars": len(v4)},
        {"id": "judge_user_v4_draft", "owner": "Aryan", "status": "draft template (per-episode content inserted)",
         "source": "m3/judge_contract_v4.py::build_user_prompt_v4"},
        {"id": "tutor_C0_basic", "owner": "Aryan", "status": "approved with M2",
         "source": "m2/study_protocol_v1.md §3.1 (display line-wraps removed)", "text": c0, "sha256": C.sha256(c0)},
        {"id": "tutor_C1_pedagogical_policy", "owner": "Aryan", "status": "approved with M2",
         "source": "m2/study_protocol_v1.md §3.1 (display line-wraps removed)", "text": c1, "sha256": C.sha256(c1)},
        {"id": "tutor_legacy_v1", "owner": "Swayam", "status": "legacy v3 tutor prompt, for comparison only",
         "source": "m2/legacy_tutor_v1.md (Swayam, M2 package)", "sha256": None},
        {"id": "simulator_system", "owner": "Swayam", "status": "to be supplied in M3", "sha256": None},
        {"id": "final_consolidation_request", "owner": "Swayam", "status": "to be supplied in M3", "sha256": None},
        {"id": "self_revision_request", "owner": "Swayam", "status": "only if Dr Saha approves the 72-episode baseline", "sha256": None},
    ],
    "generation_settings": {"judges": "temperature 0, JSON output; model versions per the approved M2 resource plan, recorded in frozen_judge_config.json at M4",
                            "tutors": "per the approved M2 plan; resolved settings recorded at the M4 freeze"},
}
json.dump(pv, open("m3/prompt_versions.json", "w"), indent=1, ensure_ascii=False)
print("written m3/schema_example.json and m3/prompt_versions.json")
