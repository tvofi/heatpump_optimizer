Hotfix restoring `origin/main` non-`entities.py` reds across `tests / fast (3.14, 1/4)`, `2/4`, `3/4`, `4/4`, and Nightly `slow` after `#4807` (`a68c4768dc`) and `#4812` (`4072139c8c`):

1. **R9-P3 (`tests/features.py`, `fast 3/4`)**: extract `_internal_gains_ceiling(params)` in `custom_components/heatpump_optimizer/fabric_learning.py` so both `fold_internal_gains` and `fold_joint_heat_loss_and_gains` share one floor function and one constant (`0.05`). Drop the stale `killed_by` ledger anchor `fold_internal_gains.CLAMP_DROP.4f4f9fef.json` for the moved line.
2. **Envelope composition pin (`tests/features.py`, `fast 3/4`)**: `#4807` extracted `np.minimum(caps, env_caps)` from `coordinator._solve_record` into `quiet_windows.tighten_caps`, leaving a stale substring check in `tests/features.py`. Update the assertion at constant line count (`106618` lines, +0 net) to verify `_solve_record` routes `self._capacity_caps(` through `quiet_windows.tighten_caps(`, `REASON_IDLE_CAPACITY`, `quiet_windows.compose_with_silent(`, `power_caps_extra=quiet.caps`, and `power_caps_reasons=quiet.cap_reasons`, and that `quiet_windows.tighten_caps` composes via `np.minimum(caps, other)`.
3. **Worker call site (`tests/deployment_shape.py`, `fast 4/4`)**: narrow `room_record._refresh` / `async_refresh_report` / `async_note_and_refresh` to accept `run_report(history)`, export `identifiability_report` in `room_record.__all__`, update `coordinator.py`'s call site to pass `room_record.identifiability_report` directly to `_await_off_loop(self.hass, room_record.identifiability_report, history)`, and update `_rh_off_loop(history)` in `tests/features.py` at constant line count.
4. **Buffer-room AST reader census (`tests/features_model.py`, `fast 2/4`)**: `#4812` extracted `sysid._held_equilibrium(model, observed, outdoor) -> (ThermalState, q_hold)` (reading `p.buffer_room_temp`) and made `_held_state` a wrapper discarding `q_hold`. Replace `("sysid", "_held_state")` with `("sysid", "_held_equilibrium")` in `_TR_DRIVERS` (driving `q_hold` with direction `"more"`) and `_TR_FOLLOWS`.
5. **Space COP simulator spy (`tests/plants.py` / `tests/features_plan.py` `#4167`, `fast 1/4`)**: `#4807` began populating `res.buffer_temp_trajectory` for unvalved two-zone plans while `heat_price.space_cops` and `simulate_step` still gate flow-priced COP on `mixing_valve.is_throttling(model.params.mixing_valve_mode)`. Gate `flow` in `tests/plants.py::_hp_sim_cops` on `res.buffer_temp_trajectory and _mv.is_throttling(model.params.mixing_valve_mode)`.

Alternatives considered and rejected:
- Re-inlining `env_caps` and `np.minimum(caps, env_caps)` inside `HeatPumpOptimizerCoordinator._solve_record` would duplicate `quiet_windows.tighten_caps` and exceed zero-headroom `class_excess_loc` (`16375`) and `max_class_loc` (`7428`).
- Ignoring an unused `_fn` parameter inside `coordinator.py`'s lambda (`lambda _fn, *a: _await_off_loop(self.hass, room_record.identifiability_report, *a)`) would silently ignore a future callable change in `room_record._refresh`.
- Removing `identifiability_report` from `room_record.py` would break `tests/features.py`'s `patch.object(_rr, "identifiability_report", ...)`.

Not touched: `tests/entities.py`, `tests/features.py` freeze manifest or `R12-SEAM-learners-sysid` span, `R11 N-confounded-learner` barrier map, `tests/structure_budgets.json`, `VERSION`, `manifest.json` version, `RELEASE_NOTES.md`.

## Head

`6ae26353b0db94dad9ba7413c2abe1b9fd0d3225` (base `d2a01cd32165bbf7550b5a66264aad5a76c6f3ed`)

## Mutation proof

Hand-reverted and single-site mutation checks (commits `6149025f81` and `6ae26353b0` hold the identical production diff over `d2a01cd321`):

- `coordinator.py` `async_note_and_refresh` worker call site reverted to `lambda fn, *a: _await_off_loop(self.hass, fn, *a)` (as at `d2a01cd321`): `PYTHONPATH=tests/hastub python3 tests/deployment_shape.py` exited 1 with `FAIL every worker call site resolved to an object  [line 5999: fn does not resolve]`; at head, it exited 0 with `ALL DEPLOYMENT SHAPE CHECKS PASSED` and verified `coordinator.py:5999 room_record.identifiability_report` in the child interpreter. Note: `tools/audit/seat/mutant_run.py --probe --in-place --diff origin/main...HEAD --mutant "custom_components/heatpump_optimizer/coordinator.py:5999 LINE_REVERT" --cmd "env PYTHONPATH=tests/hastub python3 tests/deployment_shape.py"` reported `VACUOUS ... rule A` because `tests/deployment_shape.py` is pre-existing (not modified by this diff).
- `fabric_learning.py` `fold_joint_heat_loss_and_gains` reverted (`g_hi = INTERNAL_GAINS_MAX_FACTOR * max(g0, 0.05)`): R9-P3 `_r9p3_groups` returned `{'internal_gains': (['floored in two functions'], ['fabric_learning._internal_gains_ceiling', 'fabric_learning.fold_joint_heat_loss_and_gains'], [])}`; at head, it returned `{}` across `129` modules.
- `fabric_learning.py` `_internal_gains_ceiling` floor mutated `0.05 -> 0.1`: `fold_internal_gains(None, ThermalParameters(internal_gains=0.0), ..., 1.0, 0.25)[3]` moved from `0.15` (head) to `0.30` (mutated).
- `room_record.py` `_refresh` 2-arg call reverted against head's `_rh_off_loop(history)`: raised `TypeError: _rh_off_loop() takes 1 positional argument but 2 were given`.
- Updated `tests/features.py` envelope-composition assertion: head `True`; replacing `power_caps_extra=quiet.caps` with `power_caps_extra=None` -> `False`; replacing `np.minimum(caps, other)` with `caps` in `tighten_caps` -> `False`.
- `tests/plants.py` `_hp_sim_cops` reverted (`flow = buf if res.buffer_temp_trajectory else None`) on `two zones`: `seen` collapsed to `[]` (failing `#4167`); at head with `_mv.is_throttling(model.params.mixing_valve_mode)`, `two zones` passes with `step0_flow=None` and `valve, flow-priced COP` passes with `step0_flow=40.0`.
- `tests/features_model.py` `_TR_DRIVERS` / `_TR_FOLLOWS` at `origin/main` (`("sysid", "_held_state")`) failed both census checks in CI run `50945929195` (`job 157274077507`); at head (`("sysid", "_held_equilibrium")`), `tests/features_model.py` exited 0 (`ALL 323 FEATURE CHECKS (MODEL SEAM) PASSED`).

## Null control

Measured against `d2a01cd32165bbf7550b5a66264aad5a76c6f3ed` (and `08797b8b9d` CI run `50945929195`):

- `R9-P3`: `{'internal_gains': (['floored in two functions'], ['fabric_learning.fold_internal_gains', 'fabric_learning.fold_joint_heat_loss_and_gains'], [])}` (failed before; `{}` across `129` modules at head).
- `the envelope composes through caps_extra, never a second channel`: `"np.minimum(caps, env_caps)" in inspect.getsource(HeatPumpOptimizerCoordinator._solve_record)` returned `False` at `d2a01cd321` (failed before; updated assertion returns `True` at head).
- `PYTHONPATH=tests/hastub python3 tests/deployment_shape.py`: exited 1 at `d2a01cd321` with `FAIL every worker call site resolved to an object  [line 5999: fn does not resolve]` (exited 0 at head with `ALL DEPLOYMENT SHAPE CHECKS PASSED`).
- `sysid._held_equilibrium` probe (`two_zone_enabled=True, mixing_valve_mode="manual", buffer_tank_volume=500.0`, `observed=21.0, outdoor=-5.0`): `q_hold` unset=`3.613254`, tank room `8 °C`=`3.658676` (`>` unset), buffer-room probe `20 °C`=`3.613254` (`==` unset), buffer-room probe `8 °C`=`3.658676` (`>` unset); returned `ThermalState` tuple `[:6]` stays equal to unset across all rows.
- `tests/plants.py` `#4167` probe: `nameplate law` (`buf_len=0, step0_flow=None`), `valve, flow-priced COP` (`buf_len=97, step0_flow=40.0`), `two zones` (`buf_len=97, step0_flow=None`) all match `res.space_cop[i]`; old un-gated `flow=buf` yields `seen=[]` on `two zones`.
- Boundary inputs for `_internal_gains_ceiling`: `internal_gains=0.0` clips both `fold_internal_gains` and `fold_joint_heat_loss_and_gains` at `0.15` (`3.0 * 0.05`); `internal_gains=0.3` clips both at `0.90` (`3.0 * 0.3`).
- `room_record` cache null control: calling `async_refresh_report` twice with no new cycle returns the identical dict object and invokes `run_report` exactly once.

## Figures

- `tests/deployment_shape.py`: `PYTHONPATH=tests/hastub python3 tests/deployment_shape.py` -> `ALL DEPLOYMENT SHAPE CHECKS PASSED` (exit 0), including `coordinator.py:5999 room_record.identifiability_report` imported from `custom_components` in the deployment tree.
- `tests/features_surface.py`: `PYTHONPATH=tests/hastub python3 tests/features_surface.py` -> `ALL 842 FEATURE CHECKS (surface) PASSED` (exit 0).
- `tests/features_model.py`: `PYTHONPATH=tests/hastub python3 tests/features_model.py` -> `ALL 323 FEATURE CHECKS (MODEL SEAM) PASSED` (exit 0).
- `tests/structure.py`: `python3 tests/structure.py` -> `STRUCTURE RATCHET PASSED` (exit 0; `class_excess_loc=16375`, `max_class_loc=7428`, `module_excess_loc=21519`, `seam_cut_total=416`, `coordinator_attrs=132`, `unloaded_package_imports=0`, `dead_top_level_symbols=0`, `dead_methods=0`; `tests/features_model.py` and `tests/plants.py` are outside `custom_components/` and re-verified by `prepr.sh`'s `merged structure`).
- `dev/audit/harnesses/features_freeze.py`: `python3 dev/audit/harnesses/features_freeze.py --check` -> `FEATURES FREEZE: REFUSED (2 refusal(s))` (same 2 pre-existing `#4812` refusals: span `R12-SEAM-learners-sysid`, `106618 > 106226`; `tests/features.py` net delta `0` lines).

## Red checks

- `tests / fast (3.14, 1/4)` (`tests/features_plan.py`, `#4167` `two zones`): introduced by `#4807` (`a68c4768dc`), because `optimizer.py` began populating `buffer_temp_trajectory` for unvalved two-zone plans while `tests/plants.py::_hp_sim_cops` did not gate `flow` on `mixing_valve.is_throttling`. Process state: scoped PR gate did not select `tests/features_plan.py` `#4167` for the `plants.py` assumption. Cheaper detector: `_hp_sim_cops` direct check on `two zones` and `valve, flow-priced COP` already exists; fixed here in `tests/plants.py`.
- `tests / fast (3.14, 2/4)` (`tests/features_model.py`, `_TR_DRIVERS` / `_TR_FOLLOWS` census): introduced by `#4812` (`4072139c8c`), because `sysid._held_equilibrium` became the `buffer_room_temp` AST reader while `_held_state` became a 1-line wrapper. Process state: scoped PR gate did not select `tests/features_model.py`'s buffer-room census. Cheaper detector: `tests/features_model.py` already exists; fixed here by updating both sets to `("sysid", "_held_equilibrium")` and driving `q_hold` (`"more"`).
- `tests / fast (3.14, 3/4)` (`tests/features.py`, R9-P3 `internal_gains` floored in two functions): introduced by `#4812` (`4072139c8c`), because `#4812` duplicated `INTERNAL_GAINS_MAX_FACTOR * max(g0, 0.05)` in `fold_joint_heat_loss_and_gains` instead of calling a shared helper. Process state: scoped PR gate did not select the R9-P3 span in `tests/features.py`. Cheaper detector: `R9-P3` AST check in `tests/features.py` already exists (~1 s standalone); fixed here by routing both sites through `_internal_gains_ceiling`.
- `tests / fast (3.14, 3/4)` (`tests/features.py`, `the envelope composes through caps_extra, never a second channel`): introduced by `#4807` (`a68c4768dc`), because `#4807` extracted `np.minimum(caps, env_caps)` from `_solve_record` into `quiet_windows.tighten_caps` without updating the source-substring check. Process state: scoped PR gate did not select the span at line 23823 of `tests/features.py`. Cheaper detector: already exists in `tests/features.py`; updated here at constant line count to verify the full `tighten_caps` -> `compose_with_silent` -> `power_caps_extra` / `power_caps_reasons` route.
- `tests / fast (3.14, 4/4)` (`tests/deployment_shape.py`, `line 5999: fn does not resolve`): introduced by `#4812` (`4072139c8c`), because the cycle call site passed `lambda fn, *a: _await_off_loop(self.hass, fn, *a)`. Process state: `deployment_shape.py` ran on main after merge rather than blocking `#4812`. Cheaper detector: `tests/deployment_shape.py` already exists (~15-23 s); fixed here by passing `room_record.identifiability_report` directly.
- `mutation` (`tests / mutation`): `ci_predict` reports 3 newly added unpinned sites in `custom_components/heatpump_optimizer/fabric_learning.py` (listed under `## Unpinned sites`) after extracting `_internal_gains_ceiling` and dropping the stale `fold_internal_gains.CLAMP_DROP.4f4f9fef.json` anchor. Cause: moving the clip floor from `fold_internal_gains` into `_internal_gains_ceiling` generates new site hashes. Process state: `mutation-autofix` pins `custom_components/` sites automatically once the PR runs (`ci-autofix.md`). Cheaper detector: `tests/features_surface.py` exercises `fold_internal_gains` at `internal_gains=0.0` (0.15 kW floor); standing cost is covered by `tests / mutation` (`mutation-autofix`).
- Pre-existing out-of-scope red check: `dev/audit/harnesses/features_freeze.py --check` (`R12-SEAM-learners-sysid`, `106618 > 106226`) is owned by the separate `fix-main-4812-entities` change.

## Unpinned sites

- `custom_components/heatpump_optimizer/fabric_learning.py:210 CLAMP_DROP`: pinned by `mutation-autofix` (`custom_components/` lane); `tests/features_surface.py` pins the `0.05` kW floor via `fold_internal_gains(..., internal_gains=0.0)` yielding `0.15` kW (and `0.05 -> 0.1` moves it to `0.30`).
- `custom_components/heatpump_optimizer/fabric_learning.py:210 RETURN_DEL`: pinned by `mutation-autofix` (`custom_components/` lane); removing the return returns `None` and raises `TypeError` in `np.clip` inside `fold_internal_gains` (`tests/features_surface.py`).
- `custom_components/heatpump_optimizer/fabric_learning.py:243 CLAMP_DROP`: pinned by `mutation-autofix` (`custom_components/` lane); `tests/features_surface.py` checks `fold_internal_gains` clips to `[0.0, _internal_gains_ceiling(params)]`.
- Also listed by `tools/audit/seat/mutant_run.py --diff origin/main...HEAD --list` (not separately mutated via `mutant_run.py`): `room_record.py:25,91,98,102,107,111`, `coordinator.py:5998`.

## Forward-carry

none

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
