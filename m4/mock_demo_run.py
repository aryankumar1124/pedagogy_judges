"""
M4 rehearsal with NO API calls: runs the real judge runner end to end on the five legacy v3 trace episodes (relabelled
as development_pilot COPIES), with fake providers that replay each judge's saved M1 output converted to v4. Then builds
the evidence-support sheet and the demonstration report. Shows the full chain works before any live call:
export -> runner (prompt check, budget ledger, attempt log, repairs, checkpoints) -> audit sheet -> report.
Everything written to m4/mock_demo/ is a MOCK: legacy data, replayed judge outputs, simulated token usage and cost.
    python3 m4/mock_demo_run.py
"""
import copy, glob, json, os, shutil, sys, tempfile, types
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

CURRENT = {}
class _R: pass
def _resp(judge, user):
    key = CURRENT["key"]
    out = CURRENT["outputs"].get(judge)
    text = json.dumps(out) if out is not None else "not a JSON object (judge had no usable M1 output)"
    r = _R(); r.choices = [_R()]; r.choices[0].message = _R(); r.choices[0].message.content = text
    r.model = {"mistral": "mistral-small-2603 (mock)", "groq": "qwen/qwen3.8-27b (mock)"}.get(judge)
    r.usage = _R(); r.usage.prompt_tokens = len(user) // 4; r.usage.completion_tokens = len(text) // 4
    if judge == "cohere":
        c = _R(); c.type = "text"; c.text = text; r.message = _R(); r.message.content = [c]
        r.usage.tokens = _R(); r.usage.tokens.input_tokens = len(user) // 4; r.usage.tokens.output_tokens = len(text) // 4
    CURRENT.setdefault("calls", []).append((key, judge))
    return r
class _Mistral:
    def __init__(self, api_key=None): self.chat = self
    def complete(self, **kw): return _resp("mistral", kw["messages"][1]["content"])
class _Groq:
    def __init__(self, api_key=None): self.chat = self; self.completions = self
    def create(self, **kw): return _resp("groq", kw["messages"][1]["content"])
class _Cohere:
    def __init__(self, api_key=None): pass
    def chat(self, **kw): return _resp("cohere", kw["messages"][1]["content"])
sys.modules["mistralai"] = types.ModuleType("mistralai")
sys.modules["mistralai.client"] = types.SimpleNamespace(Mistral=_Mistral)
sys.modules["groq"] = types.SimpleNamespace(Groq=_Groq)
sys.modules["cohere"] = types.SimpleNamespace(ClientV2=_Cohere)
for k in ("MISTRAL_API_KEY", "GROQ_API_KEY", "COHERE_API_KEY"):
    os.environ.setdefault(k, "mock-no-key")

import m3.judge_contract_v4 as C
import m3.run_judges_v4 as RJ
from m3.legacy_mock_export import mock_v4
import m4.evidence_support_audit as EVA
import m4.demo_report as DR

OUT = "m4/mock_demo"
P = "ollama_student_provider_comparison_full_v3_"


def main():
    cfg = RJ.load_config(); RJ.check_prompt(cfg)
    with tempfile.TemporaryDirectory() as tmp:
        ex_dir, j_dir = os.path.join(tmp, "exports"), os.path.join(tmp, "judged"); os.makedirs(ex_dir); os.makedirs(j_dir)
        ledger = RJ.Ledger(os.path.join(j_dir, "spend_ledger.jsonl"), cfg["spending"]["pilot_judge_cap_usd"])
        for path in sorted(glob.glob("m3/dry_run_output/exports/*.json")):
            ep = json.load(open(path))
            ep = copy.deepcopy(ep); ep["dataset"]["dataset_role"] = "development_pilot"; ep["dataset"]["dataset_id"] = "legacy_v3_mock_copy"
            json.dump(ep, open(os.path.join(ex_dir, os.path.basename(path)), "w"), indent=1, ensure_ascii=False)
            rec_m1 = json.load(open(f"swayam_pedagogy_v3_fix2/episodes/{ep['dataset']['run_id']}__{ep['dataset']['episode_id']}_pedagogy_scored.json"))
            ji, _ = C.build_judge_input(ep)
            CURRENT["key"] = (ep["dataset"]["run_id"], ep["dataset"]["episode_id"])
            CURRENT["outputs"] = {j: mock_v4(v3, ji)[0] for j, v3 in (rec_m1.get("judge_results_selected") or {}).items()}
            rec = RJ.run_episode(ep, cfg, j_dir, ledger, expect_role="development_pilot")
            # self-check: where every M1 judge also passes v4.1, the v4 means must equal the accepted M1 means
            if rec["episode_status"] == "scored" and set(rec["selected_outputs"]) == set(rec_m1["judge_results_selected"]):
                for k in C.FACTOR_KEYS:
                    if rec["aggregated"]["factors"][k]["mean"] != rec_m1["aggregated"]["factor_scores"][k]["mean"]:
                        raise SystemExit(f"MISMATCH {CURRENT['key']} {k}: v4 {rec['aggregated']['factors'][k]['mean']} vs M1 "
                                         f"{rec_m1['aggregated']['factor_scores'][k]['mean']}")
                CURRENT.setdefault("matched", 0); CURRENT["matched"] += 1
            ck = rec.pop("_checkpoint", None)
            RJ._atomic_json(os.path.join(j_dir, f"{rec['episode_id']}__{rec['run_id']}.judged.json"), rec)
            if ck and os.path.exists(ck):
                os.remove(ck)
        os.makedirs(OUT, exist_ok=True)
        for sub in ("exports", "judged"):
            os.makedirs(os.path.join(OUT, sub), exist_ok=True)
        for f in glob.glob(os.path.join(ex_dir, "*.json")):
            shutil.copyfile(f, os.path.join(OUT, "exports", os.path.basename(f)))
        for f in glob.glob(os.path.join(j_dir, "*")):
            shutil.copyfile(f, os.path.join(OUT, "judged", os.path.basename(f)))
        total, flagged, picked = EVA.build(j_dir, ex_dir, os.path.join(OUT, "evidence_support_review.csv"), 1.0)
        n_rec, n_miss = DR.build(j_dir, ex_dir, os.path.join(OUT, "demo_report_MOCK.md"),
                                 title="MOCK demonstration (legacy v3 episodes, replayed judge outputs, simulated cost; NOT pilot data)")
        calls = len(CURRENT.get("calls", []))
    print(f"mock run: {n_rec} episodes, {calls} simulated judge calls, {n_miss} missing judge evaluations, "
          f"{total} judge-factor rows ({flagged} with warnings), simulated cost ${ledger.total:.4f}; "
          f"{CURRENT.get('matched', 0)} episodes reproduce the M1 means exactly; outputs in {OUT}/")


if __name__ == "__main__":
    main()
