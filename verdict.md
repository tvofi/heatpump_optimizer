Fix review: blocked 9e745e558d1de6b0989523405a26c223fd41c10e features-freeze: tests/features.py keeps the unlisted part B span and 106470 lines over the 104695 freeze, so required tests / fast (3.14) is red at this head

bus-nonce: 26789393b8a91c629aa531ac9660aacb

## Block

- This is the first round of review at this head. The review scope is full (no `--reviewed-head`).
- The block is on tests, not on paperwork. The part B checks (71 of them) live in the frozen `tests/features.py`. `dev/audit/harnesses/features_freeze.py --check` at the head prints `FEATURES FREEZE: REFUSED (2 refusal(s))`:
  - span: 'R10-DRAW-MAP-EVIDENCE part B: the power-response sweep and the ceiling evidence' is not listed in `tests/features_frozen_budgets.json`;
  - lines: 106470, above 104695.
- `tests / fast (3.14, 1/4)` (job 141155348613) fails `tests/entities.py` at this head with `5 of 2802 ENTITY CHECKS FAILED`, all of them the freeze checks (`ev/ci_fast_1of4_tail.txt`). `tests / fast (3.14)` is in the `merge_train.py owed-reds` set. A head that is red takes no `merge` verdict (C8).
- The body itself states that this stays red until part B moves to `tests/features_surface.py` after #3845. The same move is to bring the test the orchestrator's ruling owes: both floor paths, a sweep held and the settle anchor with no sweep.
- Unblocks when: the move lands on this branch (or the freeze manifest is raised through budget-raise-gate). The re-review is its delta. Every other result below carries to it while the `custom_components/` diff is unchanged.

## Findings

- Note: figure: the body's `## Mutation proof` says "Restored: the block passes, 70 checks". At this head the same block call prints `ALL 71 FEATURES BLOCK PASSED`. The 71st check is `744e6cb0e4`'s `_sweep_level` clamp pin, added after that figure was taken (`ev/partB_block_unmutated.out`). Carry: dismissed: a stale count in the body, corrected by the next body repair; no stage depends on it

## Evidence

- HEAD: the head I measured is `9e745e558d1de6b0989523405a26c223fd41c10e`, which is still the PR branch tip at verdict time. Merge base `83cb59373f`. `git diff <merge-base>...origin/main -- dev/governance/roles/` is empty, so the contract is current.
- Merge: `git merge-tree --write-tree origin/main <head>` exits 0. There is no conflict (`ev/merge_tree.out`).
- Mutation proof (step 1), carry 8: `draw_range.fold`'s `elif not sweep:` changed to `else:` takes the part B block from 71 passed to `5 of 71 FEATURES BLOCK FAILED`. The 5 checks that fail are the ones the body names (`ev/carry8_mutant_fold.out`). Restored, all 71 pass.
- Reviewer's own mutants (`ev/reviewer_mutants.py`, `ev/reviewer_mutants.out`). All are killed:
  - M1, `_hold_sweep` never forgets: 3 fail.
  - M2, `_map_inputs` ignores the held sweep floor: 2 fail.
  - M3, the sweep button's `_sweep=False`: 1 fails.
  - M4, `_sweep_tank_cold` never true: 2 fail.
  - M5, the [CE] 2 probe-before-fit branch dropped: 3 fail.
  - M6, the `SWEEP_MIN_LEVELS` guard off: 1 fails.
  - M7, the ceiling source always probe: 2 fail.
  - M8, the idle reading not sweep-excluded: 1 fails.
  - M9, `ceiling_frozen` guard forced true: it passes the part B block, but fails 1 of 19 in the D2-s3-09 block. The ledger pin `fold.GUARD_OFF.d042d302` is kept (`ev/m9_ceiling_frozen.txt`).
- Figures (steps 2, 3, 8), re-derived:
  - `m5_tankfall.py` at the base: `booked_kwh_unplanned_max=3.0160`, with long and short at 0.
  - `m5_tankfall.py` at the head: the same three figures, plus `booked_kwh_draw_then_charge_max=3.0160` and `unplanned_inputs_equal_draw_then_charge=True` (`ev/m5_tankfall_*.out`).
  - `draw_map_sweep.py` `night`: `routing window=4 idle=0 ceiling=1 sources=['sweep'] probe_since=None plan_night_window=9`, and `r17 ceiling_sample_kw=[3.2] row_drawn_mean_kw=[3.2000000000000006]` (`ev/draw_map_sweep_head.out`).
  - The finder's harness is "none named" in the packet. These harnesses are the fixer's and the round's committed ones.
- Claims (step 4): `env_drift.py --all` prints `NO UNCLAIMED DRIFT: 56 scenario(s) checked against origin/main` and `NO STALE FIXTURE: 56 committed fixture(s)`. The diff touches neither claim file (`ev/env_drift_all.out`).
- Versions (step 5): `VERSION`, `manifest.json`, `RELEASE_NOTES.md` and `tests/golden/` are untouched in the three-dot diff.
- Structure and archscore (step 14):
  - `tests/structure.py` prints `STRUCTURE RATCHET PASSED` with `module_excess_loc=21953`. That is a raise from 21590 under mandate 6893738184, with the reason in commit `85773b7c11`.
  - `score.py --diff origin/main` prints `Architecture score: dS +0.0006 IMPROVES`, with `coord_footprint 2533 -> 2532`, matching the body.
  - The raise's payments: the one extraction tried is reported as measured and reverted. I did not re-measure it. I found no further payment.
- Class (step 6): the body names no enumeration rule. It ports carries 5 to 9 from a fixed source diff and is not a class finding, so I read it as one-seam per carry.
- Actuator release (step 16): `_sweep_tank_cold` stands a sweep's pass down to hot water. It ends when the tank reaches the pump's start temperature, which the part B block drives at, above and with no tank reading (M4 kills two checks). The held sweep floor is released by the first pass that is not a sweep (M1 kills three checks).
- Carry (step 10): Carry 5 is in `dev/programme/rosters/wave-r11-groups.json` on `handoff/audit-r11-roster` (SHA in `ev/roster_branch_sha.txt`), group R11-OUTSIDE-HONEST-DHW-RUNS. It states the `draw_then_charge` arm as the null control to re-run at the stage's own merge base. `carry_audit` at the head: 2 items routed, 0 unrouted.
- CI on this head:
  - `merge_train.py classify ... --pr 3933` printed `WAIT 9e745e558d1de6b0989523405a26c223fd41c10e pending: gate red: none` on every run from 23:36Z to 00:12Z.
  - The live reds are `tests / fast (3.14, 1/4)` (the block), `tests / mutation`, `budget-raise-gate`, `gate` and `tests / nightly-status`.
  - `tests / mutation` reads `MUTATION TABLE REFUSED -- 1504 unpinned site(s) against 1392 ... 118 of them added by this diff`. The body answers it under `## Red checks` and `## Unpinned sites`, and the sites are in mutation-autofix's lane.
  - Still running: `tests / mutation-pins (1-12)` and `tests / closures`.
