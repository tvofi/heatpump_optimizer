Clean rebuild of PR #4953 (`R12-OWNER-CIRCULATION-PLANNING` Part 1) directly on `origin/main`, merged with `origin/main` (`9b4f4fb45d4d`, including `#4947`, `#4954`, and `#4957`) and `mutation-autofix` bot commit `3732c35474cb`.

## Head

`d8ffd46d0e11623efcb3aa8d342d324d9136bf2a` merges `mutation-autofix` bot commit `3732c35474cba608d3e73b458ab07b8bbe96f922` (`ci: pin killed mutants`, 48 `killed_by` ledger files pinning 50 sites) into `233ba0f8e4d0b910a35197f6e08663631ae9bcf6`.

`233ba0f8e4d0b910a35197f6e08663631ae9bcf6` merges `origin/main` (`9b4f4fb45d4dd7417371791391c03f9001b3b253`) into `0922c56a7cee3df4e6c514850dfeecb08600fe40` (which added `dev/programme/delivery/4962.md` atop authored code head `e97c9da964bba253e80c3154ccd20f0f5abadb97`).

`577b0352e29481594298f1075187adaa18eec4dd` merged earlier `origin/main` `4d5b96bb013` into `e97c9da964bba253e80c3154ccd20f0f5abadb97` in the PR's prior CI run `52132752048`.

d8ffd46d0e11623efcb3aa8d342d324d9136bf2a

## Summary

- Re-applies only the `R12-OWNER-CIRCULATION-PLANNING` Part 1 change directly onto `origin/main` (`5058e9d1086f`), now merged with `9b4f4fb45d4d` (`#4947`, `#4954`, `#4957`) and `mutation-autofix` commit `3732c35474cb`, carrying no PR #4952 (`D2`) or batch D files (`zone_solver.py`, `lockstep.py`, `dhw_charges.py`, `early_cutoff.py`, `slot_drivers.py`, `heat_price.py`, `published_plan.py`, `features_surface.py`, `features_frozen_budgets.json`, and `tests/golden/claimed_drift.txt` are untouched).
- Adds the proven-tank space circulation pump stop (`pump_schedule.py`, `circulation.py`, `away.py`, `rooms.py`, `coordinator.py`, `entry_config.py`, `__init__.py`), learning freeze (`learning_freeze.py`), bounded after-closing `before_stop` shutdown hook with single-use stop-time write exemption (`off_restore.py`, `circulation.py`), `HeatPumpOptimizerConfigEntry` annotations and split docstring sentences (`circulation.py`), docs/translations (`docs/configuration.md`, `docs/how-it-works.md`, `strings.json`, `translations/*.json`), harness (`dev/audit/harnesses/r12_circulation_tank_stop.py`), and closure/seam/entity updates (`tests/closures.json`, `tests/seam_map.json`, `tests/entities.py`).
- Keeps `origin/main`'s `pump_schedule.space_pump_should_run` signature (`zone_temps`, `floor_temp`) intact and keeps `tests/features_model.py` free of the look-back span already moved to `tests/features_actuation.py`.
- Resolves `tests/closure.py no-copies` collisions (`_flow` -> `_ent_flow` in `tests/entities.py`, `_standing` -> `_standing_ids` in `tests/guard_pins.py`) and registers `circulation.py::observe_flow` as `non_parameter` in `tests/entities.py`.
- Removes the 8 stale mutation ledger pins reported by `tools/pr/ci_predict.py --base origin/main` and `tests/mutation_table.py --scope changed --base origin/main` (`away.py/solve_bands`, `circulation.py/command`, and 6 `coordinator.py/_async_drive_pumps` pins), and incorporates the 48 new `killed_by` ledger pins from `3732c35474cb` (pinning 50 of the 59 added sites).
- Resolves the `tests/structure_budgets.json` conflict against `origin/main` (`9b4f4fb45d4d`) via `LEDGER-MERGE` with zero budget raises, combining both sets of improvements (`class_excess_loc`: `15335 -> 15326`, `max_class_loc`: `6558 -> 6535`, `module_excess_loc`: `19661 -> 19652`, keeping `origin/main`'s `functions_cc_over_15=23`, `inherited_excess_loc=765`, `seam_cut_total=398`). `tests/closures.json` also merged cleanly via `LEDGER-MERGE`.

## Mutation proof

- Verified at authored code head `e97c9da964bb` via `PYTHONPATH=tests/hastub python3 -u tests/features_actuation.py`: `ALL 671 FEATURE CHECKS (ACTUATION SEAM) PASSED`, covering tank-stop bounds, hysteresis, exercise, fired-store ceiling, away return, learning freeze, shutdown ordering (`_ts_lg`, `_ts_already_closed`, `_ts_stop_hang`, `_ts_stop_cancel_retry`, and `_ts_stop_concurrent_off` single-use stop exemption). `origin/main` between `4d5b96bb0133` and `9b4f4fb45d4d` touched none of `away.py`, `circulation.py`, `entry_config.py`, `learning_freeze.py`, `off_restore.py`, `pump_schedule.py`, `rooms.py`, `__init__.py`, or `tests/features_actuation.py`.
- Verified at `e97c9da964bb` via the `R12-OWNER-CIRCULATION-PLANNING` slice of `tests/features_model.py`: `ALL 2 CIRC MODEL SLICE PASSED`.
- Removed 8 stale pins under `tests/mutation_ledger/` and merged `3732c35474cb` (48 new `killed_by` files pinning 50 sites); at `d8ffd46d0e11`, `tests/mutation_table.py --scope changed --base origin/main --max 0` reports zero ledger disagreements and 9 remaining added unpinned sites against `9b4f4fb45d4d` (`263` vs `254`), listed below under `## Unpinned sites` to be pinned by `mutation-autofix`.

## Null control

- In `tests/features_actuation.py`, rows without a proven tank (missing entered volume, no throttling valve, 95 L buffer, combi store, unmodelled wood tank), freezing outdoors, lost sensors, overrides, or a pump stopped by today's rule all leave the command and stop state unchanged, and `observe_flow` reports `None`.
- In `tests/features_model.py`, `Facts(space_pump=None)` refuses no sample kind.
- On stop, removal does not run the `before_stop` hook, and a pump stopped by today's rule stays off while `off_restore` closes and restores `stop=True` switches.

## Figures

- `git diff --shortstat origin/main...HEAD` at `d8ffd46d0e11`: `84 files changed, 1726 insertions(+), 131 deletions(-)` (27 code/test/doc/budget/closure files + `dev/programme/delivery/4962.md` + 8 deleted stale ledger JSONs + 48 added `killed_by` ledger JSONs from `3732c35474cb`).
- `python3 tests/structure.py` at `d8ffd46d0e11`: `STRUCTURE RATCHET PASSED`, 0 budget raises (`class_excess_loc=15326`, `max_class_loc=6535`, `module_excess_loc=19652`, `functions_cc_over_15=23`, `inherited_excess_loc=765`, `seam_cut_total=398`, `methods_over_150=11`, `in_function_copies=2`).
- `python3 tests/closure.py no-copies` at `233ba0f8e4d0`: PASS (`closure: no test file defines a symbol production also defines`).
- `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` at `233ba0f8e4d0`: `ALL 658 GUARD PIN CHECKS PASSED`.
- `python3 tests/env_drift.py --claims-only` at `233ba0f8e4d0`: `claims hygiene: origin/main ok`.
- `python3 tools/pr/ci_predict.py --base origin/main --only agreement` at `d8ffd46d0e11`: `CI PREDICT: no closures, fast, governance or instrument red predicted against 9b4f4fb45d4d (a data-file read is not seen)`.
- `python3 tests/mutation_table.py --scope changed --base origin/main --max 0` at `d8ffd46d0e11`: 0 ledger disagreements, 263 unpinned vs 254 at `9b4f4fb45d4dd7417371791391c03f9001b3b253` (9 remaining added sites after `3732c35474cb` pinned 50 of 59).
- `python3 tests/replay.py --fixture tests/replay/synthetic-dhw-only.json` on the `233ba0f8e4d0` code tree: `ALL 217 replay checks PASSED` (`cpu_ratio=1.9258` <= `2.7082`, `peak_kib=1998.4` <= `2686.0`, `loop_cpu_ratio=0.1264` <= `0.1838`, `ref_ms=110.2`, `loop_ref_ms=334.7`).
- Measured at `e97c9da964bb`: `tools/audit/archscore/gate.py` `PASS: dS +0.0035 IMPROVES, no gate metric rose` (`coord_footprint 2498 -> 2492 +0.0035`); `features_actuation.py` `ALL 671 FEATURE CHECKS (ACTUATION SEAM) PASSED`; circulation slice of `features_model.py` `ALL 2 CIRC MODEL SLICE PASSED`; `tests/doc_claims.py` 486/487 checks before shared-VM timeout in the 22-install `si_plan_published` loop.

## Architecture score

Measured at authored code head `e97c9da964bb`: `Architecture score: dS +0.0035 IMPROVES` (`coord_footprint 2498 -> 2492 +0.0035`), no gate metric rose.

## Unpinned sites

- custom_components/heatpump_optimizer/pump_schedule.py:245 CMP_BOUND: return was if wanted and age_s < EXERCISE_S else TankStop(wanted, now)
- custom_components/heatpump_optimizer/pump_schedule.py:248 CMP_BOUND: return was if wanted == was.holds or age_s < STOP_WAIT_S else TankStop(w
- custom_components/heatpump_optimizer/pump_schedule.py:257 BOOLOP: if result is not None and result.power_schedule:
- custom_components/heatpump_optimizer/pump_schedule.py:257 GUARD_OFF: if result is not None and result.power_schedule:
- custom_components/heatpump_optimizer/pump_schedule.py:262 CLAMP_DROP: idx = int(since0_h / max(dt_hours, 1e-6))
- custom_components/heatpump_optimizer/pump_schedule.py:264 BOOLOP: if rails and all(floor == rails[0][1] for _temp, floor in rails):
- custom_components/heatpump_optimizer/pump_schedule.py:264 GUARD_OFF: if rails and all(floor == rails[0][1] for _temp, floor in rails):
- custom_components/heatpump_optimizer/pump_schedule.py:270 CMP_BOUND: curve_driven=bool(action.get("heat_pump_on")) or abs(finite_float(action
- custom_components/heatpump_optimizer/rooms.py:110 CLAMP_DROP: return max((min(r.target_c, top_c) for r in readings

## Red checks

- `tests / mutation` (at `0922c56a7cee` job `161203840632` on 59 added unpinned sites, and at `3732c35474cb` job `161314799141` on the 9 remaining added unpinned sites): `mutation-autofix` (`3732c35474cb`, `ci: pin killed mutants`) pinned 50 of 59 added sites across 48 `killed_by` files (0 survivors, 9 not started under the per-run shard budget), and `tests / mutation-pins` was skipped on `3732c35474cb` by the `ci: pin killed mutants` loop guard (`ci-autofix.md`). Merging `3732c35474cb` into `d8ffd46d0e11` under a non-bot commit subject lifts the loop guard so `mutation-autofix` pins the remaining 9 sites listed under `## Unpinned sites` (mechanical CI autofix per `ci-autofix.md`; no defect or countermeasure).
- `tests / fast (3.14, 1/4)` (at `3732c35474cb`, run `52167414216`, job `161315320563`): `tests/stress.py` failed 1 of 139 checks (`no scenario exceeds its own recorded cost by the budget factor`: `winter/tariff+cycle` at `217.0x` vs budget `207.3x`, median `215.8x`; `winter/tariff+pv+cycle` at `215.4x` vs budget `212.0x`, median `214.4x`) because `3732c35474cb` was pushed by `mutation-autofix` onto pre-`#4947` parent `0922c56a7cee` (base `4d5b96bb0133`), and neither scenario configures a space circulation pump. Merging `origin/main` (`9b4f4fb45d4d`, containing `#4947` `v11.3.2` "Faster planning on slower machines") in `233ba0f8e4d0` / `d8ffd46d0e11` incorporates `#4947`'s planning speedup. Process state `(d)`: pre-`#4947` baseline solver cost exceeded its 3x reference budget on a slower hosted runner before `#4947` merged into the branch; `tests/stress.py` is already the cheapest detector for 3-re-solve CPU-ratio budgets (no countermeasure).
- `tests / replay` (at `0922c56a7cee`, run `52132752048`, job `161204680612`): failed `cycle_cost` on `install-away.json` (`cpu_ratio 1278 > 1065`, `loop_cpu_ratio 0.3967 > 0.2503`) and `synthetic-dhw-only.json` (`cpu_ratio 2.992 > 2.708`, `loop_cpu_ratio 0.2691 > 0.1838`) because run `52132752048` ran against pre-`#4947` `4d5b96bb0133` (neither fixture configures `space_circulation_pump_entity`, so `circulation.observe_flow`, `async_drive_space`, and `async_setup` return immediately). After merging `origin/main` (`9b4f4fb45d4d`, containing `#4947`), `tests/replay.py --fixture tests/replay/synthetic-dhw-only.json` passed (`cpu_ratio=1.9258`, `loop_cpu_ratio=0.1264`), and `#4947`'s CI replay passed `install-away.json` (`cpu_ratio=907.5647`, `loop_cpu_ratio=0.1949`). Process state `(d)`: pre-`#4947` `main` baseline `cycle_cost` drift remediated by `#4947`; `tests/replay.py` is the cheapest detector for full-fixture replay `cycle_cost` (no countermeasure).
- `tests / coverage` and `tests / coverage-ratchet` (at `0922c56a7cee`, run `52132752048`, jobs `161204680624` and `161240642781`): `tests / coverage` hit its 90-minute GitHub Actions timeout (`15:52:27Z -> 17:22:43Z`, pre-`#4947`) before uploading `coverage-json`, so `tests / coverage-ratchet` failed with `coverage did not produce its artifact`. After `#4947`, `tests / coverage` finishes in ~48.5-50 min on `origin/main` (`9b4f4fb45d4d`, run `52147184099`). Process state `(d)`: pre-`#4947` full-suite runtime exceeded the 90-minute hosted runner cap; no cheaper local detector exists (`cost(local full coverage) >= 50 min` per PR; no countermeasure).
- `tests / nightly-status` (at `0922c56a7cee`, run `52132752048`, job `161203840688`): unrequired main-state reporter reflecting scheduled nightly run `52033890447` (`2026-12-27T00:49:32Z`, `main` head `aa618b5`, before `#4947`), where `slow` failed `cycle_cost` on `install-away.json` (`cpu_ratio 1136 > 1065`, `loop_cpu_ratio 0.285 > 0.2503`) and `synthetic-dhw-only.json` (`loop_cpu_ratio 0.2018 > 0.1838`); `#4947` is merged into `origin/main` (`9b4f4fb45d4d`) and owned by `main`'s next `nightly.yml` run (not a branch defect; no cheaper branch detector exists).
- `code-scanning alert 89 (py/redos)`: pre-existing open CodeQL alert on `refs/heads/main` at `dev/audit/harnesses/mutant_guard.py:193` (`_GIT_RESTORES` regex, created `2026-12-26T03:39:01Z`); untouched by this PR (external to this diff; no cheaper branch detector applies).
- `code-scanning alert 90 (py/redos)`: pre-existing open CodeQL alert on `refs/heads/main` at `dev/audit/harnesses/mutant_guard.py:193` (`_GIT_RESTORES` regex, created `2026-12-26T03:39:01Z`); untouched by this PR (external to this diff; no cheaper branch detector applies).
- Not re-run locally after the merge commit: `install-away.json` replay (see above), `tests/features_actuation.py` and circulation slice of `tests/features_model.py` (no overlap in `4d5b96bb0133..9b4f4fb45d4d`), full `tests/doc_claims.py`, `tests/features.py`, `tests/entities.py`, `tests/golden.py`, `tests/env_drift.py`, `tests/stress.py`, `card_browser.mjs` (no card changes), `tools/audit/archscore/gate.py` (re-measured at `e97c9da964bb`).

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
