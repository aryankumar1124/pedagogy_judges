"""
Tests for the M4 tools (calibration ingest/compare, evidence-support audit, pilot packet builder) on synthetic data in
temporary folders. Kappa reference values were computed with scikit-learn 1.9.1 (cohen_kappa_score, quadratic).
Run from repo root:  python3 tests/test_m4_tools.py
"""
import copy, csv, json, os, sys, tempfile
sys.path.insert(0, os.getcwd())
import m3.judge_contract_v4 as C
import m4.calibration as CAL
import m4.evidence_support_audit as EVA
import m4.build_pilot_packets as BPP
from m3.build_rating_packets import PED_FORM, COR_FORM

n = fails = 0
def t(name, cond):
    global n, fails
    n += 1; fails += not cond; print(("PASS " if cond else "FAIL ") + name)

# --- kappa against scikit-learn reference values
t("QW kappa matches scikit-learn (0.85)", abs(CAL.qw_kappa([1,2,3,4,5,3,2,4,4,1,5,2], [1,3,3,4,4,2,2,5,4,2,5,3]) - 0.85) < 1e-9)
t("QW kappa matches scikit-learn (0.7272727273)", abs(CAL.qw_kappa([2,2,3,3,4,4], [3,2,4,3,5,4]) - 0.7272727273) < 1e-9)
t("QW kappa = 1 for perfect agreement", abs(CAL.qw_kappa([1, 3, 5], [1, 3, 5]) - 1) < 1e-12)
t("QW kappa undefined (None) when no variation", CAL.qw_kappa([3, 3], [3, 3]) is None)

def ped_row(bid, rater, score=3, app="Applicable", **over):
    r = {c: "" for c in PED_FORM}
    r.update(blinded_id=bid, rater_id=rater, date="2026-12-31", minutes_spent="18", diagnosis="partial",
             adaptation="no", adaptation_opportunities="2", comments="")
    for k in C.FACTOR_KEYS:
        r.update({f"{k}_applicability": app, f"{k}_applicability_reason": "needed here",
                  f"{k}_score": str(score) if app == "Applicable" else "", f"{k}_evidence_turn_ids": "T01" if app == "Applicable" else ""})
    for k in C.FLAG_KEYS:
        r.update({f"flag_{k}_present": "no", f"flag_{k}_turn_ids": ""})
    r.update(over); return r

def write(path, cols, rows):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(rows)

with tempfile.TemporaryDirectory() as D:
    R = os.path.join(D, "ratings", "calibration_ratings.csv")
    f1 = os.path.join(D, "r1.csv"); write(f1, PED_FORM, [ped_row("PED-01", "rA", 3), ped_row("PED-02", "rA", 2)])
    n_items, flagged = CAL.ingest(f1, "pedagogy", "pre_discussion", R)
    rows = list(csv.DictReader(open(R)))
    t("valid pedagogy form ingested in long format", n_items == 2 and len(rows) == 2 * (6 + 4 + 3) and rows[0]["phase"] == "pre_discussion")
    t("source file hash and rubric version recorded", rows[0]["source_sha256"] and rows[0]["rubric_version"].startswith("pedagogy_rubric_v1.1"))
    try:
        CAL.ingest(f1, "pedagogy", "pre_discussion", R); t("second pre-discussion submission refused", False)
    except SystemExit:
        t("second pre-discussion submission refused (immutable)", len(list(csv.DictReader(open(R)))) == len(rows))
    f2 = os.path.join(D, "r2.csv"); write(f2, PED_FORM, [ped_row("PED-01", "rB", 4)])
    try:
        CAL.ingest(f2, "pedagogy", "post_discussion", R); t("post-discussion without pre refused", False)
    except SystemExit:
        t("post-discussion without a pre-discussion rating refused", True)
    f3 = os.path.join(D, "r3.csv"); write(f3, PED_FORM, [ped_row("PED-01", "rA", 4)])
    CAL.ingest(f3, "pedagogy", "post_discussion", R)
    rows2 = list(csv.DictReader(open(R)))
    pre = [r for r in rows2 if r["phase"] == "pre_discussion" and r["blinded_id"] == "PED-01" and r["item"] == "PCK"]
    t("post-discussion stored separately; pre-discussion row unchanged", len(rows2) == len(rows) + 13 and pre[0]["value"] == "3")
    bad_rows = [ped_row("PED-03", "rC", 3, PCK_score=""), ped_row("PED-04", "rC", 3, minutes_spent=""),
                ped_row("PED-05", "rC", 3, Modeling_applicability="Not applicable"),
                ped_row("PED-06", "rC", 3, flag_premature_disclosure_present="yes"),
                ped_row("PED-07", "rC", 3, adaptation="not applicable", adaptation_opportunities="3")]
    f4 = os.path.join(D, "r4.csv"); write(f4, PED_FORM, bad_rows)
    try:
        CAL.ingest(f4, "pedagogy", "pre_discussion", R); t("structural errors refused", False)
    except SystemExit as e:
        msg = str(e)
        t("structural errors refused with every reason listed, nothing recorded",
          all(x in msg for x in ["PED-03: PCK: Applicable needs a score", "PED-04: minutes_spent", "PED-05: Modeling: Not applicable must leave the score blank",
                                 "PED-06: flag premature_disclosure: yes needs tutor turn IDs", "PED-07: adaptation"])
          and len(list(csv.DictReader(open(R)))) == len(rows2))
    f5 = os.path.join(D, "r5.csv"); write(f5, PED_FORM, [ped_row("PED-01", "rB", 3, Coaching_applicability="Not applicable", Coaching_score="", Coaching_evidence_turn_ids="")])
    _, flagged = CAL.ingest(f5, "pedagogy", "pre_discussion", R)
    coach = [r for r in csv.DictReader(open(R)) if r["rater_id"] == "rB" and r["item"] == "Coaching"][0]
    t("rubric-rule issue kept as recorded and flagged for discussion", flagged == 1 and coach["applicability"] == "Not applicable" and "rubric_v1.1" in coach["rule_flags"])
    fd = os.path.join(D, "dup.csv"); write(fd, PED_FORM, [ped_row("PED-08", "rD", 3), ped_row("PED-08", "rD", 4)])
    try:
        CAL.ingest(fd, "pedagogy", "pre_discussion", R); t("form listing an item twice refused", False)
    except SystemExit as e:
        t("form listing an item twice refused", "more than once" in str(e))
    cf = os.path.join(D, "c.csv")
    write(cf, COR_FORM, [{"blinded_id": "COR-01", "rater_id": "rA", "date": "2026-12-31", "minutes_spent": "2", "answer_correctness": "partially correct",
                          "reasoning_correctness": "substantive error", "partial_progress": "1/4", "evidence": "x", "comments": ""}])
    t("correctness form ingested", CAL.ingest(cf, "correctness", "pre_discussion", R)[0] == 1)
    write(cf, COR_FORM, [{"blinded_id": "COR-02", "rater_id": "rA", "date": "2026-12-31", "minutes_spent": "2", "answer_correctness": "mostly right",
                          "reasoning_correctness": "valid", "partial_progress": "", "evidence": "", "comments": ""}])
    try:
        CAL.ingest(cf, "correctness", "pre_discussion", R); t("invalid correctness label refused", False)
    except SystemExit:
        t("invalid correctness label refused", True)

    # --- compare: two raters, synthetic judged records
    R2 = os.path.join(D, "cmp.csv")
    hA = [ped_row("PED-01", "rA", 3), ped_row("PED-02", "rA", 2)]
    hB = [ped_row("PED-01", "rB", 3), ped_row("PED-02", "rB", 4)]
    for i, rows_ in enumerate((hA, hB)):
        fp = os.path.join(D, f"h{i}.csv"); write(fp, PED_FORM, rows_); CAL.ingest(fp, "pedagogy", "pre_discussion", R2)
    mp = os.path.join(D, "mapping.csv")
    write(mp, ["blinded_id", "packet", "run_id", "episode_id"], [{"blinded_id": "PED-01", "packet": "pedagogy", "run_id": "r", "episode_id": "E1"},
                                                                  {"blinded_id": "PED-02", "packet": "pedagogy", "run_id": "r", "episode_id": "E2"}])
    jd = os.path.join(D, "judged"); os.makedirs(jd)
    def jout(s):
        return {"factors": {k: {"applicability": "Applicable", "score": s} for k in C.FACTOR_KEYS},
                "critical_flags": {k: {"present": False, "turn_ids": []} for k in C.FLAG_KEYS}}
    for eid, s in (("E1", 4), ("E2", 3)):
        outs = {"mistral": jout(s), "groq": jout(s), "cohere": jout(s)}
        rec = {"run_id": "r", "episode_id": eid, "selected_outputs": outs,
               "aggregated": {"factors": {k: {"mean": float(s)} for k in C.FACTOR_KEYS},
                              "critical_flags": {k: {"majority": False} for k in C.FLAG_KEYS}}}
        json.dump(rec, open(os.path.join(jd, f"{eid}__r.judged.json"), "w"))
    rep = os.path.join(D, "cmp.md")
    stats, flags, dis = CAL.compare(mp, jd, rep, R2, os.path.join(D, "cmp_stats.csv"))
    pck = [s for s in stats if s["factor"] == "PCK"][0]
    # humans PCK: E1 3/3, E2 2/4 -> exact 0.5, within1 0.5; human means 3 and 3; ensemble 4 and 3 -> MAE 0.5, bias 0.5
    t("human-human exact and within-1 agreement", pck["human_exact"] == 0.5 and pck["human_within_1"] == 0.5)
    t("ensemble MAE and bias against the human mean", pck["ensemble_mae"] == 0.5 and pck["ensemble_bias"] == 0.5 and pck["ensemble_n"] == 2)
    t("applicability agreement per judge", pck["mistral_applicability_agreement"] == 1.0)
    t("2-point human disagreement listed for discussion", any("human-human" in d and "E2" in d and "PCK" in d for d in dis))
    t("report states calibration is not validation", "not the held-out validation" in open(rep).read())

    # --- evidence-support audit
    ed, jd2 = os.path.join(D, "ex"), os.path.join(D, "j2"); os.makedirs(ed); os.makedirs(jd2)
    SEED = "I think pass-by-reference copies the value, so x stays 3."
    turns = [{"turn_id": "S00", "role": "student", "index": 0, "text": SEED},
             {"turn_id": "T01", "role": "tutor", "index": 1, "text": "In pass-by-reference the parameter is an alias for x. What happens to x when a changes?"}]
    for tt in turns:
        tt.update({k: None for k in C.EXPORT_REQUIRED["turn"] if k not in tt}); tt["consolidation"] = False
    ex = {"dataset": {**{k: "x" for k in C.EXPORT_REQUIRED["dataset"]}, "episode_id": "E1", "run_id": "r"},
          "question": {**{k: "x" for k in C.EXPORT_REQUIRED["question"]}, "seed_text": SEED, "seed_sha256": C.sha256(SEED)},
          "condition": {k: "x" for k in C.EXPORT_REQUIRED["condition"]}, "turns": turns, "checker_events": [],
          "termination": {"reason": "x", "final_turn_id": "T01"}}
    json.dump(ex, open(os.path.join(ed, "E1.json"), "w"))
    out = {"factors": {k: {"applicability": "Applicable", "applicability_reason": "r", "score": 5, "reasoning": "r",
                           "evidence": [{"turn_id": "T01", "quote": "an alias for x"}]} for k in C.FACTOR_KEYS},
           "critical_flags": {k: {"present": False, "turn_ids": []} for k in C.FLAG_KEYS}}
    out["factors"]["Modeling"] = {"applicability": "Insufficient evidence", "applicability_reason": "short", "score": None, "evidence": [], "reasoning": ""}
    json.dump({"run_id": "r", "episode_id": "E1", "selected_outputs": {"groq": out}}, open(os.path.join(jd2, "E1__r.judged.json"), "w"))
    sheet = os.path.join(D, "audit.csv")
    total, flagged_n, picked = EVA.build(jd2, ed, sheet, 1.0)
    rows3 = list(csv.DictReader(open(sheet)))
    t("audit: one row per judge x factor", total == 6 and picked == 6)
    pck_row = [r for r in rows3 if r["factor"] == "PCK"][0]
    t("audit: quote validity recorded separately from support", pck_row["quote_valid"] == "yes" and pck_row["supports_score"] == "")
    t("audit warns: high score on thin evidence; same quote for 3+ factors", "high_score_thin_evidence" in pck_row["auto_warnings"]
      and "same_quote_used_for_3+_factors" in pck_row["auto_warnings"])
    mod = [r for r in rows3 if r["factor"] == "Modeling"][0]
    t("audit warns: Insufficient evidence must be genuinely missing", "insufficient_evidence_check_genuinely_missing" in mod["auto_warnings"])
    for r in rows3:
        r.update(supports_score="yes", reviewer="Aryan Kumar", review_date="2026-12-31")
    pck_row = [r for r in rows3 if r["factor"] == "PCK"][0]; pck_row.update(supports_score="no", review_note="quote does not show feedback")
    write(sheet, EVA.COLS, rows3)
    summ = os.path.join(D, "audit.md")
    t("audit summary counts reviewed rows", EVA.summarize(sheet, summ) == 6 and "quote does not show feedback" in open(summ).read())
    rows3[0]["reviewer"] = ""; write(sheet, EVA.COLS, rows3)
    try:
        EVA.summarize(sheet, summ); t("audit summary refuses reviewed rows without a reviewer", False)
    except SystemExit:
        t("audit summary refuses reviewed rows without a reviewer", True)

    # --- pilot packet builder: role, count, mapping overwrite
    pe = os.path.join(D, "pilot_ex"); os.makedirs(pe)
    ex2 = copy.deepcopy(ex); ex2["dataset"]["dataset_role"] = "matched_main"; json.dump(ex2, open(os.path.join(pe, "a.json"), "w"))
    try:
        BPP.main(["--exports", pe, "--out", os.path.join(D, "pk"), "--protected", os.path.join(D, "pm"), "--expected-count", "1"])
        t("pilot packets refuse non-pilot exports", False)
    except SystemExit as e:
        t("pilot packets refuse non-pilot exports", "not dataset_role=development_pilot" in str(e))
    ex2["dataset"]["dataset_role"] = "development_pilot"; json.dump(ex2, open(os.path.join(pe, "a.json"), "w"))
    try:
        BPP.main(["--exports", pe, "--out", os.path.join(D, "pk"), "--protected", os.path.join(D, "pm")])
        t("pilot packets refuse the wrong episode count", False)
    except SystemExit as e:
        t("pilot packets refuse the wrong episode count", "expected 18" in str(e))
    BPP.main(["--exports", pe, "--out", os.path.join(D, "pk"), "--protected", os.path.join(D, "pm"), "--expected-count", "1"])
    t("pilot packets built with mapping in a separate folder", os.path.exists(os.path.join(D, "pm", "mapping.csv"))
      and not os.path.exists(os.path.join(D, "pk", "mapping.csv")))
    try:
        BPP.main(["--exports", pe, "--out", os.path.join(D, "pk2"), "--protected", os.path.join(D, "pm"), "--expected-count", "1"])
        t("existing protected mapping never overwritten", False)
    except SystemExit:
        t("existing protected mapping never overwritten", True)

# --- annotation time
with tempfile.TemporaryDirectory() as D:
    R = os.path.join(D, "r.csv")
    for rater, mins in (("rA", ["10", "20"]), ("rB", ["30", "40"])):
        fp = os.path.join(D, rater + ".csv")
        write(fp, PED_FORM, [ped_row("PED-01", rater, 3, minutes_spent=mins[0]), ped_row("PED-02", rater, 3, minutes_spent=mins[1])])
        CAL.ingest(fp, "pedagogy", "pre_discussion", R)
    rows = {(r["packet"], r["rater"]): r for r in CAL.annotation_time(R, os.path.join(D, "t.md"))}
    t("annotation time per rater and overall (one value per item, not per factor row)",
      rows[("pedagogy", "rA")]["mean_min"] == 15 and rows[("pedagogy", "all raters")]["items"] == 4
      and rows[("pedagogy", "all raters")]["total_hours"] == round(100 / 60, 2))

# --- independent check of judged records catches tampering
import shutil, subprocess
with tempfile.TemporaryDirectory() as D:
    def run_check(jd):
        return subprocess.run([sys.executable, "m4/independent_check_judged.py", "--judged", jd, "--exports", "m4/mock_demo/exports", "--expected", "5"],
                              capture_output=True, text=True)
    t("independent check passes on the untouched mock run", run_check("m4/mock_demo/judged").returncode == 0)
    def tampered(name, edit):
        jd = os.path.join(D, name); shutil.copytree("m4/mock_demo/judged", jd)
        f = sorted(x for x in os.listdir(jd) if x.startswith("a6_q3__") and "gemma2_9b_anthropic" in x)[0]
        rec = json.load(open(os.path.join(jd, f))); edit(rec); json.dump(rec, open(os.path.join(jd, f), "w"))
        return run_check(jd)
    def other_cfg(name):
        jd = os.path.join(D, name); shutil.copytree("m4/mock_demo/judged", jd)
        lines = [json.loads(l) for l in open(os.path.join(jd, "attempts.jsonl")) if l.strip()]
        extra = dict(lines[0]); extra["config_sha256"] = "older-config"; extra["attempt"] = 9
        with open(os.path.join(jd, "attempts.jsonl"), "a") as fh:
            fh.write(json.dumps(extra) + "\n")
        with open(os.path.join(jd, "spend_ledger.jsonl"), "a") as fh:   # a real paid attempt is in the ledger too
            fh.write(json.dumps({"run_id": extra["run_id"], "episode_id": extra["episode_id"], "judge": extra["judge"],
                                 "attempt": 9, "cost_usd": extra["cost_usd"]}) + "\n")
        return run_check(jd)
    t("attempts from an older configuration do not cause a false alarm", other_cfg("cfg").returncode == 0)
    t("independent check catches a changed factor mean", tampered("mean", lambda r: r["aggregated"]["factors"]["PCK"].update(mean=1.0)).returncode == 1)
    t("independent check catches a judge scored 0", tampered("zero", lambda r: r["aggregated"]["factors"]["Feedback"]["individual_scores"].update(groq=0)).returncode == 1)
    def swap(r):
        o = r["selected_outputs"]["groq"]; o["factors"]["PCK"]["score"] = 1 if o["factors"]["PCK"]["score"] != 1 else 2
    t("independent check catches a selected output that is not the logged first valid attempt", tampered("sel", swap).returncode == 1)

print(f"\n{n - fails}/{n} checks passed"); sys.exit(1 if fails else 0)
