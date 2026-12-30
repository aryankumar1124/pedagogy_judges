"""
M4 (Aryan): writes m4/frozen_judge_config.json, the single configuration the judge runner reads.
Status stays DRAFT until the protocol freeze at the end of M4; fields that depend on the live pilot are null/pending.
Model choices (checked against provider documentation on 30 Dec 2026):
  - Mistral: pinned snapshot mistral-small-2603 (Mistral Small 4), as proposed in the approved M2 resource plan. The M1
    alias mistral-medium-latest is not used: aliases move between models, and Mistral Medium 3.5 is deprecated
    (31 Oct 2026). Thinking is switched off with reasoning_effort="none" (protocol: non-thinking mode where supported).
  - Groq: qwen/qwen3.8-27b in instruct mode (reasoning_effort="none"). Groq lists this model as Preview (risk item).
  - Cohere: command-a-03-2025 (dated snapshot; no reasoning mode).
Run: python3 m4/build_judge_config.py
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import m3.judge_contract_v4 as C
import rubrics.pedagogy_rubric_v1 as R

OUTPUT_CAP = 4096          # resource_estimate.csv judge_output_cap
INPUT_CAP = 32000          # planned_runs.csv judge_input_cap (planned budget; over-cap inputs are flagged, see rules)
cfg = {
    "config_version": "frozen_judge_config-draft-2026-12-30",
    "status": "DRAFT: frozen after the M4 pilot and Dr Saha's acceptance; any change after freezing creates a new version",
    "contract_version": C.CONTRACT_VERSION, "validator_version": C.VALIDATOR_VERSION,
    "aggregation_version": C.AGGREGATION_VERSION, "rubric_version": R.RUBRIC_VERSION,
    "judge_system_prompt_sha256": C.sha256(C.build_system_prompt_v4()),
    "selection_rule": "first valid attempt in order: original, repair 1, repair 2, repair 3 (score-blind)",
    "max_attempts_per_judge": 4,
    "api_retry_policy": "judges/api_retry.py: up to 4 retries with backoff on rate limits, 5xx, timeouts; context errors -> input_too_long; other errors -> failed",
    "judge_input_cap_tokens": INPUT_CAP,
    "input_rules": "Transcripts are never truncated. Estimated input above a judge's context window -> input_too_long without a call; "
                   "above the planned cap but within the window -> called and flagged over_planned_input_cap.",
    "judges": {
        "mistral": {"provider": "mistral", "model": "mistral-small-2603", "context_window_tokens": 256000,
                    "generation": {"temperature": 0, "max_tokens": OUTPUT_CAP, "response_format": {"type": "json_object"},
                                   "reasoning_effort": "none"},
                    "usd_per_million_input": 0.15, "usd_per_million_output": 0.60,
                    "source": "https://docs.mistral.ai/models/mistral-small-4-0-26-03 (checked 2026-12-30)"},
        "groq": {"provider": "groq", "model": "qwen/qwen3.8-27b", "context_window_tokens": 131072,
                 "generation": {"temperature": 0, "max_tokens": OUTPUT_CAP, "response_format": {"type": "json_object"},
                                "reasoning_effort": "none"},
                 "usd_per_million_input": 0.80, "usd_per_million_output": 4.00,
                 "source": "https://console.groq.com/docs/model/qwen/qwen3.8-27b (checked 2026-12-30; listed as Preview)"},
        "cohere": {"provider": "cohere", "model": "command-a-03-2025", "context_window_tokens": 256000,
                   "generation": {"temperature": 0, "max_tokens": OUTPUT_CAP, "response_format": {"type": "json_object"}},
                   "usd_per_million_input": 2.50, "usd_per_million_output": 10.00,
                   "source": "https://docs.cohere.com/docs/command-a (checked 2026-12-30)"},
    },
    "spending": {"pilot_judge_cap_usd": 15.00,
                 "rule": "The runner refuses a call whose worst-case cost (estimated input + max output) would push the ledger "
                         "total over the cap; the cap covers all judges and restarts (ledger is persistent)."},
    "pending_after_pilot": {"measured_cost_usd": None, "measured_judge_latency_s": None, "smoke_test_one_call_per_judge": "pending",
                            "sdk_versions": "pending (record mistralai, groq, cohere versions used)", "freeze_date": None},
}
json.dump(cfg, open("m4/frozen_judge_config.json", "w"), indent=1)
print("written m4/frozen_judge_config.json; prompt sha256", cfg["judge_system_prompt_sha256"][:12])
