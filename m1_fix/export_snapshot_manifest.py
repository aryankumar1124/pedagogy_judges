"""
M1 step 6: export the Part 2 baseline snapshot manifest - every input and output
file with its SHA-256, so the baseline can be verified byte-for-byte.
Run from repo root:  python3 m1_fix/export_snapshot_manifest.py
"""
import csv, glob, hashlib, os
GROUPS = [
    ("input_raw_conversations", "swayam_pedagogy_v3/aryan_v3_handoff/raw/*.json"),
    ("input_original_judge_records", "swayam_pedagogy_v3/pedagogy_scored_episodes/*.json"),
    ("input_original_summary", "swayam_pedagogy_v3/pedagogy_scored_episodes_summary.json"),
    ("input_saved_rerun_attempts", "swayam_pedagogy_v3_fix1/rerun_attempts/*.json"),
    ("output_rerun_attempts_annotated", "swayam_pedagogy_v3_fix1/rerun_attempts_annotated/*.json"),
    ("output_corrected_episodes_v3_fix2", "swayam_pedagogy_v3_fix2/episodes/*.json"),
    ("previous_version_episodes_v3_fix1", "swayam_pedagogy_v3_fix1/episodes/*.json"),
    ("output_tables", "m1_fix/*.csv"),
    ("output_reports", "m1_fix/*.txt"), ("output_reports", "m1_fix/*.md"), ("output_reports", "m1_fix/traces/*.md"),
    ("code", "m1_fix/*.py"), ("code", "judges/*.py"), ("code", "utils/*.py"),
    ("code", "prompts/*.py"), ("code", "rubrics/*.py"), ("code", "tests/*.py"), ("code", "main.py"), ("code", "batch_run_v3.py"),
]
rows = []
for role, pat in GROUPS:
    for f in sorted(glob.glob(pat)):
        # the manifest itself, and the hand-signed review record (changes when each reviewer signs)
        if f.endswith(("baseline_snapshot_manifest.csv", "trace_review_record.md")): continue
        rows.append({"role": role, "path": f, "bytes": os.path.getsize(f),
                     "sha256": hashlib.sha256(open(f, "rb").read()).hexdigest()})
with open("m1_fix/baseline_snapshot_manifest.csv", "w", newline="") as fh:
    w = csv.DictWriter(fh, fieldnames=["role", "path", "bytes", "sha256"]); w.writeheader(); w.writerows(rows)
from collections import Counter
print(len(rows), "files", dict(Counter(r["role"] for r in rows)))
