# Rater workload, proposed schedule and milestone timeline (M2, joint: Aryan + Swayam)

Version 1, 23 December 2026 · Prepared by Aryan Kumar (coordinator); Swayam to confirm the M3, M5 and M6 dates and
the run counts in `planned_runs.csv` · Hours: `rater_hours_estimate.csv` (regenerate with
`python3 m2/rater_hours_estimate.py`).

**All minutes per item are assumptions** (15–30 min per full pedagogy episode, 1–4 min per correctness response,
5–15 min per adjudicated item). No timing data exists from earlier ratings; the M4 pilot measures real times and this
estimate is then updated.

## 1. Staffing the plan requires
- **Two qualified raters** who cover both assessments (the plan allows this): answer and reasoning correctness for
  M6, and pedagogy (experienced computing educators) for M7. Both also rate the M4 pilot for calibration.
- **One adjudicator**, a qualified reviewer who is not one of the two raters.
- Aryan and Swayam coordinate packets, completeness checks and analysis; they are not the independent raters.
- Dr Saha confirms staffing, any payment or credit, and the ethics determination for human data and reused student
  work.

## 2. Workload from the M6 and M7 sample plans
| Scenario | What changes | Hours per rater (low–mid–high) | Adjudicator (mid) |
|---|---|---|---|
| **A. Plan as written** | M6 ≤1,674 initial + terminal responses (405 existing + 432 new), double-rated; M7 120 held-out + 45 bridge | 76 – **121** – 211 | 52 |
| **B. Plan with deduplication** | New episodes start from the 24 seeded responses already expert-verified in M3, so only their 432 terminal responses are rated (M6 ≤1,242) | 69 – **107** – 182 | 41 |
| **C. Reduced (needs your approval)** | M6: 432 new terminal + stratified 120-response sample of existing v3, split between raters with 30% double-rated; M7: 120 held-out, no bridge sample (so no v3 pedagogy comparisons in the paper) | 43 – **62** – 100 | 12 |

Common to all scenarios: M4 pilot (18 episodes, 36 responses, ≈7 h per rater) and the M6 intermediate-response
audit, proposed here as **60 responses stratified by topic, tutor, dataset and turn position** (≈3 h per rater).

**The largest fixed load is M7:** 120 full episodes double-rated is ≈40 h per rater at 20 minutes each. Reducing it
below 120 would weaken RQ3 (factor-level judge validation), so we do not propose that.

## 3. Proposed schedule (subject to rater availability over the holidays)
| Window | Raters | Adjudicator |
|---|---|---|
| Jan 3–4 | M4 pilot calibration: 18 episodes + 36 responses; disagreements discussed after original scores are recorded | Not needed |
| Jan 6–13 | M6 rolling: each M5 batch as it arrives (Jan 6, 7, 8); 60-response audit | Rolling, within 24 h of each completed batch |
| Jan 7–13 | M7 rolling: 120 held-out episodes; first 30 by Jan 9 as the progress report | Rolling; all disagreements by Jan 13 |

Under scenario C this is ≈62 h per rater in about 10 working days (≈6 h per day, including a weekend). Scenarios A
and B (≈107–121 h) are **not achievable in this window** with two part-time raters.

## 4. Coordinated milestone timeline (proposed; requires Swayam's confirmation)
| Milestone | Coordinator | Proposed date | Notes |
|---|---|---|---|
| M2 study design | Aryan | **Handover Sun Dec 27**; decision requested by Tue Dec 29 | Aryan's parts ready Dec 23; Swayam's `planned_runs.csv`, `resource_estimate.csv` due Dec 26 |
| M3 materials | Swayam | One example per topic Tue Dec 29; full bank Sat Jan 2 | Aryan drafts rubric v1 and sample packets in parallel |
| M4 pilot and freeze | Aryan | Pilot Jan 3–4; freeze Tue Jan 5 | Requires raters booked by Dec 29 |
| M5 matched experiment | Swayam | Batches Wed Jan 6, Thu Jan 7, Fri Jan 8 | First batch reviewed before the rest |
| M6 correctness validation | Swayam | Rolling Jan 6–13 | |
| M7 pedagogy validation | Aryan | First 30 by Sat Jan 9; complete Wed Jan 13 | |
| ITiCSE abstract | Aryan | **Mon Jan 11** (AoE) | Based on the approved design and pilot; no unvalidated results |
| M8 findings | Aryan | Jan 13–14 | |
| M9 paper | Aryan | Draft Fri Jan 15; final Sun Jan 17 | One-day buffer before the Jan 18 deadline |

## 5. Staffing and resource decisions needed from Dr Saha
1. Two qualified raters and one adjudicator, available Jan 3–13 (including a weekend).
2. Which scenario (A, B or C). **Scope adjustment flagged, not applied:** the original timeline (M7 on 22 Dec) has
   passed, and only scenario C fits before the paper deadline. Under C the paper reports no existing-v3 pedagogy
   comparisons and estimates checker accuracy on existing v3 from a sample rather than a census.
3. Whether optional components (self-revision baseline, simulator robustness) are postponed; robustness is the plan's
   first candidate.
4. Rater payment or credit, and the ethics determination.
5. Paid API tiers for the judges (estimated in the 18 Dec cost note), so rate limits do not delay M5 evaluation.
