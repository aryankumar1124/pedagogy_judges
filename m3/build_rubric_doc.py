"""M3 step 4: writes m3/pedagogy_rubric_v1.md and m3/pedagogy_rubric_v1.json from rubrics/pedagogy_rubric_v1.py.
Then builds m3/pedagogy_rubric_v1.docx with m3/build_rubric_docx.js (node, `docx` package) and removes the ZIP's
folder entries (Word has refused files that contain them when opened through cloud co-editing). Run from the repo root:
    python3 m3/build_rubric_doc.py
"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import rubrics.pedagogy_rubric_v1 as R
from m3.legacy_mock_export import export_legacy_episode

# every real excerpt must be an exact substring of the cited turn in the original legacy data
for fk, exs in R.REAL_EXAMPLES.items():
    assert fk in R.FACTORS, fk
    for ex in exs:
        run, ep = R.DEV_SOURCES[ex["source"]].split("/")
        turn = next(t for t in export_legacy_episode(run, ep)["turns"] if t["turn_id"] == ex["turn_id"])
        assert ex["quote"] in turn["text"], f"{fk} {ex['source']} {ex['turn_id']}: quote not found verbatim"

doc = {
    "version": R.RUBRIC_VERSION,
    "general_rules": R.GENERAL_RULES,
    "applicability": R.APPLICABILITY,
    "factors": [{"key": k, **{f: v for f, v in d.items() if f != "anchors"},
                 "anchors": [{"score": s, "text": t} for s, t in d["anchors"].items()],
                 "boundary_examples": [{"boundary": b, "text": t} for b, t in d["boundary_examples"]],
                 "real_examples": [{k: v for k, v in ex.items()} for ex in R.REAL_EXAMPLES.get(k, [])]}
                for k, d in R.FACTORS.items()],
    "critical_flags": [{"key": k, **d} for k, d in R.CRITICAL_FLAGS.items()],
    "secondary_measures": [{"key": k, **d} for k, d in R.SECONDARY_MEASURES.items()],
    "changes_from_v2": R.CHANGES_FROM_V2,
    "change_log": R.CHANGE_LOG,
    "references": R.REFERENCES,
}
json.dump(doc, open("m3/pedagogy_rubric_v1.json", "w"), indent=1, ensure_ascii=False)

L = ["# Pedagogy rubric v1.1 (revised after the M3 review)", "",
     f"Version `{R.RUBRIC_VERSION}` · Owner: Aryan Kumar · Generated from `rubrics/pedagogy_rubric_v1.py` "
     "(the same source feeds the rating packets and the draft judge prompt). Implements plan Appendix A. "
     "Frozen at M4 after the pilot; constructed examples are illustrative and are replaced or extended with "
     "task-grounded examples from the M3 problem bank and the pilot.", "",
     "## 1. General rules", ""]
L += [f"{i}. {r}" for i, r in enumerate(R.GENERAL_RULES, 1)]
L += ["", "## 2. Factors", "",
      "For each factor: record applicability with a reason; score 1-5 only if Applicable; cite evidence by turn ID.", ""]
for i, (k, f) in enumerate(R.FACTORS.items(), 1):
    L += [f"### 2.{i} {f['name']} (`{k}`)", "",
          f"**Definition.** {f['definition']}", "",
          f"**Rationale.** {f['rationale']}", "",
          f"**Evidence.** {'At least one tutor-turn quote required.' if f['tutor_evidence_required'] else 'Tutor turns; student turns may be cited as context.'}", "",
          "| Applicability | When |", "|---|---|",
          f"| Applicable | {f['applicable_when']} |",
          f"| Not applicable | {f['not_applicable_when']} |",
          f"| Insufficient evidence | {f['insufficient_evidence_when']} |", "",
          f"**Do not reward.** {f['do_not_reward']}", ""] + ([f"**Scoring note.** {f['scoring_note']}", ""] if f.get("scoring_note") else []) + [
          
          "| Score | Anchor |", "|---|---|"]
    L += [f"| {s} | {t} |" for s, t in f["anchors"].items()]
    L += ["", "**Boundary examples** (constructed, illustrative)", ""] + [f"- *{b}.* {t}" for b, t in f["boundary_examples"]] + [""]
    if R.REAL_EXAMPLES.get(k):
        L += ["**Examples from development transcripts** (legacy v3; level describes the excerpt)", ""]
        for ex in R.REAL_EXAMPLES[k]:
            q = ex["quote"].replace("\n", " / ")
            L += [f"- *{ex['source']} {ex['turn_id']}, level {ex['level']}.* \"{q}\" {ex['note']}"]
        L += [""]
L += ["## 3. Critical error flags", "",
      "Recorded per episode as yes/no with the turn IDs where they occur. They stay visible beside the factor "
      "scores and are never folded into them.", "", "| Flag | Definition | Exclude |", "|---|---|---|"]
L += [f"| {d['name']} (`{k}`) | {d['definition']} | {d['exclude']} |" for k, d in R.CRITICAL_FLAGS.items()]
L += ["", "## 4. Secondary measures", ""]
L += [f"- **{d['name']}** (`{k}`; {' / '.join(d['values'])}). {d['definition']}" for k, d in R.SECONDARY_MEASURES.items()]
L += ["", "## 5. Changes from the v2 rubric", ""] + [f"- {c}" for c in R.CHANGES_FROM_V2]
L += ["", "## 5a. Rubric change log", ""]
for c in R.CHANGE_LOG:
    L += [f"**{c['version']}** ({c['date']}): {c['reason']}", ""] + [f"- {x}" for x in c["changes"]] + \
         [f"- Affected outputs: {'; '.join(c['affected_outputs'])}", ""]
L += ["", "## 6. Open points for Dr Saha (decided at M4)", "",
      "- Thresholds for premature disclosure (two supported attempts) and persistent repetition (three consecutive "
      "turns) are provisional and calibrated on the 18 pilot episodes.",
      "- Raters and judges see the labelled seeded misconception (needed for the diagnosis measure); it is task "
      "material, not condition information.",
      "- Task-grounded anchor examples from the M3 problem bank replace the constructed ones before the freeze.", "",
      "## References", ""] + [f"- {r}" for r in R.REFERENCES]
open("m3/pedagogy_rubric_v1.md", "w").write("\n".join(L) + "\n")
CL = ["# Rubric change log", "", "Generated from `rubrics/pedagogy_rubric_v1.py` (CHANGE_LOG). Plan Appendix B: every "
      "rubric change is recorded with the outputs it affects. M4 pilot changes are appended here before the freeze.", ""]
for c in R.CHANGE_LOG:
    CL += [f"## {c['version']} ({c['date']})", "", f"Reason: {c['reason']}", ""] + [f"- {x}" for x in c["changes"]] + \
          ["", f"Affected outputs: {'; '.join(c['affected_outputs'])}", ""]
open("m3/rubric_change_log.md", "w").write("\n".join(CL))
print("written m3/pedagogy_rubric_v1.md and .json")

import io, subprocess, zipfile
subprocess.run(["node", "m3/build_rubric_docx.js"], check=True)
src = "m3/pedagogy_rubric_v1.docx"
zin = zipfile.ZipFile(io.BytesIO(open(src, "rb").read())); buf = io.BytesIO()
with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zout:
    for item in zin.infolist():
        if not item.filename.endswith("/"):
            zout.writestr(item, zin.read(item.filename))
open(src, "wb").write(buf.getvalue())
print("removed ZIP folder entries from", src)
