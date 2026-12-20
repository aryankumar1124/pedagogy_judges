"""
Retry policy for judge API calls (added Dec 2026 after the failure audit).

Before this, ANY exception from a provider ended the judge immediately with status
"failed" - including errors that succeed on a second try:
  - Groq 429 rate limit ("Please try again in 873.84ms")
  - Cohere 422 NO_VALID_RESPONSE_GENERATED (a generation glitch)
  - timeouts / connection resets / HTTP 5xx
Now those are retried with exponential backoff. Errors that cannot succeed on retry
(e.g. the input is longer than the model's context window) are NOT retried and are
reported with their own status so they are never confused with poor teaching.
"""
import random
import re
import time

MAX_API_RETRIES = 4          # extra tries after the first call
BASE_DELAY_S = 2.0           # 2, 4, 8, 16 s (+ jitter), or the provider's own retry-after
MAX_DELAY_S = 60.0

_TOO_LONG = re.compile(r"reduce the length|too long|context length|maximum context|"
                       r"context_length_exceeded|exceeds the maximum|prompt is too long", re.I)
_TRANSIENT = re.compile(r"\b(429|500|502|503|504|529)\b|rate limit|NO_VALID_RESPONSE_GENERATED|"
                        r"timed? ?out|timeout|temporarily|overloaded|connection (reset|aborted|error)|"
                        r"service unavailable|internal server error", re.I)
_RETRY_AFTER = re.compile(r"try again in ([0-9.]+)\s*(ms|s)\b", re.I)


class InputTooLongError(Exception):
    """The request exceeds the model's context window; retrying cannot help."""


def classify_api_error(err: Exception) -> str:
    text = f"{type(err).__name__}: {err}"
    if _TOO_LONG.search(text):
        return "input_too_long"
    if _TRANSIENT.search(text):
        return "transient"
    return "permanent"


def _suggested_wait(err: Exception):
    m = _RETRY_AFTER.search(str(err))
    if not m:
        return None
    v = float(m.group(1))
    return v / 1000 if m.group(2).lower() == "ms" else v


def call_with_retry(fn, retry_log: list = None, sleep=None):
    """Calls fn(); retries transient errors with backoff. Raises InputTooLongError for
    context-window errors and re-raises anything else. Each retry is appended to retry_log."""
    for i in range(MAX_API_RETRIES + 1):
        try:
            return fn()
        except Exception as e:
            kind = classify_api_error(e)
            if kind == "input_too_long":
                raise InputTooLongError(str(e)) from e
            if kind != "transient" or i == MAX_API_RETRIES:
                raise
            wait = _suggested_wait(e)
            wait = min(MAX_DELAY_S, (wait + 0.5) if wait is not None else BASE_DELAY_S * 2 ** i) + random.uniform(0, 1)
            if retry_log is not None:
                retry_log.append({"retry": i + 1, "error": str(e)[:300], "wait_s": round(wait, 2)})
            (sleep or time.sleep)(wait)
