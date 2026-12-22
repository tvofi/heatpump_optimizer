Fixes the five input-boundary defects in group `R12-SEAM-inputs-guards` (ADR-R12-002): post-conversion finiteness in `inputs.py`, a step-0 set-point regression pin, an absent `read_state` text pin, one shared `_begin_recorded` helper for `InputReader.read` and `InputReader.read_state`, and non-finite / `OverflowError` refusal across `wood_fuel.py`'s what-if wood override parsers.

This update merges `origin/main` (`c6dc0116eab50cd39e96cf3ff0bc601df9ee8d00`) to resolve the `DIRTY` conflict in `tests/features_inputs.py` (keeping both `R12-SEAM-inputs-guards` and `R12-SEAM-learners-sysid`), restores frozen `tests/features.py` to `origin/main` (106225 lines, within `tests/features_frozen_budgets.json` cap 106226), moves the `#4503` checks into `tests/features_inputs.py`, and fixes the `kw_overflow` arm so it produces finite `wood_sek` (`1e+304`) and overflowing `kw` (`[0.0, inf, 0.0, 0.0, 0.0, 0.0]`).

Closes #4501
Closes #4503
Closes #4691
Closes #4720
Closes #4723

## Head

`20b1d0b168adfd6c550d39f31c2ed8d22673a38c` (base `origin/main` `c6dc0116eab50cd39e96cf3ff0bc601df9ee8d00`, measured `2026-12-22T22:47:50Z`).

## Mutation proof

Targeted hand-written mutants on the `#4503` block extracted verbatim from `tests/features_inputs.py` (now covering `wood_fuel.py:477` both halves independently):

- `HEAD`: `PASS` (`kw_overflow`: `wood_sek=1e+304` finite, `kw=[0.0, inf, 0.0, 0.0, 0.0, 0.0]` non-finite, returns `('invalid_wood_slots', None, 0.0)`)
- `NULL_COMMENT` (`wood_fuel.py` with inert trailing comment): `PASS`
- `MUTANT_4503_sim_kw_half_dropped` (`if not math.isfinite(wood_sek) or not all(math.isfinite(v) for v in kw):` -> `if not math.isfinite(wood_sek):`): `KILLED` (`sek_overflow` still returned `('invalid_wood_slots', None, 0.0)`, `kw_overflow` leaked `(None, [0.0, inf, 0.0, 0.0, 0.0, 0.0], 1e+304)`)
- `MUTANT_4503_sim_sek_half_dropped` (`if not math.isfinite(wood_sek) or not all(math.isfinite(v) for v in kw):` -> `if not all(math.isfinite(v) for v in kw):`): `KILLED` (`kw_overflow` still returned `('invalid_wood_slots', None, 0.0)`, `sek_overflow` leaked `(None, [0.0, 35625.0, 35625.0, 0.0, 0.0, 0.0], inf)`)

Prior diff mutant proof on unchanged `inputs.py` / `wood_fuel.py` production edits (`221809091e1037ea0ab4f58f7a372d3a6dd6fa21`, production files unchanged through `20b1d0b168adfd6c550d39f31c2ed8d22673a38c`):

- `custom_components/heatpump_optimizer/inputs.py:1369 LINE_REVERT`: killed by `tests/features_inputs.py`; green on head and inert edit.
- `4720_setpoint_step_CMP_BOUND_901cc8a6` (`inputs.py:678` `step > 0.0` -> `step >= 0.0`): killed by `tests/features_inputs.py`.
- `4723_read_state_GUARD_OFF_9ebc2cb3` (`inputs.py:1307` `if state is None:` -> `if False:`): killed by `tests/features_inputs.py`.
- `4691_read_RETURN_DEL_1254` (`inputs.py:1254` `return reading` -> `pass`): killed by `tests/features_inputs.py`.
- Equivalent survivors documented in round 1: `inputs.py:1254` and `inputs.py:1308` `LINE_REVERT return self.health.record(reading)` (`_begin_recorded` already calls idempotent `reader.health.record(reading)`); docstring-only `wood_fuel.py:391`.

## Null control

- `NULL_COMMENT` on `wood_fuel.py` against the extracted `#4503` block of `tests/features_inputs.py`: `PASS`.
- `#4501` (`energy_unit_overflow.py`, sha1 `d973abf2f7979a6665617cf66234410f49c302c8`, measured at `221809091e10`, `inputs.py` unchanged): baseline `unit=MWh: measured_energy=inf`, `nonfinite_published=1 fields`, `control_nonfinite_published=0 fields`; head `unit=MWh: measured_energy=None`, `unit=kWh: measured_energy=1e+306`, `nonfinite_published=0 fields`, `control_nonfinite_published=0 fields`.
- `#4503` (`wood_nonfinite.py`, sha1 `0ce71a5996d90652ae2d9af1957556542e834581`, measured at `221809091e10`, `wood_fuel.py` unchanged): baseline `nonfinite_answers=2 arms`, `raised=1 arms`, `wood_nan_steps=8 steps`, `null_arm_nonfinite=0 arms`; head `nonfinite_answers=0 arms`, `raised=0 arms`, `wood_nan_steps=0 steps`, `null_arm_nonfinite=0 arms`.
- `#4720` (`d3s2_probe.py setpoint_zero_step`, sha1 `02b196873e677e06f021ca121470cc2d68840ef4`, measured at `221809091e10`, `inputs.py` unchanged): baseline `setpoint_step=1.0`, `--mutant` `ZeroDivisionError`, head `tests/features_inputs.py` snaps step 0 / `-0.5` via `DEFAULT_SETPOINT_STEP`, null control `0.5` -> `21.5`.
- `#4723` (`d3s2_probe.py mode_state_text`, sha1 `02b196873e677e06f021ca121470cc2d68840ef4`, measured at `221809091e10`, `inputs.py` unchanged): baseline `unconfigured_text_is_none=1`, `--mutant` `0`, head pins `text is None` on unconfigured/missing/unavailable, null control `"heat"` -> `ok=True`.
- `#4691` (`m7_prototype.py` sha1 `78b7a1a62d75123c2525a07e00f0266f7d204fc2`, patch sha1 `eff6d9a0ddbdb84183528dd893c948a189917ab6`): baseline `duplication_copies 9->8`, null `9->9`.

## Figures

Measured at `20b1d0b168adfd6c550d39f31c2ed8d22673a38c` (merged tree prior to commit):

- `PYTHONPATH=tests/hastub python3 tests/features_inputs.py`: `ALL 174 FEATURE CHECKS (inputs) PASSED`
- `PYTHONPATH=tests/hastub python3 tests/deployment_shape.py`: `ALL DEPLOYMENT SHAPE CHECKS PASSED` (including `coordinator.py:5999 room_record.identifiability_report`)
- `PYTHONPATH=tests/hastub python3 tests/features_model.py`: `ALL 332 FEATURE CHECKS (MODEL SEAM) PASSED`
- `python3 tests/closure.py no-copies`: `closure: no test file defines a symbol production also defines`
- `wc -l tests/features.py`: `106225` lines (byte-identical to `origin/main`, within `tests/features_frozen_budgets.json` cap `106226`)
- `git diff origin/main -- VERSION custom_components/heatpump_optimizer/manifest.json RELEASE_NOTES.md tests/golden/`: empty

Prior unchanged production metrics at `221809091e10` (`inputs.py`, `wood_fuel.py`, and `tests/structure_budgets.json` unchanged):

- `python3 tools/audit/archscore/score.py --diff 8178ae9f363ace2c6a66a59ee2322d0c08012cb7`: `Architecture score: dS +1.3570 IMPROVES` (`duplication_copies 9 -> 8`)
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` (`duplication_copies 2 <= 2`, recorded from `3`)

## Architecture score

`duplication_copies` improved `3 -> 2` in `tests/structure_budgets.json` (`9 -> 8` in `archscore`) by moving the duplicated `_begin` + `if state is None: return self.health.record(reading)` prologue from `InputReader.read` and `InputReader.read_state` into module-level `_begin_recorded`. No budget raised.

## Unpinned sites

9 `ADDED UNPINNED` sites reported by `tests/mutation_table.py --base origin/main` (657 total vs 665 at previous base `08797b8b9d`), left for `mutation-autofix` (`--pin-killed`) once baseline checks are green:

- `custom_components/heatpump_optimizer/inputs.py:931 GUARD_OFF: if converted is None:` — killed by `tests/features_inputs.py`
- `custom_components/heatpump_optimizer/inputs.py:964 GUARD_OFF: if not math.isfinite(converted):` — killed by `tests/features_inputs.py`
- `custom_components/heatpump_optimizer/inputs.py:1263 RETURN_DEL: return self.health.record(reading)` — killed by `tests/features_inputs.py`
- `custom_components/heatpump_optimizer/inputs.py:1395 GUARD_OFF: if converted is None or not math.isfinite(converted) or converted < 0.0:` — killed by `tests/features_inputs.py`
- `custom_components/heatpump_optimizer/inputs.py:1425 GUARD_OFF: if state is None:` — killed by `tests/features_inputs.py`
- `custom_components/heatpump_optimizer/wood_fuel.py:369 GUARD_OFF: if not isinstance(slot, dict):` — killed by `tests/features_inputs.py` (`#4503`)
- `custom_components/heatpump_optimizer/wood_fuel.py:380 CMP_BOUND: return (liters, start, end, hours) if hours > 0.0 else None` — killed by `tests/features_inputs.py` (`#4503`)
- `custom_components/heatpump_optimizer/wood_fuel.py:380 RETURN_DEL: return (liters, start, end, hours) if hours > 0.0 else None` — killed by `tests/features_inputs.py` (`#4503`)
- `custom_components/heatpump_optimizer/wood_fuel.py:477 GUARD_OFF: if not math.isfinite(wood_sek) or not all(math.isfinite(v) for v in kw):` — killed by `tests/features_inputs.py` (`#4503`, both `wood_sek` and `kw` halves verified independently)

## Red checks

- `tests / mutation` (at previous head `f8b15f2ae0`): failed on the 9 `ADDED UNPINNED` sites listed under `## Unpinned sites`. They remain unpinned here for `mutation-autofix` (`--pin-killed`) to record once baseline checks are green.
- `tests / mutation-autofix` (at previous head `f8b15f2ae0`): reported `skip-measure-failed` because `mutation-pins (1)` saw `baseline tests/features.py: rc=1 failed=3` and `mutation-pins (2)` saw `baseline tests/features_model.py: rc=1 failed=2`, both inherited from merged base `08797b8b9d`. Merging `origin/main` (`c6dc0116ea`) clears the inherited baseline failures (verified locally: `tests/features_model.py` passes all 332 checks).
- `tests / fast (3.14, 1/4)` (at previous head `f8b15f2ae0`): failed on inherited base `08797b8b9d` defects in `tests/features_plan.py` (`#4167` two-zones COP) and `tests/entities.py` (`R12-SEAM-learners-sysid` freeze span and `R11 N-confounded-learner barrier`). Merging `origin/main` (`c6dc0116ea`) pulls in those fixes; restoring `tests/features.py` to `origin/main` (106225 lines <= 106226 cap) also prevents a new `features_frozen_budgets.json` line-count refusal.
- `tests / fast (3.14, 3/4)` (at previous head `f8b15f2ae0`): failed on inherited base `08797b8b9d` defects in `tests/features.py` (`caps_extra` envelope composition and `R9-P3` `internal_gains` floor). Merging `origin/main` (`c6dc0116ea`) pulls in those fixes; `tests/features.py` is now byte-identical to `origin/main`.
- `tests / fast (3.14, 4/4)` (at previous head `f8b15f2ae0`): failed on inherited base `08797b8b9d` defects in `tests/features_model.py` (`('sysid', '_held_equilibrium')`, `('sysid', '_held_state')`) and `tests/deployment_shape.py` (`line 5999: fn does not resolve`). Fixed by merging `origin/main` (`c6dc0116ea`); both pass locally (`ALL 332 FEATURE CHECKS (MODEL SEAM) PASSED`, `ALL DEPLOYMENT SHAPE CHECKS PASSED`).
- `governance / env-matrix` (at prior head `221809091e10`): failed on `since-ref` reporting merged PR `#4797` (`ea0227a431`), which landed on `origin/main` after base `8178ae9f36`. Passed on `f8b15f2ae0` after merging `origin/main`; re-running against updated base `c6dc0116ea`.
- `tests / nightly-status` (at previous head `f8b15f2ae0`): unrequired check reporting pre-existing dispatched nightly run `50715060230` (`2026-12-21T02:33:15+00:00`, head `924c213`: `mutation-ledger-plan`, `mutation-nightly`, `nightly-ha (floor)`). Outside this PR's diff; owned by the nightly maintenance lane.
- `gate` (at previous head `f8b15f2ae0`): rollup of the red checks above (`fast 1/4, 3/4, 4/4`, `mutation`, `pr-contract`).

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
