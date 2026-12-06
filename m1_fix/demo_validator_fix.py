"""
M1 step 3 proof: evidence matching uses COMPLETE tutor messages and does not
match student text. Uses a real v3 episode. Run from repo root:
    python3 m1_fix/demo_validator_fix.py
"""
import glob, json, os, re, sys
sys.path.insert(0, os.getcwd())
from utils.transcript_converter import load_raw_transcript, iter_episode_contexts
from judges.validation import _normalize, _extract_teacher_text, _evidence_matches_teacher, VALIDATOR_VERSION

def v1_extract_teacher_text(transcript_text):   # exact copy of the old (buggy) logic
    lines = []
    for block in (transcript_text or "").split("\n\n"):
        block = block.strip()
        if block.startswith("Teacher:"):
            lines.append(block[len("Teacher:"):].strip())
    return _normalize(" ".join(lines))

def first_case():
    for path in sorted(glob.glob("swayam_pedagogy_v3/aryan_v3_handoff/raw/*.json")):
        if "failed_runs" in path: continue
        data = load_raw_transcript(path)
        for ctx in iter_episode_contexts(data):
            v1 = v1_extract_teacher_text(ctx["transcript_text"])
            for msg in ctx["teacher_messages"]:
                paras = [p.strip() for p in msg.split("\n\n") if p.strip()]
                for p in paras[1:]:
                    sents = [x.strip() for x in re.split(r"(?<=[.?!])\s+", p) if len(x.split()) >= 8]
                    for q in sents:
                        if not _evidence_matches_teacher(q, v1):
                            return path, ctx, q
    raise SystemExit("no case found")

path, ctx, later_quote = first_case()
v1_text = v1_extract_teacher_text(ctx["transcript_text"])
v2_text = _extract_teacher_text(ctx)
student_text = _normalize(" ".join(ctx["student_messages"]))

fake_quote = "The tutor drew a memory diagram of the heap and explained garbage collection in detail."
student_quote = next((s.strip() for m in ctx["student_messages"]
                      for s in re.split(r"(?<=[.?!])\s+", m) if len(s.split()) >= 8
                      and not _evidence_matches_teacher(s, v2_text)), None)

print(f"Validator version: {VALIDATOR_VERSION}")
print(f"Record: {os.path.basename(path)} / episode {ctx['episode_id']}")
print(f"Tutor words seen by v1: {len(v1_text.split())}  |  by v2: {len(v2_text.split())}\n")
print("A) Real quote from a LATER paragraph of a tutor message:")
print(f"   {later_quote!r}")
print(f"   v1 -> {'ACCEPTED' if _evidence_matches_teacher(later_quote, v1_text) else 'REJECTED (bug)'}")
print(f"   v2 -> {'ACCEPTED' if _evidence_matches_teacher(later_quote, v2_text) else 'REJECTED'}\n")
print("B) Fabricated quote not present in tutor text:")
print(f"   {fake_quote!r}")
print(f"   v2 -> {'ACCEPTED (bad)' if _evidence_matches_teacher(fake_quote, v2_text) else 'REJECTED'}\n")
if student_quote:
    print("C) Quote taken from a STUDENT message:")
    print(f"   {student_quote!r}")
    print(f"   v2 -> {'ACCEPTED (bad)' if _evidence_matches_teacher(student_quote, v2_text) else 'REJECTED'}")

# ---- Corpus-wide check: how often is a STUDENT sentence accepted as tutor evidence?
_STOP = {"the","a","an","is","are","was","were","be","been","being","to","of","and","or","but","in","on","at","for",
 "with","this","that","these","those","it","its","you","your","i","we","he","she","they","them","do","does","did","what",
 "when","where","why","how","here","there","as","so","if","not","no","yes","let","me","can","will","would","should","could",
 "get","got","have","has","had","then","than","now","just","about","into","up","out","again"}
def v1_match(item, teacher_text):          # exact copy of the old word-overlap matcher
    s = _normalize(item)
    if len(s) < 8: return True
    cw = [w for w in s.split() if len(w) > 2 and w not in _STOP]
    if not cw: return True
    tw = set(teacher_text.split())
    return sum(w in tw for w in cw) / len(cw) >= 0.5
tot = old = new = echo = 0
for p in sorted(glob.glob("swayam_pedagogy_v3/aryan_v3_handoff/raw/*.json")):
    if "failed_runs" in p: continue
    for c in iter_episode_contexts(load_raw_transcript(p)):
        v1t, v2t = v1_extract_teacher_text(c["transcript_text"]), _extract_teacher_text(c)
        for m in c["student_messages"]:
            for s in re.split(r"(?<=[.?!])\s+", m):
                if len(s.split()) < 8: continue
                tot += 1; old += v1_match(s, v1t)
                if _evidence_matches_teacher(s, v2t):
                    new += 1; echo += _normalize(s) in v2t
print(f"\nStudent sentences (8+ words) across all v3 episodes: {tot}")
print(f"  accepted as tutor evidence by v1 (word overlap, first paragraphs): {old/tot:.1%}")
print(f"  accepted as tutor evidence by v2 (4-gram quote match, full messages): {new/tot:.1%}")
print(f"  of the v2 acceptances, sentences the student copied verbatim from the tutor: {echo/max(new,1):.0%}")
