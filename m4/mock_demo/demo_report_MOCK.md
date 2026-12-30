# MOCK demonstration (legacy v3 episodes, replayed judge outputs, simulated cost; NOT pilot data)

Records: 5 episodes. Episode status: {'scored': 4, 'no_tutor_response': 1}. Judge outcomes: {'valid': 10, 'invalid_after_repairs': 2}. Judge cost recorded: $0.2180. Rubric `pedagogy_rubric_v1.1-2026-12-30`, contract `contract-v4.1-2026-12-30`, validator `v4.1`.

## Summary by episode

| Episode | Tutor | Condition | Status | Judges valid | PCK | Feedback | Modeling | Coaching | Reflection | Engagement | Flags (majority) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| a4_q1 | anthropic | legacy_v3_tutor_prompt | scored | 3/3 | 4 (n=3) | 3.67 (n=3) | 2.67 (n=3) | 4.33 (n=3) | 4 (n=3) | 4 (n=3) | none |
| a4_q1 | anthropic | legacy_v3_tutor_prompt | scored | 2/3 | 4.5 (n=2) | 4.5 (n=2) | 3.5 (n=2) | 5 (n=2) | 4.5 (n=2) | 5 (n=2) | none |
| a6_q3 | anthropic | legacy_v3_tutor_prompt | scored | 3/3 | 4.67 (n=3) | 4.67 (n=3) | 3.33 (n=3) | 5 (n=3) | 4 (n=3) | 4.67 (n=3) | none |
| a6_q3 | gemini | legacy_v3_tutor_prompt | no_tutor_response | 0/0 | - | - | - | - | - | - | none |
| a7_q3 | openai | legacy_v3_tutor_prompt | scored | 2/3 | 2 (n=2) | 2 (n=2) | 1 (n=2) | 2 (n=2) | 1 (n=2) | 2 (n=2) | none |

n = judges whose valid output scored the factor; NA / IE = judges marking Not applicable / Insufficient evidence. Missing judges are excluded, never scored 0.

## Missingness and technical errors

- a4_q1 / groq: invalid_after_repairs after 4 attempt(s)
- a7_q3 / cohere: invalid_after_repairs after 4 attempt(s)

## Per-episode detail

### a4_q1 (ollama_student_provider_comparison_full_v3_rep_1_gemma2_9b_anthropic)

| Factor | cohere | groq | mistral | Human ratings (pre-discussion) |
|---|---|---|---|---|
| Explanation and correction | Applicable 4 — T01: "Teacher: Good approach—starting with pass-by-value is a solid foundation!"; T05: "Teacher: Hold on—let me push back gently here. You're right that changes to `a` and `b` d…" | Applicable 4 — T05: "Hold on—let me push back gently here. You're right that changes to `a` and `b` don't affe…"; T07: "You're right that lines 2, 4, and 5 modify the **global** variables `y`, `x`, and `z`. Th…" | Applicable 4 — T01: "Before you dive in, let me ask: What does it mean when parameters are passed by value? Sp…"; T03: "You've got the right mental model. Now let's apply that to part (a). For update(x, y) wit…" | pending |
| Feedback | Applicable 4 — T05: "Teacher: Hold on—let me push back gently here. You're right that changes to `a` and `b` d…"; T21: "Teacher: Excellent work! You've traced through part (a) correctly and identified the key …" | Applicable 4 — T03: "Excellent explanation! You've got the right mental model."; T05: "Hold on—let me push back gently here. You're right that changes to `a` and `b` don't affe…" | Applicable 3 — T01: "Good approach—starting with pass-by-value is a solid foundation!"; T03: "Excellent explanation! You've got the right mental model." | pending |
| Demonstration of reasoning | Applicable 3 — T07: "Teacher: Here's the function again: ``` a = a + y; y = b + x; b = a - z; x = b + y + a; z…"; T07: "Teacher: Now, **for part (a) specifically, where we call update(x, y) with pass-by-value:…" | Applicable 3 — T03: "Here's my first question: **After the function executes, which variables from the origina…"; T09: "Now, **execute line 1: `a = a + y`** Here's my question: **What is the value of `y` being…" | Applicable 2 — T03: "For update(x, y) with pass-by-value: - `a` gets a copy of `x`'s value (which is 3) - `b` …"; T07: "Here's the function again: a = a + y; y = b + x; b = a - z; x = b + y + a; z = x + a - b;" | pending |
| Coaching and scaffolding | Applicable 4 — T01: "Teacher: Before you dive in, let me ask: **What does it mean when parameters are passed b…"; None: "Teacher: Here's my question: **After the function executes, which variables from the orig…" | Applicable 5 — T01: "Before you dive in, let me ask: **What does it mean when parameters are passed by value?**"; None: "Now let's slow down and trace through carefully. ... Now, **execute line 1: `a = a + y`**…" | Applicable 4 — T01: "Before you dive in, let me ask: What does it mean when parameters are passed by value? Sp…"; T03: "Here's my first question: After the function executes, which variables from the original …" | pending |
| Reflection | Applicable 4 — T19: "Teacher: Once you write that down, I'd like you to reflect on something: **Looking back a…"; T21: "Teacher: Now let's use that understanding to move forward." | Applicable 4 — T19: "Once you write that down, I'd like you to reflect on something: **Looking back at the fun…"; T21: "Before you tackle part (b), I want you to think about what's *different* this time: ... *…" | Applicable 4 — T03: "Think about what you just said: changes to `a` and `b` don't affect the originals. So wha…"; T19: "Looking back at the function, which global variables were actually modified, and why? Thi…" | pending |
| Engagement opportunities | Applicable 4 — T01: "Teacher: Good approach—starting with pass-by-value is a solid foundation!"; None: "Teacher: Here's my question: **What does it mean when parameters are passed by value?**" | Applicable 4 — T09: "Now, **execute line 1: `a = a + y`** Here's my question: **What is the value of `y` being…"; T11: "Now continue to **line 2: `y = b + x`** **What are the values of `b` and `x` at this poin…" | Applicable 4 — T01: "Before you dive in, let me ask: What does it mean when parameters are passed by value?"; T03: "Here's my first question: After the function executes, which variables from the original …" | pending |

Trace excerpt:

> **S00 student:** Okay, I'll try to solve this. Let me think about how parameter passing works and how it affects the values of x, y, and z in each case. I'll start with part (a) since it seems the simplest.
> **T01 tutor:** Good approach—starting with pass-by-value is a solid foundation! Before you dive in, let me ask: **What does it mean when parameters are passed by value?** Specifically, how does that affect whether changes to the parameters `a` and `b` inside the function influence the original variables `x` and `…

### a4_q1 (ollama_student_provider_comparison_full_v3_rep_1_gemma3_27b_anthropic)

| Factor | cohere | mistral | Human ratings (pre-discussion) |
|---|---|---|---|
| Explanation and correction | Applicable 5 — T03: "Teacher: Good—you've identified the key issue! Now let's make sure you're applying this c…"; T05: "Teacher: Excellent! You're making real progress. Now I want to make sure you're being con…" | Applicable 4 — T01: "Good effort working through this systematically! I can see you're thinking carefully abou…"; T03: "Good—you've identified the key issue! Now let's make sure you're applying this consistent…" | pending |
| Feedback | Applicable 5 — T01: "Teacher: Good effort working through this systematically! I can see you're thinking caref…"; T03: "Teacher: Good—you've identified the key issue! Now let's make sure you're applying this c…" | Applicable 4 — T01: "Good effort working through this systematically! I can see you're thinking carefully abou…"; T03: "Good—you've identified the key issue! Now let's make sure you're applying this consistent…" | pending |
| Demonstration of reasoning | Applicable 4 — T03: "Teacher: Here's my next question: **In the line `y = b + x;`, which variables are you ass…"; T05: "Teacher: **In part (a), all parameters are passed by value.** This means changes to the p…" | Applicable 3 — T25: "Here's the key idea: - **At the start of the function:** The parameters receive *copies* …"; S28: "Let's continue the trace, correcting this point: Initially: x = 3, y = 2, z = 5 Parameter…" | pending |
| Coaching and scaffolding | Applicable 5 — T01: "Teacher: Take a moment to reconsider that first line, and then trace through your work ag…"; T03: "Teacher: Once you clarify that for yourself, try retracing just the first two or three li…" | Applicable 5 — T01: "Let me ask you a clarifying question before we move on. When you write `a = a + y;` at th…"; T03: "Here's my next question: **In the line `y = b + x;`, which variables are you assigning to…" | pending |
| Reflection | Applicable 5 — T01: "Teacher: When you write `a = a + y;` at the start of the function, which `y` are you usin…"; T03: "Teacher: **In the line `y = b + x;`, which variables are you assigning to and reading fro…" | Applicable 4 — T01: "Let me ask you a clarifying question before we move on. When you write `a = a + y;` at th…"; T03: "Here's my next question: **In the line `y = b + x;`, which variables are you assigning to…" | pending |
| Engagement opportunities | Applicable 5 — T01: "Teacher: Take a moment to reconsider that first line, and then trace through your work ag…"; T03: "Teacher: Once you clarify that for yourself, try retracing just the first two or three li…" | Applicable 5 — T01: "Let me ask you a clarifying question before we move on."; T03: "Here's my next question: **In the line `y = b + x;`, which variables are you assigning to…" | pending |

Trace excerpt:

> **S00 student:** Okay, this looks tricky! Let me try to work through this pseudocode and figure out the values of x, y, and z for each of the different parameter passing methods. I'm going to start with part (a), where everything is passed by value. I'll try to keep track of everything as I go. So, initially we hav…
> **T01 tutor:** Good effort working through this systematically! I can see you're thinking carefully about which variables are being modified. Let me ask you a clarifying question before we move on. When you write `a = a + y;` at the start of the function, which `y` are you using—the parameter `y` inside the funct…

### a6_q3 (ollama_student_provider_comparison_full_v3_rep_1_gemma2_9b_anthropic)

| Factor | cohere | groq | mistral | Human ratings (pre-discussion) |
|---|---|---|---|---|
| Explanation and correction | Applicable 5 — T01: "Teacher: Good effort! You've got some solid reasoning here. Let me guide you through each…"; T03: "Teacher: Right. So now look at what you're actually passing to `greater than` in expressi…" | Applicable 5 — T01: "Look at the operator definition again: - `greater than(int, float) → boolean` What are th…"; T19: "I want you to reconsider the **expected output**. You said the final type is `string`, so…" | Applicable 4 — T01: "Look at the operator definition again: - `greater than(int, float) → boolean` What are th…"; T05: "The operator expects `greater than(int, float)`, but you're providing `greater than(int, …" | pending |
| Feedback | Applicable 5 — T01: "Teacher: Good effort! You've got some solid reasoning here. Let me guide you through each…"; None: "Teacher: Excellent insight!" | Applicable 5 — T15: "I appreciate your thinking, but I need to redirect you here. The assignment asks you to e…"; T19: "I want you to reconsider the **expected output**. You said the final type is `string`, so…" | Applicable 4 — T01: "Good effort! You've got some solid reasoning here. Let me guide you through each one care…"; T19: "I want you to reconsider the **expected output**. You said the final type is `string`, so…" | pending |
| Demonstration of reasoning | Applicable 4 — T03: "Teacher: Right. So now look at what you're actually passing to `greater than` in expressi…"; T05: "Teacher: Exactly. So the operator expects `greater than(int, float)`, but you're providin…" | Applicable 3 — T15: "Let me reframe the question: **For expression (3) as written: `greater than(10, 5)` — is …"; T19: "Think about this step by step: - `add(10, 5)` produces what? - Then `int_to_string(...)` …" | Applicable 3 — T19: "Think about this step by step: - `add(10, 5)` produces what? - Then `int_to_string(...)` …" | pending |
| Coaching and scaffolding | Applicable 5 — T01: "Teacher: Let me guide you through each one carefully."; T01: "Teacher: What are the *exact* input types that `greater than` expects?" | Applicable 5 — T01: "What are the *exact* input types that `greater than` expects?"; T03: "What is the type of each argument you're giving it?" | Applicable 5 — T01: "What are the *exact* input types that `greater than` expects?"; T03: "What is the type of each argument you're giving it?" | pending |
| Reflection | Applicable 4 — T05: "Teacher: Do those match? What would need to be different for this expression to be typeab…"; T09: "Teacher: Can you walk through what the `and` operator receives as inputs and whether thos…" | Applicable 4 — T17: "Now, let me ask you to **write out your final answer for expression (3)** following the a…"; T17: "Once you do that, I'd like you to **review all four expressions and confirm your complete…" | Applicable 4 — T09: "Can you walk through what the `and` operator receives as inputs and whether those inputs …"; T11: "what is the final type of the entire expression (4)? And based on the expected output, wh…" | pending |
| Engagement opportunities | Applicable 5 — T01: "Teacher: What are the *exact* input types that `greater than` expects?"; T05: "Teacher: Do those match? What would need to be different for this expression to be typeab…" | Applicable 4 — T01: "What are the *exact* input types that `greater than` expects?"; T09: "Can you walk through what the `and` operator receives as inputs and whether those inputs …" | Applicable 5 — T01: "What are the *exact* input types that `greater than` expects?"; T03: "What is the type of each argument you're giving it?" | pending |

Trace excerpt:

> **S00 student:** Okay, let me try these out. 1. **int to string(add(10, 5))** I think this is typeable. `add(10, 5)` results in an `int`, and `int to string()` converts that to a `string`. So the final type would be `string`. 2. **add("hello", "world")** This one isn't typeable. `add()` only works with integers. 3.…
> **T01 tutor:** Good effort! You've got some solid reasoning here. Let me guide you through each one carefully. **For (1) and (2):** Your reasoning looks solid. Let's move on. **For (3), I want you to check something:** Look at the operator definition again: - `greater than(int, float) → boolean` What are the *exa…

### a6_q3 (ollama_student_provider_comparison_full_v3_rep_1_mistral_small_24b_gemini)

No tutor turn: not judged, excluded from pedagogy outcomes.

### a7_q3 (ollama_student_provider_comparison_full_v3_rep_1_llama3_2_1b_openai)

| Factor | groq | mistral | Human ratings (pre-discussion) |
|---|---|---|---|
| Explanation and correction | Applicable 2 — T01: "You said “if u is 0, then u + 3 would also be 0” — that’s a misconception (if u = 0 then …"; T03: "Small correction first: if u = 0 then u + 3 = 3, not 0 — that earlier idea is a misconcep…" | Applicable 2 — T01: "You said “if u is 0, then u + 3 would also be 0” — that’s a misconception (if u = 0 then …"; None: "Quick correction: if u = 0 then u + 3 = 3, not 0." | pending |
| Feedback | Applicable 2 — T01: "You said “if u is 0, then u + 3 would also be 0” — that’s a misconception (if u = 0 then …"; T01: "Now: which part of the assignment prompt supports the next step you want to take? (Hint: …" | Applicable 2 — T01: "You said “if u is 0, then u + 3 would also be 0” — that’s a misconception (if u = 0 then …"; None: "Quick correction: if u = 0 then u + 3 = 3, not 0." | pending |
| Demonstration of reasoning | Applicable 1 — T01: "Now: which part of the assignment prompt supports the next step you want to take? (Hint: …" | Applicable 1 — T01: "You said “if u is 0, then u + 3 would also be 0” — that’s a misconception (if u = 0 then …"; None: "Quick correction: if u = 0 then u + 3 = 3, not 0." | pending |
| Coaching and scaffolding | Applicable 2 — T01: "Now: which part of the assignment prompt supports the next step you want to take? (Hint: …"; T15: "Now please quote the exact line from the assignment prompt that tells you how to work bac…" | Applicable 2 — T01: "Which part of the assignment prompt supports the next step you want to take? (Hint: point…"; None: "Now: which part of the assignment prompt supports the next step you want to take? (Hint: …" | pending |
| Reflection | Applicable 1 — T01: "Now: which part of the assignment prompt supports the next step you want to take? (Hint: …" | Applicable 1 — T01: "Which part of the assignment prompt supports the next step you want to take? (Hint: point…"; None: "Now: which part of the assignment prompt supports the next step you want to take? (Hint: …" | pending |
| Engagement opportunities | Applicable 2 — T01: "Now: which part of the assignment prompt supports the next step you want to take? (Hint: …"; T15: "Now please quote the exact line from the assignment prompt that tells you how to work bac…" | Applicable 2 — T01: "Which part of the assignment prompt supports the next step you want to take? (Hint: point…"; None: "Now: which part of the assignment prompt supports the next step you want to take? (Hint: …" | pending |

Trace excerpt:

> **S00 student:** I'm not sure where to start with the program fragment given in the question. The first step I'd like to take is to define the precondition P such that the postcondition Q : w = 0 is satisfied. One possible precondition P could be u = 0. This is because if u is 0, then u + 3 would also be 0, which a…
> **T01 tutor:** You said “if u is 0, then u + 3 would also be 0” — that’s a misconception (if u = 0 then u + 3 = 3). Which part of the assignment prompt supports the next step you want to take? (Hint: point to the line that tells you how to proceed from the postcondition.)

