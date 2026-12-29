## Head

40ece60994b595fecb772a2d002051855993572f

## Summary

Cloud prototype build for **Round 13 True N-Zone / Per-Room Model (Phase 2: `R13-NZONE-P1..P3`)** over `origin/handoff/r12-batch-r-plus-combi-layered` (`bd31cd4bf8b9b4539c2efb6e6efcc71108b3c182`), implementing the approved Revision 2 design substrate.

**Do NOT open a PR yet** — Round 12 (`v12.0.0`) closes first.

- **P1 (Schema & 1-Room Builder)**:
  - Restored `ZoneActuationSlot` (`monitor`/`climate`/`valve`, `min_flow_share`, hardware bounds, `override_hold_minutes >= 120`, `trv_proportional_band_k`) on `ZoneGroupSpec` in `custom_components/heatpump_optimizer/zone_groups.py`, omitted on serialize when `None`, with nested lossless validation and updated `tests/features_inputs.py`.
  - Added `rooms_to_zone_groups()` (1-room-per-group builder preserving single-room `actuation_slot` verbatim, keeping first room ID on multi-room splits, and pruning dangling adjacency) in `custom_components/heatpump_optimizer/entry_config.py`.
  - Registered `store_schema.DOMAINS["zone_actuation"]` and updated `README.md` store census (`24` files).
- **P2 (Controllable `u_{k,i}` Physics)**:
  - Added `CLOSED_THERMOSTAT_PART`, `BENT_MIN_K`, `EMITTER_EXPONENT`, `EMITTER_REF_DT_K`, and `effective_ua()` in `custom_components/heatpump_optimizer/valve_store.py`, plus array `ua` support in `direct_excess_kw` keeping the scalar path untouched.
  - Added optional `zone_open` (`[n, K]` or `[B, n, K]`) and `zone_leakage` in `custom_components/heatpump_optimizer/zone_physics.py` (`simulate_nzone`, `_unvalved_flows`, `_valved_flows`), preserving bitwise 0-ULP parity when `zone_open is None`, and extracted shared `nzone_setup()`.
- **P3 (Exact Reverse-Mode Discrete Adjoint)**:
  - Added pure `custom_components/heatpump_optimizer/zone_adjoint.py` implementing consistent C^1-smooth `(J_tilde, grad J_tilde)` with `BENT_MIN_K` softplus floor, smooth soft-min/soft-max valve saturation, log-sum-exp capacity peak, vectorized `rounded_hinge` comfort, C9/hydraulic minimum-flow barrier, two-level reverse tape over `n_sub` inner sub-steps plus outer `store_below_kw`/`buffer_charged`, `tank_bounded_draw`, `WOOD_TANK_MAX_TEMP`, joined two-tank coupling, `SecondSource` series lift, COP map/Carnot/part-load derivatives, deadline guard, and GIL yields.
- **Harness & Ledger Cleanup**:
  - Added `dev/audit/harnesses/r13_nzone_bench.py`.
  - Removed 2 stale mutation pins (`valve_store.py:direct_excess_kw CMP_BOUND 3101b355` and `zone_groups.py:_lost_keys RETURN_DEL da309d5d`).

## Verification

- `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 python3 -I dev/audit/harnesses/r13_nzone_bench.py` (at `7f54d6544f52`; follow-up `40ece60994b5` only deletes 2 JSON files under `tests/mutation_ledger/`): **PASS**
  - P1 schema validation, lossless round-trip, `rooms_to_zone_groups()`, `store_schema.DOMAINS["zone_actuation"]`: PASS
  - P2 null control (`N=1, 2`, unvalved & valved): **0 ULP** (`zone_open=None`), **`< 1e-12 K`** (`zone_open=ones`)
  - Exact energy conservation across all 7 plant cells (incl. `0.04 kWh/K` bathroom `n_sub >= 2`, combi-layered `store_below_kw`, wood joined, `SecondSource`, mixed bypass): **`2.220e-16` to `2.665e-15 kWh`** (`<< 1e-12 kWh`)
  - Central-FD adjoint parity across all 14 checks (all 8 topologies, `cop_map`, `Delta T = 0.0 K`, active `direct_excess_kw`, active `tank_bounded_draw`, active `WOOD_TANK_MAX_TEMP`): **`5.860e-09` to `2.379e-07`** (`<< 1e-6`)
  - Joint L-BFGS-B descent check: `J0=16.6439 -> J1=14.9560` (35 evals)
  - Scaling (`n=96, n_ctrl=48, dt=0.25 h`, single-thread BLAS):
    - `K=1` (`N=2`, `d=144`): `7.575 ms`/grad, `0.909 s` est. 2x60 evals, `46.6 KiB` peak alloc
    - `K=8` (`N=12`, `d=480`): `13.614 ms`/grad, `1.634 s` est. 2x60 evals, `113.2 KiB` peak alloc
    - `K=12` (`N=18`, `d=672`): `11.968 ms`/grad, `1.436 s` est. 2x60 evals, `150.9 KiB` peak alloc
    - `K=32` (`N=48`, `d=1632`): `18.314 ms`/grad, `2.198 s` est. 2x60 evals, `339.1 KiB` peak alloc
  - `D9` `B2` `asyncio` 1 ms heartbeat max lag at `K=32`: **`25.16 ms`** (limit `100 ms`)
- `tests/typing_ruler.py --mypy` (`mypy 2.4.1`, `homeassistant-stubs 2026.9.3`, stub-free): **ALL 9 typing-ruler checks PASSED** (`0` errors, `0` `type_ignores`)
- `PYTHONPATH=tests:tests/hastub python3 tests/features_inputs.py`: **ALL 378 FEATURE CHECKS (inputs) PASSED**
- `README.md` vs `store_schema.DOMAINS` census check: **PASS** (`24` files)
- `tests/structure.py` `measure()` / `ratchet()` (no raises to `tests/structure_budgets.json`):
  - `class_excess_loc=14077`, `module_excess_loc=16770`, `duplication_copies=0`, `in_function_copies=0`, `dead_nested_functions=0`, `functions_cc_over_15=23`, `functions_cc_over_25=5`, `max_cc=44`, `import_cycle_modules=0`, `coordinator_attrs=101`, `seam_cut_total=306` — all `<= budget`.
  - Expected prototype-only unreferenced symbols until P4/P6a/P6b wire them in: `dead_top_level_symbols=55`, `dead_methods=1`.
- `tools/audit/seat/ref_privacy.py guard --strict`: **PASS** (exit 0)
- `VERSION`, `manifest.json`, `RELEASE_NOTES.md`, `tests/structure_budgets.json`: untouched.

## Prototype handoff notes (why `body_push.sh` predictor exited 1)

`body_push.sh` invokes `ci_predict.py --base origin/main` (`d36419773290`), whereas this standalone prototype branches off unmerged `bd31cd4bf8b9` (`origin/handoff/r12-batch-r-plus-combi-layered`) with no PR/roster entry:
- `AGREEMENT UNMERGED`: `bd31cd4bf8b9` predates/conflicts with `d36419773290` (expected until R12 closes and this is rebased onto `v12.0.0`).
- `UNCLASSIFIED`: `custom_components/heatpump_optimizer/zone_adjoint.py` and `dev/audit/harnesses/r13_nzone_bench.py` are intentionally not yet added to `tests/closures.json` or `tests/closure.py` `INERT` (re-derive closures once P4 wires `zone_adjoint.py` into `optimizer.py`).
- Both stale mutation pins flagged by `ci_predict.py` were removed in `40ece60994b5`.
