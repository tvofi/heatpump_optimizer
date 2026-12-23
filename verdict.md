Fix review: merge 28cae1ef670763ce53caef43dd3ec921cc6ff36d

Round 2, a delta review of 07d9785dececf3333f72b786e49b3eab377b85af..28cae1ef670763ce53caef43dd3ec921cc6ff36d, limited to the pin commits. No block on code, tests or harness.

RESULT ledger rows added since the reviewed head: 47; measured pin rows: 47; rows without exactly one pin: 0; pins without a row: 0.
RESULT files of the pull request that moved, besides those rows: none, except where `tests/features_model.py` was resolved against main.

## Prior findings

- Still open, unchanged: the local-time conversion of the return instant in `away.comfort_lookup` is unpinned, because the stub home runs in UTC. The delta touches neither that line nor its checks. A check with a non-UTC home would pin it. Carry: R11-SEAM-cycle-reporting
- Still open, unchanged: `supply_hold.tank_reason` and `boost._dhw_floor` compare a combi store with the raw tap minimum. Both predate this PR and lie outside its claim. Precondition for the later fix: convert with `dhw_store.store_temp_for_tap` and keep the separate tank unchanged. Carry: R11-OWNER-COOLING-AUTORETURN
- Resolved: the root-cause note. The body's Red checks section now names `gate` and `governance / env-matrix`.
- Not resolved, paperwork only: the first two notes below.

Note: carry-missing: the body leaves the between-cycles pin limit to R12-SEAM-cycle while its Forward-carry still reads none.
Note: class-rule: the body still names no enumeration rule; round 1 ran the issues' own rules and found every seam answered.
Note: stale-figure: the body quotes 171 manual plan, 336 model and 3254 entity checks. At this head they print 173, 337 and 3256, after main's additions. All pass.

## Evidence

The rows (`ev/ledger_cmp.py`, the reviewer's own, reading git objects). Two pin commits add rows and touch nothing else: 252e43f3 adds 46, 5c10d608 adds 1. Each row equals one row of a `pins/4857-07d9785d/*` ref in `killed_by`, `old` and `reason`. All twelve refs say status `measured`, head 07d9785d, and list no survivor. The 29 rows the PR deletes were already deleted at the reviewed head.

What else moved. I compared the PR's own patch, file by file, against each head's merge base (c2f41ca8 and 733cc7fc). Only `tests/features_model.py` differs. Its conflict in 3646cd39 keeps both appended blocks, main's first, and loses no check. The other merges in the range replay with no manual resolution. `VERSION`, the manifest, the notes and the goldens are untouched. The three budget rows still move only down, by 6, 6 and 4.

Replay at this head (`ev/pin_check.py`, the reviewer's own; `ev/pin_check.log`). Main changed `tests/manual_plan.py` and `tests/features_model.py` after the pins were measured, so I replayed all 17 rows those two scripts kill, plus one row each for `guard_pins`, `features_actuation`, `plan_view`, `typing_ruler` and `config_flow_steps`. All 22 were killed by the script the row names. The `manual_plan` null passes in the same kind of copy, and the other scripts pass on the unedited head. Failure counts differ in some rows because my counter reads FAIL lines and the table has its own rule.

Not replayed by their own killer: the four `tests/features.py` rows. My run of that script passed 900 s and I stopped the retry. One of them, `_planned_duty` GUARD_OFF, is killed at this head by `tests/manual_plan.py`, the script the body names. The other three, and the remaining 21 rows I did not replay, rest on their shards' measurement at 07d9785d. The PR's `mutation` lane had not run at this head when I last looked.

Head checks: `manual_plan` 173, `features_model` 337, `guard_pins` 615, `config_flow_steps` 1041, `features_actuation` 207, `entities` 3256 and `typing_ruler` 12 pass; `plan_view` and `structure` pass. `env_drift --all` against 733cc7fc: no unclaimed drift, 57 scenarios. A merge onto main 733cc7fc is clean. The production mutants and finders' harnesses of round 1 were not re-run: the PR's production diff is the same.

## The named reds

- corpus-mirror self-test: exits 0 at this head (119 s). The PR changes nothing under `tools/`. Intermittent on the evidence of both rounds, and not caused by this PR; the cause is not established.
- `governance / env-matrix`: not reproduced. `policy_lint.mjs` without arguments, the row that failed, exits 0 twice at this head. The GitHub re-run is still owed before merge.
- `tests / mutation`: the 47 pins it asked for are now in the ledger. Its run at this head is still owed before merge.

When I last read them, `prelude` and `gate` were still running at this head, `arch-score` and `budget-raise-gate` had passed, and no check was red. No stand-in result for this head was published.

## The head moved during the review

The pull request's head is now 353959a2278ff5e0f3d51c3452cc728888b84483, one automatic merge of main by github-actions[bot]. `review_carry.py` prints `CARRY` from the reviewed head to it (`ev/review_carry.log`). Nothing above was measured at that head.
