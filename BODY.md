R11-SEAM-learners part 2 of 3: carries 5-9. Carries 6-9 port draw-map part B (archive/handoff/r10-draw-map-evidence-b 8c1508d9c1, its own diff cc335482ae..59cbdccb57) onto main: the power-response sweep armed only by its own button (owner ruling S1, flat price allowed), the ceiling row's source cell, the probe-only clock reader `DrawRange.probe_since` (r14), and the ceiling probe armed ahead of an unconverged fit where the pump's top is unlearned (S3, [CE] 2). Carry 5's measurement and its destination are under `## Forward-carry`.

Port conflicts resolved against main: the press is `arm_system_identification(sweep=...)`, synchronous and answering its refusal (D10-s1-02), so the sweep button reuses the system-identification button's press through a class flag instead of its own; `SystemIdentification.arm` keeps ADR-003's keyword-only `enabled` beside part B's `sweep`; the ceiling store's cells keep their whole-row refusal (`_DRAW_ROW`), the third cell included; `fold` keeps `ceiling_frozen` (D2-s3-09) around the sourced `observe_ceiling`; `_map_inputs` keeps main's high-limit top with part B's held sweep floor.

By carry:
- Carry 5: the m5_tankfall harness gains the `draw_then_charge` null arm; the measurement and its destination are under `## Forward-carry`.
- Carry 6: [CE] 2 built: `sysid.armable` arms the ceiling probe ahead of an unconverged fit where the store holds no learned top and the probe's clock allows, its armed result naming why (the part B block's [CE] 2 checks).
- Carry 7: owner rulings S1 and S3 built: the sweep arms on a flat price, its armed reason the upper cost bound (levels x 30 minutes x band top) and the metered energy in `last_sweep`; the probe-only clock reader is `DrawRange.probe_since` (r14), the learned-top lapse and the solve band keep `ceiling_since`.
- Carry 8: the routing invariant lives in `draw_range.fold` (`elif not sweep`), and its null mutant fails five checks (`## Mutation proof`).
- Carry 9: the r17 comparison is the `night` arm's `r17` row of `dev/audit/harnesses/draw_map_sweep.py` (`## Figures`).

Repair of the `tests / mutation` red at `d70f2ef0` (topic r11-repair-3933): one killing check for the two `_sweep_level` clamps no check drove, and a merge of origin/main, whose `pump_arbiter.py` conflict with R11-OWNER-STEP-KICK is resolved below.

## Head

`86b067aff91fffab57f027cc1f9537e4c9e08be8`, measured 2026-11-28T20:12Z against origin/main `b0a4ae22dee63f1cd7a93e14f299e21f4df8e5ba` (committed 2026-11-28T19:14Z). It is five commits on the PR's head `d70f2ef0fa388566e9eea3e880cb32aab8269595`:

- `744e6cb0e4`: the killing check, `tests/features.py` part B block (`_sw_level_at`).
- `0ce87b3d62`: merges origin/main `b0a4ae22de`. `git merge-tree --write-tree origin/main 744e6cb0e4` reported a content conflict in `custom_components/heatpump_optimizer/pump_arbiter.py` (12 hunks) and a rename/delete in the ledger. Resolution: main's R11-OWNER-STEP-KICK settle record (`settle: flow_anchor.Served`) and this branch's held sweep floor (`sweep_floor_c`) both reach the space floor; both keyword arguments are kept through `_space_target`, `_flow_target` and `_map_inputs`, both `ArbiterState` fields and both pass hooks (`_hold_sweep`, `_note_served`). In `_map_inputs` a held sweep floor is used as is, otherwise main's `min(live, anchored)` floor. They never apply together: main's `_settle` returns `None` while an experiment commands the level (its I6). The ledger pin main moved to `_settle RETURN_DEL b4b71bc2` is kept, since its line is in the merged tree. The ledger merge driver resolved `tests/structure_budgets.json` (`module_excess_loc` main plus both deltas), `tests/closures.json` and the D6 register.
- `9d6d41c2db`: pays the resolution's lines back (`module_excess_loc` under the merged budget). The floor-on-an-inlet expression main inlined and part B's `_live_floor_c` both computed is one function, `_floor_on_c`; the wrapper is removed and its two callers read `_floor_on_c(inp, _flow_inlet_c(inp))`. It also removes main's `_space_target RETURN_DEL 4dd771a4` pin, whose line the merge rewrote.
- `72d00505bf`: records that gain, `module_excess_loc` 21955 -> 21953, `recorded_at` origin/main `b0a4ae22de` (`tests/structure.py --record`).
- `86b067aff9`: merges `14e863e095`, the tip an earlier repair seat left on `handoff/r11-repair-3933` (a merge of origin/main into an older head of this PR), so the return ref moves fast-forward. Its tree equals `72d00505bf`'s (`git rev-parse HEAD^{tree}` at both), so every figure here measures this head.

Earlier heads of this PR (`433dc17553` and before) are described in the PR's history; nothing in them changed here.

## Mutation proof

The two sites no check drove at `d70f2ef0`, `sysid._sweep_level`'s level-index clamps (`index = min(max(round(elapsed / CYCLE_HOURS) - 1, 0), len(levels) - 1)`), mutated with `tools/audit/seat/mutant_run.py --root <tree> --spec <spec> --cmd "python3 tools/audit/seat/features_block.py --prelude 'exec(open(\"<prelude>\").read())' 'R.section(\"R10-DRAW-MAP-EVIDENCE part B' 'R.section(\"Room history and the identifiability report\")'"`. The spec holds the two `CLAMP_DROP` edits `mutation_table.py` generates for that line: `sweep_level_index_upper` (the `min` dropped) and `sweep_level_index_lower` (the `max` dropped). The prelude is `features_block.py --emit-prelude` on the same block at the same tree. At the head both print `KILLED`, after `SURVIVED NULL`. Each fails exactly one check, the new one:
- a sweep's level index is clamped at both ends of its run: a pass at or minutes into the step, before the first boundary, holds the first level (not the last), and a tick landing a cycle or more past the last level holds the last one, still running, rather than indexing past the levels

The upper mutant raises `IndexError` on the tick 3 and 9 cycles in, and the lower one holds the last level (2.5 kW) at 0 h and 0.1 h. Restored, the block passes 71 checks.

Carry 8's null mutant, `draw_range.fold`'s sweep exclusion `elif not sweep:` turned to `else:`, still fails the five part B routing checks the earlier body named: the routing invariant, the band-top ceiling evidence, the flag being the interval's, where the night's draws went, and the window null.

## Null control

At `d70f2ef0fa` the same `mutant_run.py` call (its own `--root`, prelude emitted from that tree) prints `SURVIVED NULL`, then `SURVIVED sweep_level_index_upper` and `SURVIVED sweep_level_index_lower`: no check in the part B block, the R10-CEILING-PROBE block or anywhere else in `features.py` drove either clamp. At the head both are `KILLED`.

## Figures

- Head `86b067aff9` (tree of `72d00505bf`); origin/main `b0a4ae22de`; measured 2026-11-28T20:12Z.
- Added unpinned sites: `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --scope changed --base origin/main --max 0` lists each `ADDED UNPINNED` site (the rule: a ratcheted operator site on a line this diff adds, with no `killed_by` or `survivor_triage` disposition). Every one is driven against `features.py` blocks: each site's own mutant, as `mutation_table.py --pin-killed` generates it, written into the tree, then the block run by `features_block.py`, then restored. At the head the part B block kills every site but `sysid.py:1964 CLAMP_DROP`, and the R10-CEILING-PROBE block kills that one. That block also killed it at the base, as the pin this PR's diff deleted (`SystemIdentification._begin_step_phase CLAMP_DROP b1d752e0`) records. At `d70f2ef0` the same drive left exactly the two `sysid.py:1618 CLAMP_DROP*2` mutants alive in both blocks. The site list is `## Unpinned sites`.
- `PYTHONPATH=tests/hastub python3 tests/features.py` at the merged tree: rc 0, every check passed.
- `PYTHONPATH=tests/hastub python3 tests/structure.py`: passes; `module_excess_loc` is recorded down two lines below the merged budget (main plus both deltas).
- `python3 tools/audit/archscore/score.py --diff origin/main`: see `## Architecture score`.
- Scope: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir $D` prints `MODE: SCOPED`. Of what `scope.run` names, `tests/features.py`, `tests/structure.py` and `tests/entities.py` were run at the merged tree. `entities.py` fails the features freeze (`## Red checks`) and passes its other checks; the rest is left to CI.
- `tools/pr/prepr.sh` with `PREPR_SKIP_CLOSURES=1`: its result line is the receipt for the head named under `## Head`.

## Architecture score

Architecture score: dS +0.0006 IMPROVES (`coord_footprint` down by one: the experiment's override action is built in `sysid.override_action`, not inline in the coordinator; unchanged by the merge resolution).

## Raise justification

`module_excess_loc` rises by the lines part B adds to `sysid.py` and `pump_arbiter.py`, both past `MODULE_LOC_LIMIT` at the base; `draw_range.py`, under it, costs nothing. Raised under mandate 6893738184 (scope all, in force until 2026-12-15); the reason is in the re-record commit's message. After the merge, the ledger driver's value (main plus both deltas) is recorded two lines down by this head's resolution payment.

Architecture score: dS +0.0006 IMPROVES (the port with the raise, `score.py --diff origin/main`).

Payments tried: four, one measured and reverted; each below.
- the sweep's levels, constants and arm refusal moved to a new pure module beside `sysid.py`: dS +0.0006, unchanged from the port, 40 of the lines paid, and `unloaded_package_imports` rose by one; reverted. The rest of the sweep (`sweep_level_count`, `_begin_bounded`, `_sweep_level`, `sweep_hold_reason`, `_may_start`) reads the experiment's phase, comfort predictor and `_finish`, so moving it reads `sysid` privates across a module boundary: a mechanical split, refused by `fixer.md` step 17.
- `pump_arbiter.py`'s additions (the held sweep floor, the experiment's duty, `sweep_band_k`) are the actuator write's own: the write's module owns them.
- no dead code in either module's touched spans was found to delete; the port itself shares `_whole_bound` between the probe and the sweep and folds the night-window and price tests of `conditions_met` into `_hour_price_refusal`, which the sweep's level boundary also reads.
- the merge resolution: the floor-on-an-inlet expression main inlined and part B's `_live_floor_c` computed is one function, `_floor_on_c`, and the wrapper is gone (`module_excess_loc` 21964 -> 21953 at the merged tree, under main's 21955 by two).

## Red checks

Red at `d70f2ef0` (run 46171699689 and the pull-request-target run 46171701088); this head has run no CI yet (a handoff ref runs no job).

- `tests / mutation`: `MUTATION TABLE REFUSED`, 118 unpinned sites this diff adds. At this head every added site is killed by a `features.py` check (`## Figures`); the two no check drove are killed by this repair's new check. The `killed_by` records are `mutation-autofix`'s (`ci-autofix.md`: once the pull request exists, a `tests / mutation` refusal waits for the bot's commit and is not duplicated). Its `mutation-pins` shards were still running on `d70f2ef0` when this was measured. A local `--pin-killed` was started and stopped: one `features.py` run is 869 s here, so the 120 mutants over the driver net do not fit a seat. Cheaper detector: `prepr.sh`'s unpinned-sites step and `ci_predict.py` already name every site before the handoff; none exists for the pins themselves, which only a driver run records.
- `tests / fast (3.14)` (shard 1/4): `tests/entities.py` fails the features freeze (`dev/audit/harnesses/features_freeze.py --check`, merged to main by #3940 and on this PR's base `a59a1b0d9a`). Two refusals: the part B section is a span `tests/features_frozen_budgets.json` does not list, and `tests/features.py` (106163 lines at `d70f2ef0`) is above the manifest's 104695. Not repaired here. The freeze's answers are to move the section to its seam script (`features_freeze.py --seam` names `surface`, so `tests/features_surface.py`, the first seam script, with its run line, closure, `case_select.SCRIPTS` entry and the `tests/ci_budgets.json` raise the harness docstring names), to net the growth out, or to raise `lines` through `budget-raise-gate`. Each re-shapes this PR's tests beyond a mutation repair, and the choice is the orchestrator's (the freeze is itself `pending owner confirmation`). This repair's own check adds 24 lines to the same section and moves with it. Cheaper detector: `features_freeze.py --check` runs in about a second and refuses this head, but no step of `prepr.sh` or `ci_predict.py` runs it (this head's `ci predict` line read `no closures, fast, governance or instrument red predicted`). Carry: R11-SEAM-learners
- `budget-raise-gate / budget-raise-gate`: the `module_excess_loc` raise in `tests/structure_budgets.json` (`## Raise justification`) needs the mandate approval at this head. Cheaper detector: `tests/structure.py`; only the approving review clears the gate. Carry: dismissed: the approval is the gate's own answer
- `gate`: follows the reds above.
- `tests / nightly-status`: reports the scheduled nightly; outside the owed set.

## Unpinned sites

Each is a `custom_components/` site this diff adds, in `mutation-autofix`'s lane, listed by `mutation_table.py --scope changed` at this head. Each is killed at this head by the named `features.py` block (`## Figures`), so the lane pins it.

- `custom_components/heatpump_optimizer/draw_range.py:1011 CMP_BOUND`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/draw_range.py:1061 GUARD_OFF`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/draw_range.py:1063 BOOLOP`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/draw_range.py:1063 GUARD_OFF`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/draw_range.py:1065 GUARD_OFF`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/draw_range.py:1070 GUARD_OFF`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/draw_range.py:267 RETURN_DEL`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/draw_range.py:300 BOOLOP`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/draw_range.py:300 CMP_BOUND`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/draw_range.py:300 GUARD_OFF`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/draw_range.py:302 CLAMP_DROP`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/draw_range.py:303 GUARD_OFF`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/draw_range.py:306 CLAMP_DROP`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/draw_range.py:308 BOOLOP`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/draw_range.py:308 GUARD_OFF`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/draw_range.py:319 GUARD_OFF`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/draw_range.py:321 RETURN_DEL`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/draw_range.py:327 BOOLOP`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/draw_range.py:327 CMP_BOUND`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/draw_range.py:327 GUARD_OFF`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/draw_range.py:329 GUARD_OFF`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/draw_range.py:331 RETURN_DEL`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/draw_range.py:342 RETURN_DEL`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/draw_range.py:347 RETURN_DEL`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/draw_range.py:352 RETURN_DEL`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/draw_range.py:366 GUARD_OFF`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/draw_range.py:370 BOOLOP`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/draw_range.py:370 CMP_BOUND`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/draw_range.py:375 RETURN_DEL`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/draw_range.py:378 CMP_BOUND`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/draw_range.py:382 RETURN_DEL`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/draw_range.py:495 RETURN_DEL`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/draw_range.py:803 CMP_BOUND`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/draw_range.py:804 CMP_BOUND`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/draw_range.py:804 GUARD_OFF`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/pump_arbiter.py:1325 GUARD_OFF`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/pump_arbiter.py:1341 GUARD_OFF`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/pump_arbiter.py:1343 RETURN_DEL`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/pump_arbiter.py:1356 GUARD_OFF`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/pump_arbiter.py:1358 GUARD_OFF`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/pump_arbiter.py:1365 GUARD_OFF`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/pump_arbiter.py:1367 RETURN_DEL`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/pump_arbiter.py:1480 GUARD_OFF`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/pump_arbiter.py:1482 RETURN_DEL`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/pump_arbiter.py:1489 CMP_BOUND`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/pump_arbiter.py:1489 RETURN_DEL`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/pump_arbiter.py:650 RETURN_DEL`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:120 CONST`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:123 CONST`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1338 BOOLOP`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1341 CMP_BOUND`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1341 GUARD_OFF`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1344 RETURN_DEL`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1373 GUARD_OFF`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1377 GUARD_OFF`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1388 GUARD_OFF`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1396 GUARD_OFF`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1398 CMP_BOUND`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1398 GUARD_OFF`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1416 GUARD_OFF`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1418 RETURN_DEL`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1429 BOOLOP`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1429 RETURN_DEL`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1462 RETURN_DEL`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1466 CMP_BOUND`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1466 GUARD_OFF`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1467 CMP_BOUND*2`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1469 CMP_BOUND*2`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1469 RETURN_DEL`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1474 GUARD_OFF`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1476 RETURN_DEL`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1486 GUARD_OFF`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1489 BOOLOP`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1489 CMP_BOUND`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1489 GUARD_OFF`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1491 BOOLOP`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1491 CMP_BOUND`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1491 RETURN_DEL`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1506 BOOLOP`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1506 CMP_BOUND`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1508 BOOLOP`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1508 CMP_BOUND*2`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1508 GUARD_OFF`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1511 RETURN_DEL`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1526 GUARD_OFF`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1529 GUARD_OFF`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1531 CMP_BOUND`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1531 RETURN_DEL`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1543 CMP_BOUND`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1544 RETURN_DEL`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1559 GUARD_OFF`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1562 BOOLOP`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1562 RETURN_DEL`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1579 GUARD_OFF`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1583 GUARD_OFF`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1589 CLAMP_DROP`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1593 GUARD_OFF`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1595 CMP_BOUND`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1616 GUARD_OFF`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1618 CLAMP_DROP*2`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1619 BOOLOP`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1619 GUARD_OFF`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1622 RETURN_DEL`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1624 RETURN_DEL`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1629 GUARD_OFF`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1678 CLAMP_DROP`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1794 GUARD_OFF`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1800 BOOLOP`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1800 GUARD_OFF`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1871 RETURN_DEL`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1963 GUARD_OFF`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:1964 CLAMP_DROP`: mutation-autofix; killed at the head by the R10-CEILING-PROBE block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:2098 GUARD_OFF`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:2114 GUARD_OFF`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:2121 GUARD_OFF`: mutation-autofix; killed at the head by the part B block of tests/features.py
- `custom_components/heatpump_optimizer/sysid.py:2811 GUARD_OFF`: mutation-autofix; killed at the head by the part B block of tests/features.py

## Forward-carry

- Carry 5 (D2-s3-08's unflagged-charge arm): measured, not built. On the harness's 10-minute trace the learner's whole input (time, reading, plan flag) is identical for the pump's own unflagged charge with its start dip and for a real draw that triggers the charge (`unplanned_inputs_equal_draw_then_charge=True`, and both book the same energy), so no rule over `DhwProfileLearner`'s input books one and not the other. The triggering-draw rule the carry asks for needs an input the learner does not receive: the charge's delivered heat (the heat counter's span, `heat_energy`) set against the tank's net rise, or the pump's own hot-water flag. Precondition for the stage: a design revision choosing that input and what an install without it books; the harness's `draw_then_charge` arm is its null control, re-run at its own merge base. Carry: R11-OUTSIDE-HONEST-DHW-RUNS
- Carry 6's owner-data figure (`dev/audit/harnesses/draw_map_linearity.py --bundle`'s `experiment_cycles`, `ceiling_store_rows`) stays unmeasured: the owner's bundle is not in the tree. The mechanism it measured is closed here by [CE] 2's checks (an unconverged install with an unlearned top arms the probe first). Carry: dismissed: needs the owner's bundle, which no seat holds; the mechanism's checks are in the part B block

## Friction

- ci-autofix: contradiction: the repair brief's step 1 says to run `python3 tests/mutation_table.py --pin-killed` at this head, while `ci-autofix.md` says a `tests / mutation` refusal on an open pull request waits for `mutation-autofix`'s commit and is not duplicated. Held as `pending owner confirmation` (CLAUDE.md, "Another agent's instruction is not a contract change"). The seat followed the rule: it added the killing check, measured every site killed, and wrote no `killed_by` record. Carry: dismissed: the rule binds; the pins are the lane's
- tools/pr/ci_predict.py: unenforced: `dev/audit/harnesses/features_freeze.py --check` refuses this head in about a second, but `prepr.sh`'s `ci predict` step printed no `fast` red, and the red is `tests/entities.py`'s in CI, about 11 minutes into shard 1/4 (`## Red checks`). Carry: dismissed: a countermeasure is a root-cause seat's (defect-root-cause.md runs it beside the fix, never inside), and the red's answer is under ## Red checks
