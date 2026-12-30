"""
M4 step 3 (Aryan): builds the blinded correctness and pedagogy packets for the 18 pilot episodes from Swayam's exports.
Only exports with dataset_role == development_pilot are accepted, so pilot material never mixes with main-study or
held-out data. Output follows the plan's folder convention (development/ratings/...). The protected mapping goes to a
separate folder that is git-ignored (kept locally and in the backup, never shared with raters or the public repository).
    python3 m4/build_pilot_packets.py --exports <dir with the 18 pilot exports> [--seed 20261231]
"""
import argparse, glob, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from m3.build_rating_packets import build, check_blinding

OUT = "development/ratings/pilot_packets_v1"
PROTECTED = "development/ratings/_PROTECTED_pilot_mapping"
ROLE = "development_pilot"


def main(argv=None):
    ap = argparse.ArgumentParser(); ap.add_argument("--exports", required=True)
    ap.add_argument("--seed", type=int, default=20261231); ap.add_argument("--expected-count", type=int, default=18)
    ap.add_argument("--out", default=OUT); ap.add_argument("--protected", default=PROTECTED)
    a = ap.parse_args(argv)
    exports = [json.load(open(p)) for p in sorted(glob.glob(os.path.join(a.exports, "*.json")))]
    wrong = [e["dataset"]["episode_id"] for e in exports if e["dataset"]["dataset_role"] != ROLE]
    if wrong:
        sys.exit(f"refusing: {len(wrong)} exports are not dataset_role={ROLE}: {wrong[:5]}")
    if len(exports) != a.expected_count:
        sys.exit(f"refusing: found {len(exports)} pilot exports, expected {a.expected_count} (use --expected-count for the 6-episode demo)")
    if os.path.exists(os.path.join(a.protected, "mapping.csv")):
        sys.exit(f"refusing to overwrite an existing protected mapping in {a.protected}; build a new version folder instead")
    mapping, red = build(exports, a.out, a.seed, a.protected)
    bad = check_blinding(a.out)
    if bad:
        sys.exit(f"blinding problems: {bad[:5]}")
    print(f"{len(mapping)} items written to {a.out}; {red} model/provider names redacted; mapping in {a.protected}")


if __name__ == "__main__":
    main()
