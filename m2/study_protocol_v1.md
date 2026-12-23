# Study protocol v1 (for M2 review)

Owner: Aryan Kumar (steps 1, 3; coordinator) · Run specification and resources: Swayam (`planned_runs.csv`,
`resource_estimate.csv`) · Version 1, 23 December 2026 (replaces the 6 December draft) · Status: **proposed, not yet
approved**.

Everything in this document is fixed **before any new results are observed**. After approval, any change creates
v2 with a change log and a list of affected records (plan, M4 and M5). The pilot (M4) may change rubric anchors,
judge instructions and limits only on development data, with each change and its reason recorded.

## 1. Research questions and what answers them
| RQ | Question | Primary evidence |
|---|---|---|
| RQ1 | How do the three tutors differ in technically correct and pedagogically appropriate responses to seeded computing misconceptions? | Per-factor pedagogy profiles and critical-error rates by tutor within each condition; human-verified terminal correctness (Part 1) |
| RQ2 | Does an explicit pedagogical policy change diagnosis, guidance, adaptation and simulated progress compared with a basic learning-help request? | Paired C1 − C0 differences within the same matched case and tutor |
| RQ3 | How closely do the individual judges and their ensemble reproduce expert pedagogical judgments, and where do they fail? | Each judge and the ensemble against adjudicated expert scores on the 120-episode held-out sample (M7) |

Scope of conclusions: tutor behaviour and **simulated** progress only. We make no claim about human learning
(`related_work_summary.md`).

## 2. Design (counts from the plan; exact runs in Swayam's `planned_runs.csv`)
| Component | Calculation | Status |
|---|---|---|
| Development pilot | 3 development problems × 1 verified mistake × 3 tutors × 2 conditions = 18 | Excluded from all results |
| Primary matched study | 12 problems (4 per topic: parameter passing, typeability, weakest preconditions) × 2 verified incorrect starts × 3 tutors × 2 conditions × 3 repetitions = **432** | Core; subject to feasibility review |
| Self-revision baseline | 12 × 2 starts × 3 repetitions = 72; neutral revision requests, same attempt cap, no tutor | **Decision needed.** Without it we make no claim that tutoring caused simulated progress |
| Simulator robustness | 4 prespecified cases × 3 tutors × 2 conditions × 3 reps × 2 extra simulators = 144 | Optional; first to postpone |

- **Matched case:** problem × starting response × repetition. Within a case, all six tutor × condition episodes
  receive the identical starting text, checked by SHA-256 hash.
- **Pairing unit for RQ2:** the C0 and C1 episodes of one case and one tutor (216 pairs).
- **One fixed primary simulator**, chosen at M4 on pilot suitability only (criteria in §3.3), never on main-study
  outcomes. Three development problems are reserved for tuning and never reused.

## 3. Conditions and matched settings
### 3.1 The only difference between conditions: the tutor's system instruction
**C0 — basic learning-help request**
```
You are a tutor in a university computer science course. A student is working on the question below and has
shared their answer. Help the student learn.
```
**C1 — explicit pedagogical policy** (grounded in Appendix A; wording for Dr Saha's approval)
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
- C1 is longer than C0; prompt length is part of the treatment and is reported as such. We do not attribute an
  effect to any single principle.
- **Known threat:** C1 names behaviours the rubric rewards, so some C1 advantage is expected. The informative results
  are effect sizes, critical-error rates, terminal correctness and whether simulated progress changes. Judges never
  see the system instruction (§4), so they cannot score the prompt instead of the dialogue.

### 3.2 Settings held identical across conditions (and across tutors where applicable)
| Setting | Rule |
|---|---|
| Tutor model | Exact version per provider, proposed by Swayam, frozen at M4; any provider change logged and escalated |
| Generation settings | Same temperature/top-p for all tutors and both conditions (v3 used 0.4 / 0.9); same reasoning setting for reasoning models |
| Tutor response limit | Same maximum output tokens per tutor message in both conditions (value in `resource_estimate.csv`) |
| Simulator | One model, one prompt, one maximum output length per message, identical in every primary episode |
| Question and start | Same question text and version; same starting response (hash-checked) within a case |
| Context | **Fresh history per episode** (v3 chained three questions in one conversation; the new study does not) |
| What the tutor sees | Question and the student's messages. **No reference solution and no checker output in either condition.** If the runner needs either, it is given identically in both, decided with Swayam at M3 |
| Turn limits | 15 student attempts including the fixed initial response and the final consolidation attempt; at most 14 tutor responses; exact runner semantics settled at M4 |
| Stopping and final answer | Same stopping rule and the same complete-final-answer request in every episode |
| Retries | Same API retry policy (backoff on rate limits and server errors) for every provider and condition |

### 3.3 Simulator suitability criteria (fixed now, applied to pilot data only)
Checked on the 18 pilot episodes: (a) the starting misconception is held in the first reply; (b) replies respect the
length limit; (c) no infrastructure interruptions attributable to the simulator; (d) the complete transcript fits the
smallest judge context window. **Reason for (b) and (d):** in the v3 data, 21 student messages in 14 episodes reached
the 40,960-token output cap, and two judge inputs were too long for one judge (M1 audit).

## 4. Judge configuration for the new data (Aryan)
- **Judges:** the three-provider ensemble, with versions and settings frozen at M4 in `frozen_judge_config.json`
  (temperature 0, JSON output). Paid API tiers are recommended so rate limits do not create missingness.
- **Judge input:** the question, the **expert-approved reference solution** (M3), and the complete transcript of
  student and tutor messages.
- **Never in the judge input:** the checker verdict, tutor identity, provider, condition label, or the tutor's system
  instruction. (The v3 judges saw a checker verdict; Dr Saha recorded this as a limitation of the existing scores on
  23 Dec 2026.)
- **Validation and selection:** validator v3 (tutor-only quote matching), score-blind selection of the first valid
  attempt (original, then up to three repairs), full attempt logs on the documented batch and rerun paths.
- **Too-long inputs:** if a transcript exceeds a judge's context window, that judge's result is recorded as
  `input_too_long` and treated as missing. Transcripts are never truncated. Counts are reported by tutor and condition.
- **Aggregation:** mean of available valid judge scores per factor (decision of 23 Dec 2026); missing,
  not-applicable and insufficient-evidence values are never set to 0; the number of usable judges is stored per
  episode and factor.
- **Critical-error flags:** added to the judge output schema at M3 (the current judges do not produce them), validated
  against experts in M7.

## 5. Measures (definitions per plan Appendix A; anchors drafted at M3)
**Primary**
1. Six pedagogy factor scores (1–5) with applicability (Applicable / Not applicable / Insufficient evidence) from the
   frozen ensemble.
2. Premature solution disclosure (episode-level flag).
3. Human-verified terminal answer correctness (Part 1, Swayam).

**Secondary**
- Other critical-error flags: false technical guidance, reinforcement of the misconception, persistent unhelpful
  repetition.
- Diagnosis: tutor correctly identifies the seeded misconception (yes / partial / no).
- Adaptation after an unsuccessful student attempt (yes / no / not applicable).
- Simulated progress: attempts until the first correct and complete response; partial progress; reasoning correctness.
- Tutor turns, tutor tokens, latency, cost; judge coverage and missingness.
- Exploratory composite, only alongside the fixed-factor sensitivity analysis.

**RQ3 (M7 sample)**
Per factor: human–human agreement before adjudication (quadratic-weighted kappa); each judge and the ensemble against
adjudicated scores (mean absolute error, signed bias, 95% intervals); applicability agreement reported separately;
error examples with transcript IDs.

## 6. Planned comparisons (fixed before new results)
**Primary family, RQ2 (7 tests):** C1 − C0 for the six factors and premature disclosure.
- Estimate: mean of paired differences over cases and tutors, using pairs where both episodes have a score for that
  outcome; the number of pairs is reported.
- Test: per-problem mean difference, then an exact two-sided sign-flip permutation test over the 12 problems
  (4,096 sign patterns). Holm correction across the 7 tests at α = 0.05.
- Interval: 95% cluster bootstrap over problems (10,000 resamples, seed 2027).
- Messages are never treated as independent observations.

**Secondary (Holm within the family):** the same method for terminal correctness, diagnosis, adaptation and attempts
to the first correct response.

**RQ1:** pairwise tutor differences within each condition, paired by case (3 pairs × 7 outcomes per condition), same
test and interval method, Holm within each condition. Reported as estimates for these 12 problems, not general
rankings.

**RQ3:** as in §5, with bootstrap intervals over the 20 sampled blocks. The ensemble mean is rounded to the nearest
integer only for kappa; error and bias use unrounded means.

**Sensitivity (all prespecified):** complete-judge episodes only; leave-one-judge-out; fixed-factor composite;
adjustment for transcript length; excluding pairs with any interrupted episode.

**Exploratory (labelled as such):** condition × topic, condition × tutor, turn-level sequence analysis (M8).

## 7. Exclusions, interruptions and missing data
- **Infrastructure interruptions** (API error, timeout, parse error, provider unavailability) are recorded with a
  status and never scored as low quality. A replacement receives a new ID linked to the original; both records are
  kept. If the replacement also fails, the slot keeps its interrupted status and its pair is dropped from that paired
  contrast; counts are reported by tutor and condition.
- Valid but low-performing conversations are never replaced or excluded.
- Episodes with no tutor turn: excluded from pedagogy outcomes, kept in correctness and coverage tables.
- A case whose starting-text hashes differ is excluded from paired contrasts and reported.
- Judge `input_too_long` and invalid outputs: missing for that judge (§4), never 0.
- Pilot episodes and development problems are excluded from all results. Previously examined v2 rating material is
  development material only, never held-out evidence.

## 8. Existing v3 data
Per Dr Saha's 23 December decision, the existing v3 scores remain **descriptive**, reported in a separate panel from
the matched study. Their judges saw a checker verdict, and provenance gaps remain. Reporting v3 pedagogy comparisons in
the paper requires the separate 45-episode bridge sample in M7.

## 9. Decisions requested from Dr Saha
1. Approve C0 and C1 wording, or edit.
2. Include the 72-episode self-revision baseline?
3. Tutors see neither the reference solution nor checker output in either condition — agree?
4. Approve the primary outcome set and the analysis in §6 (sign-flip test over problems, Holm across 7 tests).
5. Report existing v3 pedagogy comparisons (needs the 45-episode bridge sample)?
6. Scope, raters and dates: see `rater_schedule.md`.

## 10. Inputs still needed
- From Swayam: the v3 tutor system prompt (to compare with C0), `planned_runs.csv`, `resource_estimate.csv` (exact
  tutor and simulator versions, token limits, cost and runtime).
- From Dr Saha: raters, adjudicator, ethics determination, budget.
