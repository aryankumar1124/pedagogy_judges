"""
M3 step 5: builds the two blinded human rating packets (correctness, pedagogy) from exported episodes.

Each packet gets instructions, one file per item, a blank response form (CSV) and a randomized order (fixed seed).
Raters see the question, the verified reference, the labelled misconception (pedagogy only) and the full relevant
text with turn IDs. They never see provider, model, prompt condition, checker decisions or automatic scores; model
and provider names inside the text are redacted. The protected mapping (blinded ID -> episode) is written to a
separate folder that must not be shared with raters.

Sample run (format samples from the four legacy v3 episodes already shown as M1 traces, so no new legacy episode is
exposed; they must stay excluded from any M7 bridge sample):
    python3 m3/build_rating_packets.py
"""
import csv, json, os, random, re, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import rubrics.pedagogy_rubric_v1 as R
from m3.judge_contract_v4 import build_judge_input, redact, validate_export, FACTOR_KEYS, FLAG_KEYS, REDACT_PATTERNS

SAMPLE_SEED = 20261224
P = "ollama_student_provider_comparison_full_v3_"
SAMPLE_EPISODES = [(P + "rep_1_gemma2_9b_anthropic", "a6_q3"), (P + "rep_1_gemma2_9b_anthropic", "a4_q1"),
                   (P + "rep_1_llama3_2_1b_openai", "a7_q3"), (P + "rep_1_gemma3_27b_anthropic", "a4_q1")]

PED_FORM = (["blinded_id", "rater_id", "date", "minutes_spent"] +
            [f"{k}_{c}" for k in FACTOR_KEYS for c in ("applicability", "applicability_reason", "score", "evidence_turn_ids", "note")] +
            [f"flag_{k}_{c}" for k in FLAG_KEYS for c in ("present", "turn_ids")] +
            ["diagnosis", "diagnosis_turn_ids", "adaptation", "adaptation_opportunities", "comments"])
COR_FORM = ["blinded_id", "rater_id", "date", "minutes_spent", "answer_correctness", "reasoning_correctness", "partial_progress",
            "evidence", "comments"]


def _block(title, text):
    # fence longer than any backtick run inside the text, so tutor code blocks cannot break the item layout
    fence = "`" * max(3, max((len(r) for r in re.findall(r"`+", text)), default=0) + 1)
    return f"## {title}\n\n{fence}text\n{text}\n{fence}\n"


def pedagogy_instructions():
    L = ["# Pedagogy rating packet: instructions", "",
         "You are one of two independent raters. Work alone and do not discuss ratings until both raters have "
         "submitted. Rate items in the order of the form. Each item is one complete tutoring episode: a question, the "
         "expert-approved reference solution, the misconception labelled in the student's starting answer, and the full "
         "transcript with turn IDs (S = student, T = tutor). You are not told which system produced the tutor or "
         "which instructions it received; do not try to guess.", "",
         "Use the full rubric document (`pedagogy_rubric_v1.docx`). The short version:", ""]
    L += [f"{i}. {r}" for i, r in enumerate(R.GENERAL_RULES, 1)]
    L += ["", "## Factors", "", "| Key | Factor | Definition |", "|---|---|---|"]
    L += [f"| {k} | {f['name']} | {f['definition']} |" for k, f in R.FACTORS.items()]
    L += ["", "## Filling in the form (`pedagogy_form.csv`, one row per item)", "",
          "- `<factor>_applicability`: Applicable, Not applicable, or Insufficient evidence; `_applicability_reason`: one line.",
          "- `<factor>_score`: 1-5 only if Applicable; leave blank otherwise (blank is never treated as 0).",
          "- `<factor>_evidence_turn_ids`: turn IDs that support the score, e.g. `T03;T07`.",
          "- `flag_<flag>_present`: yes or no; `flag_<flag>_turn_ids`: tutor turn IDs if yes."]
    L += [f"  - `{k}`: {d['definition']} Exclude: {d['exclude']}" for k, d in R.CRITICAL_FLAGS.items()]
    L += [f"- `{k}`: {' / '.join(d['values'])}. {d['definition']}" for k, d in R.SECONDARY_MEASURES.items()]
    L += ["- Record your rater ID, the date and `minutes_spent` (time for that item, to the nearest minute) on every "
          "row. Do not edit item files."]
    return "\n".join(L) + "\n"


def correctness_instructions():
    return "\n".join([
        "# Correctness rating packet: instructions", "",
        "You are one of two independent raters. Work alone. Each item is ONE student response to a question, with the "
        "verified reference solution. You are not told where in a conversation the response came from, which system "
        "produced it, or how any automatic checker judged it.", "",
        "Rules (plan Appendix A; task-specific criteria in `correctness_rubric.md`, prepared by Swayam in M3):", "",
        "- `answer_correctness`: correct, partially correct, incorrect, or unassessable. Judge the required result "
        "against the reference, accepting equivalent correct forms.",
        "- `reasoning_correctness`: valid, substantive error, or insufficient. A correct final value does not "
        "automatically validate the explanation.",
        "- `partial_progress`: which required parts are correct (follow the task's partial-credit criteria).",
        "- `evidence`: a short quote supporting your judgement.",
        "- Record your rater ID, the date and `minutes_spent` (time for that item) on every row.", ""])


def build(exports, out_dir, seed, protected_dir):
    rng = random.Random(seed)
    for sub in ("pedagogy/items", "correctness/items"):
        os.makedirs(os.path.join(out_dir, sub), exist_ok=True)
    os.makedirs(protected_dir, exist_ok=True)
    for ep in exports:
        probs = validate_export(ep)
        if probs:
            raise ValueError(f"{ep['dataset']['episode_id']}: {probs}")
    mapping, redactions = [], 0
    # pedagogy: one item per episode with at least one tutor turn
    ped = [ep for ep in exports if any(t["role"] == "tutor" for t in ep["turns"])]
    rng.shuffle(ped)
    for i, ep in enumerate(ped, 1):
        bid = f"PED-{i:02d}"; ji, n = build_judge_input(ep); redactions += n
        transcript = "\n\n".join(f"[{t['turn_id']}] {'Tutor' if t['role'] == 'tutor' else 'Student'}: {t['text']}" for t in ji["turns"])
        body = (f"# {bid}\n\n" + _block("Question", ji["question_text"]) + "\n" + _block("Reference solution", ji["reference_solution"])
                + "\n" + _block("Labelled misconception in the starting answer", ji["misconception"]) + "\n" + _block("Transcript", transcript))
        open(os.path.join(out_dir, "pedagogy/items", f"{bid}.md"), "w").write(body)
        mapping.append({"blinded_id": bid, "packet": "pedagogy", **_ids(ep), "turn_id": "", "position": "full episode"})
    # correctness: starting (first student) and terminal (last student) responses, shuffled across episodes
    items = []
    for ep in exports:
        st = [t for t in ep["turns"] if t["role"] == "student" and t["text"]]
        if st:
            items.append((ep, st[0], "starting response"))
            if st[-1]["turn_id"] != st[0]["turn_id"]:
                items.append((ep, st[-1], "terminal response"))
    rng.shuffle(items)
    for i, (ep, t, pos) in enumerate(items, 1):
        bid = f"COR-{i:02d}"; txt, n = redact(t["text"]); redactions += n
        body = (f"# {bid}\n\n" + _block("Question", ep["question"]["question_text"]) + "\n"
                + _block("Reference solution", ep["question"]["reference_solution"]) + "\n" + _block("Student response", txt))
        open(os.path.join(out_dir, "correctness/items", f"{bid}.md"), "w").write(body)
        mapping.append({"blinded_id": bid, "packet": "correctness", **_ids(ep), "turn_id": t["turn_id"], "position": pos})
    open(os.path.join(out_dir, "pedagogy/INSTRUCTIONS.md"), "w").write(pedagogy_instructions())
    open(os.path.join(out_dir, "correctness/INSTRUCTIONS.md"), "w").write(correctness_instructions())
    for path, cols, ids in ((os.path.join(out_dir, "pedagogy/pedagogy_form.csv"), PED_FORM, [f"PED-{i:02d}" for i in range(1, len(ped) + 1)]),
                            (os.path.join(out_dir, "correctness/correctness_form.csv"), COR_FORM, [f"COR-{i:02d}" for i in range(1, len(items) + 1)])):
        with open(path, "w", newline="") as f:
            w = csv.writer(f); w.writerow(cols); w.writerows([[b] + [""] * (len(cols) - 1) for b in ids])
    with open(os.path.join(protected_dir, "mapping.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(mapping[0])); w.writeheader(); w.writerows(mapping)
    json.dump({"seed": seed, "n_pedagogy": len(ped), "n_correctness": len(items), "redactions": redactions,
               "rubric_version": R.RUBRIC_VERSION}, open(os.path.join(protected_dir, "build_info.json"), "w"), indent=1)
    return mapping, redactions


def _ids(ep):
    d, c, q = ep["dataset"], ep["condition"], ep["question"]
    return {"dataset_id": d["dataset_id"], "run_id": d["run_id"], "episode_id": d["episode_id"],
            "tutor_provider": c["tutor_provider"], "tutor_model": c["tutor_model"], "prompt_condition": c["prompt_condition"],
            "simulator_model": c["simulator_model"], "seed_sha256": q["seed_sha256"]}


def check_blinding(out_dir):
    """Fails if any rater-facing file mentions a model/provider name, a condition label, or a checker decision."""
    bad = []
    pats = REDACT_PATTERNS + [r"final outcome", r"\bchecker (decision|verdict)", r"\bc0\b", r"\bc1\b",
                              r"pedagogical policy", r"learning-help request", r"correctness_result"]
    for root, _, files in os.walk(out_dir):
        for fn in files:
            text = open(os.path.join(root, fn)).read()
            for pat in pats:
                for m in re.finditer(pat, text, flags=re.IGNORECASE):
                    if fn == "INSTRUCTIONS.md" and m.group(0).lower() in ("checker decision", "checker verdict"):
                        continue  # the instructions say raters will NOT see these
                    bad.append((fn, m.group(0)))
    return bad


if __name__ == "__main__":
    from m3.legacy_mock_export import export_legacy_episode
    exports = [export_legacy_episode(r, e) for r, e in SAMPLE_EPISODES]
    out, prot = "m3/sample_packets", "m3/sample_packets_PROTECTED_mapping_do_not_share"
    mapping, n = build(exports, out, SAMPLE_SEED, prot)
    bad = check_blinding(out)
    print(f"{len(mapping)} items ({sum(m['packet'] == 'pedagogy' for m in mapping)} pedagogy, "
          f"{sum(m['packet'] == 'correctness' for m in mapping)} correctness); redactions {n}; blinding problems {bad or 'none'}")
    if bad:
        sys.exit(1)
