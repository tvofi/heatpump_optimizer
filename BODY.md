R11-CARRY-LOOP-POLICY part 2 of 2: carries 5-9. Policy text; merges on the owner's approving review or under a mandate in force.

- Carry 7 (design-review.md): a `decision: owner` or `decision: orchestrator` point still open at `approve` is named on the verdict, and no fixer is dispatched before its ruling is quoted on that ref. Under the old text the item-7e48b773 instance (an owner decision routed in round 1, open at `approve`) dispatched a fixer with no ruling; under the new text it dispatches none.
- Carry 8 (finding-propagation.md, "What to write"): a carry asking for what a gate refuses (a failing test kept red) is an instruction against the contract (`CLAUDE.md`); the gate binds and the body reports the ask. The item-ab721197 instance (report failing tests, gate wants green) now has one reading: green gate, ask reported.
- Carry 9 (finding-propagation.md, "Where it goes"): a stage needing what only a handed-off, unmerged predecessor holds carries to that predecessor's roster group, never its frozen head, and takes it as `after:`. The item-0ad646f0 instance (P2's mutants file, roster carry 7) had no destination; it now has one.
- Carry 6 (#3369): recorded refusal of both the keying change and the vocabulary ruling, with the measurement, in `dev/audit/rca/R11-CARRY-UNTAUGHT-KEYING.md`; #3369 stays open as the drift signal, since closing it is what re-files it.
- Carry 5 (N-silent-stop barrier): not a seat's call. Re-measured at the base: `bugclasses.json` `N-silent-stop.status` is `detector`, `_rca.R10-RCA-ORCH-CONTINUITY.status` is `proposed` with `parts_missing` naming the off-host schedule as the owner's call. It stays pending the owner's choice of (A) the hourly scheduled cloud probe running `pulse.py --dump`, or (B) the hourly CI cron. Nothing built; the register stays `detector`.

Budgets paid, none raised: design-review.md cut a restated list of steps 1-6 and a quoted heading; finding-propagation.md cut three sentences that restated a rule stated elsewhere in the same file (the "importance threshold" line restates the opening rule; "Name a destination that exists" restates `carry_audit.py`'s refusal of a destination gone, stated under Enforcement; the scratch-copy sentence restates "both must receive it").

## Approval

Awaiting the owner's approving review, or an approval under a mandate in force: the diff changes `design-review.md` and `finding-propagation.md`.

## Head

Measured at `b66ae6d909b3d41a2c13b47c285c13bcdc09f218`, base `origin/main` `5b5d86ff383a44e8cb40b7a95c56aad619d40c66`, 2026-12-02T17:30Z.

`tools/pr/prepr.sh` with `PREPR_SKIP_CLOSURES=1` at this head refused one step, inherited from main and not this diff's: `machinery ratchet` `FAIL target nonproduction_merges 453 <= 430 + band 5`, which #4012 re-anchors. Every other step was clean; the text-only rerun after the body edit (`PREPR_SKIP_CODE=1`) exited 0.

## Mutation proof

n/a: no production or instrument line changes; the diff is policy prose and one RCA record. Carry 6's probe carries its own null control below.

## Null control

Carry 6's probe on the `v10.1.10` window, which holds a declared-family member, prints it (`mutation-survivor`), so its zeros on `v10.1.12` and `v10.1.14` are not the probe's blindness. Carries 7-9: each source instance replayed through the old text has no disposition (7: fixer dispatched without the ruling; 8: two readings; 9: no destination), and through the new text one, listed above.

## Figures

- untaught family row, `v10.1.10`/`v10.1.12`/`v10.1.14`..origin/main: 4 PRs / 11, 4 / 11, 3 / 13, all over threshold 3: `node tools/policy/policy_lint.mjs --stats --since <tag>`.
- untaught members in a declared family, same windows: 1 of 19, 0 of 17, 0 of 13: the enumerator in `dev/audit/rca/R11-CARRY-UNTAUGHT-KEYING.md` section 2 over those outputs.
- design-review.md 51 lines / ~774 tokens against caps 53 / 778; `.claude/rules/finding-propagation.md` 98 / ~1329 against 101 / 1336: `node tools/policy/policy_lint.mjs --budgets <file>`.
- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED.

## Red checks

none

## Forward-carry

- Carry 5, the N-silent-stop off-host barrier (A or B, `dev/audit/rca/R10-RCA-ORCH-CONTINUITY.md` section 6): pending the owner's ruling, nothing built (item 68d05f47). Carry: R11-CARRY-LOOP-POLICY

## Friction

none
