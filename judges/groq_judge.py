import os
import json
from groq import Groq

from prompts.judge_prompt import build_system_prompt, build_user_prompt
from judges.validation import validate_judge_output, build_repair_note

MODEL = "qwen/qwen3.8-27b"  # swap to whichever Groq model you have access to
MAX_ATTEMPTS = 3


def score_episode(episode_context: dict) -> dict:
    client = Groq(api_key=os.environ["GROQ_API_KEY"])
    system_prompt = build_system_prompt()
    base_user_prompt = build_user_prompt(episode_context)

    last_problems = []
    raw_text = None

    for attempt in range(1, MAX_ATTEMPTS + 1):
        user_prompt = base_user_prompt
        if last_problems:
            user_prompt += build_repair_note(last_problems)

        try:
            response = client.chat.completions.create(
                model=MODEL,
                response_format={"type": "json_object"},
                max_tokens=8000,
                temperature=0,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt},
                ],
            )
            raw_text = response.choices[0].message.content.strip()
            parsed = json.loads(raw_text)
        except json.JSONDecodeError as e:
            last_problems = [f"Response was not valid JSON: {e}"]
            continue
        except Exception as e:
            return {"error": str(e), "status": "failed"}

        is_valid, problems = validate_judge_output(parsed, episode_context)
        if is_valid:
            return parsed
        last_problems = problems

    return {
        "error": f"Failed schema validation after {MAX_ATTEMPTS} attempts",
        "status": "partial",
        "problems": last_problems,
        "raw_output": raw_text,
    }
