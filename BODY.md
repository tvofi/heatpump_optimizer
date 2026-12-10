This is the permanent countermeasure for the recurring `governance / instrument-self-tests` red (owner order 2026-12-09). The full analysis is `dev/audit/rca/instrument-selftest-main-red.md`.

The cause is a semantic merge race. A D5 seat's `text_ledger` units are a sum over every file the seat holds. Two pull requests can each fit under `ledger.max_units` and still exceed it once merged. `check_scopes.py --self-test`'s live arms and `owner_only_channel.py`'s `SCOPES null` arm checked that sum against the committed cap on every head, so the red landed on `main` and on every later pull request, and no diff owned it. That happened eight times in 14 days, two of them on `main`. Process state (c).

The fix removes the race instead of detecting it earlier:
- `--self-test` reads `hermetic_caps()`: each cap becomes the dimension's largest seat at the tree plus one.
- Three arms check the cap at its boundary instead: a D5 seat exactly at its cap passes, a cap one under its largest seat refuses that seat by name, and the hermetic copy differs from the committed table only in `max_units`.
- The `SCOPES` arm lifts the caps, which it does not test.
- The committed cap is still read by the default invocation that `audit-find.js` Prepare runs at the round's baseline, which is where the re-cut rule places the repair.

## Head

`b7d260ca0ba9cc74d3634d6b1aa11d9de5108809`

## Mutation proof

- Delete the line `committed, scopes = scopes, hermetic_caps(scopes, tree, units)`; that is the shape `origin/main` ships. `check_scopes.py --self-test --repo .` at `84b68dc994` then prints `SELF-TEST FAILED` on `null control: the live D5 and D6 pass the cap and the line`, `the verdict's plant in .claude/workflows/ is a D5 unit`, `the default verdict passes the live scopes` and `the default invocation exits 0 on the live scopes` (local run, and CI job 148695864973).
- Over the two-branch merge, `dev/audit/rca/instrument-selftest-main-red/race_demo.py` shows the old shape failing at M `037b184326` and at `84b68dc994` with `over ledger.max_units 4500: s10 holds 4506 units`, while the new shape passes there.

## Null control

- At A `9a08a4a37f`, at B `13f1e3326b` and at the hotfix re-cut `c1a4f2e18e`, both shapes pass (`race_demo.out`).
- The new self-test at `84b68dc994` prints `SELF-TEST passed (every perturbed scope refused)` with rc 0, including `D5 at its cap True, one under refuses s10 True`. So the cap arms do not pass by skipping.

## Figures

none

## Red checks

none expected. On a base without the re-cut, `instrument-self-tests` goes green from this head's own change.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
