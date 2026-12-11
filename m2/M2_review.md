# M2 review note — Agree on the study design

| Field | Entry |
|---|---|
| **Milestone and version** | M2, v1 draft · Coordinator: Aryan Kumar · Contributors: Aryan (steps 1, 3, 5), Swayam (steps 2, 4, 5) · Date: [DATE] · Files: `m2/` on branch `m1-fixes` |
| **Status** | Aryan's parts complete as drafts. **Pending from Swayam:** `planned_runs.csv`, `resource_estimate.csv`, run specification, v3 tutor system prompt |

## Completed work
1. **Related work (step 1):** 10 papers compared on task, student-data source, human validation, multi-turn analysis and the difference we could establish (`related_work.csv`, `related_work_summary.md`).
2. **Conditions and measures (step 3):** C0 basic help request vs C1 explicit pedagogical policy, all other settings matched; primary/secondary measures, exclusions and planned comparisons fixed before new data (`study_protocol_v1.md`).
3. **Rater workload (step 5, Aryan's half):** hours by milestone and role, with assumptions stated (`rater_hours_estimate.csv`, `rater_schedule_draft.md`).

## Main finding
Among the papers reviewed, no study holds the student input fixed while varying both commercial tutor and pedagogical prompt over full dialogues on computing misconceptions. The cited ITiCSE feedback studies are single-turn, multi-turn tutoring benchmarks are mostly in math, and prior judge validation used one human rater or none. This supports three bounded novelty claims (`related_work_summary.md`); we should avoid "first" until a systematic search is done.

## Coverage
Primary study 432 episodes (12 problems × 2 starts × 3 tutors × 2 conditions × 3 reps) + 18 pilot. Recommended: 72 self-revision baseline. Optional: 144 simulator robustness. Rating load (mid): ≈46 h per pedagogy rater, ≈60 h per content rater, ≈50 h adjudicator.

## Quality checks
Each novelty claim cites the specific papers that support it. Two papers were read at abstract level only (PromptTutor, Socratic debugging) and are marked as such. Rating times are assumptions, to be measured in the M4 pilot. Swayam has not yet reviewed this package.

## Decisions requested
1. Approve C0/C1 prompt wording and the primary outcome set (six factors + premature disclosure, Holm-corrected).
2. Include the 72-episode self-revision baseline (needed to attribute progress to tutoring)?
3. Tutors receive no reference solution in either condition — agree?
4. Report existing v3 pedagogy comparisons (requires the 45-episode bridge sample)?
5. Raters, adjudicator, ethics determination, and an M6 workload reduction (deduplicate / sample).
6. Approve scope, budget and dates once Swayam's resource estimate is added.

## Next work
Depends on these decisions: M3 materials (problem bank, rubric v1, rating packets). Can proceed now: rubric v1 definitions and anchors (Aryan), problem drafts (Swayam). Proposed next handover: M3, date to be agreed with Swayam.
