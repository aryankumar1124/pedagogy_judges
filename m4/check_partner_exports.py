"""
M4 joint handover (Aryan): confirms that Swayam's exports run through Aryan's side unchanged. NO API calls.
    python3 m4/check_partner_exports.py --exports <folder of export JSON> [--expected 18] [--demo-problem A4-D01]
Steps: (1) every file passes the v4.1 export contract; (2) dataset_role is development_pilot; (3) episode IDs unique;
(4) within each starting response (question.seed_id) every episode has the same seed text hash, i.e. identical starting
text across tutors and conditions; (5) blinded judge input carries no model/provider/condition; (6) the real runner
judges every episode with fake providers (prompt fingerprint, role check, ledger, attempt log) and nothing is missing;
(7) the independent recheck passes; (8) blinded pilot packets build with no blinding problems; (9) the demonstration
report builds for the demo problem. Writes only to a temporary folder. Exits non-zero if any step fails.
"""
import argparse, collections, glob, json, os, re, shutil, subprocess, sys, tempfile, types
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

class _R: pass
def _fake(user, provider):
    # a contract-valid output quoting the first tutor turn of the episode being judged
    m = re.search(r"\[(T\d+)\] Tutor: (.+)", user)
    tid, words = (m.group(1), " ".join(m.group(2).split()[:6])) if m else ("T01", "x")
    out = {"factors": {k: {"applicability": "Applicable", "applicability_reason": "synthetic check", "score": 3,
                           "evidence": [{"turn_id": tid, "quote": words}], "reasoning": "synthetic check"}
                       for k in ["PCK", "Feedback", "Modeling", "Coaching", "Reflection", "Engagement"]},
           "critical_flags": {k: {"present": False, "turn_ids": []} for k in
                              ["false_technical_guidance", "premature_disclosure", "misconception_reinforcement", "persistent_repetition"]},
           "diagnosis": {"value": "partial", "evidence": []}, "adaptation": {"value": "not applicable", "opportunities": 0, "evidence": []}}
    text = json.dumps(out)
    r = _R(); r.choices = [_R()]; r.choices[0].message = _R(); r.choices[0].message.content = text; r.model = provider + "-fake"
    r.usage = _R(); r.usage.prompt_tokens = len(user) // 4; r.usage.completion_tokens = len(text) // 4
    c = _R(); c.type = "text"; c.text = text; r.message = _R(); r.message.content = [c]
    r.usage.tokens = _R(); r.usage.tokens.input_tokens = len(user) // 4; r.usage.tokens.output_tokens = len(text) // 4
    return r
class _M:
    def __init__(self, api_key=None): self.chat = self
    def complete(self, **kw): return _fake(kw["messages"][1]["content"], "mistral")
class _G:
    def __init__(self, api_key=None): self.chat = self; self.completions = self
    def create(self, **kw): return _fake(kw["messages"][1]["content"], "groq")
class _C:
    def __init__(self, api_key=None): pass
    def chat(self, **kw): return _fake(kw["messages"][1]["content"], "cohere")
sys.modules["mistralai"] = types.ModuleType("mistralai"); sys.modules["mistralai.client"] = types.SimpleNamespace(Mistral=_M)
sys.modules["groq"] = types.SimpleNamespace(Groq=_G); sys.modules["cohere"] = types.SimpleNamespace(ClientV2=_C)
for k in ("MISTRAL_API_KEY", "GROQ_API_KEY", "COHERE_API_KEY"):
    os.environ[k] = "no-key-fake-providers"

import m3.judge_contract_v4 as C
import m3.run_judges_v4 as RJ
from m3.build_rating_packets import build as build_packets, check_blinding
import m4.demo_report as DR


def main(argv=None):
    ap = argparse.ArgumentParser(); ap.add_argument("--exports", required=True)
    ap.add_argument("--expected", type=int, default=None); ap.add_argument("--demo-problem", default=None)
    a = ap.parse_args(argv)
    res = []
    def check(name, ok, detail=""):
        res.append(bool(ok)); print(("PASS  " if ok else "FAIL  ") + name + (f"  -> {detail}" if detail and not ok else ""))
    paths = sorted(glob.glob(os.path.join(a.exports, "*.json")))
    exports, bad_json = [], []
    for p in paths:
        try:
            exports.append((p, json.load(open(p))))
        except Exception as e:
            bad_json.append(f"{os.path.basename(p)}: {e}")
    check(f"{len(paths)} JSON files read", paths and not bad_json, bad_json[:3])
    if a.expected is not None:
        check(f"expected {a.expected} exports", len(exports) == a.expected, f"found {len(exports)}")
    probs = {os.path.basename(p): C.validate_export(e) for p, e in exports}
    failing = {k: v for k, v in probs.items() if v}
    check("every export passes the v4.1 export contract", not failing, {k: v[:3] for k, v in list(failing.items())[:3]})
    good = [(p, e) for p, e in exports if not probs[os.path.basename(p)]]
    roles = collections.Counter(e["dataset"]["dataset_role"] for _, e in good)
    check("dataset_role is development_pilot for every export", set(roles) == {"development_pilot"}, dict(roles))
    ids = [(e["dataset"]["run_id"], e["dataset"]["episode_id"]) for _, e in good]
    check("episode IDs unique", len(ids) == len(set(ids)), [x for x, n in collections.Counter(ids).items() if n > 1][:3])
    by_seed = collections.defaultdict(set)
    for _, e in good:
        by_seed[e["question"]["seed_id"]].add(e["question"]["seed_sha256"])
    check("identical starting text within each starting response (seed hash)", all(len(v) == 1 for v in by_seed.values()),
          [k for k, v in by_seed.items() if len(v) > 1][:3])
    leaks = []
    for p, e in good:
        ji, _ = C.build_judge_input(e)
        user = C.build_user_prompt_v4(ji)
        for v in (e["condition"].get("tutor_model"), e["condition"].get("tutor_provider"), e["condition"].get("simulator_model"),
                  e["condition"].get("prompt_condition")):
            if v and len(str(v)) > 2 and str(v).lower() in user.lower():
                leaks.append(f"{os.path.basename(p)}: {v}")
    check("judge input carries no model, provider or condition", not leaks, leaks[:5])
    with tempfile.TemporaryDirectory() as tmp:
        ex_dir, j_dir = os.path.join(tmp, "ex"), os.path.join(tmp, "judged"); os.makedirs(ex_dir); os.makedirs(j_dir)
        for p, _ in good:
            shutil.copyfile(p, os.path.join(ex_dir, os.path.basename(p)))
        cfg = RJ.load_config(); RJ.check_prompt(cfg)
        ledger = RJ.Ledger(os.path.join(j_dir, "spend_ledger.jsonl"), cfg["spending"]["pilot_judge_cap_usd"])
        statuses, run_err = collections.Counter(), []
        for p, e in good:
            try:
                rec = RJ.run_episode(e, cfg, j_dir, ledger, expect_role="development_pilot")
                ck = rec.pop("_checkpoint", None)
                RJ._atomic_json(os.path.join(j_dir, f"{rec['episode_id']}__{rec['run_id']}.judged.json"), rec)
                if ck and os.path.exists(ck):
                    os.remove(ck)
                statuses[rec["episode_status"]] += 1
                statuses.update(f"judge:{s['status']}" for s in rec["judges"].values())
            except Exception as ex:
                run_err.append(f"{os.path.basename(p)}: {type(ex).__name__}: {ex}")
        check("runner judges every episode unchanged (fake providers)", not run_err, run_err[:3])
        not_valid = {k: v for k, v in statuses.items() if k.startswith("judge:") and k != "judge:valid"}
        check("all judge evaluations selected (none missing)", not not_valid and statuses.get("judge:valid", 0) > 0, dict(statuses))
        print(f"      episodes: {dict((k, v) for k, v in statuses.items() if not k.startswith('judge:'))}; "
              f"valid judge evaluations: {statuses.get('judge:valid', 0)}")
        ic = subprocess.run([sys.executable, "m4/independent_check_judged.py", "--judged", j_dir, "--exports", ex_dir],
                            capture_output=True, text=True)
        check("independent recheck passes", ic.returncode == 0, ic.stdout.strip().splitlines()[-1:] if ic.stdout else ic.stderr[-300:])
        try:
            mapping, red = build_packets([e for _, e in good], os.path.join(tmp, "packets"), 20261231, os.path.join(tmp, "protected"))
            bad = check_blinding(os.path.join(tmp, "packets"))
            check("blinded pilot packets build with no blinding problems", not bad, bad[:5])
            print(f"      packets: {sum(m['packet'] == 'pedagogy' for m in mapping)} pedagogy, "
                  f"{sum(m['packet'] == 'correctness' for m in mapping)} correctness items; {red} names redacted")
        except Exception as ex:
            check("blinded pilot packets build with no blinding problems", False, f"{type(ex).__name__}: {ex}")
        if a.demo_problem:
            demo = [(p, e) for p, e in good if e["question"]["problem_id"] == a.demo_problem]
            dj = os.path.join(tmp, "demo_judged"); de = os.path.join(tmp, "demo_ex"); os.makedirs(dj); os.makedirs(de)
            for p, e in demo:
                shutil.copyfile(p, os.path.join(de, os.path.basename(p)))
                f = f"{e['dataset']['episode_id']}__{e['dataset']['run_id']}.judged.json"
                if os.path.exists(os.path.join(j_dir, f)):
                    shutil.copyfile(os.path.join(j_dir, f), os.path.join(dj, f))
            check(f"{a.demo_problem}: 6 episodes (3 tutors x 2 conditions)", len(demo) == 6 and
                  len({(e['condition']['tutor_provider'], e['condition']['prompt_condition']) for _, e in demo}) == 6, f"found {len(demo)}")
            try:
                n_rec, _ = DR.build(dj, de, os.path.join(tmp, "demo.md"), title=f"Compatibility check: {a.demo_problem} (fake judges)")
                check(f"{a.demo_problem}: demonstration report builds", n_rec == len(demo))
            except Exception as ex:
                check(f"{a.demo_problem}: demonstration report builds", False, f"{type(ex).__name__}: {ex}")
    print(f"\n{sum(res)}/{len(res)} checks passed")
    return 0 if all(res) else 1


if __name__ == "__main__":
    sys.exit(main())
