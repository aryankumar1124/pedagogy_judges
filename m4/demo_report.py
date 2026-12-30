"""
M4 (Aryan): report for the six-episode demonstration (one development problem x 3 tutors x 2 conditions) and, later,
the full pilot. Built only from judged records and exports, so every number traces back to raw records.
Shows per episode: status, judge outcomes and cost; factor-level means with applicability and number of usable judges;
critical flags; missingness; evidence quotes; human-rating fields (pending until calibration ratings exist); and a
representative trace excerpt.
    python3 m4/demo_report.py --judged <dir> --exports <dir> --out <md> [--ratings calibration_ratings.csv --mapping <protected mapping.csv>]
"""
import argparse, collections, csv, glob, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import m3.judge_contract_v4 as C
import rubrics.pedagogy_rubric_v1 as R


def _short(s, n=220):
    s = " ".join(str(s).split())
    return s if len(s) <= n else s[:n - 1] + "…"


def build(judged_dir, exports_dir, out_md, ratings=None, mapping=None, title="Six-episode demonstration"):
    exports = {}
    for p in glob.glob(os.path.join(exports_dir, "*.json")):
        e = json.load(open(p)); exports[(e["dataset"]["run_id"], e["dataset"]["episode_id"])] = e
    recs = [json.load(open(p)) for p in sorted(glob.glob(os.path.join(judged_dir, "*.judged.json")))]
    human = collections.defaultdict(dict)
    if ratings and mapping and os.path.exists(ratings):
        mp = {r["blinded_id"]: (r["run_id"], r["episode_id"]) for r in csv.DictReader(open(mapping)) if r["packet"] == "pedagogy"}
        for r in csv.DictReader(open(ratings)):
            if r["phase"] == "pre_discussion" and r["packet"] == "pedagogy" and r["item"] in C.FACTOR_KEYS and r["blinded_id"] in mp:
                human[mp[r["blinded_id"]]].setdefault(r["item"], []).append(f"{r['rater_id']}: {r['applicability']}{' ' + r['value'] if r['value'] else ''}")
    statuses = collections.Counter(r["episode_status"] for r in recs)
    jstat = collections.Counter(s["status"] for r in recs for s in r.get("judges", {}).values())
    cost = sum(s.get("cost_usd", 0) for r in recs for s in r.get("judges", {}).values())
    L = [f"# {title}", "",
         f"Records: {len(recs)} episodes. Episode status: {dict(statuses)}. Judge outcomes: {dict(jstat)}. "
         f"Judge cost recorded: ${cost:.4f}. Rubric `{R.RUBRIC_VERSION}`, contract `{C.CONTRACT_VERSION}`, validator `{C.VALIDATOR_VERSION}`.", "",
         "## Summary by episode", "",
         "| Episode | Tutor | Condition | Status | Judges valid | " + " | ".join(C.FACTOR_KEYS) + " | Flags (majority) |",
         "|---|---|---|---|---|" + "---|" * len(C.FACTOR_KEYS) + "---|"]
    for r in recs:
        ex = exports.get((r["run_id"], r["episode_id"]), {}); cond = ex.get("condition", {})
        valid = sum(s["status"] == "valid" for s in r.get("judges", {}).values())
        agg = r.get("aggregated") or {}
        cells = []
        for k in C.FACTOR_KEYS:
            f = (agg.get("factors") or {}).get(k)
            if not f:
                cells.append("-"); continue
            na, ie = f["n_not_applicable"], f["n_insufficient_evidence"]
            cells.append(("-" if f["mean"] is None else f"{f['mean']}") + f" (n={f['n_scored']}" + (f", NA={na}" if na else "") + (f", IE={ie}" if ie else "") + ")")
        fl = [k for k, v in (agg.get("critical_flags") or {}).items() if v.get("majority")]
        L.append(f"| {r['episode_id']} | {cond.get('tutor_provider', '?')} | {cond.get('prompt_condition', '?')} | {r['episode_status']} | "
                 f"{valid}/{len(r.get('judges', {}))} | " + " | ".join(cells) + f" | {', '.join(fl) or 'none'} |")
    L += ["", "n = judges whose valid output scored the factor; NA / IE = judges marking Not applicable / Insufficient evidence. "
          "Missing judges are excluded, never scored 0.", "", "## Missingness and technical errors", ""]
    miss = [(r["episode_id"], j, s) for r in recs for j, s in r.get("judges", {}).items() if s["status"] != "valid"]
    L += [f"- {e} / {j}: {s['status']} after {s['n_attempts']} attempt(s)" for e, j, s in miss] or ["- none"]
    over = [(r["episode_id"], e["judge"]) for r in recs for e in r.get("attempt_logs", []) if e.get("over_planned_input_cap")]
    if over:
        L += [f"- over planned judge input cap: {e} / {j}" for e, j in over]
    L += ["", "## Per-episode detail", ""]
    for r in recs:
        ex = exports.get((r["run_id"], r["episode_id"]))
        L += [f"### {r['episode_id']} ({r['run_id']})", ""]
        if r["episode_status"] == "no_tutor_response":
            L += ["No tutor turn: not judged, excluded from pedagogy outcomes.", ""]; continue
        L += ["| Factor | " + " | ".join(sorted(r["selected_outputs"])) + " | Human ratings (pre-discussion) |",
              "|---|" + "---|" * len(r["selected_outputs"]) + "---|"]
        for k in C.FACTOR_KEYS:
            cells = []
            for j in sorted(r["selected_outputs"]):
                f = r["selected_outputs"][j]["factors"][k]
                ev = "; ".join(f"{e.get('turn_id')}: \"{_short(e.get('quote', ''), 90)}\"" for e in (f.get("evidence") or [])[:2])
                cells.append(f"{f['applicability']}{' ' + str(f['score']) if f.get('score') is not None else ''} — {ev}".replace("|", "/"))
            L.append(f"| {R.FACTORS[k]['name']} | " + " | ".join(cells) + f" | {'; '.join(human[(r['run_id'], r['episode_id'])].get(k, [])) or 'pending'} |")
        if ex:
            tut = [t for t in ex["turns"] if t["role"] == "tutor"]
            flagged = {tid for o in r["selected_outputs"].values() for v in o["critical_flags"].values() for tid in v["turn_ids"]}
            show = [ex["turns"][0]] + tut[:1] + [t for t in tut if t["turn_id"] in flagged][:1]
            L += ["", "Trace excerpt:", ""] + [f"> **{t['turn_id']} {t['role']}:** {_short(t['text'], 300)}" for t in show]
        L += [""]
    open(out_md, "w").write("\n".join(L) + "\n")
    return len(recs), len(miss)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--judged", required=True); ap.add_argument("--exports", required=True); ap.add_argument("--out", required=True)
    ap.add_argument("--ratings", default=None); ap.add_argument("--mapping", default=None)
    ap.add_argument("--title", default="Six-episode demonstration")
    a = ap.parse_args()
    n_rec, n_miss = build(a.judged, a.exports, a.out, a.ratings, a.mapping, a.title)
    print(f"report for {n_rec} episodes ({n_miss} missing judge evaluations) written to {a.out}")
