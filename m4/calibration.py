"""
M4 step 3 (Aryan): pilot calibration ratings and judge-human comparison. Calibration establishes a common
interpretation of the rubric; it is NOT the held-out validation of the judges (that is M7).

  ingest:   validates one rater's filled form and appends it, in long format, to calibration_ratings.csv.
            Pre-discussion ratings are immutable: a second pre-discussion submission for the same rater and item is refused,
            and post-discussion ratings are stored as separate rows. Structural errors are refused (fix the form);
            rubric-rule issues are kept exactly as recorded and flagged for the calibration discussion.
            python3 m4/calibration.py ingest --form <csv> --packet pedagogy|correctness --phase pre_discussion|post_discussion
  time:     annotation time per packet and rater from the forms (M4 step 6).
            python3 m4/calibration.py time --out <md>
  compare:  per-factor human-human agreement and each judge / the ensemble against the humans, from PRE-discussion ratings.
            python3 m4/calibration.py compare --mapping <protected mapping.csv> --judged <dir> --out <report.md>
"""
import argparse, collections, csv, datetime, hashlib, json, os, re, statistics, sys, glob
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import rubrics.pedagogy_rubric_v1 as R
import m3.judge_contract_v4 as C

RATINGS = "development/ratings/calibration_ratings.csv"
LONG = ["phase", "packet", "rater_id", "rating_date", "minutes_spent", "blinded_id", "item", "applicability", "value",
        "turn_ids", "note", "rule_flags", "rubric_version", "source_file", "source_sha256", "ingested_at"]
TURN = re.compile(r"^[ST]\d{2,}$")
ANSWER = ["correct", "partially correct", "incorrect", "unassessable"]
REASONING = ["valid", "substantive error", "insufficient"]


def _ids(s):
    return [x.strip() for x in str(s or "").split(";") if x.strip()]


def validate_pedagogy_row(r):
    errs, out = [], []
    for k in C.FACTOR_KEYS:
        a, sc = r.get(f"{k}_applicability", "").strip(), r.get(f"{k}_score", "").strip()
        reason, tids = r.get(f"{k}_applicability_reason", "").strip(), _ids(r.get(f"{k}_evidence_turn_ids"))
        if a not in R.APPLICABILITY:
            errs.append(f"{k}: applicability must be one of {R.APPLICABILITY}"); continue
        if not reason:
            errs.append(f"{k}: applicability_reason required")
        if a == "Applicable":
            if sc not in {"1", "2", "3", "4", "5"}:
                errs.append(f"{k}: Applicable needs a score 1-5")
            if not tids:
                errs.append(f"{k}: Applicable needs evidence turn IDs")
        elif sc:
            errs.append(f"{k}: {a} must leave the score blank (blank is never 0)")
        if any(not TURN.match(x) for x in tids):
            errs.append(f"{k}: turn IDs look like S00 or T01")
        f = []
        if a == "Not applicable" and k in C.NA_FORBIDDEN_AFTER_TUTOR_TURN:
            f.append("rubric_v1.1: Not applicable not allowed after a tutor response (visible omission scores low)")
        if a == "Insufficient evidence":
            f.append("check: Insufficient evidence only for missing, interrupted or uninterpretable evidence")
        out.append({"item": k, "applicability": a, "value": sc, "turn_ids": ";".join(tids),
                    "note": (reason + " | " + r.get(f"{k}_note", "").strip()).strip(" |"), "rule_flags": ";".join(f)})
    for k in C.FLAG_KEYS:
        pres, tids = r.get(f"flag_{k}_present", "").strip().lower(), _ids(r.get(f"flag_{k}_turn_ids"))
        if pres not in ("yes", "no"):
            errs.append(f"flag {k}: present must be yes or no")
        elif pres == "yes" and (not tids or any(not x.startswith("T") for x in tids)):
            errs.append(f"flag {k}: yes needs tutor turn IDs")
        elif pres == "no" and tids:
            errs.append(f"flag {k}: no must have no turn IDs")
        out.append({"item": f"flag_{k}", "applicability": "", "value": pres, "turn_ids": ";".join(tids), "note": "", "rule_flags": ""})
    d = r.get("diagnosis", "").strip()
    if d not in R.SECONDARY_MEASURES["diagnosis"]["values"]:
        errs.append("diagnosis must be yes, partial or no")
    out.append({"item": "diagnosis", "applicability": "", "value": d, "turn_ids": ";".join(_ids(r.get("diagnosis_turn_ids"))), "note": "", "rule_flags": ""})
    ad, opp = r.get("adaptation", "").strip(), r.get("adaptation_opportunities", "").strip()
    if ad not in R.SECONDARY_MEASURES["adaptation"]["values"]:
        errs.append("adaptation must be yes, no or not applicable")
    elif not opp.isdigit():
        errs.append("adaptation_opportunities must be a whole number")
    elif (ad == "not applicable") != (int(opp) == 0):
        errs.append("adaptation: 'not applicable' if and only if opportunities is 0")
    out.append({"item": "adaptation", "applicability": "", "value": ad, "turn_ids": "", "note": f"opportunities={opp}", "rule_flags": ""})
    out.append({"item": "comments", "applicability": "", "value": "", "turn_ids": "", "note": r.get("comments", "").strip(), "rule_flags": ""})
    return errs, out


def validate_correctness_row(r):
    errs = []
    a, rs = r.get("answer_correctness", "").strip(), r.get("reasoning_correctness", "").strip()
    if a not in ANSWER:
        errs.append(f"answer_correctness must be one of {ANSWER}")
    if rs not in REASONING:
        errs.append(f"reasoning_correctness must be one of {REASONING}")
    out = [{"item": "answer_correctness", "applicability": "", "value": a, "turn_ids": "", "note": r.get("evidence", "").strip(), "rule_flags": ""},
           {"item": "reasoning_correctness", "applicability": "", "value": rs, "turn_ids": "", "note": "", "rule_flags": ""},
           {"item": "partial_progress", "applicability": "", "value": "", "turn_ids": "", "note": r.get("partial_progress", "").strip(), "rule_flags": ""},
           {"item": "comments", "applicability": "", "value": "", "turn_ids": "", "note": r.get("comments", "").strip(), "rule_flags": ""}]
    return errs, out


def ingest(form, packet, phase, ratings=RATINGS):
    raw = open(form, "rb").read()
    rows = list(csv.DictReader(open(form, newline="", encoding="utf-8-sig")))
    if not rows:
        raise SystemExit("form has no rows")
    errs, longrows = [], []
    raters = {r.get("rater_id", "").strip() for r in rows}
    if len(raters) != 1 or "" in raters:
        raise SystemExit("every row needs the same, non-empty rater_id")
    rater = raters.pop()
    existing = list(csv.DictReader(open(ratings))) if os.path.exists(ratings) else []
    seen_pre = {(e["rater_id"], e["packet"], e["blinded_id"]) for e in existing if e["phase"] == "pre_discussion"}
    ids = [r.get("blinded_id", "").strip() for r in rows]
    if "" in ids:
        raise SystemExit("form refused: a row has no blinded_id")
    dup = sorted({x for x in ids if ids.count(x) > 1})
    if dup:
        raise SystemExit(f"form refused: blinded_id listed more than once: {dup}")
    for r in rows:
        bid = r.get("blinded_id", "").strip()
        if not r.get("date", "").strip():
            errs.append(f"{bid}: date required")
        m = r.get("minutes_spent", "").strip()
        try:
            if float(m) <= 0:
                raise ValueError
        except ValueError:
            errs.append(f"{bid}: minutes_spent must be a positive number")
        e, out = (validate_pedagogy_row if packet == "pedagogy" else validate_correctness_row)(r)
        errs += [f"{bid}: {x}" for x in e]
        key = (rater, packet, bid)
        if phase == "pre_discussion" and key in seen_pre:
            errs.append(f"{bid}: pre-discussion rating already recorded for {rater}; pre-discussion ratings cannot be replaced")
        if phase == "post_discussion" and key not in seen_pre:
            errs.append(f"{bid}: no pre-discussion rating recorded for {rater}; record that first")
        for o in out:
            longrows.append({"phase": phase, "packet": packet, "rater_id": rater, "rating_date": r.get("date", "").strip(),
                             "minutes_spent": m, "blinded_id": bid, **o, "rubric_version": R.RUBRIC_VERSION,
                             "source_file": os.path.basename(form), "source_sha256": hashlib.sha256(raw).hexdigest(),
                             "ingested_at": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds")})
    if errs:
        raise SystemExit("form refused (nothing recorded):\n" + "\n".join(errs[:40]))
    new = not os.path.exists(ratings)
    os.makedirs(os.path.dirname(ratings) or ".", exist_ok=True)
    with open(ratings, "a", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=LONG)
        if new:
            w.writeheader()
        w.writerows(longrows)
    return len(rows), sum(bool(x["rule_flags"]) for x in longrows)


def qw_kappa(a, b, k=5):
    """Quadratic-weighted Cohen's kappa for paired integer scores 1..k; None if undefined."""
    n = len(a)
    if n == 0:
        return None
    O = [[0.0] * k for _ in range(k)]
    for x, y in zip(a, b):
        O[x - 1][y - 1] += 1 / n
    ra = [sum(O[i]) for i in range(k)]; cb = [sum(O[i][j] for i in range(k)) for j in range(k)]
    w = lambda i, j: (i - j) ** 2 / (k - 1) ** 2
    num = sum(w(i, j) * O[i][j] for i in range(k) for j in range(k))
    den = sum(w(i, j) * ra[i] * cb[j] for i in range(k) for j in range(k))
    return None if den == 0 else 1 - num / den


def compare(mapping_csv, judged_dir, out_md, ratings=RATINGS, out_csv=None):
    mp = {r["blinded_id"]: (r["run_id"], r["episode_id"]) for r in csv.DictReader(open(mapping_csv)) if r["packet"] == "pedagogy"}
    rows = [r for r in csv.DictReader(open(ratings)) if r["phase"] == "pre_discussion" and r["packet"] == "pedagogy"]
    human = collections.defaultdict(dict)       # rater -> (episode key, factor) -> (applicability, score or None)
    hflag = collections.defaultdict(dict)
    for r in rows:
        key = mp.get(r["blinded_id"])
        if key is None:
            raise SystemExit(f"{r['blinded_id']} not in the protected mapping")
        if r["item"] in C.FACTOR_KEYS:
            human[r["rater_id"]][(key, r["item"])] = (r["applicability"], int(r["value"]) if r["value"] else None)
        elif r["item"].startswith("flag_"):
            hflag[r["rater_id"]][(key, r["item"][5:])] = r["value"] == "yes"
    judged = {}
    for p in glob.glob(os.path.join(judged_dir, "*.judged.json")):
        rec = json.load(open(p)); judged[(rec["run_id"], rec["episode_id"])] = rec
    raters = sorted(human)
    stats, disagreements = [], []
    for k in C.FACTOR_KEYS:
        eps = sorted({e for rt in raters for (e, f) in human[rt] if f == k})
        st = {"factor": k, "episodes_rated": len(eps)}
        if len(raters) >= 2:
            r1, r2 = raters[:2]
            both = [(human[r1][(e, k)], human[r2][(e, k)]) for e in eps if (e, k) in human[r1] and (e, k) in human[r2]]
            st["human_applicability_agreement"] = round(sum(a[0] == b[0] for a, b in both) / len(both), 3) if both else None
            sc = [(a[1], b[1]) for a, b in both if a[1] is not None and b[1] is not None]
            st["human_pairs_scored"] = len(sc)
            st["human_exact"] = round(sum(x == y for x, y in sc) / len(sc), 3) if sc else None
            st["human_within_1"] = round(sum(abs(x - y) <= 1 for x, y in sc) / len(sc), 3) if sc else None
            kq = qw_kappa([x for x, _ in sc], [y for _, y in sc]) if sc else None
            st["human_qw_kappa"] = round(kq, 3) if kq is not None else None
            for e in eps:
                a, b = human[r1].get((e, k)), human[r2].get((e, k))
                if a and b and (a[0] != b[0] or (a[1] is not None and b[1] is not None and abs(a[1] - b[1]) >= 2)):
                    disagreements.append(f"human-human | {e[1]} ({e[0]}) | {k}: {r1}={a[0]}/{a[1]} vs {r2}={b[0]}/{b[1]}")
        for jn in ["mistral", "groq", "cohere", "ensemble"]:
            diffs, app_agree, app_n = [], 0, 0
            for e in eps:
                hs = [human[rt][(e, k)][1] for rt in raters if (e, k) in human[rt] and human[rt][(e, k)][1] is not None]
                rec = judged.get(e)
                if rec is None:
                    continue
                if jn == "ensemble":
                    js = rec["aggregated"]["factors"][k]["mean"] if rec.get("aggregated") else None
                else:
                    out = rec["selected_outputs"].get(jn)
                    js = out["factors"][k]["score"] if out else None
                    if out:
                        for rt in raters:
                            if (e, k) in human[rt]:
                                app_n += 1; app_agree += out["factors"][k]["applicability"] == human[rt][(e, k)][0]
                if js is not None and hs:
                    d = js - statistics.mean(hs); diffs.append(d)
                    if jn == "ensemble" and abs(d) >= 1.5:
                        disagreements.append(f"ensemble-human | {e[1]} ({e[0]}) | {k}: ensemble {js} vs human mean {statistics.mean(hs):.2f}")
            st[f"{jn}_n"] = len(diffs)
            st[f"{jn}_mae"] = round(statistics.mean(abs(d) for d in diffs), 3) if diffs else None
            st[f"{jn}_bias"] = round(statistics.mean(diffs), 3) if diffs else None
            if jn != "ensemble":
                st[f"{jn}_applicability_agreement"] = round(app_agree / app_n, 3) if app_n else None
        stats.append(st)
    flag_stats = []
    for fl in C.FLAG_KEYS:
        keys = sorted({e for rt in raters for (e, f) in hflag[rt] if f == fl})
        hh = [hflag[raters[0]][(e, fl)] == hflag[raters[1]][(e, fl)] for e in keys
              if len(raters) >= 2 and (e, fl) in hflag[raters[0]] and (e, fl) in hflag[raters[1]]]
        jm = [(judged[e]["aggregated"]["critical_flags"][fl]["majority"], any(hflag[rt].get((e, fl)) for rt in raters))
              for e in keys if e in judged and judged[e].get("aggregated")]
        flag_stats.append({"flag": fl, "human_agreement": round(sum(hh) / len(hh), 3) if hh else None,
                           "judge_majority_vs_any_human": round(sum(a == b for a, b in jm) / len(jm), 3) if jm else None,
                           "n": len(keys)})
    cols = list(stats[0]) if stats else []
    if out_csv:
        with open(out_csv, "w", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=cols); w.writeheader(); w.writerows(stats)
    L = ["# Pilot calibration: judge-human comparison (pre-discussion ratings)", "",
         "Calibration checks that raters and judges share an interpretation of the rubric. It is not the held-out "
         "validation of the judges (M7); with 18 episodes, agreement statistics are descriptive only.", "",
         f"Raters: {', '.join(raters) or 'none'}. Episodes judged: {len(judged)}.", "",
         "| Factor | Episodes | Human applicability agr. | Human exact | Human within 1 | Human QW kappa | Ensemble MAE | Ensemble bias | Mistral MAE | Groq MAE | Cohere MAE |",
         "|---|---|---|---|---|---|---|---|---|---|---|"]
    for s in stats:
        g = lambda x: "-" if s.get(x) is None else s[x]
        L.append(f"| {s['factor']} | {s['episodes_rated']} | {g('human_applicability_agreement')} | {g('human_exact')} | {g('human_within_1')} | "
                 f"{g('human_qw_kappa')} | {g('ensemble_mae')} | {g('ensemble_bias')} | {g('mistral_mae')} | {g('groq_mae')} | {g('cohere_mae')} |")
    L += ["", "Bias = judge minus human mean (positive: judges score higher).", "", "## Critical flags", "",
          "| Flag | Episodes | Human agreement | Judge majority vs any human |", "|---|---|---|---|"]
    L += [f"| {f['flag']} | {f['n']} | {f['human_agreement'] if f['human_agreement'] is not None else '-'} | "
          f"{f['judge_majority_vs_any_human'] if f['judge_majority_vs_any_human'] is not None else '-'} |" for f in flag_stats]
    L += ["", "## Items for the calibration discussion", ""] + ([f"- {d}" for d in disagreements] or ["- none"])
    open(out_md, "w").write("\n".join(L) + "\n")
    return stats, flag_stats, disagreements


def annotation_time(ratings=RATINGS, out_md=None):
    """M4 step 6: annotation time from the forms (pre-discussion ratings only; one value per rater and item)."""
    per = {}
    for r in csv.DictReader(open(ratings)):
        if r["phase"] == "pre_discussion":
            per[(r["packet"], r["rater_id"], r["blinded_id"])] = float(r["minutes_spent"])
    groups = collections.defaultdict(list)
    for (packet, rater, _), m in per.items():
        groups[(packet, rater)].append(m); groups[(packet, "all raters")].append(m)
    rows = [{"packet": p, "rater": rt, "items": len(v), "mean_min": round(statistics.mean(v), 2),
             "median_min": round(statistics.median(v), 2), "total_hours": round(sum(v) / 60, 2)} for (p, rt), v in sorted(groups.items())]
    if out_md:
        L = ["# Annotation time (pilot, pre-discussion forms)", "", "| Packet | Rater | Items | Mean min | Median min | Total hours |",
             "|---|---|---|---|---|---|"] + [f"| {r['packet']} | {r['rater']} | {r['items']} | {r['mean_min']} | {r['median_min']} | {r['total_hours']} |" for r in rows]
        L += ["", "These replace the assumed minutes per item in m2/rater_hours_estimate.py when the workload is re-estimated."]
        open(out_md, "w").write("\n".join(L) + "\n")
    return rows


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="cmd", required=True)
    i = sub.add_parser("ingest"); i.add_argument("--form", required=True); i.add_argument("--packet", choices=["pedagogy", "correctness"], required=True)
    i.add_argument("--phase", choices=["pre_discussion", "post_discussion"], required=True); i.add_argument("--ratings", default=RATINGS)
    c = sub.add_parser("compare"); c.add_argument("--mapping", required=True); c.add_argument("--judged", required=True)
    c.add_argument("--out", required=True); c.add_argument("--csv", default=None); c.add_argument("--ratings", default=RATINGS)
    tm = sub.add_parser("time"); tm.add_argument("--out", required=True); tm.add_argument("--ratings", default=RATINGS)
    a = ap.parse_args()
    if a.cmd == "time":
        rows = annotation_time(a.ratings, a.out)
        print(f"annotation time summarized for {len(rows)} packet/rater groups in {a.out}")
    elif a.cmd == "ingest":
        n, flagged = ingest(a.form, a.packet, a.phase, a.ratings)
        print(f"recorded {n} items ({a.phase}); {flagged} ratings flagged for discussion")
    else:
        s, f, d = compare(a.mapping, a.judged, a.out, a.ratings, a.csv)
        print(f"compared {len(s)} factors; {len(d)} items for discussion; report {a.out}")
