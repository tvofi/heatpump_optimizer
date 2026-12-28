Fix review: blocked dfbbe66ac77e7a8c6d55ee5026db84d00723b6ff code-defect: solve_gate.py:308 NameError, tank_memory.py read_lower leak, generality_matrix.py DhwStore.combi AttributeError, mypy 16 errors, origin/main conflicts

bus-nonce: c352aa9da9140be96fa98ea564c15370

## Round

Round 2 adversarial fix-review of re-joined Batch T (`R12-OWNER-COMBI-LAYERED` `fe5bc6d3ee07c455d319356719080315554f0c46` + `R12-OWNER-SLOW-DEVICE-FALLBACK` `239311dc47cc1f97fdad63a87bc98750cf2d822c` + `#4931` regression check, stacked on Wave alpha2 `4e8e9bd15dc1584ed5ffb767d0b5b0a227a26106`) at `dfbbe66ac77e7a8c6d55ee5026db84d00723b6ff`.

## Blocking Findings

1. **Runtime `NameError` in `custom_components/heatpump_optimizer/solve_gate.py:308` (introduced in `239311dc47`)**
   - `solve_gate.py:65` imports `from dataclasses import dataclass, field` without `replace`.
   - `solve_gate.py:308` calls `replace(record, inputs=work.shortened(record.params, record.inputs, due, minutes))`.
   - Direct call raises `NameError: name 'replace' is not defined` (`ev/probes.txt`).
   - `tests/worker_deadlines.py` `shortened_solves` (called at `tests/features_plan.py:4288`) prints `NameError: name 'replace' is not defined` and fails `a computer that never finishes a full solve gets a plan: with none in force the shortened one follows the killed one at once` (`ev/cancel-hybrid-and-shortened.txt`, `ev/features-plan-timeout-tail.txt`). Full `tests/features_plan.py` hit this `NameError` twice plus cascading `TypeError: replace() should be called on dataclass instances` at `tests/worker_deadlines.py:334` (`base = coord._optimization_result` is `None` after the failed solve).

2. **`tests/typing_ruler.py --mypy` fails: 16 errors vs recorded 0 (+16)**
   - Measured with pinned `mypy 2.4.1`, `homeassistant-stubs 2026.9.3`, `scipy-stubs 1.18.1.1`: 6 of 14 checks failed (`arg-type=5`, `attr-defined=1`, `name-defined=3`, `return-value=1`, `union-attr=6`; `type_ignores=0` ok) (`ev/typing-ruler.txt`, `ev/mypy-errors.txt`).
   - Attribution across base, parents, and merge commit `9b8815624f`:
     - `239311dc47` (2 errors): `solve_gate.py:308` (`name-defined`: `replace`, runtime crash above); `duty_legs.py:32` (`attr-defined`: `thermal_model.py:1297` switched `MIN_RUNNING_DRAW_KW` from assignment to `from .const import MIN_RUNNING_DRAW_KW` without explicit re-export).
     - `fe5bc6d3ee` (2 errors): `assistant.py:814` (`arg-type`, `return-value`: `parse_tuning_answer` narrowed `shape_fn` from 5-bool tuple to 4-bool tuple while `parse_setup_answer` still passes a 5-bool lambda; runtime `parse_tuning_answer` lines 408/412/420 only compare tuples for equality).
     - `9b8815624f` (2 errors): `dhw_charges.py:539,545` (`name-defined`: merge dropped `DhwStore` from `if TYPE_CHECKING:` line 37 while keeping `hold_steps(store: DhwStore, dt: float)` and `shows_a_cycle(..., store: DhwStore, dt: float)`).
     - Wave alpha2 `4e8e9bd15dc1` (10 errors, pre-existing): `away.py:451,454` (`arg-type`: `_SetbackConfig` passed to `_solve_fields`); `coordinator.py:4462,4463,4469,4471,4472,4473,4474,4481` (`union-attr` x6, `arg-type` x2: `_update_external_heat_detection` does not narrow `reader: InputReader | None`).

3. **Option 1B `read_lower=False` leak in `tank_memory.py` + `coordinator.py:5588-5589` join**
   - `tank_levels` documents that a combi store reads the lower probe only when `read_lower` is set and two distinct probes are configured.
   - `coordinator.py:5588` calls `tanks.async_fallback(ctx._config, params, dhw, buffer_reading)` -> `async_note` records `buffer_reading` into `self.records["buffer"]` even when `params.combi_read_lower_probe` is `False` (`tank_in_tank`).
   - When `result is None`, `tank_levels` replaces `buffer` with `InputReading(buffer.key, None)`, and `_tank_seed` falls back to `stand_in("buffer")`, which returns the saved lower probe (`31.0`, `buffer_source='kept'`). When `dhw` is unavailable and `buffer` is ok (`31.0`) with `read_lower=False` and `result is None`, `stand_in("dhw")` ignores `combi_read_lower_probe` (`if params.one_store: names = _TANKS`) and returns `dhw=31.0` (`dhw_source='kept'`). Reproduced for both 1-zone and 2-zone (`ev/probes.txt`).
   - `tests/features_dhw.py:1816-1828` only tests `read_lower=False` with `plan_c=44.0` and `fallback=None`; `tests/features_dhw.py:1864-1873` (`_r12_combi_stand`) uses default `combi_read_lower_probe=True`.

4. **`tests/generality_matrix.py:710,715` crashes with `AttributeError`**
   - `fe5bc6d3ee` removed `DhwStore.combi` (`@dataclass(frozen=True, slots=True)` has no `combi` field) and updated lines 106 and 397, leaving lines 710 and 715 reading `params.dhw_store.combi`.
   - `execute_row(0, row, spec, horizon_h=2.0, step_min=30)` raises `AttributeError: 'DhwStore' object has no attribute 'combi'` (`ev/generality-matrix-repro.txt`).

5. **Merge conflict against `origin/main` `0a62438dcd9d91bc81b0dd6e1fba6a5999b3b1af` (`rc=1`)**
   - `git merge-tree --write-tree origin/main HEAD` resolved `tests/structure_budgets.json` via `LEDGER-MERGE`, and reported conflicts in `tests/features.py`, `tests/features_actuation.py`, and `tests/features_frozen_budgets.json` (`ev/merge-tree.txt`).

## Notes

- Note: dead-shim: `custom_components/heatpump_optimizer/dhw_charges.py:542` (`hold_steps`) replaced `store.combi` with `getattr(store, "combi", False)` during `9b8815624f`; `fe5bc6d3ee` had deleted `hold_steps`/`shows_a_cycle`. Because `DhwStore` has no `.combi` attribute, `hold_steps` always returns `0` in production (consistent with `thermal_model.py:4194-4215`, where space heating does not draw down the DHW tank), while `tests/features_dhw.py:1405-1413` passes `SimpleNamespace(combi=True)` to test the dead branch.
- Note: stale-test-config: `tests/features_dhw.py:1719` passes `dhw_combi_tank_enabled=True` into `_r12_guard`, which builds `ThermalParameters.from_config` (not `store_as_two_tanks`), so that `combi_store` row runs with `one_store=False` (`ev/probes.txt`).
- Note: probe-fallback: `pump_arbiter.py:1857` passes `getattr(inp.params, "one_store", False)` to `duty_switch.note_charge` (inherited from `fe5bc6d3ee`). When `dhw_temp_entity` is unavailable, `duty_switch.py:837-845` falls back to `buffer_tank_temp_entity` (`31.0`) as `charge_peak_c` regardless of `combi_read_lower_probe` (`ev/probes.txt`).
- Note: docstring: `custom_components/heatpump_optimizer/coordinator.py:5392` inserts `issues.note_shortened(...)` above `_solve_landed`'s docstring, detaching `_solve_landed.__doc__`.
- Note: unrun-full: Full `tests/features_model.py` (857/857 requested) and the remainder of `tests/features_plan.py` past `shortened_solves` exceeded the 600 s wall timeout (exit `-1`) under VM load average 8.34–8.96 across 4 CPUs. `tests/features_model.py` had buffered stdout with no failure output before timeout; `tests/features_plan.py` had already logged `NameError: name 'replace' is not defined` twice and `TypeError: replace() should be called on dataclass instances` (`ev/features-plan-timeout-tail.txt`).
- Note: stale-harnesses: Pre-existing harnesses under `dev/audit/harnesses/` (`disinfection_cycle.py`, `disinfection_solve.py`, `disinfection_guarded.py`, `disinfection_reopen.py`, `r10_combi_tank.py`, `r11_d0_combi_dhw_breach_price.py`, `r11_d0_solver_basins.py`, `r11_nightly_cold_rank_p2.py`, `r12_circulation_tank_stop.py`, `disinfection_guarded_houses.json`) still reference `dhw_combi_tank_enabled` or `combi_tank_active`.

## Evidence

- RESULT head measured: `dfbbe66ac77e7a8c6d55ee5026db84d00723b6ff` (detached worktree, clean)
- RESULT origin/main: `0a62438dcd9d91bc81b0dd6e1fba6a5999b3b1af`, merge-base `4b559714ef6ed1d2aa1876036241ed89a947bfb3`
- RESULT roles diff vs origin/main: empty
- RESULT VERSION, manifest.json, RELEASE_NOTES.md: untouched vs both `4e8e9bd15dc1` and merge-base with `origin/main`
- RESULT merge-tree vs origin/main: rc=1; `LEDGER-MERGE` resolved `tests/structure_budgets.json`; conflicts in `tests/features.py`, `tests/features_actuation.py`, `tests/features_frozen_budgets.json` (`ev/merge-tree.txt`)
- RESULT `tests/structure.py`: rc=0, `STRUCTURE RATCHET PASSED` (25/25 metrics exact match including `dfbbe66ac7` tighter budgets: `class_excess_loc=14996`, `inherited_excess_loc=754`, `max_class_loc=6484`, `module_excess_loc=18965`) (`ev/structure-closure-slow-tail.txt`)
- RESULT `tests/closure.py no-copies`: rc=0 (`ev/structure-closure-slow-tail.txt`)
- RESULT `dev/audit/harnesses/r12_slow_device_cycles.py --self-test`: rc=0, `RESULT self_test=ok` (`ev/structure-closure-slow-tail.txt`)
- RESULT `tests/guard_pins.py`: rc=0, `ALL 670 GUARD PIN CHECKS PASSED` (`ev/guard-pins-tail.txt`)
- RESULT `tests/features_dhw.py`: rc=0, `ALL 194 FEATURE CHECKS (DHW SEAM) PASSED` (`ev/features-dhw-tail.txt`)
- RESULT `tests/worker_deadlines.py` `run()`: 27/27 `ok` (`ev/worker-deadlines-run.txt`); `unload_mid_solve` + `shortened_solves` + `pace_kept`: 4 `ok`, 1 `FAIL` (`NameError: name 'replace' is not defined`) (`ev/cancel-hybrid-and-shortened.txt`)
- RESULT `tests/features_plan.py` `_rs_cancel_and_hybrid` + `#4931` ancestry: `9d15551c2e` is an ancestor on Wave alpha2 `4e8e9bd15dc1`; `_replay_interval` propagates `CancelledError` unlogged; `_hybrid_replayed` suppresses under `WORKER_STOPPING=True` and warns under `WORKER_STOPPING=False`; mutant `log_latch.worker_stopping -> False` breaks suppression (`ev/cancel-hybrid-and-shortened.txt`)
- RESULT `tests/features_model.py`: NOT VERIFIED (exit -1 at 600 s wall timeout under VM load avg 8.34–8.96)
- RESULT `tests/features_plan.py` (full): FAILED / timed out (exit -1 at 600 s after `solve_gate.py:308` `NameError` and `worker_deadlines.py:334` `TypeError`) (`ev/features-plan-timeout-tail.txt`)
- RESULT `tests/typing_ruler.py --mypy`: rc=1, 6 of 14 checks FAILED, 16 errors vs recorded 0 (`ev/typing-ruler.txt`, `ev/mypy-errors.txt`)
- RESULT join files inspected:
  - `coordinator.py`: `params.one_store` / `params.combi_read_lower_probe` passed at lines 4475-4476 (safe, `fallback=None`) and 5588-5589 (leaks under `read_lower=False` when `result is None`, Blocking Finding 3); `sync_combi_store_issue` at line 5654; `dhw_probe_isolated` at line 5679; `issues.note_shortened` above docstring at line 5392.
  - `tank_memory.py`: `tank_levels` unified with `read_lower` and `fallback`; `stand_in` still uses `if params.one_store: names = _TANKS` (Blocking Finding 3).
  - `pump_schedule.py:166`: `not params.one_store and not params.nzone_active` (consistent with `fe5bc6d3ee`).
  - `emitters.py:57`: `("combi", p.one_store)` (consistent with `fe5bc6d3ee`).
  - `duty_switch.py`: `SwitchContext.combi`, `_Record.combi`, and `approach_inputs(..., params)` removed cleanly across `duty_switch.py` and `pump_arbiter.py:1593`; `note_charge` retains `one_store` fallback (Note).
  - `pump_arbiter.py:1857`: passes `getattr(inp.params, "one_store", False)` to `duty_switch.note_charge`; `run_open` / `run_step` kept cleanly.
  - `dhw_charges.py`: `work.current().budget is None or planner.model.params.one_store` kept at line 566; `hold_steps` uses `getattr(store, "combi", False)` (Note) and `DhwStore` missing from `TYPE_CHECKING` (Blocking Finding 2).
  - `optimizer.py:1887,2075-2076`, `dhw_planner.py:1483,1501`, `work.py:242`: `work.current().walked(...)` and `params.one_store` preserved alongside R12 two-tank paths.
