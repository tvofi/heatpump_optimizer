Fix review: blocked a0fafb8ac1c452fdc97aed30d98113869cb00ebe tooling: check_scopes.py refuses the head, tools/policy/platform_antigravity.md belongs to no part of the D6 scope table
pending-ci: gate

## The block

- Block: dev/audit/config/scopes.json, D6. `check_scopes.py --ref` on this head ends "FAIL D6 ... classified in neither universe nor static: tools/policy/platform_antigravity.md". The file is new in this batch (8d8c15c1, platform-rules), and the table came with batch F, so neither side was red alone. The file is a source both generators read, so it is measured, not static: add `tools/policy/*.md` to D6's `universe` and to a seat with room under the cap of 4500 (s3 has 3367, s9 has 3562), then run the check again.
  Carry: dismissed: repaired in this batch

## The rest is right

- The three joins since 25e21cba (bf4db539, batch F at 551f4b02, F's repair here) each equal the automatic merge exactly. In tests/case_closures.json every case is as one parent has it or as both have it together, and no name is lost.
- What `probe/pre-batch-tools2-25e21cba-local` and `probe/pre-archscore-c15-time-bf4db539-local` say carries over: no production file differs from batch F.
- No budget is above main or above batch F. No anchor is both a listed survivor and a ledger record.

## Findings

- Note: the box at 25e21cba shows the wave-script step red, "every DRIVEN entry has its script: web-decomp-stage.js". The check is restored from main and still drives the script this batch deletes; the head's own copy passes, 329 checks. The body must name that red and its cause.
  Carry: dismissed: paperwork, asked of the batch owner

## Still owed before the merge

- tests/arch_score.py on a box at bf4db539 or later with the same score tool: its last box was ended from outside before that script ran.
  Carry: dismissed: a condition of the merge, not of the code
- The closures check, and the owner's approving review for the code-owned files.
  Carry: dismissed: a condition of the merge, not of the code
