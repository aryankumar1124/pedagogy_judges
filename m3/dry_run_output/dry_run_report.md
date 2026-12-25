# M3 dry run report

Contract `contract-v4-draft-2026-12-24`, validator `v4-draft`, aggregation `v4-draft`. No API calls. Mock judge outputs are saved v3 outputs converted to v4; their applicability, flags and secondary measures are placeholders that only exercise the pipeline.

**Result: ALL CHECKS PASSED** (36/36)

| Result | Check | Detail |
|---|---|---|
| PASS | rep_1_gemma2_9b_anthropic__a6_q3: export passes the contract |  |
| PASS | rep_1_gemma2_9b_anthropic__a6_q3: judge input holds only question, reference, misconception, turns |  |
| PASS | rep_1_gemma2_9b_anthropic__a6_q3: no condition, checker or model information in the judge prompt |  |
| PASS | rep_1_gemma2_9b_anthropic__a6_q3: accepted M1 outputs pass v4, except where they used the removed v3 'Insufficient Evidence' bypass |  |
| PASS | rep_1_gemma2_9b_anthropic__a6_q3: v4 factor means equal the accepted M1 means |  |
| PASS | rep_1_gemma2_9b_anthropic__a4_q1: export passes the contract |  |
| PASS | rep_1_gemma2_9b_anthropic__a4_q1: judge input holds only question, reference, misconception, turns |  |
| PASS | rep_1_gemma2_9b_anthropic__a4_q1: no condition, checker or model information in the judge prompt |  |
| PASS | rep_1_gemma2_9b_anthropic__a4_q1: accepted M1 outputs pass v4, except where they used the removed v3 'Insufficient Evidence' bypass |  |
| PASS | rep_1_gemma2_9b_anthropic__a4_q1: v4 factor means equal the accepted M1 means |  |
| PASS | rep_1_llama3_2_1b_openai__a7_q3: export passes the contract |  |
| PASS | rep_1_llama3_2_1b_openai__a7_q3: judge input holds only question, reference, misconception, turns |  |
| PASS | rep_1_llama3_2_1b_openai__a7_q3: no condition, checker or model information in the judge prompt |  |
| PASS | rep_1_llama3_2_1b_openai__a7_q3: accepted M1 outputs pass v4, except where they used the removed v3 'Insufficient Evidence' bypass |  |
| PASS | rep_1_llama3_2_1b_openai__a7_q3: cohere would need a v4 repair (v3 bypass on Modeling); expected stricter behaviour, recorded |  |
| PASS | rep_1_mistral_small_24b_gemini__a6_q3: export passes the contract |  |
| PASS | rep_1_mistral_small_24b_gemini__a6_q3: judge input holds only question, reference, misconception, turns |  |
| PASS | rep_1_mistral_small_24b_gemini__a6_q3: no condition, checker or model information in the judge prompt |  |
| PASS | rep_1_mistral_small_24b_gemini__a6_q3: no tutor turn -> no judge call, excluded (never 0) |  |
| PASS | rep_1_gemma3_27b_anthropic__a4_q1: export passes the contract |  |
| PASS | rep_1_gemma3_27b_anthropic__a4_q1: judge input holds only question, reference, misconception, turns |  |
| PASS | rep_1_gemma3_27b_anthropic__a4_q1: no condition, checker or model information in the judge prompt |  |
| PASS | rep_1_gemma3_27b_anthropic__a4_q1: accepted M1 outputs pass v4, except where they used the removed v3 'Insufficient Evidence' bypass |  |
| PASS | rep_1_gemma3_27b_anthropic__a4_q1: v4 factor means equal the accepted M1 means |  |
| PASS | base mock output is valid |  |
| PASS | validator rejects: Not applicable factor with a score of 0 | ['Modeling: Not applicable must have score null (never 0)'] |
| PASS | validator rejects: tutor-evidence factor citing only a student turn | ['PCK: needs at least one quote that matches the cited tutor turn'] |
| PASS | validator rejects: quote attributed to the wrong turn | ['Feedback: needs at least one quote that matches the cited tutor turn'] |
| PASS | validator rejects: fabricated words appended to a real quote | ['Coaching: needs at least one quote that matches the cited tutor turn'] |
| PASS | validator rejects: score outside 1-5 | ['Reflection: Applicable factor needs an integer score 1-5'] |
| PASS | validator rejects: applicability not in the allowed list | ["Engagement: applicability must be one of ['Applicable', 'Not applicable', 'Insufficient evidence']"] |
| PASS | validator rejects: flag present without turn IDs | ['flag premature_disclosure: present flags need tutor turn IDs'] |
| PASS | validator rejects: flag citing a student turn | ['flag persistent_repetition: present flags need tutor turn IDs'] |
| PASS | validator rejects: adaptation not applicable but opportunities > 0 | ["adaptation: 'not applicable' if and only if opportunities is 0"] |
| PASS | validator rejects: missing diagnosis | ["diagnosis: value must be one of ['yes', 'partial', 'no']"] |
| PASS | validator rejects: missing factor | ['Engagement: missing'] |
