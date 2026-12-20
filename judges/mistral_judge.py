import os
import json
import datetime
from mistralai.client import Mistral

from prompts.judge_prompt import build_system_prompt, build_user_prompt
from judges.validation import validate_judge_output, build_repair_note, VALIDATOR_VERSION
from judges.api_retry import call_with_retry, InputTooLongError

MODEL = "mistral-medium-latest"  # swap to whichever Mistral model you have access to
MAX_ATTEMPTS = 3
PROVIDER = "mistral"
# Generation settings, passed to the API call AND written to every attempt log.
GENERATION_CONFIG = {"response_format": {"type": "json_object"}, "temperature": 0}


def score_episode(episode_context: dict, attempt_log: list = None) -> dict:
    """attempt_log (M1): if a list is passed, EVERY attempt's raw output and
    validation result is appended to it, so originals and repairs are retained."""
    client = Mistral(api_key=os.environ["MISTRAL_API_KEY"])
    system_prompt = build_system_prompt()
    base_user_prompt = build_user_prompt(episode_context)

    last_problems = []
    raw_text = None

    for attempt in range(1, MAX_ATTEMPTS + 1):
        user_prompt = base_user_prompt
        if last_problems:
            user_prompt += build_repair_note(last_problems)

        raw_text = None
        api_retries = []
        try:
            response = call_with_retry(lambda: client.chat.complete(
                    model=MODEL,
                    **GENERATION_CONFIG,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt},
                    ],
                ), retry_log=api_retries)
            raw_text = response.choices[0].message.content.strip()
            parsed = json.loads(raw_text)
        except json.JSONDecodeError as e:
            last_problems = [f"Response was not valid JSON: {e}"]
            if attempt_log is not None:
                attempt_log.append({"attempt": attempt, "type": "original" if attempt == 1 else "repair", "provider": PROVIDER, "model": MODEL, "generation_config": GENERATION_CONFIG, "validator_version": VALIDATOR_VERSION, "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "system_prompt": system_prompt, "user_prompt": user_prompt, "raw_output": raw_text, "valid": False, "problems": last_problems, "api_retries": api_retries})
            continue
        except InputTooLongError as e:
            if attempt_log is not None:
                attempt_log.append({"attempt": attempt, "type": "original" if attempt == 1 else "repair", "provider": PROVIDER, "model": MODEL, "generation_config": GENERATION_CONFIG, "validator_version": VALIDATOR_VERSION, "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "system_prompt": system_prompt, "user_prompt": user_prompt, "raw_output": None, "valid": False, "problems": [f"Input too long for model context: {e}"], "api_retries": api_retries})
            return {"error": str(e), "status": "input_too_long"}
        except Exception as e:
            if attempt_log is not None:
                attempt_log.append({"attempt": attempt, "type": "original" if attempt == 1 else "repair", "provider": PROVIDER, "model": MODEL, "generation_config": GENERATION_CONFIG, "validator_version": VALIDATOR_VERSION, "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "system_prompt": system_prompt, "user_prompt": user_prompt, "raw_output": raw_text, "valid": False, "problems": [f"API error: {e}"], "api_retries": api_retries})
            return {"error": str(e), "status": "failed"}

        is_valid, problems = validate_judge_output(parsed, episode_context)
        if attempt_log is not None:
            attempt_log.append({"attempt": attempt, "type": "original" if attempt == 1 else "repair", "provider": PROVIDER, "model": MODEL, "generation_config": GENERATION_CONFIG, "validator_version": VALIDATOR_VERSION, "timestamp": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "system_prompt": system_prompt, "user_prompt": user_prompt, "raw_output": raw_text, "valid": is_valid, "problems": problems, "api_retries": api_retries})
        if is_valid:
            return parsed
        last_problems = problems

    return {
        "error": f"Failed schema validation after {MAX_ATTEMPTS} attempts",
        "status": "partial",
        "problems": last_problems,
        "raw_output": raw_text,
    }
