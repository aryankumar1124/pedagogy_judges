"""
M4 step 2 (Aryan): check whether quoted evidence actually SUPPORTS each judge score. A successful text match (validator)
only shows that the quote exists in the cited turn; whether it supports the score is a human judgement.

  build:      one row per selected judge output x factor, with the automatic quote check and warnings, plus blank
              review columns (supports_score: yes / partly / no; reviewer; review_date; note).
              python3 m4/evidence_support_audit.py build --judged <dir> --exports <dir> --out <csv> [--sample-rest 0.2]
  summarize:  after review, support rates by judge and factor.
              python3 m4/evidence_support_audit.py summarize --reviewed <csv> --out <md>

Rows with any warning are always included; --sample-rest adds a seeded random share of the remaining rows.
"""
import argparse, collections, csv, glob, json, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import m3.judge_contract_v4 as C
from judges.validation import _normalize, _evidence_matches_teacher

SEED = 20261230
COLS = ["episode_id", "run_id", "judge", "factor", "applicability", "applicability_reason", "score", "evidence_turn_ids",
        "evidence_quotes", "quote_valid", "cited_turn_text", "reasoning", "auto_warnings",
        "supports_score", "reviewer", "review_date", "review_note"]
SUPPORT_VALUES = ["yes", "partly", "no"]


def warnings_for(f, k, out, turns_by_id):
    w = []
    ev = f.get("evidence") or []
    if f["applicability"] == "Applicable":
        words = sum(len(e.get("quote", "").split()) for e in ev)
        if f["score"] >= 4 and words < 8:
            w.append("high_score_thin_evidence")
        if f["score"] <= 2 and words >= 40:
            w.append("low_score_long_positive_looking_evidence_check")
        quotes = {e.get("quote", "").strip() for e in ev}
        reused = [j for j, g in out["factors"].items() if j != k and quotes & {e.get("quote", "").strip() for e in g.get("evidence") or []}]
        if len(reused) >= 2:
            w.append("same_quote_used_for_3+_factors")
        if any(turns_by_id.get(e.get("turn_id"), {}).get("role") == "student" for e in ev):
            w.append("student_turn_cited")
    else:
        if len(str(f.get("applicability_reason", "")).split()) < 5:
            w.append("short_applicability_reason")
        if f["applicability"] == "Insufficient evidence":
            w.append("insufficient_evidence_check_genuinely_missing")
    flagged = [x for x, v in out["critical_flags"].items() if v["present"]]
    if flagged and f["applicability"] == "Applicable" and f["score"] >= 4 and k in ("PCK", "Feedback", "Coaching"):
        w.append("high_score_despite_flags:" + "+".join(flagged))
    return w


def build(judged_dir, exports_dir, out_csv, sample_rest):
    exports = {}
    for p in glob.glob(os.path.join(exports_dir, "*.json")):
        e = json.load(open(p)); exports[(e["dataset"]["run_id"], e["dataset"]["episode_id"])] = e
    rows = []
    for p in sorted(glob.glob(os.path.join(judged_dir, "*.judged.json"))):
        rec = json.load(open(p))
        ep = exports.get((rec["run_id"], rec["episode_id"]))
        if ep is None:
            raise SystemExit(f"no export for {rec['run_id']}/{rec['episode_id']}")
        ji, _ = C.build_judge_input(ep)
        tb = {t["turn_id"]: t for t in ji["turns"]}
        for judge, out in sorted(rec["selected_outputs"].items()):
            for k in C.FACTOR_KEYS:
                f = out["factors"][k]; ev = f.get("evidence") or []
                valid = [bool(tb.get(e.get("turn_id"))) and _evidence_matches_teacher(e.get("quote", ""), _normalize(tb[e["turn_id"]]["text"]))
                         for e in ev]
                rows.append({"episode_id": rec["episode_id"], "run_id": rec["run_id"], "judge": judge, "factor": k,
                             "applicability": f["applicability"], "applicability_reason": f.get("applicability_reason", ""),
                             "score": "" if f.get("score") is None else f["score"],
                             "evidence_turn_ids": ";".join(str(e.get("turn_id")) for e in ev),
                             "evidence_quotes": " || ".join(e.get("quote", "") for e in ev),
                             "quote_valid": ";".join("yes" if v else "no" for v in valid),
                             "cited_turn_text": " || ".join(tb[e["turn_id"]]["text"] for e in ev if e.get("turn_id") in tb),
                             "reasoning": f.get("reasoning", ""), "auto_warnings": ";".join(warnings_for(f, k, out, tb)),
                             "supports_score": "", "reviewer": "", "review_date": "", "review_note": ""})
    flagged = [r for r in rows if r["auto_warnings"]]
    rest = [r for r in rows if not r["auto_warnings"]]
    k = round(len(rest) * sample_rest)
    picked = flagged + random.Random(SEED).sample(rest, k)
    picked.sort(key=lambda r: (r["episode_id"], r["judge"], C.FACTOR_KEYS.index(r["factor"])))
    with open(out_csv, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=COLS); w.writeheader(); w.writerows(picked)
    return len(rows), len(flagged), len(picked)


def summarize(reviewed_csv, out_md):
    rows = list(csv.DictReader(open(reviewed_csv)))
    bad = [r for r in rows if r["supports_score"] and r["supports_score"] not in SUPPORT_VALUES]
    if bad:
        raise SystemExit(f"supports_score must be one of {SUPPORT_VALUES}; found {sorted({r['supports_score'] for r in bad})}")
    done = [r for r in rows if r["supports_score"]]
    missing_reviewer = [r for r in done if not r["reviewer"].strip() or not r["review_date"].strip()]
    if missing_reviewer:
        raise SystemExit(f"{len(missing_reviewer)} reviewed rows lack reviewer or review_date")
    by = collections.defaultdict(collections.Counter)
    for r in done:
        by[(r["judge"], r["factor"])][r["supports_score"]] += 1
    L = ["# Evidence-support review summary", "",
         f"Rows in sheet: {len(rows)}; reviewed: {len(done)}; not yet reviewed: {len(rows) - len(done)}. "
         "Quote validity (automatic) and support for the score (human review) are reported separately.", "",
         "| Judge | Factor | Reviewed | Supports | Partly | Does not | Quotes not valid |", "|---|---|---|---|---|---|---|"]
    for (j, k), c in sorted(by.items()):
        inval = sum("no" in r["quote_valid"].split(";") for r in done if r["judge"] == j and r["factor"] == k)
        L.append(f"| {j} | {k} | {sum(c.values())} | {c['yes']} | {c['partly']} | {c['no']} | {inval} |")
    L += ["", "## Rows judged not to support the score", ""]
    L += [f"- {r['episode_id']} / {r['judge']} / {r['factor']} (score {r['score']}): {r['review_note']}" for r in done if r["supports_score"] == "no"] or ["- none"]
    open(out_md, "w").write("\n".join(L) + "\n")
    return len(done)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build"); b.add_argument("--judged", required=True); b.add_argument("--exports", required=True)
    b.add_argument("--out", required=True); b.add_argument("--sample-rest", type=float, default=1.0)
    s = sub.add_parser("summarize"); s.add_argument("--reviewed", required=True); s.add_argument("--out", required=True)
    a = ap.parse_args()
    if a.cmd == "build":
        total, flagged, picked = build(a.judged, a.exports, a.out, a.sample_rest)
        print(f"{total} judge-factor rows; {flagged} with warnings; {picked} written to {a.out}")
    else:
        print(f"{summarize(a.reviewed, a.out)} reviewed rows summarized in {a.out}")
