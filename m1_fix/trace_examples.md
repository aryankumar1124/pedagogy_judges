# M1 traces for joint verification (Aryan + Swayam)

Corrected baseline: `swayam_pedagogy_v3_fix2` (validator v3). Original records are untouched.
Each trace has a full transcript file in `m1_fix/traces/`. **Swayam:** please confirm the question, transcript,
and checker fields; **Aryan:** judge selection, factor scores and aggregate contribution.

Personal review (reviewer names and dates) is recorded by hand in `m1_fix/trace_review_record.md`.

| # | run_id / episode |
|---|---|
| 1 | `rep_1_gemma2_9b_anthropic` / `a6_q3` |
| 2 | `rep_1_gemma2_9b_anthropic` / `a4_q1` |
| 3 | `rep_1_llama3_2_1b_openai` / `a7_q3` |
| 4 | `rep_1_mistral_small_24b_gemini` / `a6_q3` |
| 5 | `rep_1_gemma3_27b_anthropic` / `a4_q1` |

## Trace 1: All 3 judges valid, unchanged (also Swayam's checker false-negative example)

- **Record:** `ollama_student_provider_comparison_full_v3_rep_1_gemma2_9b_anthropic` / `a6_q3` · tutor anthropic (claude-haiku-4-5-20251001) · student gemma2:9b · rep 1
- **Question:** Advanced Type Checking — full text and transcript in `m1_fix/traces/trace_1_a6_q3_transcript.md`
- **Transcript:** 29 messages, 14 tutor turns, 1707 words · sha256[:16] of judge input `67b501ffee556734`
- **Checker:** 15 decisions recorded · termination `threshold_reached` · outcome `unresolved` · correct=False
- **Last checker reason:** v3: each numbered expression must contain consistent classification and type/output evidence.
- **Episode status:** `scored` · usable judges 3 ['cohere', 'groq', 'mistral']

| Judge | Original status | Candidates tried | Selected | Outcome |
|---|---|---|---|---|
| mistral | complete | 1 | stored_v3_attempt | valid_unchanged |
| groq | complete | 1 | stored_v3_attempt | valid_unchanged |
| cohere | complete | 1 | stored_v3_attempt | valid_unchanged |

| Factor | cohere | groq | mistral | Mean | n |
|---|---|---|---|---|---|
| PCK | 5 | 5 | 4 | 4.67 | 3 |
| Feedback | 5 | 5 | 4 | 4.67 | 3 |
| Modeling | 4 | 3 | 3 | 3.33 | 3 |
| Coaching | 5 | 5 | 5 | 5 | 3 |
| Reflection | 4 | 4 | 4 | 4 | 3 |
| Engagement | 5 | 4 | 5 | 4.67 | 3 |

- **Composite:** original (v1) 87.8 → corrected (v3) 87.8
- **Aggregate contribution:** included in all averages that contain this episode

## Trace 2: Judge recovered by revalidation (later-paragraph evidence)

- **Record:** `ollama_student_provider_comparison_full_v3_rep_1_gemma2_9b_anthropic` / `a4_q1` · tutor anthropic (claude-haiku-4-5-20251001) · student gemma2:9b · rep 1
- **Question:** Parameter Passing Exercise — full text and transcript in `m1_fix/traces/trace_2_a4_q1_transcript.md`
- **Transcript:** 29 messages, 14 tutor turns, 1454 words · sha256[:16] of judge input `d7e335d663bbdfc1`
- **Checker:** 15 decisions recorded · termination `threshold_reached` · outcome `unresolved` · correct=False
- **Last checker reason:** v3: explicit case-local final states and ordered effective LHS writes are required.
- **Episode status:** `scored` · usable judges 3 ['cohere', 'groq', 'mistral']

| Judge | Original status | Candidates tried | Selected | Outcome |
|---|---|---|---|---|
| mistral | complete | 1 | stored_v3_attempt | valid_unchanged |
| groq | complete | 1 | stored_v3_attempt | valid_unchanged |
| cohere | partial | 1 | stored_v3_attempt | recovered_by_revalidation |

| Factor | cohere | groq | mistral | Mean | n |
|---|---|---|---|---|---|
| PCK | 4 | 4 | 4 | 4 | 3 |
| Feedback | 4 | 4 | 3 | 3.67 | 3 |
| Modeling | 3 | 3 | 2 | 2.67 | 3 |
| Coaching | 4 | 5 | 4 | 4.33 | 3 |
| Reflection | 4 | 4 | 4 | 4 | 3 |
| Engagement | 4 | 4 | 4 | 4 | 3 |

- **Composite:** original (v1) 75.0 → corrected (v3) 75.6
- **Aggregate contribution:** included in all averages that contain this episode

## Trace 3: Former artificial zero; all three recovery paths

- **Record:** `ollama_student_provider_comparison_full_v3_rep_1_llama3_2_1b_openai` / `a7_q3` · tutor openai (gpt-5-mini) · student llama3.2:1b · rep 1
- **Question:** Program Verification I Variant — full text and transcript in `m1_fix/traces/trace_3_a7_q3_transcript.md`
- **Transcript:** 29 messages, 14 tutor turns, 2327 words · sha256[:16] of judge input `a201e9641bb708d4`
- **Checker:** 15 decisions recorded · termination `threshold_reached` · outcome `unresolved` · correct=False
- **Last checker reason:** v3: complete final WPs, independent backward steps, initial restriction, and consistent supported relations are required.
- **Episode status:** `scored` · usable judges 3 ['cohere', 'groq', 'mistral']

| Judge | Original status | Candidates tried | Selected | Outcome |
|---|---|---|---|---|
| mistral | partial | 3 | rerun_attempt_2 | recovered_by_rerun |
| groq | partial | 1 | stored_v3_attempt | recovered_by_revalidation |
| cohere | partial | 1 | stored_v3_attempt | recovered_by_revalidation |

| Factor | cohere | groq | mistral | Mean | n |
|---|---|---|---|---|---|
| PCK | 2 | 2 | 2 | 2 | 3 |
| Feedback | 2 | 2 | 2 | 2 | 3 |
| Modeling | 1 | 1 | 1 | 1 | 3 |
| Coaching | 2 | 2 | 2 | 2 | 3 |
| Reflection | 2 | 1 | 1 | 1.33 | 3 |
| Engagement | 2 | 2 | 2 | 2 | 3 |

- **Composite:** original (v1) 0.0 → corrected (v3) 34.4
- **Aggregate contribution:** included in all averages that contain this episode

## Trace 4: No tutor response (distinct status, excluded)

- **Record:** `ollama_student_provider_comparison_full_v3_rep_1_mistral_small_24b_gemini` / `a6_q3` · tutor gemini (gemini-3.5-flash-lite) · student mistral-small:24b · rep 1
- **Question:** Advanced Type Checking — full text and transcript in `m1_fix/traces/trace_4_a6_q3_transcript.md`
- **Transcript:** 1 messages, 0 tutor turns, 255 words · sha256[:16] of judge input `bc893f8722fa7b32`
- **Checker:** 1 decisions recorded · termination `solved` · outcome `solved` · correct=True
- **Last checker reason:** v3: each numbered expression must contain consistent classification and type/output evidence.
- **Episode status:** `no_tutor_response` · usable judges 0 

- **Composite:** original (v1) N/A (excluded) → corrected (v3) N/A (excluded)
- **Aggregate contribution:** excluded from averages (never counted as 0)

## Trace 5: Accepted in v1, rejected by stricter quote check; rerun also failed

- **Record:** `ollama_student_provider_comparison_full_v3_rep_1_gemma3_27b_anthropic` / `a4_q1` · tutor anthropic (claude-haiku-4-5-20251001) · student gemma3:27b · rep 1
- **Question:** Parameter Passing Exercise — full text and transcript in `m1_fix/traces/trace_5_a4_q1_transcript.md`
- **Transcript:** 29 messages, 14 tutor turns, 4774 words · sha256[:16] of judge input `2af533ccb19533f8`
- **Checker:** 15 decisions recorded · termination `threshold_reached` · outcome `unresolved` · correct=False
- **Last checker reason:** v3: explicit case-local final states and ordered effective LHS writes are required.
- **Episode status:** `scored` · usable judges 2 ['cohere', 'mistral']

| Judge | Original status | Candidates tried | Selected | Outcome |
|---|---|---|---|---|
| mistral | complete | 1 | stored_v3_attempt | valid_unchanged |
| groq | complete | 4 | — | missing |
| cohere | complete | 1 | stored_v3_attempt | valid_unchanged |

| Factor | cohere | mistral | Mean | n |
|---|---|---|---|---|
| PCK | 5 | 4 | 4.5 | 2 |
| Feedback | 5 | 4 | 4.5 | 2 |
| Modeling | 4 | 3 | 3.5 | 2 |
| Coaching | 5 | 5 | 5 | 2 |
| Reflection | 5 | 4 | 4.5 | 2 |
| Engagement | 5 | 5 | 5 | 2 |

- **Composite:** original (v1) 81.1 → corrected (v3) 90.0
- **Aggregate contribution:** included in all averages that contain this episode
