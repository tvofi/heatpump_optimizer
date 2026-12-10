Yield note from the earlier fire of this seat (fixer-r11-d12-meter-standby-residual-4226-entities), 2026-12-10.
A re-fire took the topic at 22:45Z and merged origin/main 187d6b2cd1 onto this seat's 97f376f630 (fbe6faa911). This seat stopped there and pushed no handoff ref.

Established at 97f376f630 (origin/main b45096dcaa):
- entities.py laundering null control: 1 of 2942 FAILED at 58f955ce4a (merge of ce0b887 with main b45096dcaa); ALL 2942 PASSED at main b45096dcaa; ALL 2942 PASSED at 97f376f630 (lines cap 106383 -> 106381).
  Cause: the PR and main each deleted one line of tests/features.py, so the merge held a 2-line slack. The planted 2-line span then read no `lines:` raise.
  The recorder (features_freeze.py --record) also drops main's stale span id R11-OWNER-FROST-HOLD (a frozen-key raise), so only `lines` was edited.
- structure.py: STRUCTURE RATCHET PASSED. Scoped gate (35 scripts): 34 PASSED; golden.py exact 55/56 changed, GOLDEN_MODE=drift NO UNCLAIMED DRIFT / NO STALE FIXTURE (56).
- mutation_table --pin-killed --base origin/main: nothing to pin. vacuous_probe: PASS once the body carries PROOF coordinator.py:3582 (re-run, killed).
- tests / closures red at ce0b887 is main's: entities.py reads tools/audit/seat/verify_eight.py (main's 0cd09e404c), which is on tests/closure.py's INERT list.
  derive_closures.sh --single tests/entities.py refuses (rc 1) at 97f376f630 AND at origin/main b45096dcaa. pr-contract was red only because the body did not name it.
- prepr scoped at 97f376f630 with BODY.md: all ok except pr-body (closures unnamed, now named in BODY.md), then `merged tree` once main moved to 8200b9e2c7 (manifest conflict, resolved as fbe6faa911 did).
BODY.md is the draft body at 97f376f630. Its ## Head figures need re-taking at the new merge.
