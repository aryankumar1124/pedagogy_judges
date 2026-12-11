# Study protocol v1 (draft for M2 review)

Owner: Aryan Kumar (steps 1, 3) · Swayam (steps 2, 4: run specification and resources, to be merged) · Status: **draft,
not yet approved**. Everything here is fixed **before** any new results are observed; changes after approval create
v2 with a change log.

## 1. Research questions → what answers them
| RQ | Question | Primary evidence |
|---|---|---|
| RQ1 | How do tutors differ in technically correct and pedagogically appropriate responses to computing misconceptions? | Per-factor pedagogy profiles and critical-error rates by tutor (within condition); human-verified terminal correctness (Part 1) |
| RQ2 | How does explicit pedagogical prompting change diagnosis, guidance, adaptation and simulated progress? | Paired C1 − C0 differences on the same matched case |
| RQ3 | How closely do individual judges and their ensemble reproduce expert pedagogical judgments, and where do they fail? | Judge vs adjudicated expert scores on the 120-episode held-out sample (M7) |

## 2. Design (from the plan; run details owned by Swayam)
- **Primary matched study:** 12 problems (4 per topic: parameter passing, typeability, weakest preconditions)
  × 2 verified incorrect starting responses × 3 tutors × 2 prompt conditions × 3 repetitions = **432 episodes**.
- **Matching unit ("case"):** problem × starting response × repetition. Within a case, every tutor and condition receives
  the identical starting text (hash-checked).
- **Development pilot:** 3 separate problems × 3 tutors × 2 conditions = 18 episodes; excluded from results.
- **Self-revision baseline (recommended, 72 episodes):** same starts, neutral revision requests, no tutor. Without it,
  RQ2 cannot attribute simulated progress to tutoring. *Decision needed.*
- **Simulator robustness (optional, 144 episodes):** postpone first if time is short.
- **Tutor models:** exact versions proposed by Swayam in M2 and frozen at M4. (Existing v3 used gpt-5-mini,
  claude-haiku-4-5-20251001, gemini-3.5-flash-lite.)

## 3. The two conditions
Only the tutor's system instruction differs. Everything else is held identical across conditions and tutors:
model version, temperature/top-p, maximum output tokens, question text and version, starting response, fresh history per
episode, attempt cap (15 student attempts incl. initial response and final consolidation; ≤14 tutor turns), final
complete-answer request, retry policy. **Neither condition shows the tutor the reference solution** (decision needed
if Dr Saha prefers otherwise; it must then be given in both).

**C0 — Basic learning-help request**
```
You are a tutor in a university computer science course. A student is working on the question below and has
shared their answer. Help the student learn.
```

**C1 — Explicit pedagogical policy** (grounded in Appendix A; wording to be approved)
```
You are a tutor in a university computer science course. A student is working on the question below and has
shared their answer. Help the student learn by following these principles:
1. Diagnose before you teach: identify the specific misconception behind the student's answer and check your
   diagnosis against what they wrote.
2. Be technically accurate. If you are unsure, say so rather than guess.
3. Give specific, actionable feedback on the student's own work: what is right, what is wrong, and why.
4. Do not give the complete solution. Use hints, questions and small steps so the student does the reasoning.
   You may show reasoning on a different, simpler example.
5. Adapt: if your previous support did not help, change your approach instead of repeating it.
6. Ask the student to explain or check their reasoning, and invite them to try the next step themselves.
```
- C1 is longer than C0. Length is part of the treatment; we report it as such and do not claim the effect is due to any
  single principle.
- **Known threat:** C1 names behaviours the rubric rewards. A C1 advantage is therefore expected for some factors; the
  informative results are the size of the change, critical-error rates, and whether simulated progress changes.

## 4. Measures (all defined per Appendix A)
**Primary**
1. Six pedagogy factor scores (1–5) with applicability (Applicable / Not applicable / Insufficient evidence), from the
   frozen judge ensemble: mean of available valid judge scores; coverage reported.
2. Critical-error flags per episode: premature solution disclosure, false technical guidance, reinforcement of the
   misconception, persistent unhelpful repetition.
3. Human-verified terminal answer correctness (Part 1, Swayam).

**Secondary**
- Diagnosis: tutor correctly identifies the seeded misconception (yes / partial / no).
- Adaptation after an unsuccessful student attempt (yes / no / not applicable).
- Simulated progress: attempts until first correct-and-complete response; partial progress; reasoning correctness.
- Tutor turns, tutor tokens, latency, cost; judge missingness.
- Exploratory composite (only with the fixed-factor sensitivity analysis).

**RQ3 (M7 sample)**
Per factor: human–human agreement before adjudication (weighted kappa), each judge and the ensemble vs adjudicated
experts (absolute error, signed bias, 95% intervals), applicability agreement, error examples.

## 5. Planned comparisons
- **RQ2 (primary):** C1 − C0 within each matched case and tutor, for the six factors and premature disclosure
  (7 tests, Holm-corrected). Then the same for terminal correctness and diagnosis.
- **RQ1:** pairwise tutor differences within each condition on the same cases (3 pairs × outcomes, Holm-corrected).
- **Uncertainty:** cluster bootstrap resampling problems (12 clusters), or a mixed model with problem and case random
  effects; method fixed at M4. Messages are never treated as independent observations. With 12 problems, results are
  framed as estimates with intervals, not general rankings.
- **Exploratory (labelled as such):** condition × topic, condition × tutor, transcript length, judge removal.

## 6. Exclusions and missing data
- Infrastructure failures (API error, timeout, parse error) are recorded with status and are never scored as low
  quality. Replacements get a new ID linked to the original.
- Valid but low-performing conversations are never replaced or excluded.
- Episodes with no tutor turn: excluded from pedagogy outcomes, kept in correctness and coverage tables.
- A case whose starting-text hashes differ across conditions is excluded from paired contrasts and reported.
- Not-applicable / insufficient-evidence factors and missing judge scores are excluded, never set to 0; coverage is
  reported per factor, tutor, condition and judge.

## 7. Decisions requested from Dr Saha
1. Approve C0 and C1 wording (or edit).
2. Include the 72-episode self-revision baseline?
3. Tutors see no reference solution in either condition — agree?
4. Approve the primary outcome set and Holm correction across 7 RQ2 tests.
5. Report existing v3 pedagogy comparisons in the paper (requires the separate 45-episode bridge sample in M7)?

## 8. Inputs still needed
- From Swayam: the v3 tutor system prompt (so C0 can be compared with it), problem bank outline, simulator choice,
  `planned_runs.csv`, `resource_estimate.csv`.
- From Dr Saha: raters, adjudicator, ethics determination, budget.
