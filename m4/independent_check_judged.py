"""
M4 step 2 (Aryan): independent check of judged pilot records, recomputed from the raw attempt log with separate code.
Checks: (1) every episode has a record and every record an export; (2) selection = first valid attempt per judge, in
attempt order (score-blind); (3) every selected output passes the validator again; (4) factor means, counts and
applicability tallies recomputed by hand match the record; (5) missing judges are absent from aggregation and nothing is
0; (6) parse failures and statuses agree with the log; (7) ledger total equals the sum of attempt costs.
    python3 m4/independent_check_judged.py --judged <dir> --exports <dir> [--expected 18]
Exits non-zero if any check fails.
"""
import argparse, collections, glob, json, os, statistics, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import m3.judge_contract_v4 as C

FACTORS = ["PCK", "Feedback", "Modeling", "Coaching", "Reflection", "Engagement"]   # typed out on purpose (independent of C)


def main(argv=None):
    ap = argparse.ArgumentParser(); ap.add_argument("--judged", required=True); ap.add_argument("--exports", required=True)
    ap.add_argument("--expected", type=int, default=None)
    a = ap.parse_args(argv)
    res = []
    def check(name, ok, detail=""):
        res.append((bool(ok), name, detail)); print(("PASS  " if ok else "FAIL  ") + name + (f"  {detail}" if detail and not ok else ""))
    exports = {}
    for p in glob.glob(os.path.join(a.exports, "*.json")):
        e = json.load(open(p)); exports[(e["dataset"]["run_id"], e["dataset"]["episode_id"])] = e
    recs = {}
    for p in glob.glob(os.path.join(a.judged, "*.judged.json")):
        r = json.load(open(p)); recs[(r["run_id"], r["episode_id"])] = r
    attempts = collections.defaultdict(list)
    ap_path = os.path.join(a.judged, "attempts.jsonl")
    for line in open(ap_path) if os.path.exists(ap_path) else []:
        if line.strip():
            e = json.loads(line); attempts[(e["run_id"], e["episode_id"], e["judge"])].append(e)
    if a.expected is not None:
        check(f"{a.expected} exports and {a.expected} judged records", len(exports) == a.expected and len(recs) == a.expected,
              f"{len(exports)} exports, {len(recs)} records")
    check("every export has a judged record and vice versa", set(exports) == set(recs),
          f"missing records {sorted(set(exports) - set(recs))[:3]}, records without export {sorted(set(recs) - set(exports))[:3]}")
    sel_ok = val_ok = agg_ok = miss_ok = stat_ok = True; problems = []
    for key, r in recs.items():
        ex = exports.get(key)
        if ex is None:
            continue
        ji, _ = C.build_judge_input(ex)
        has_tutor = any(t["role"] == "tutor" for t in ji["turns"])
        if not has_tutor:
            stat_ok &= r["episode_status"] == "no_tutor_response" and not r["selected_outputs"]
            continue
        for j, info in r["judges"].items():
            log = sorted((e for e in attempts[(key[0], key[1], j)] if e.get("config_sha256") == r.get("config_sha256")),
                         key=lambda e: e["attempt"])   # only attempts made under this record's configuration
            first_valid = next((e for e in log if e.get("valid")), None)
            got = r["selected_outputs"].get(j)
            if first_valid is None:
                sel_ok &= got is None
                if got is not None: problems.append(f"{key[1]}/{j}: selected output but no valid attempt in the log")
            else:
                same = got == json.loads(first_valid["parsed_output"]) and info["selected_attempt"] == first_valid["attempt"]
                sel_ok &= same
                if not same: problems.append(f"{key[1]}/{j}: selection is not the first valid attempt")
            if got is not None:
                ok, probs = C.validate_v4_output(got, ji)
                val_ok &= ok
                if not ok: problems.append(f"{key[1]}/{j}: selected output fails validation now: {probs[:1]}")
            stat_ok &= info["n_attempts"] == len(log)
            expected_status = "valid" if first_valid else (log[-1].get("terminal") if log and log[-1].get("terminal") else "invalid_after_repairs")
            stat_ok &= info["status"] == expected_status
        sel = r["selected_outputs"]
        agg = r["aggregated"]
        miss_ok &= set(agg["usable_judges"]) == set(sel) and agg["n_usable_judges"] == len(sel)
        for k in FACTORS:
            scored = [o["factors"][k]["score"] for o in sel.values() if o["factors"][k]["applicability"] == "Applicable"]
            na = sum(o["factors"][k]["applicability"] == "Not applicable" for o in sel.values())
            ie = sum(o["factors"][k]["applicability"] == "Insufficient evidence" for o in sel.values())
            mean = round(statistics.mean(scored), 2) if scored else None
            f = agg["factors"][k]
            same = (f["mean"] == mean and f["n_scored"] == len(scored) and f["n_not_applicable"] == na and f["n_insufficient_evidence"] == ie)
            agg_ok &= same
            miss_ok &= f["mean"] != 0 and 0 not in f["individual_scores"].values()
            if not same: problems.append(f"{key[1]}/{k}: aggregation {f['mean']} vs recomputed {mean}")
    check("selection = first valid attempt in the log (score-blind)", sel_ok)
    check("every selected output passes the validator again", val_ok)
    check("factor means, counts and applicability tallies recomputed independently", agg_ok)
    check("missing judges excluded; no 0 scores or 0 means", miss_ok)
    check("judge statuses and attempt counts agree with the log; no-tutor episodes unjudged", stat_ok)
    led_path = os.path.join(a.judged, "spend_ledger.jsonl")
    led = sum(json.loads(l)["cost_usd"] for l in open(led_path) if l.strip()) if os.path.exists(led_path) else 0.0
    paid = sum(e.get("cost_usd", 0) for log in attempts.values() for e in log)   # all paid calls, any configuration
    check("ledger total equals the sum of attempt costs", abs(led - paid) < 1e-9, f"ledger {led:.6f} vs attempts {paid:.6f}")
    for p in problems[:20]:
        print("   ", p)
    n_ok = sum(x[0] for x in res)
    print(f"\n{n_ok}/{len(res)} checks passed; total recorded judge cost ${paid:.4f}")
    return 0 if n_ok == len(res) else 1


if __name__ == "__main__":
    sys.exit(main())
