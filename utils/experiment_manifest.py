"""
Builds a frozen experiment manifest (Issue 8, direction 25 in the prof's
remediation guide): exact model IDs, temperature/decoding settings, a
prompt-version fingerprint, and the run date - so any reported repeatability
or scoring result can be traced back to exactly what configuration produced it.
"""

import hashlib
from datetime import datetime, timezone

from judges import mistral_judge, groq_judge, cohere_judge
from prompts.judge_prompt import build_system_prompt


def build_experiment_manifest() -> dict:
    prompt_text = build_system_prompt()
    prompt_fingerprint = hashlib.sha256(prompt_text.encode("utf-8")).hexdigest()[:16]

    return {
        "run_timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "judges": {
            "mistral": {"model": mistral_judge.MODEL, "temperature": 0},
            "groq": {"model": groq_judge.MODEL, "temperature": 0},
            "cohere": {"model": cohere_judge.MODEL, "temperature": 0},
        },
        "prompt_version_fingerprint": prompt_fingerprint,
        "notes": (
            "Temperature set to 0 (lowest deterministic setting) on all 3 providers. "
            "This does not guarantee bit-identical repeats - provider-side batching/"
            "routing can still introduce minor variation even at temperature 0. "
            "Judges are provider-diverse (no direct overlap with the OpenAI/Anthropic/"
            "Gemini tutor providers) - this has NOT been proven to be statistically "
            "independent; see the repeatability report before calling them independent."
        ),
    }


if __name__ == "__main__":
    import json
    print(json.dumps(build_experiment_manifest(), indent=2))
