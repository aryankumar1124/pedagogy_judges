# M2 step 1 — Related work and novelty (v2, 23 December 2026)

Owner: Aryan Kumar · Detail per paper: `m2/related_work.csv` (14 papers: the four cited ITiCSE papers [3–6],
Martynova [7], and nine related simulated-tutoring and evaluation studies). Columns follow Dr Saha's request: task,
student-data source, human validation, multi-turn analysis, and the specific contribution our study could establish.
Regenerate with `python3 m2/build_related_work.py`.

**Changes from v1 (6 Dec):** numbers re-checked against full texts; four 2025–2026 papers added after a targeted
search (R13 TRAVER, R14 SocraticRepair, R15 prompt optimization for math tutoring, R16 simulated programming
misconceptions). R13 and R14 show that multi-turn tutoring in computing already exists, so novelty claim 1 is
narrowed below.

## What prior work covers
| Dimension | Prior work |
|---|---|
| Single-response feedback on CS1 code | Koutcheme 2024 [P3], Azaiz 2024 [P4], Alyahyan 2026 [P5] |
| Real learners and learning outcomes | PromptTutor 2025 [P6]: 50 students, crossover (abstract only) |
| Multi-turn tutoring with simulated students, math | MathDial [R8], MRBench [R9, next-turn], MathTutorBench [R10], prompt optimization [R15] |
| Multi-turn tutoring with simulated students, computing | TRAVER [R13]: repository-level coding tasks, knowledge levels, no seeded misconceptions; SocraticRepair [R14]: Python debugging and misconception repair |
| Pedagogical system instructions | LearnLM [R12]: same instructions given to all models; MathTutorBench task 7 [R10]: instruction following on fixed dialogues; Lee 2026 [R15]: optimized prompts, open models, math; Alyahyan [P5]: unguided educator prompts, single turn |
| LLM judges checked against humans | Koutcheme [P3]: one rater, kappa 0.22–0.48; MRBench [R9]: open judges correlated negatively with humans; MathTutorBench [R10]: LLM judges below 0.7 accuracy; SocraticRepair [R14]: one undergraduate rater, 40 turns |
| Limits of simulated students | Martynova [R7]: too attentive, unemotional, agreeable, linguistically complex; Yeltekin & Bauer [R16]: smaller and code-tuned models fail to hold misconceptions |

## Differences our study could establish (each tied to the evidence)
1. **Full tutor-led dialogues on conceptual programming-language misconceptions** (parameter passing, typeability,
   weakest preconditions), each starting from a verified incorrect answer with a labelled misconception.
   *Evidence:* the cited ITiCSE studies are single-turn [P3–P5]; most multi-turn benchmarks are in math [R8–R10, R15];
   the computing dialogue studies target coding or debugging tasks, and TRAVER varies knowledge level rather than
   seeding misconceptions [R13, R14]. **We do not claim multi-turn computing tutoring is new.**
2. **A matched contrast of a basic versus an explicit pedagogical-policy prompt across three commercial tutors**,
   with identical starting text in every matched case. *Evidence:* LearnLM gives all models the same instructions
   [R12]; MathTutorBench scores instruction following on fixed dialogues [R10]; Lee 2026 optimizes prompts for open
   models in math with LLM-only evaluation [R15]; SocraticRepair compares a fine-tuned model with GPT-4o [R14].
3. **Factor-level validation of each judge and the ensemble against two independent expert raters on held-out full
   dialogues**, with applicability and critical-error flags reported separately. *Evidence:* prior checks used one
   rater [P3, R14], no agreement statistic [P4, P5], pairwise preferences [R12, R13], or found open judges
   unreliable [R9, R10].

## Claims we must NOT make
- Learning gains or human-learner effects (needs a learner study like [P6]; simulated students have documented
  authenticity limits [R7, R16]).
- "First" claims. The differences above hold **among the papers reviewed** (targeted searches on 6 and
  23 December 2026 of ACL Anthology, arXiv and ACM DL listings); they are not the result of a systematic review.

## Gaps in this review
- PromptTutor [P6]: abstract and publisher metadata only; both full-text sources refused access on 23 Dec 2026.
- R15 (abstract and overview) and R16 (abstract only) are recent preprints; details are marked unverified in the CSV.
- R14's venue is not stated on its arXiv page.
