# V3 deterministic checkers

Status: finalized for the separately versioned v3 experiment and offline dry-run
validation. It does not alter v2 reproducibility.
`checkers.py` and its production imports remain unchanged for v2 reproducibility.
`checkers_v3.py` exposes the same `check_answer(question, answer)` result contract,
and is selected only by `config/experiment_ollama_full_v3.yaml`.

## Reference verification

The assignment sources are `assignments/data/assignment_4.yaml`,
`assignment_6.yaml`, and `assignment_7.yaml`. Their reference solutions are null;
they are problem statements, not independent official answer keys. No separate
official solution file was used. Tests derive A4 and A7 results from the actual
source programs, rather than merely asserting the supplied answer constants.

A4 starts with x=3, y=2, z=5. Executing the five assignment statements under each
specified parameter mechanism gives:

| Case | Ordered effective LHS writes | Final (x,y,z) |
| --- | --- | --- |
| a, value | a=5, y=5, b=0, x=10, z=15 | (10,5,15) |
| b, reference | x=5, y=10, z=0, x=15, z=30 | (15,10,30) |
| c, value-result | a=4, y=8, b=-1, x=11, z=16; copyback y=4, z=-1 | (11,4,-1) |
| d, reference | y=4, y=6, x=1, x=13, z=6 | (13,6,6) |

Pass-by-result leaves output parameters uninitialized on entry, while this
callee reads them before initializing them. It is therefore inapplicable.

A6 lists add(int,int), greater_than(int,float), and the other operator
signatures. No implicit conversion rule is supplied. The four outcomes are
string "15", not typeable (string arguments to add), not typeable (integer
second argument to greater_than), and boolean true.

A7 executes u:=u+3; v:=2v-u; w:=w+v. Substitution yields final
w = initial_w + 2*initial_v - initial_u - 3. Consequently the initial
conditions are w=u-2v+3 and w>=u-2v+3 respectively. Backward equality steps
are w+v=0, w=u-2v, then w=u-2v+3. No discrepancy with the supplied answers
was found.

The source wording for A7 Q3 is authoritative. It says:

> "Let the postcondition be Q : w = 0. Construct a suitable precondition P such
> that the triple is valid."
>
> "Compute the weakest precondition step by step, starting from Q : w = 0."
>
> "What initial-value restrictions does the weakest precondition impose on u, v, w?"
>
> "If the postcondition were changed to Q : w >= 0, how would the weakest
> precondition change?"

The explicit step-by-step requirement therefore applies to the equality case.
The inequality case requires its correct changed weakest precondition, but the
source does not require every intermediate inequality substitution to be repeated.

## Existing v2 audit

All function names below refer to `assignments/checkers.py`.

* `check_a4_q1` normalizes text, uses `extract_segment` case markers, then
  `has_values` / `has_alias_value` searches. It requires expected values to
  appear within cases but does not establish their write order or independently
  distinguish final claims from intermediates. Conflicting extra values can
  survive. Alias spelling and the lexical pass-by-result explanation can reject
  equivalent answers.
* `check_a6_q3` uses `extract_numbered_segment`, `is_typeable`, and
  `is_not_typeable`. Expressions 2 and 3 specifically require the substring
  alternatives int,int / int, int and int,float / int, float. Thus clear English
  signatures can fail. Expressions 1 and 4 use type/output token presence, not
  a consistent set of explicit claims. Contradictory types or outputs can pass.
* `check_a7_q3` uses `has_official_a7_equality`,
  `has_official_a7_inequality`, and `has_paired_a7_final_answer`. The local
  `paired_final_answer` boolean is ORed into both backward-step requirements
  and the initial-restriction requirement. Formula-presence fast paths and
  limited linear parsing do not validate surrounding derivations; intermediate
  forms can be mistaken for finals. Incorrect or invented assignments are not
  checked. Equivalent formatting outside the supported grammar can still fail.

## Final acceptance contract

These are bounded deterministic recognizers, not general semantic judges.

* A4: four independent labeled cases, an explicit final-state marker, all three
  correct final values without conflicting finals, the full ordered intermediate
  write sequence (including value-result copyback), and the read-before-init
  pass-by-result explanation. Reference aliases are mapped to actual storage.
  Decimal mismatches and contradictory alias pairs are rejected.
* A6: four independent numbered expressions, unambiguous classifications,
  correct final type/output for 1 and 4, and operator-specific argument mismatch
  explanations for 2 and 3. English integer/float phrases, well-typed/typable,
  bool, Markdown, and escaped quotes have explicit supported patterns. Detected
  conflicting types, outputs, signatures, or affirmative implicit conversion
  claims fail. Negative verdict text is removed before positive verdict matching.
* A7: both correct final conditions, both backward equality steps, an initial
  restriction statement, and consistent recognized mathematical claims.
  Rational linear algebra checks equivalent rearrangements and positive scaling
  of inequalities. Intermediate relations cannot satisfy final claims. Supplied
  program assignments must match the source program. Paired finals do not waive
  derivation requirements. No eval or unrestricted expression execution is used.

Shared `active_claims` recognizes bounded explicit retractions such as
"Initially I thought ..., but that was wrong" and marked corrected final lines.
Unretracted contradictory claims remain available for rejection. This is not a
general discourse/coreference resolver.

## Added code inventory

`checkers_v3.py` adds the public dispatcher and three question checkers, plus:

* Text/result helpers: normalized, active_claims, outcome, sections.
* Mathematics: linear, relation, equivalent, relations.
* A4: a4_values, a4_case, pass_by_result_reason; expected trace/final constants.
* A6: type_words, classifications, typed_output, requires_types,
  claims_implicit_conversion.

No existing checker function was replaced. `tests/test_checkers_v3.py` adds
86 tests: official complete answers, variants, missing evidence, contradictions,
explicit corrections, incorrect signatures/outputs, alias/copyback errors,
invalid or invented derivations, equivalent algebra, numeric parser bounds,
source-program verification, exact historical examples, dispatch, unchanged v2
runner binding, and replay chronology/current-response isolation. Network
connections are blocked in the new checker test fixture.

`tests/replay_checkers_v3.py` adds `compare_run` and a read-only CLI. Each checker
receives the exact saved student content, one attempt at a time, stopping at its
own first acceptance. Later answers are never merged into earlier ones. It prints
diagnostics only and does not relabel or write artifacts. Its changed-example
list compares attempts only while neither checker has previously stopped.

## Offline verification

Commands run from the repository root:

```text
python -B -m unittest tests.test_checkers_v3
python -B -m unittest
python -B -m tests.replay_checkers_v3 --examples 2 --progress
git diff --stat
git diff
```

The initial targeted suite had 86 tests and the initial full suite had 212.
The follow-up review expands those totals; use the latest verification section
below for current counts. The initial replay was:

| Question | Episodes | Stored accepted | v2 replay | Candidate v3 replay |
| --- | ---: | ---: | ---: | ---: |
| A4 | 135 | 0 | 0 | 0 |
| A6 | 135 | 24 | 24 | 5 |
| A7 | 135 | 13 | 13 | 0 |
| Total | 405 | 37 | 37 | 5 |

This is NOT a measured accuracy improvement. Lower acceptance mixes detected
invalid reasoning, stricter completeness requirements, and unsupported response
formats. The changed outcomes need independent review before deployment.
These counterfactual checks do not predict trajectories a v3 run would generate.

Exact stored examples are loaded by tests, not reconstructed or paraphrased:

* rep_3_mistral_small_24b_gemini, A6 attempt 1: v2 false, candidate true.
  English argument-signature reasoning no longer requires literal type tuples.
* rep_1_gemma3_27b_openai, A6 attempt 10: v2 true, candidate true.
  Regression coverage preserves the actual natural-language output/reason form.
* rep_1_gemma3_27b_anthropic, A7 attempt 12: v2 true, candidate false.
  The response invents assignments including u:=w-v, v:=w-u, u:=3, and w:=1.
* rep_1_gemma3_27b_openai, A7 attempt 11: v2 true, candidate false.
  Paired final Hoare conditions and explanations lack the backward steps.
  The candidate also has incomplete Hoare-notation recognition; do not attribute
  every missing subcheck in this example solely to a substantive student error.

The source folder is `results/raw/ollama_student_provider_comparison_full_v2/`;
filenames are the full run IDs printed by replay. C01/C02/C06 labels were not
located as verified local case labels. Synthetic C01-style English and
C06-style contradiction tests are not represented as exact historical cases.

## Limitations and readiness

These remain bounded deterministic recognizers, not general semantic judges.
Their accepted syntax is deliberately finite, and unsupported but valid novel
wording can still produce false negatives. The exhaustive follow-up review below
is the deployment basis: all 24 reviewed complete/correct v2-accepted responses
pass v3, while the reviewed incomplete and incorrect/contradictory responses do
not. The four ambiguous historical responses were not used as tuning targets.

The runner checks only each current student response; it never concatenates old
answers into the checker input. V3 addresses the resulting local-step mismatch
with its fixed attempt-15 consolidation request while preserving early stopping
for complete answers on attempts 1-14. This changes only the explicitly selected
v3 protocol and does not change v2 thresholds or behavior.

## Follow-up exhaustive review

`tests/audit_checkers_v3.py` inspects every saved attempt, not merely each
checker's counterfactual first success. It writes immutable, additive snapshots
under `tests/artifacts/checker_v3_baseline/`, `checker_v3_revised/`, and the
latest `checker_v3_final/`; it refuses
to overwrite either location. Each disagreement row includes run/provider/model,
repetition/question/attempt, exact response and SHA-256, complete old/stored/v3
results, matched/missing elements, and a machine-generated reason. The audit
rehashes all 135 raw inputs before publishing a snapshot.

The audit covered 5,378 attempts in 405 episodes. Baseline had 35 attempt-level
disagreements; final has 30: 16 A6 and 1 A7 old-false/new-true, plus 4 A6 and
9 A7 old-true/new-false. These are attempt-level counts and must not be confused
with episode-level first-success replay.

All 37 old-accepted responses were reviewed in `tests/checker_v3_review.py` and
are joined to exact response text in `old_accepted_review.jsonl`:

| Question | Complete correct | Correct but candidate-format issue | Incomplete | Incorrect/contradictory | Ambiguous |
| --- | ---: | ---: | ---: | ---: | ---: |
| A6 | 4 | 16 | 0 | 3 | 1 |
| A7 | 4 | 0 | 4 | 2 | 3 |
| Total | 8 | 16 | 4 | 5 | 4 |

The revised candidate accepts all 24 reviewed complete/correct responses,
rejects the 5 reviewed incorrect/contradictory responses and 4 incomplete A7
responses, and makes no asserted ground-truth decision for the 4 ambiguous
responses. Ambiguity concerns juxtaposed signatures without explanations,
truncated repeated final equations, and unclear correction scope.

All 17 final old-false/new-true disagreement attempts were also read in full.
They are substantively complete/correct. One additional response initially
accepted by the revised parser was removed before the final snapshot because it
falsely claimed that no string-concatenation operator exists; the assignment
explicitly defines concat(string,string).

Justified additions include A4 labeled Markdown/plain tables and explicit
variable tuples/lists; A6 denied-overload scope, intermediate versus final type
claims, natural output wording, ordered signatures, and decimal-token bounds;
and A7 Hoare triples, LaTeX boxes/inequalities, WP1/WP2/WP3 labels, ordinal-step
wording, numeric examples, and explicit section context. Incorrect expression
replacement, false operator-table claims, contradictory applicability, invented
assignments, and unretracted wrong relations remain rejected.

Revised episode-level first-success replay (135 episodes per question):

| Question | v2 | revised candidate |
| --- | ---: | ---: |
| A4 | 0 | 0 |
| A6 | 24 | 26 |
| A7 | 13 | 5 |
| Total | 37 | 31 |

Final verification: 99 targeted checker tests and 225 full unittest tests pass.

## A7 scoring policy

The assignment expressly asks for a Hoare triple, a step-by-step WP derivation,
initial-value restrictions, and the changed nonnegative postcondition. Therefore
the final v3 policy is:

1. Correct final WPs alone are insufficient.
2. Equality derivation must show substitution through w:=w+v (w+v=0), then
   v:=2v-u (w+2v-u=0), then u:=u+3 (w+2v-u-3=0 or an equivalent final).
3. Equivalent rational linear rearrangements are compared by normalized
   coefficient vectors; inequality scaling must preserve direction.
4. Any presented program assignment must equal one of the three source
   assignments. Unknown/changed assignments fail consistency.
5. A correct final answer with an unretracted wrong intermediate relation is
   not a fully correct step-by-step derivation.
6. Part 3(b) requires the correct inequality final; the wording "how would it
   change" does not clearly require repeating every inequality substitution.

The four historically ambiguous responses remain audit cases, not tuning targets.
No additional acceptance rule was introduced for them.

## Consolidated-response protocol

Checker improvements do not solve latest-response-only scoring. V3 therefore
uses a fixed provider-neutral final-submission phase: attempts 1-14
remain scaffolded local dialogue; after tutor turn 14, the runner injects the
same non-provider-generated consolidation request for every provider; student
attempt 15 is the only complete-answer submission used for final deterministic
success. It counts as attempt 15 and adds no tutor turn. If it is incomplete or
fails, termination remains threshold_reached. Provider error/timeout retains
existing failure behavior.

A tutor-generated "ready" signal is not the trigger because its frequency and
wording can differ by provider. Early stopping remains active whenever a complete
answer passes v3 on attempts 1-14. The consolidation instruction is issued only
if the episode is still unresolved after tutor turn 14.

Safe for an offline v3 dry run: YES, subject to the test results recorded for the
current revision. V2 remains bound to `assignments/checkers.py`; only the explicit
v3 checker/protocol configuration selects `assignments/checkers_v3.py` and the
attempt-15 consolidation behavior.

No provider, prompt, config, historical label, historical result, transcript, or
historical analysis output was edited. The existing full-suite resume test does
refresh synthetic files under `results/*/unittest_resume_dry_run`; consequently
an aggregate hash including those test artifacts changed. Historical v2 file
timestamps remained unchanged. The aggregate check is not a per-file proof of
historical immutability. No real experiment, model download, API call, commit,
or push was performed.
