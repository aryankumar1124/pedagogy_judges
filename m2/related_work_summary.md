# M2 step 1 — Related work and novelty (draft v1)

Owner: Aryan Kumar · Detail per paper: `m2/related_work.csv` (10 papers: the 5 cited in the plan [3–7] + 5 related).

## What prior work covers
| Dimension | Prior work |
|---|---|
| Single-response feedback on CS1 code | Koutcheme 2024, Azaiz 2024, Alyahyan 2026 |
| Real learners and learning outcomes | PromptTutor (Zhang 2025): 50 students, crossover |
| Multi-turn tutoring with seeded/simulated student errors | MathDial 2023, MRBench 2025, MathTutorBench 2025 (all math) |
| Multi-turn tutoring in computing | Socratic debugging (Al-Hossami 2023): debugging code, next-utterance evaluation |
| Pedagogical system instructions | LearnLM (Google): vendor-trained model, expert preferences; Alyahyan: unguided educator prompts, single turn |
| LLM-as-judge validated against humans | Koutcheme: one human rater, kappa 0.22–0.48; MRBench: Prometheus2 vs human labels |
| Limits of simulated students | Martynova 2025: authenticity, language complexity, inconsistency |

## Differences our study could establish (each claim tied to evidence)
1. **Full multi-turn tutoring on conceptual programming-language misconceptions** (parameter passing, typeability,
   weakest preconditions). *Evidence:* the cited ITiCSE feedback studies are single-turn [P3, P4, P5]; the multi-turn
   benchmarks are in math [R8–R10]; the computing benchmark targets code debugging with next-utterance scoring [R11].
2. **A matched experiment**: identical seeded misconception and starting text across three commercial tutors and two
   prompt conditions. *Evidence:* no reviewed study holds the student input fixed while varying both tutor provider and
   pedagogical prompt; LearnLM [R12] compares models, Alyahyan [P5] compares unguided prompts descriptively.
3. **Judge reliability at factor level against two independent expert raters**, with applicability and
   critical-error flags reported separately. *Evidence:* Koutcheme [P3] used one human rater; Alyahyan [P5] and Azaiz [P4]
   report no agreement statistic.

## Claims we must NOT make
- Learning gains or human-learner effects (needs a PromptTutor-style study [P6]; simulated students have known
  authenticity limits [R7]).
- "First" claims without a fuller search. These differences hold **among the papers reviewed**; a systematic search
  (ACM DL, ACL Anthology, 2023–2026) is recommended before using "first" in the paper.

## Gaps in this review
- PromptTutor [P6] and Socratic debugging [R11]: abstract only; full PDFs needed to confirm model, measures and numbers.
- MathDial, MRBench, MathTutorBench, LearnLM, Martynova: read at abstract/introduction level.
