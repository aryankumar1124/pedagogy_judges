// M3 step 4: builds m3/pedagogy_rubric_v1.docx from m3/pedagogy_rubric_v1.json (run build_rubric_doc.py first).
// Usage from the repo root: node m3/build_rubric_docx.js
const fs = require("fs");
const { Document, Packer, Paragraph, TextRun, Table, TableRow, TableCell, WidthType, ShadingType,
        HeadingLevel, LevelFormat, AlignmentType, BorderStyle } = require("docx");

const R = JSON.parse(fs.readFileSync("m3/pedagogy_rubric_v1.json", "utf8"));
const FONT = "Arial";
const W = 9360; // content width in DXA (US Letter, 1-inch margins)
const border = { style: BorderStyle.SINGLE, size: 4, color: "999999" };
const borders = { top: border, bottom: border, left: border, right: border };

const p = (text, opts = {}) => new Paragraph({ spacing: { after: 100 }, ...opts,
  children: Array.isArray(text) ? text : [new TextRun({ text, font: FONT, size: 22 })] });
const lead = (label, text) => p([new TextRun({ text: label + " ", bold: true, font: FONT, size: 22 }),
                                 new TextRun({ text, font: FONT, size: 22 })]);
const h = (text, level) => new Paragraph({ heading: level, children: [new TextRun({ text })] });
const bullet = (text) => new Paragraph({ numbering: { reference: "bullets", level: 0 }, spacing: { after: 60 },
  children: [new TextRun({ text, font: FONT, size: 22 })] });
const numbered = (text) => new Paragraph({ numbering: { reference: "numbers", level: 0 }, spacing: { after: 60 },
  children: [new TextRun({ text, font: FONT, size: 22 })] });

function table(header, rows, widths) {
  const cell = (text, w, head) => new TableCell({
    borders, width: { size: w, type: WidthType.DXA },
    shading: head ? { fill: "E7ECF2", type: ShadingType.CLEAR, color: "auto" } : undefined,
    margins: { top: 60, bottom: 60, left: 100, right: 100 },
    children: [new Paragraph({ children: [new TextRun({ text: String(text), bold: !!head, font: FONT, size: 20 })] })] });
  return new Table({ width: { size: W, type: WidthType.DXA }, columnWidths: widths,
    rows: [new TableRow({ tableHeader: true, children: header.map((t, i) => cell(t, widths[i], true)) }),
           ...rows.map(r => new TableRow({ children: r.map((t, i) => cell(t, widths[i], false)) }))] });
}

const kids = [
  new Paragraph({ heading: HeadingLevel.TITLE, children: [new TextRun({ text: "Pedagogy rubric v1" })] }),
  p(`Version ${R.version} · Owner: Aryan Kumar · Revised after Dr Saha\u2019s M3 review`),
  p("Implements plan Appendix A. Generated from rubrics/pedagogy_rubric_v1.py, the same source that feeds the "
    + "rating packets and the draft judge prompt. Frozen at M4 after the pilot. Constructed examples are illustrative "
    + "and are replaced or extended with task-grounded examples from the M3 problem bank and the pilot."),
  h("1. General rules", HeadingLevel.HEADING_1),
  ...R.general_rules.map(numbered),
  h("2. Factors", HeadingLevel.HEADING_1),
  p("For each factor: record applicability with a reason; score 1–5 only if Applicable; cite evidence by turn ID."),
];
R.factors.forEach((f, i) => {
  kids.push(h(`2.${i + 1} ${f.name} (${f.key})`, HeadingLevel.HEADING_2),
    lead("Definition.", f.definition), lead("Rationale.", f.rationale),
    lead("Evidence.", f.tutor_evidence_required ? "At least one tutor-turn quote required."
                                                 : "Tutor turns; student turns may be cited as context."),
    table(["Applicability", "When"], [["Applicable", f.applicable_when], ["Not applicable", f.not_applicable_when],
          ["Insufficient evidence", f.insufficient_evidence_when]], [2200, 7160]),
    p(""), lead("Do not reward.", f.do_not_reward), ...(f.scoring_note ? [lead("Scoring note.", f.scoring_note)] : []),
    table(["Score", "Anchor"], f.anchors.map(a => [a.score, a.text]), [900, 8460]),
    p(""), p([new TextRun({ text: "Boundary examples (constructed, illustrative)", bold: true, font: FONT, size: 22 })]),
    ...f.boundary_examples.map(b => bullet(`${b.boundary}: ${b.text}`)));
  if (f.real_examples.length) {
    kids.push(p([new TextRun({ text: "Examples from development transcripts (legacy v3; level describes the excerpt)", bold: true, font: FONT, size: 22 })]),
      ...f.real_examples.map(e => bullet(`${e.source} ${e.turn_id}, level ${e.level}: "${e.quote.replace(/\n/g, " / ")}" ${e.note}`)));
  }
});
kids.push(h("3. Critical error flags", HeadingLevel.HEADING_1),
  p("Recorded per episode as yes/no with the turn IDs where they occur. They stay visible beside the factor scores "
    + "and are never folded into them."),
  table(["Flag", "Definition", "Exclude"], R.critical_flags.map(c => [c.name, c.definition, c.exclude]),
        [2000, 4180, 3180]),
  h("4. Secondary measures", HeadingLevel.HEADING_1),
  ...R.secondary_measures.map(s => lead(`${s.name} (${s.values.join(" / ")}).`, s.definition)),
  h("5. Changes from the v2 rubric", HeadingLevel.HEADING_1), ...R.changes_from_v2.map(bullet),
  h("5a. Rubric change log", HeadingLevel.HEADING_1),
  ...R.change_log.flatMap(c => [lead(`${c.version} (${c.date}).`, c.reason), ...c.changes.map(bullet),
                                bullet(`Affected outputs: ${c.affected_outputs.join("; ")}`)]),
  h("6. Open points for Dr Saha (decided at M4)", HeadingLevel.HEADING_1),
  bullet("Thresholds for premature disclosure (two supported attempts) and persistent repetition (three consecutive "
         + "turns) are provisional and calibrated on the 18 pilot episodes."),
  bullet("Raters and judges see the labelled seeded misconception (needed for the diagnosis measure); it is task "
         + "material, not condition information."),
  bullet("Task-grounded anchor examples from the M3 problem bank replace the constructed ones before the freeze."),
  h("References", HeadingLevel.HEADING_1), ...R.references.map(r => p(r)));

const hs = (size) => ({ run: { font: FONT, size, bold: true }, paragraph: { spacing: { before: 240, after: 120 }, keepNext: true } });
const doc = new Document({
  styles: { default: { document: { run: { font: FONT, size: 22 } },
            title: { run: { font: FONT, size: 40, bold: true }, paragraph: { spacing: { before: 0, after: 160 }, keepNext: true } },
            heading1: hs(30), heading2: hs(25) } },
  numbering: { config: [
    { reference: "bullets", levels: [{ level: 0, format: LevelFormat.BULLET, text: "•", alignment: AlignmentType.LEFT,
      style: { paragraph: { indent: { left: 540, hanging: 270 } } } }] },
    { reference: "numbers", levels: [{ level: 0, format: LevelFormat.DECIMAL, text: "%1.", alignment: AlignmentType.LEFT,
      style: { paragraph: { indent: { left: 540, hanging: 360 } } } }] }] },
  sections: [{ properties: { page: { size: { width: 12240, height: 15840 },
               margin: { top: 1440, bottom: 1440, left: 1440, right: 1440 } } }, children: kids }],
});
Packer.toBuffer(doc).then(b => { fs.writeFileSync("m3/pedagogy_rubric_v1.docx", b); console.log("written m3/pedagogy_rubric_v1.docx"); });
