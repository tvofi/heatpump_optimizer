This re-cuts the D5 and D6 finder seats so that each holds at most `ledger.max_units` 4500 text units. At the committed `dev/audit/config/scopes.json`, `tools/audit/check_scopes.py` exits 1 because five seats are over the cap. `audit-find.js` then refuses round 12 at its baseline whatever else is ready (round-12 parallel-finders study, blocker 6).

The fix moves whole globs between existing seats and adds no seat, so `.claude/workflows/audit-find.js` BOXES and `tools/policy/check-wave-script.mjs` are unchanged. The moves are produced by `dev/audit/rounds/round12/finder-cut/resplit.py` (on `handoff/r12-finder-cut`) and re-run on main after the round-11 stamp, because the round-11 tail moves the units:

- D5: tools/pr/** s5->s10; tests/features_*, tools/audit/{archscore,round4}/**, tools/release/** s8->s2.
- D11: M4+M5 spread over all three seats by tool family (s1 tools/audit/**, s2 tools/{pr,ci,plan,policy,release}/**, s3 rest). In round 11, D11-s3 held both steps alone and reached 66 of 229 rows (its REPORT.json coverage), finishing inside its window.
- D6: RELEASE_NOTES.md s1->s8; docs/index.html s1->s9; dev/governance briefs s2->s7; package *.py split from s3 to s6 ({_..p}) and s11 ({q..z}).

## Head

<fill: the head sha after re-running resplit.py on main past the round-11 stamp>

## Mutation proof

Revert any one move and `check_scopes.py` goes red on that seat's `over ledger.max_units 4500` line. At b29766d502 the committed scopes print D5 s5 4555, D5 s8 5021, D6 s1 4766, D6 s2 5055 and D6 s3 5190.

## Null control

At b29766d502 with the committed scopes, `python3 -I tools/audit/check_scopes.py --repo . --ref HEAD` gives rc 1 on the five seats above. With this file (`--scopes`), it gives rc 0, and every other dimension row is unchanged.

## Figures

- `python3 -I tools/audit/check_scopes.py --repo . --ref <head>`
- `python3 -I dev/audit/rounds/round12/finder-cut/glob_units.py --repo . --ref <head>`: the highest seats at b29766d502 are D5-s9 4460, D5-s7 4456 and D6-s11 4331.

## Red checks

none

## Forward-carry

D5-s7 (`tests/features.py`, one file) and D5-s9 (`rest`) cannot be re-cut by moving globs. If either one passes 4500, the cut is a file-axis split or a new seat, and a new seat is an `audit-find.js` BOXES change. Carry: owner decision card R12-PREP-C5.

## Friction

none

## Contribution licence

- [ ] I certify the three points of the contributing guide's licence section.
Third-party: `none`
