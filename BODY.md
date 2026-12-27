R12-OWNER-EMITTER-P3 (Part 3 and Part 4 of `design/r12-owner-emitter-conductance` at `b6f41676ae82`): adds the per-zone emitter learner (`emitter_learning.py`) owned by M8 `ThermalLearning`, removes Ruling A's temporary one-kind condition, carries replay closed-circuit open-part ownership (`emitter_open_part`) and the quarter rule, and adds Part 4 (`valve_sample_owner` and in-memory `ValveCurveShift` across 3-way and 4-way layouts).

This branch stacks cleanly on `origin/handoff/r12-move-m8` (`4193d9379b88a19c3da9b872f2291e93c9f27a00`) with `origin/handoff/r12-owner-emitter-p2` (`018d0628c6ea42c2c618acacbf9437c452e48c25`) merged in at `bb87ed3bc32d34629f579280a58ebc94420ff91f`, followed by three commits:

- `3810bee5fd1723906acedbf3f61790b146343dc8`: Part 3 per-zone emitter learner, Ruling A removed.
- `b1baad47859a066c40830485a42d6604e00fdeac`: Part 4 `valve_sample_owner` and in-memory `ValveCurveShift`.
- `24f537da9b7d00aa6c84a7088df56c5ee0304bdb`: merge-seam repairs, relocation of unused `emitter_evidence.py` to `dev/audit/harnesses/emitter_evidence_p1.py`, structural tightening (`EmitterLearner` helpers, `optimizer._settlement_tracks`, `valve_store._two_zone_nodes`/`_two_zone_state`/`_two_zone_x0`/`_two_zone_balance`/`_settled_two_zone`), removal of double `open_part` division in `zone_learning._apply_replay_open`, `topology.py` routing for `radiators`/`radiators` under `valve_upper_direct_slab`, and suite alignment.

`VERSION`, `custom_components/heatpump_optimizer/manifest.json`, and `RELEASE_NOTES.md` are untouched vs `origin/main`. `tests/structure_budgets.json` was not edited by hand; its values came from the `merge=ledgermerge` resolution during `bb87ed3bc32` (see `## Red checks`).

## Head

`24f537da9b7d00aa6c84a7088df56c5ee0304bdb`

## Mutation proof

Targeted in-memory mutation probes were run at `24f537da9b7d00aa6c84a7088df56c5ee0304bdb` without editing the worktree, and every planted mutant moved the asserted output:

- `zone_learning._apply_replay_open` (`emitter_open_part` single-owner check): `KILLED base=(True, False) mut=(True, True)` (`emitter_design_delta_t` is no longer divided by `open_part`).
- `emitter_learning.DISAGREE_MAX_GAP` (`0.30` -> `0.50` via `_record_state_residual`): `KILLED base=True mut=False`.
- `emitter_learning.SETTLE_H` (`2.0` -> `0.0` via `_gate_reason`): `KILLED base=12.0 mut=10.0`.
- `emitter_learning.UNMETERED_RISE_K` (`0.05` -> `0.50` via `_gate_reason`): `KILLED base=(True, 'collecting') mut=(False, None)`.
- `emitter_learning.HALF_LIFE_H` (`8760.0` -> `1.0`): `KILLED base=0.5 mut=0.0`.
- `zone_learning.QUARTER_EMITTER_SHARE` (`0.25` -> `0.50` on two-zone `p2` at `loss=4.2, kw=1.5`): `KILLED base=False mut=True`.
- `emitters.floor_kinds` (`upper_floor_emitter='radiators'` -> `'floor'`): verified distinct normalized `ThermalParameters` output.
- `valve_store.VALVE_REGULATING_MARGIN_K` (`2.0` -> `0.5`): `KILLED base=5.0 mut=2.0`.
- `valve_store.VALVE_SHIFT_MAX_AGE_H` (`1.0` -> `2.0`): `KILLED base=0.0 mut=4.0`.
- `valve_store.VALVE_SHIFT_MAX_K` (`25.0` -> `10.0`): `KILLED base=25.0 mut=10.0`.
- `valve_store.VALVE_SHIFT_MIN_K` (`-15.0` -> `-5.0`): `KILLED base=-15.0 mut=-5.0`.
- `valve_store.valve_sample_owner` (mixed rooms vs all below target; all above target vs all below target): `KILLED base=None mut=shift` and `KILLED base=drop mut=shift`.

Note: `tests/mutation_table.py` was not run locally on this branch; CI owns full unpinned-site detection and pinning.

## Null control

- Targeted smoke checks at `24f537da9b7d00aa6c84a7088df56c5ee0304bdb` passed:
  - `_settlement_schedule` (12-step bent-radiator solve): `12 {'stored_kw_th': -1.5502162834883393, 'comfort_kw': -0.09890756730520989, 'steady_cop': 3.0625, 'baseline_kw': 1.066800432741235}`.
  - `valve_top_equilibrium` + `settled_floors` (two-zone valved, unvalved, and hot/zero-draw): `21.045 14.632 15.093` and `15.179` (identical before and after extracting `_two_zone_x0` and `_two_zone_balance`).
- `dev/audit/harnesses/r12_emitter_coverage.py --repo .`: `RESULT levels=240 unplaced=0 unit=count`.
- `dev/audit/harnesses/r12_emitter_null.py --base <other checkout>` was not run locally because creating a second checkout was unsafe under the local disk floor.
- Not run locally: `tests/entities.py`, `tests/run.sh`, `tests/stress.py`, `tests/mutation_table.py`, full `derive_closures.sh` (prohibited off Linux), `tools/audit/archscore/score.py --diff 4193d9379b HEAD` (cancelled after hanging over 60 minutes with no output), browser card previews, and real-house checks.

## Figures

none

Local verification outputs measured at `24f537da9b7d00aa6c84a7088df56c5ee0304bdb`:

- `tests/features_cycle.py`: `ALL 105 FEATURE CHECKS (CYCLE SEAM) PASSED`.
- `tests/features_surface.py`: `ALL 1374 FEATURE CHECKS (surface) PASSED`.
- `tests/features_model.py`: `ALL 1083 FEATURE CHECKS (MODEL SEAM) PASSED`.
- `tests/structure.py`: 20 of 25 budget rows passed (`duplication_copies 1 <= 1`, `functions_cc_over_15 24 <= 24`, `functions_cc_over_25 6 <= 6`, `max_cc 44 <= 44`, `coordinator_attrs 101 <= 101`, `coordinator_module_reach 9 <= 9`, `coordinator_private_reach 0 <= 0`, `dead_top_level_symbols 0 <= 0`, `unloaded_package_imports 0 <= 0`, `name_kept_members 33 <= 33`, `in_function_copies 0 <= 0`, `import_cycle_modules 0 <= 0`); 5 rows breached the `ledgermerge`-lowered budget file (see `## Red checks`).
- `dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`.
- `node tools/policy/policy_lint.mjs`: `TOTAL: 0 error(s) across 58 policy file(s)` and `FIXTURE ok: 98 error(s) hold 329 pins across 12 check classes`.
- `dev/audit/harnesses/r12_emitter_coverage.py --repo .`: `RESULT levels=240 unplaced=0 unit=count`.
- `python3 -I tools/audit/seat/ref_privacy.py --check`: `38 file(s) with a push site, 14 guarded, 18381 line(s) added since d8f38327b872 judged, 0 refused`.
- `python3 -I tools/audit/seat/tmp_paths.py --check`: `0 refused, 0 stale allow entries at HEAD`.

## Red checks

- `budget-raise-gate`: `tests/features_frozen_budgets.json` `lines: 105525 -> 105874` (inherited unchanged from predecessor `origin/handoff/r12-move-m8` at `4193d9379b88a19c3da9b872f2291e93c9f27a00`; `018d0628c6` is `105525`, and Part 3/Part 4 did not touch this file). Cheaper detector: `dev/audit/harnesses/features_freeze.py --check`, which passes here (`FEATURES FREEZE: HOLDS (0 refusal(s))`). Clears when `r12-move-m8` merges onto `origin/main` or with owner approval at head.
- `tests/structure.py` (5 rows exceed `tests/structure_budgets.json` recorded at `0bba75592750` after `merge=ledgermerge` combined `4193d9379b` and `018d0628c6`):
  - `class_excess_loc`: `15041 > 14944 (+97)` (vs `m8` `15004`, `p2` `15347`, `origin/main` `15400`).
  - `max_class_loc`: `5641 > 5628 (+13)` (vs `m8` `5647`, `p2` `6606`, `origin/main` `6626`).
  - `module_excess_loc`: `18301 > 18137 (+164)` (vs `m8` `18219`, `p2` `19657`, `origin/main` `19720`).
  - `coordinator_multiassigned_attrs`: `70 > 68 (+2)` (vs `m8` `70`, `p2` `87`, `origin/main` `89`).
  - `seam_cut_total`: `322 > 320 (+2)` (vs `m8` `322`, `p2` `399`, `origin/main` `400`).
  - Root cause: `.gitattributes` uses `merge=ledgermerge` on `tests/structure_budgets.json`; when `bb87ed3bc32` merged `p2` into `m8`, `ledgermerge` subtracted `p2`'s deltas from `m8`'s budgets, producing floors lower than `m8` itself. Against `m8`, this branch lowers `max_class_loc` (`5641 < 5647`), ties `coordinator_multiassigned_attrs` (`70`) and `seam_cut_total` (`322`), and adds `+37` `class_excess_loc` and `+82` `module_excess_loc` for the new `emitter_learning.py` and Part 4 `ValveCurveShift` (and sits far below `origin/main` on all 5 rows). No budget file was raised or edited here; resolution waits on owner/orchestrator confirmation and a clean CI re-record after `m8` and `p2` land.
- `git merge-tree --write-tree origin/main HEAD`: `CONFLICT (content): Merge conflict in tests/features_plan.py` (where the bent-radiator span moved to `tests/features_model.py`; resolved when rebasing/merging onto updated `origin/main`).
- `tests/closures.json`: not regenerated off Linux (`gate-scoping.md`); CI `closures-autofix` records `emitter_learning.py` and the move to `dev/audit/harnesses/emitter_evidence_p1.py`.
- `tools/audit/archscore/score.py --diff 4193d9379b HEAD`: did not complete in 60+ minutes locally and was cancelled; needs a CI or clean runner measurement.
- `dev/audit/harnesses/r12_emitter_null.py --base <base>` and `tests/mutation_table.py`: not run locally due to disk/time limits; need CI or fix-review runner execution.

## Raise justification

No budget cap was raised by Part 3 or Part 4. The single raise reported against `origin/main` (`tests/features_frozen_budgets.json: lines: 105525 -> 105874`) is inherited unchanged from predecessor `origin/handoff/r12-move-m8` (`4193d9379b88a19c3da9b872f2291e93c9f27a00`).

Payments tried: none for `tests/features_frozen_budgets.json` (owned by predecessor `r12-move-m8`); in this branch, `EmitterLearner` was decomposed into module-level helpers, `_settlement_tracks` was extracted in `optimizer.py`, and `_two_zone_nodes`/`_two_zone_state`/`_two_zone_x0`/`_two_zone_balance`/`_settled_two_zone` were extracted in `valve_store.py` to clear `duplication_copies`, `functions_cc_over_15`, `dead_top_level_symbols`, and `unloaded_package_imports`.
Architecture score: not measured locally (`tools/audit/archscore/score.py --diff 4193d9379b HEAD` hung over 60 minutes and was cancelled; requires CI measurement).

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
