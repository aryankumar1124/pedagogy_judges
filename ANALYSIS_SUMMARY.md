# Analysis Summary - Pedagogy Judge Pipeline v3 Run

## Headline result: Issue 1 fix (student-model confounding)

Variance in the pedagogy composite score explained by each variable, computed
the same way the prof's original audit did, for direct before/after comparison:

| | Before fix (prof's original audit) | After fix (this v3 run) |
|---|---|---|
| Student model identity | ~84% | 48.4% |
| Tutor provider identity | ~1% | 0.2% |

Tutor-provider means are now nearly identical (Anthropic 70.1, Gemini 67.8,
OpenAI 68.8 - a 2.3-point spread). Student-model confounding is real progress
(roughly cut in half) but not eliminated - smaller/weaker student models
(phi3:mini mean 34.3, qwen2.5:0.5b mean 42.2) still produce lower scores than
larger ones (gemma3:27b mean 81.6). Per the guide's own fallback clause, this
remaining confound should be disclosed, not hidden - "tutor pedagogy" is a more
defensible label now than before, but not a fully clean measurement.

## Validation report (Issue 5)

384 of 405 episodes scored (21 correctly marked N/A for zero tutor turns, 0
hard failures). Judge completion rates:

| Judge | Complete | Partial | Failed |
|---|---|---|---|
| Mistral | 346 (90.1%) | 38 | 0 |
| Groq | 271 (70.6%) | 110 | 3 |
| Cohere | 310 (80.7%) | 68 | 6 |

Mistral is the most schema-reliable judge at scale. Groq's higher partial rate
is consistent with the provider-side inconsistency found in the repeatability
test (Issue 8), not a new problem.

## Calibration findings (Issue 7)

See `calibration_report.md` for full detail with quoted examples. Headline:
Groq tracks human Modeling judgment best (Spearman=0.627 on validation set);
Cohere does not (Spearman=-0.04). A concrete example in the report shows
Cohere scoring Modeling=5 on an episode where the tutor was actually asking
the student to trace through steps (Coaching), not demonstrating its own
reasoning (Modeling) - exactly the construct confusion the rubric warns
against.

## Repeatability findings (Issue 8)

See `repeatability_report.json`. Mistral: perfectly repeatable (0.0 stdev)
across the sample at temperature=0. Groq and Cohere showed ~24% of calls
failing schema validation even after retries - genuine provider-side
inconsistency, not deterministic at temperature=0 despite the setting.
Per the guide's wording, judges are described as "provider-diverse" rather
than "independent" as a result.

## Human validation findings (Issue 9)

See `agreement_analysis_report.txt` for full per-factor stats (both raters:
friend + professor, blind, independent). Headline:
- PCK: solid on all fronts (human-human 86% exact match; AI judges track well)
- Feedback, Coaching: POOR human-human agreement - rubric wording for these
  two factors is still ambiguous even to humans, independent of the AI judges
- Engagement: humans agree strongly with each other (88.9% exact match) but
  ALL THREE AI judges show weak/negative correlation with human judgment -
  the clearest remaining blind spot, not yet fixed
- Modeling: see calibration findings above

## What this means for the paper

Factor-level claims are more defensible now than the overall composite score.
PCK is ready to report with confidence. Feedback, Coaching, and Engagement
need either rubric revision (Feedback/Coaching - humans disagree) or judge
revision/replacement (Engagement - judges miss what humans see) before being
treated as validated measurements, not just exploratory ones.
