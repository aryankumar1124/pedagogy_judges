"""
Edge-case tests for the judge-output validator (M1 step 3). No API calls.
Run from repo root:  python3 tests/test_validation.py
"""
import os, sys
sys.path.insert(0, os.getcwd())
from judges.validation import (validate_judge_output, _evidence_matches_teacher, _extract_teacher_text,
                               VALIDATOR_VERSION)
from rubrics.pedagogy_rubric import FACTORS

TUTOR_1 = "Good start on part (a).\n\nBefore you continue, what does it mean when parameters are passed by value in this language?"
TUTOR_2 = "Look at line 3 again.\n\nWhen `b` is copied into the function, changing `b` inside does not change `y` outside."
STUDENT = "I think pass by value means the original variable gets updated every single time the function runs."
CTX = {"teacher_messages": [TUTOR_1, TUTOR_2], "student_messages": [STUDENT],
       "transcript_text": f"Student: {STUDENT}\n\nTeacher: {TUTOR_1}\n\nTeacher: {TUTOR_2}"}
T = _extract_teacher_text(CTX)
LATER = "what does it mean when parameters are passed by value in this language?"

results = []
def check(name, got, expected):
    results.append((name, got == expected))
    print(f"{'PASS' if got == expected else 'FAIL'}  {name}  (got {got}, expected {expected})")

# --- quote matching -------------------------------------------------------------
check("real quote from a LATER paragraph is accepted", _evidence_matches_teacher(LATER, T), True)
check("fabricated quote is rejected", _evidence_matches_teacher("The tutor drew a heap diagram and explained garbage collection.", T), False)
check("student sentence is rejected", _evidence_matches_teacher(STUDENT, T), False)
check("valid quote + '...' + fabricated SHORT phrase is rejected", _evidence_matches_teacher(LATER + " ... answer is 42", T), False)
check("valid quote + unicode ellipsis + fabricated short phrase is rejected", _evidence_matches_teacher(LATER + " \u2026 answer is 42", T), False)
check("valid quote + fabricated phrase without ellipsis is rejected", _evidence_matches_teacher(LATER + " so the answer is 42", T), False)
check("fabricated short phrase BEFORE a valid quote is rejected", _evidence_matches_teacher("answer is 42 ... " + LATER, T), False)
check("valid quote elided into two real segments is accepted", _evidence_matches_teacher("Before you continue ... passed by value in this language", T), True)
check("short real segment (under 4 words) is accepted verbatim", _evidence_matches_teacher("Good start", T), True)
check("short fake segment (under 4 words) is rejected", _evidence_matches_teacher("Great job", T), False)
check("markdown/punctuation/case differences are tolerated", _evidence_matches_teacher("WHEN **b** is copied into the function, changing b inside", T), True)
check("quote spanning two different tutor messages' ends is not required to match", _evidence_matches_teacher("Look at line 3 again", T), True)
check("empty quote is rejected", _evidence_matches_teacher("", T), False)
check("quote of only an ellipsis is rejected", _evidence_matches_teacher("...", T), False)

# --- tutor-text extraction --------------------------------------------------------
check("tutor text includes the later paragraph", "passed by value in this language" in T, True)
check("tutor text excludes student text", "original variable gets updated" in T, False)
fallback = _extract_teacher_text({"transcript_text": CTX["transcript_text"]})
check("fallback parser (no teacher_messages) keeps multi-paragraph tutor messages", fallback == T, True)

# --- whole-output validation -------------------------------------------------------
def output(evidence):
    return {f: {"score": 3, "confidence": 80, "evidence": list(evidence), "reasoning": "r",
                "strengths": ["s"], "weaknesses": ["w"], "suggestions": ["x"]} for f in FACTORS}
ok, probs = validate_judge_output(output([LATER]), CTX)
check("complete output with real tutor quotes validates", ok, True)
ok, _ = validate_judge_output(output([LATER + " ... answer is 42"]), CTX)
check("output whose only quote has a fabricated tail is rejected", ok, False)
ok, _ = validate_judge_output(output(["Insufficient Evidence"]), CTX)
check("explicit 'Insufficient Evidence' is allowed for tutor-evidence factors", ok, True)
ok, _ = validate_judge_output(output([]), CTX)
check("empty evidence list is rejected", ok, False)
bad = output([LATER]); bad[list(FACTORS)[0]]["score"] = 6
check("score outside 1-5 is rejected", validate_judge_output(bad, CTX)[0], False)
miss = output([LATER]); miss.pop(list(FACTORS)[-1])
check("missing factor is rejected", validate_judge_output(miss, CTX)[0], False)
nofield = output([LATER]); nofield[list(FACTORS)[0]].pop("reasoning")
check("missing required field is rejected", validate_judge_output(nofield, CTX)[0], False)
check("non-object output is rejected", validate_judge_output(["not", "a", "dict"], CTX)[0], False)

failed = [n for n, ok in results if not ok]
print(f"\nvalidator {VALIDATOR_VERSION}: {len(results) - len(failed)}/{len(results)} tests passed")
sys.exit(1 if failed else 0)
