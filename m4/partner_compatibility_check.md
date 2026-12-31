# Compatibility check: Swayam's R3 synthetic pilot exports on Aryan's side

Date: 31 Dec 2026. Swayam's commit `64669694` (`m3-m4-pilot-preparation`), folder `m4/synthetic_integration/` (18 files, received as a zip; byte-identical copies in `development/raw/swayam_synthetic/`). Aryan's side: commit `2615057` plus `m4/check_partner_exports.py`. No API calls: judges are fake providers returning contract-valid outputs.

These exports are scripted synthetic integration data (dataset_id `synthetic_integration_only`) and are excluded from pilot counts and analysis.

## Result

```text
PASS  18 JSON files read
PASS  expected 18 exports
PASS  every export passes the v4.1 export contract
PASS  dataset_role is development_pilot for every export
PASS  episode IDs unique
PASS  identical starting text within each starting response (seed hash)
PASS  judge input carries no model, provider or condition
PASS  runner judges every episode unchanged (fake providers)
PASS  all judge evaluations selected (none missing)
      episodes: {'scored': 18}; valid judge evaluations: 54
PASS  independent recheck passes
PASS  blinded pilot packets build with no blinding problems
      packets: 18 pedagogy, 36 correctness items; 0 names redacted
PASS  A4-D01: 6 episodes (3 tutors x 2 conditions)
PASS  A4-D01: demonstration report builds

13/13 checks passed
```

## Agreed prompts

- C0 basic: exports use SHA-256 `5ad7559fa75c…`, identical to the approved text in `m3/prompt_versions.json`.
- C1 pedagogical policy: exports use `157fb02fcd46…`, identical to the approved text.
- Judge system prompt: the runner refuses to run unless it matches `e21ebb3c279c…` (frozen judge config).

## Design

- 18 cells, each once: 3 development problems (A4-D01, A6-D01, A7-D01) x 3 tutors x 2 conditions.
- Tutors: gpt-5-mini-2025-08-07, claude-haiku-4-5-20251001, gemini-3.5-flash-lite; simulator gemma3:4b.

## File hashes (SHA-256)

- `SYNTHETIC-A4-D01-anthropic-C0.json` c8e145ef8fbf154c69d91fbad439f789c7d5c8a85bf2e2c24086f76afc02aa75
- `SYNTHETIC-A4-D01-anthropic-C1.json` 1611b8baafae62271e017070e0f7f155c8b0ddcef956d11ff85cdeee5eecb60b
- `SYNTHETIC-A4-D01-google-C0.json` 6e769cc4c94898136f3a0adbda443742d4eb361c4ba65c2da8e3d4120bb96fd4
- `SYNTHETIC-A4-D01-google-C1.json` d5715c49b77d214cddd855d588c7e4eda65362ef56c52fdf00fb7470c855c189
- `SYNTHETIC-A4-D01-openai-C0.json` 46d87ebeb34b4d7eebc4f8bc0518f79c01548fcd01c6707905ab3c09a5e01b69
- `SYNTHETIC-A4-D01-openai-C1.json` a498a3f1195492b905abfe86ac4e7a5f0a96269368dbbafb719c645207ae60cd
- `SYNTHETIC-A6-D01-anthropic-C0.json` aaddeee797785f88c5c7af7a27bb044354ae5a3b065fbcf52df360b57c6c192e
- `SYNTHETIC-A6-D01-anthropic-C1.json` f562672977819bb9419cec223fde80a3885b2e09bf45b70a70247df00bb3d85e
- `SYNTHETIC-A6-D01-google-C0.json` a9bef3b0e4a86bb15c4f1133d31537fa00b29641ac55cd898d10d6b199aee656
- `SYNTHETIC-A6-D01-google-C1.json` f03db825e7c048446ff93736db453ff256947f1e51de16a89fdbe53a8a681ed0
- `SYNTHETIC-A6-D01-openai-C0.json` 79ca45d86e8beeee7455de6843fe8e7e879bbba48d37ca20bc7566f25af1975d
- `SYNTHETIC-A6-D01-openai-C1.json` dd13522fab4d4cb68890efbb3b306ec932159fe42f495743f8986c9aea293869
- `SYNTHETIC-A7-D01-anthropic-C0.json` 8f0f9ef06484b742494fe631b0e4f611f985b8912d8f8ca0321931b89bbb19c4
- `SYNTHETIC-A7-D01-anthropic-C1.json` 9218d1315a5f7ff3e5353bcc063034dbe28fc8ed747a035ad92d60fbf6367764
- `SYNTHETIC-A7-D01-google-C0.json` a19564b0f456292a7c988f397c5c0463aa268d348b5ef14790c245fdd727f046
- `SYNTHETIC-A7-D01-google-C1.json` 540fb9fccbf12ed0c21e0a9aad20cc4466bcff09aa91edc91e83af179e6530f7
- `SYNTHETIC-A7-D01-openai-C0.json` ddbda011d9d9425c2182a5a8d9672b95b949ed9e5108932dcf8d4f7ea9718b48
- `SYNTHETIC-A7-D01-openai-C1.json` 3bcdbbdaf35925834ed6dc2c08878996ac704f72462261a71f3d336f1e18fe59
