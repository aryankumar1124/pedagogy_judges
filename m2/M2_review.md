# M2 review note — Agree on the study design

| Field | Entry |
|---|---|
| **Milestone and version** | M2, v1 · Coordinator: Aryan Kumar · Contributors: Aryan (steps 1, 3, 5), Swayam (steps 2, 4, 5) · Prepared 23 Dec 2026 · Branch `m1-fixes`, folder `m2/` |
| **Proposed handover** | Sun 27 Dec 2026 (complete package with Swayam's files) |
| **Status** | Aryan's deliverables complete. **Pending from Swayam:** `planned_runs.csv`, `resource_estimate.csv`, v3 tutor system prompt, confirmation of the M3/M5/M6 dates |

## Deliverables
| File | Owner | Status |
|---|---|---|
| `study_protocol_v1.md` | Aryan | Complete: RQs, C0/C1 conditions with matched settings, judge configuration, primary/secondary measures, exclusions, planned comparisons, fixed before new results |
| `related_work.csv` (+ `related_work_summary.md`) | Aryan | Complete: 14 papers on task, student-data source, human validation, multi-turn analysis and specific contribution |
| `planned_runs.csv` | Swayam | Pending |
| `resource_estimate.csv` | Swayam | Pending |
| `rater_schedule.md` (+ `rater_hours_estimate.csv`) | Both | Aryan's draft complete; Swayam to confirm |

## Main findings
1. **Novelty is narrower than first drafted.** Two 2025–2026 papers already study multi-turn tutoring in computing
   with simulated students (TRAVER; SocraticRepair). What remains supported among the papers reviewed: seeded,
   verified misconceptions on conceptual PL questions; a matched basic-vs-pedagogical prompt contrast across three
   commercial tutors; and factor-level judge validation against two independent expert raters. We avoid "first".
2. **The human-rating load does not fit the remaining time as planned.** With two raters covering both
   assessments, the plan needs ≈121 h per rater (mid estimate; ≈107 h with deduplication). A reduced scenario needs
   ≈62 h per rater and drops the v3 bridge sample. This is flagged for your decision; nothing has been changed.

## Lessons from M1 built into the protocol
Judges never receive the checker verdict, tutor identity or condition; transcripts are never truncated
(`input_too_long` is missing, not 0); simulator and tutor response lengths are capped identically; fresh history per
episode; every interruption keeps a traceable status.

## Decisions requested
1. Approve C0/C1 wording, primary outcomes and the analysis plan (sign-flip test over 12 problems, Holm across 7 tests).
2. Include the 72-episode self-revision baseline?
3. Tutors see neither the reference solution nor checker output — agree?
4. Report existing v3 pedagogy comparisons (needs the 45-episode bridge sample)?
5. Raters (two) and adjudicator for Jan 3–13; rating scenario A, B or C; ethics determination; paid judge API tiers.
6. Approve the coordinated timeline in `rater_schedule.md` §4.

## Quality checks
Every related-work figure was re-checked against the full text, except PromptTutor (abstract only; full text not
accessible) and two recent preprints (marked in the CSV). Rating times are assumptions to be replaced with pilot
measurements. Swayam reviews this package before handover.
