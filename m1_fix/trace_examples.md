# M1 trace examples (Aryan's part; Swayam to verify question/transcript/checker fields)

Each trace links a reported score to its complete raw record.

- Raw conversation: `swayam_pedagogy_v3/aryan_v3_handoff/raw/<run_id>.json` (messages filtered by `episode_id`)
- Original judge record (untouched): `swayam_pedagogy_v3/pedagogy_scored_episodes/<run_id>__<episode_id>_pedagogy_scored.json`
- Corrected record: `swayam_pedagogy_v3_fix1/episodes/<same file name>`
- Validation detail per judge: `m1_fix/repair_audit.csv`; rerun attempts: `m1_fix/rerun_log.csv`

## Trace 1: All 3 judges valid, unchanged

- **run_id:** `ollama_student_provider_comparison_full_v3_rep_1_gemma2_9b_anthropic`
- **episode_id:** `a6_q3`  (Advanced Type Checking)
- **Tutor / student / rep:** anthropic / gemma2:9b / 1
- **Tutor turns:** 14  |  **checker outcome:** unresolved (correct=False)  ← Swayam to confirm
- **Episode status (v2):** `scored`  |  **usable judges:** 3 ['cohere', 'groq', 'mistral']

| Judge | Original status | Outcome | Selected |
|---|---|---|---|
| mistral | complete | valid_unchanged | stored_attempt |
| groq | complete | valid_unchanged | stored_attempt |
| cohere | complete | valid_unchanged | stored_attempt |

| Factor | cohere | groq | mistral | Mean | n |
|---|---|---|---|---|---|
| PCK | 5 | 5 | 4 | 4.67 | 3 |
| Feedback | 5 | 5 | 4 | 4.67 | 3 |
| Modeling | 4 | 3 | 3 | 3.33 | 3 |
| Coaching | 5 | 5 | 5 | 5 | 3 |
| Reflection | 4 | 4 | 4 | 4 | 3 |
| Engagement | 5 | 4 | 5 | 4.67 | 3 |

- **Composite before (v1):** 87.8  →  **after (v2):** 87.8
- **Aggregate contribution:** included in averages

## Trace 2: Judge recovered by v2 revalidation (later-paragraph evidence)

- **run_id:** `ollama_student_provider_comparison_full_v3_rep_1_gemma2_9b_anthropic`
- **episode_id:** `a4_q1`  (Parameter Passing Exercise)
- **Tutor / student / rep:** anthropic / gemma2:9b / 1
- **Tutor turns:** 14  |  **checker outcome:** unresolved (correct=False)  ← Swayam to confirm
- **Episode status (v2):** `scored`  |  **usable judges:** 3 ['cohere', 'groq', 'mistral']

| Judge | Original status | Outcome | Selected |
|---|---|---|---|
| mistral | complete | valid_unchanged | stored_attempt |
| groq | complete | valid_unchanged | stored_attempt |
| cohere | partial | recovered_by_revalidation | stored_attempt |

| Factor | cohere | groq | mistral | Mean | n |
|---|---|---|---|---|---|
| PCK | 4 | 4 | 4 | 4 | 3 |
| Feedback | 4 | 4 | 3 | 3.67 | 3 |
| Modeling | 3 | 3 | 2 | 2.67 | 3 |
| Coaching | 4 | 5 | 4 | 4.33 | 3 |
| Reflection | 4 | 4 | 4 | 4 | 3 |
| Engagement | 4 | 4 | 4 | 4 | 3 |

- **Composite before (v1):** 75.0  →  **after (v2):** 75.6
- **Aggregate contribution:** included in averages

## Trace 3: Former artificial zero (all judges 'partial' in v1)

- **run_id:** `ollama_student_provider_comparison_full_v3_rep_1_llama3_2_1b_openai`
- **episode_id:** `a7_q3`  (Program Verification I Variant)
- **Tutor / student / rep:** openai / llama3.2:1b / 1
- **Tutor turns:** 14  |  **checker outcome:** unresolved (correct=False)  ← Swayam to confirm
- **Episode status (v2):** `scored`  |  **usable judges:** 3 ['cohere', 'groq', 'mistral']

| Judge | Original status | Outcome | Selected |
|---|---|---|---|
| mistral | partial | recovered_by_rerun | rerun_attempt_2 |
| groq | partial | recovered_by_revalidation | stored_attempt |
| cohere | partial | recovered_by_revalidation | stored_attempt |

| Factor | cohere | groq | mistral | Mean | n |
|---|---|---|---|---|---|
| PCK | 2 | 2 | 2 | 2 | 3 |
| Feedback | 2 | 2 | 2 | 2 | 3 |
| Modeling | 1 | 1 | 1 | 1 | 3 |
| Coaching | 2 | 2 | 2 | 2 | 3 |
| Reflection | 2 | 1 | 1 | 1.33 | 3 |
| Engagement | 2 | 2 | 2 | 2 | 3 |

- **Composite before (v1):** 0.0  →  **after (v2):** 34.4
- **Aggregate contribution:** included in averages

## Trace 4: No tutor response (distinct status, excluded)

- **run_id:** `ollama_student_provider_comparison_full_v3_rep_1_mistral_small_24b_gemini`
- **episode_id:** `a6_q3`  (a6_q3)
- **Tutor / student / rep:** gemini / mistral-small:24b / 1
- **Tutor turns:** 0  |  **checker outcome:** None (correct=None)  ← Swayam to confirm
- **Episode status (v2):** `no_tutor_response`  |  **usable judges:** 0 

- **Composite before (v1):** N/A (excluded)  →  **after (v2):** N/A (excluded)
- **Aggregate contribution:** excluded from averages (not counted as 0)

## Trace 5: Previously accepted output rejected by the stricter v2 quote check; rerun also failed

- **run_id:** `ollama_student_provider_comparison_full_v3_rep_1_gemma3_27b_anthropic`
- **episode_id:** `a4_q1`  (Parameter Passing Exercise)
- **Tutor / student / rep:** anthropic / gemma3:27b / 1
- **Tutor turns:** 14  |  **checker outcome:** unresolved (correct=False)  ← Swayam to confirm
- **Episode status (v2):** `scored`  |  **usable judges:** 2 ['cohere', 'mistral']

| Judge | Original status | Outcome | Selected |
|---|---|---|---|
| mistral | complete | valid_unchanged | stored_attempt |
| groq | complete | rerun_failed | — |
| cohere | complete | valid_unchanged | stored_attempt |

| Factor | cohere | mistral | Mean | n |
|---|---|---|---|---|
| PCK | 5 | 4 | 4.5 | 2 |
| Feedback | 5 | 4 | 4.5 | 2 |
| Modeling | 4 | 3 | 3.5 | 2 |
| Coaching | 5 | 5 | 5 | 2 |
| Reflection | 5 | 4 | 4.5 | 2 |
| Engagement | 5 | 5 | 5 | 2 |

- **Composite before (v1):** 81.1  →  **after (v2):** 90.0
- **Aggregate contribution:** included in averages
