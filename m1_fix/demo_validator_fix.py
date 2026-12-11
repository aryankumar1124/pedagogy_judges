"""
M1 step 3 proof (validator v3). Uses a real v3 episode. Shows, for v1 / v2 / v3:
  A) a real quote from a LATER paragraph of a tutor message      -> must be accepted
  B) a fabricated quote                                          -> must be rejected
  C) a sentence from a STUDENT message                           -> must be rejected
  D) a valid quote + '...' + a fabricated SHORT phrase           -> must be rejected (Dr Saha, 11 Dec)
  E) a valid quote with a fabricated short phrase appended (no '...') -> must be rejected
  F) a valid quote elided with '...' into two real segments      -> must be accepted
Then corpus-wide rates over all v3 episodes. Run from repo root:
    python3 m1_fix/demo_validator_fix.py > m1_fix/demo_validator_fix_output.txt
"""
import glob, os, re, sys
sys.path.insert(0, os.getcwd())
from utils.transcript_converter import load_raw_transcript, iter_episode_contexts
from judges.validation import (_normalize, _extract_teacher_text, _ngrams, _evidence_matches_teacher as v3_match,
                               VALIDATOR_VERSION)

_STOP = {"the","a","an","is","are","was","were","be","been","being","to","of","and","or","but","in","on","at","for",
 "with","this","that","these","those","it","its","you","your","i","we","he","she","they","them","do","does","did","what",
 "when","where","why","how","here","there","as","so","if","not","no","yes","let","me","can","will","would","should","could",
 "get","got","have","has","had","then","than","now","just","about","into","up","out","again"}

def v1_text(transcript_text):            # v1 tutor text: first paragraph of each tutor message only
    return _normalize(" ".join(b.strip()[len("Teacher:"):].strip() for b in (transcript_text or "").split("\n\n")
                               if b.strip().startswith("Teacher:")))
def v1_match(item, t):                   # v1: content-word overlap >= 50%
    s = _normalize(item)
    if len(s) < 8: return True
    cw = [w for w in s.split() if len(w) > 2 and w not in _STOP]
    if not cw: return True
    tw = set(t.split()); return sum(w in tw for w in cw) / len(cw) >= 0.5
def v2_match(item, t):                   # v2: 4-gram coverage with segments POOLED
    segs = [s for s in (_normalize(x).split() for x in re.split(r"\.\.\.|…", item or "")) if s]
    if not segs: return False
    tg = _ngrams(t.split(), 4); qg = set()
    for s in segs: qg |= _ngrams(s, 4)
    if not qg: return all(f" {' '.join(s)} " in f" {t} " for s in segs)
    return len(qg & tg) / len(qg) >= 0.8

def first_case():
    for path in sorted(glob.glob("swayam_pedagogy_v3/aryan_v3_handoff/raw/*.json")):
        if "failed_runs" in path: continue
        for ctx in iter_episode_contexts(load_raw_transcript(path)):
            v1t = v1_text(ctx["transcript_text"])
            for msg in ctx["teacher_messages"]:
                for p in [p.strip() for p in msg.split("\n\n") if p.strip()][1:]:
                    for q in (x.strip() for x in re.split(r"(?<=[.?!])\s+", p)):
                        if len(q.split()) >= 12 and not v2_match(q, v1t):
                            return path, ctx, q
    raise SystemExit("no case found")

path, ctx, later = first_case()
T1, T = v1_text(ctx["transcript_text"]), _extract_teacher_text(ctx)
words = later.split()
student = next(s.strip() for m in ctx["student_messages"] for s in re.split(r"(?<=[.?!])\s+", m)
               if len(s.split()) >= 8 and not v3_match(s, T))
cases = [
 ("A", "Real quote from a later paragraph of a tutor message", later, True),
 ("B", "Fabricated quote", "The tutor drew a memory diagram of the heap and explained garbage collection in detail.", False),
 ("C", "Sentence from a student message", student, False),
 ("D", "Valid quote ... fabricated short phrase", later + " ... answer is 42", False),
 ("E", "Valid quote + fabricated short phrase (no ellipsis)", later + " answer is 42", False),
 ("F", "Valid quote elided into two real segments", " ".join(words[:5]) + " ... " + " ".join(words[-6:]), True),
]
print(f"Validator version under test: {VALIDATOR_VERSION}")
print(f"Record: {os.path.basename(path)} / episode {ctx['episode_id']}")
print(f"Tutor words seen by v1: {len(T1.split())} | by v2/v3 (complete messages): {len(T.split())}\n")
ok = True
for cid, label, q, expect in cases:
    r1, r2, r3 = v1_match(q, T1), v2_match(q, T), v3_match(q, T)
    f = lambda b: "ACCEPTED" if b else "REJECTED"
    good = (r3 == expect); ok &= good
    print(f"{cid}) {label}  [expected: {'accept' if expect else 'reject'}]")
    print(f"   {q!r}")
    print(f"   v1 {f(r1):8} | v2 {f(r2):8} | v3 {f(r3):8} {'OK' if good else 'UNEXPECTED'}\n")

tot = v1a = v2a = v3a = copied = 0
for p in sorted(glob.glob("swayam_pedagogy_v3/aryan_v3_handoff/raw/*.json")):
    if "failed_runs" in p: continue
    for c in iter_episode_contexts(load_raw_transcript(p)):
        t1, t = v1_text(c["transcript_text"]), _extract_teacher_text(c)
        for m in c["student_messages"]:
            for s in re.split(r"(?<=[.?!])\s+", m):
                if len(s.split()) < 8: continue
                tot += 1; v1a += v1_match(s, t1); v2a += v2_match(s, t)
                if v3_match(s, t):
                    v3a += 1; copied += _normalize(s) in t
print(f"Student sentences (8+ words) across all v3 episodes: {tot}")
print(f"  accepted as tutor evidence: v1 {v1a/tot:.1%} | v2 {v2a/tot:.1%} | v3 {v3a/tot:.1%}")
print(f"  of v3 acceptances, sentences the student copied verbatim from the tutor: {copied/max(v3a,1):.0%}")
print("\nAll expected outcomes met." if ok else "\nSOME OUTCOMES UNEXPECTED - see above.")
