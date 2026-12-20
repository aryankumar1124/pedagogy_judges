"""
M1: independent consistency check of the corrected baseline (no API calls).
Recomputes the key results from the ORIGINAL files with separate code and compares them with the
published outputs. Any mismatch prints FAIL and exits non-zero.
Run from repo root (after the rebuild):  python3 m1_fix/independent_check.py
"""
import csv, glob, json, os, re, statistics, sys
sys.path.insert(0, os.getcwd())
from judges.validation import validate_judge_output
from utils.transcript_converter import load_raw_transcript, iter_episode_contexts
from rubrics.pedagogy_rubric import FACTORS

checks = []
def check(name, ok, detail=""):
    checks.append(ok); print(("PASS  " if ok else "FAIL  ") + name + (f"  [{detail}]" if detail and not ok else ""))

ORIG = "swayam_pedagogy_v3/pedagogy_scored_episodes"
NEW = "swayam_pedagogy_v3_fix2/episodes"
orig = {os.path.basename(f): json.load(open(f)) for f in glob.glob(f"{ORIG}/*_pedagogy_scored.json")}
new = {os.path.basename(f): json.load(open(f)) for f in glob.glob(f"{NEW}/*_pedagogy_scored.json")}
ctx = {}
for p in glob.glob("swayam_pedagogy_v3/aryan_v3_handoff/raw/*.json"):
    if "failed_runs" in p: continue
    d = load_raw_transcript(p)
    for c in iter_episode_contexts(d): ctx[(d["run_id"], c["episode_id"])] = c
reruns = {}
for f in sorted(glob.glob("swayam_pedagogy_v3_fix1/rerun_attempts/*.json")):
    l = json.load(open(f)); reruns.setdefault((l["run_id"], l["episode_id"], l["judge"]), []).append(l)

check("405 original records and 405 corrected records with the same names", len(orig) == 405 and set(orig) == set(new))
check("135 raw conversations cover all 405 episodes", len(ctx) == 405)

def parse(t):
    if not t: return None
    try: return json.loads(re.sub(r"^```(?:json)?\s*|\s*```$", "", t.strip()))
    except json.JSONDecodeError: return None

sel_ok = valid_ok = link_ok = orig_agg_ok = True
n_usable = n_missing = 0
for name, r in new.items():
    o = orig[name]; key = (o["run_id"], o["episode_id"])
    link_ok &= (r["source_record"] == f"{ORIG}/{name}" and r["run_id"] == o["run_id"] and r["episode_id"] == o["episode_id"])
    orig_agg_ok &= (r.get("original_aggregated") == o.get("aggregated"))
    if o.get("tutor_turn_count", 0) == 0:
        sel_ok &= (r["episode_status"] == "no_tutor_response" and not r["judge_results_selected"]); continue
    for j in ("mistral", "groq", "cohere"):
        out = (o.get("judge_results") or {}).get(j)
        cands = []
        if out is not None:
            cands.append(out if "error" not in out else parse(out.get("raw_output")))
        for l in reruns.get((key[0], key[1], j), []):
            cands += [parse(a.get("raw_output")) for a in l["attempts"]]
        expect = next((c for c in cands if c is not None and validate_judge_output(c, ctx[key])[0]
                       and all(isinstance(c.get(f), dict) and isinstance(c[f].get("score"), (int, float)) for f in FACTORS)), None)
        got = r["judge_results_selected"].get(j)
        sel_ok &= (got == expect)
        if got is not None:
            n_usable += 1; valid_ok &= validate_judge_output(got, ctx[key])[0]
        else:
            n_missing += 1
check("every selection equals the first valid candidate (score-blind rule)", sel_ok)
check("every selected output passes the current validator", valid_ok)
check("every corrected record links to its original record", link_ok)
check("original aggregate preserved unchanged in every corrected record", orig_agg_ok)
check("1,142 usable + 10 missing = 1,152 evaluations", (n_usable, n_missing) == (1142, 10), f"{n_usable}+{n_missing}")

# independent aggregation
zero = False; agg_ok = True; comps = []
for r in new.values():
    sel = r["judge_results_selected"]
    if r["episode_status"] == "no_tutor_response": continue
    means = {f: statistics.mean([o[f]["score"] for o in sel.values()]) for f in FACTORS} if sel else {}
    comp = round(sum(means.values()) / (5 * len(FACTORS)) * 100, 1) if sel else None
    agg = r["aggregated"]
    agg_ok &= (agg["exploratory_composite"] == comp and agg["n_usable_judges"] == len(sel)
               and all(round(means[f], 2) == agg["factor_scores"][f]["mean"] for f in means))
    zero |= (comp == 0) or any(v["mean"] == 0 for v in agg["factor_scores"].values())
    if comp is not None: comps.append((r, comp))
check("composites and factor means recomputed independently match", agg_ok)
check("no score of 0 anywhere", not zero)
status = {}
for r in new.values(): status[r["episode_status"]] = status.get(r["episode_status"], 0) + 1
check("episode statuses: 384 scored, 21 no tutor response, 0 missing evaluation",
      status == {"scored": 384, "no_tutor_response": 21}, str(status))
nj = [r["n_usable_judges"] for r, _ in comps]
check("judge coverage 375 x3, 8 x2, 1 x1", (nj.count(3), nj.count(2), nj.count(1)) == (375, 8, 1), str((nj.count(3), nj.count(2), nj.count(1))))

# compare with published summary
summ = {(row["group_by"], row["group"]): row for row in csv.DictReader(open("m1_fix/baseline_summary.csv"))}
before = {(x["run_id"], x["episode_id"]): x for x in json.load(open("swayam_pedagogy_v3/pedagogy_scored_episodes_summary.json"))}
def m(v): return round(statistics.mean(v), 2)
groups = {("overall", "all"): lambda r: True}
for prov in ("anthropic", "gemini", "openai"):
    groups[("tutor_provider", prov)] = (lambda p: lambda r: r.get("tutor_provider") == p)(prov)
pub_ok = True
for g, fn in groups.items():
    after = [c for r, c in comps if fn(r)]
    bef = [before[(r["run_id"], r["episode_id"])]["exploratory_composite"] for r in new.values()
           if fn(r) and "exploratory_composite" in before[(r["run_id"], r["episode_id"])]]
    row = summ[g]
    pub_ok &= (float(row["after_mean_composite"]) == m(after) and int(row["after_n_in_average"]) == len(after)
               and float(row["before_mean_composite"]) == m(bef) and int(row["before_zero_scores"]) == bef.count(0))
check("published baseline_summary.csv matches independent recomputation (overall + tutors)", pub_ok)
check("16 artificial zeros in the original, all now scored",
      sum(1 for x in before.values() if x.get("exploratory_composite") == 0) == 16
      and all(new[f"{k[0]}__{k[1]}_pedagogy_scored.json"]["aggregated"]["exploratory_composite"] not in (None, 0)
              for k, x in before.items() if x.get("exploratory_composite") == 0))
print(f"\n{sum(checks)}/{len(checks)} checks passed")
sys.exit(0 if all(checks) else 1)
