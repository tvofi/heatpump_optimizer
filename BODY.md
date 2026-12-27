## Summary

Reduces CPU cost of the exact-step zone engine (`R12-ONE-ENGINE-CPU`, based on `R12-ONE-ENGINE-P2` code commit `97df6db202d8407eccdf1c917e0003940bc45a38`) while keeping bitwise identity across every optimized path.

Resumed from snapshot `3340000b734f82d46ba445abedbe7f6a8c32b8f2` (column layout, span walks via `parted`/`_spans`, hoisted `ZoneCircuits`, independent space/DHW sides and known schedules through `simulate_trajectory_batch`).

Changes on top of `3340000b734f82d46ba445abedbe7f6a8c32b8f2` through `9b6a5a2343147a6d172022d02abacdf71f653387`:

1. `batchmath.py` (`rounded_hinge`) and `zone_solver.py` (`comfort_terms`): `comfort_terms` allocated full `[B, K, n]` arrays (up to 14.3 MB each at `B=582, K=32, n=96` under `lockstep.py` multi-start batching), dominating solves through glibc `mmap`/`munmap` and page faults (3,661.4 ms wall per call on `big(582)` 32 groups). Evaluating per zone in row chunks capped at `chunk = max(1, 12288 // max(n, 1))` keeps both scratch buffers below glibc's mmap threshold (~96 KB at `n=96`) and inside L2 cache, and skips `rounded_hinge` + `row_sums` when `np.all(b <= -half)` (NaN-safe). `rounded_hinge(over, width, out=None, scratch=None)` unifies the in-place and allocating paths so `dead_top_level_symbols` remains 0 while keeping existing callers unchanged. Result: 32.2 ms CPU (15.0 ms comfortable), bit-exact.
2. `valve_store.py` (`_flow_balance`, `ZoneCircuits.any_bypass`, `nzone_valve_delivery`): caches the steady zone balance solve in `@lru_cache(maxsize=4)` keyed on `(zones, losses_bytes, ua)` (same pattern and cache size as `zone_physics._operators`), returns immutable `tuple` entries for `loss_sums` and `series_sums` (with read-only `weights`) to prevent cache poisoning, and uses the 1D mixed inlet directly when no circuit bypasses the valve.
3. `zone_groups.py` (`_weighted_sum_last`, `house_temperatures`, `zone_loss`): accumulates weighted air and slab sums across `k` in place for batched arrays instead of allocating full `[B, n+1, K]` products, and guards `zone_loss` for empty `n=0` horizons.
4. `zone_physics.py` (`simulate_nzone`, `_horizon_spans`, `_run_span`, `_scatter_values`, `_scatter_span`, `_scatter_end_slabs`, `_assemble_nzone_run`, `house_tracks`, `parted`, `dhw_clock_hours`, `end_state`, `uncoupled_dhw_tracks`), `thermal_model.py` (`simulate_trajectory_batch`, `simulate_trajectory_with_dhw`), `optimizer.py` (`objective_batch`, `_replay_end_state`): writes span outputs directly into final C-order `[B, K, n+1]` arrays (removing the `[n+1, N, B]` `nodes` intermediate buffer and 3D fancy-index scatter), adds `full_tracks: bool = True` so `objective_batch` keeps only end-of-horizon slabs (`[B, K, 1]`) and house summaries while skipping unused flow books, guards `parted()` and `simulate_nzone()` for empty batch/horizon shapes (`B=0` or `n=0`), factors `simulate_nzone` to CC 8 (all helpers CC <= 12), moves `end_state`, `dhw_clock_hours`, and `uncoupled_dhw_tracks` from `thermal_model.py` into `zone_physics.py` (keeping `simulate_trajectory_with_dhw` at CC 15 and lowering `module_excess_loc` and `class_excess_loc`). Result on `big(582)` 32 groups, valve 300 L: 401.0 ms -> 121.6 ms CPU (user 94.0 -> 75.8 ms, sys 307.1 -> 45.8 ms, minor page faults 2,618 -> 789; 3.30x faster), bit-exact.
5. `tests/structure_budgets.json`: lowered `class_excess_loc` (`15515 -> 15512`, -3) and `module_excess_loc` (`19947 -> 19946`, -1) via `structure.record_budgets` (zero raises).
6. `tests/features_surface.py`: expands `R12-ONE-ENGINE-CPU` with `SecondSource` under `full_tracks=False`, parabola-interior comfort bounds (`20.01` and `21.99` at `width=0.1`), isolated NaN propagation inside an otherwise comfortable chunk, `_flow_balance` `ua` cache key and immutability, `_weighted_sum_last` and `house_temperatures` vs `sum_groups` across 1D/2D/3D shapes (including the last zone), and empty batch/horizon checks. Testing `zone_groups` in this section gives `surface` 3 modules (`zone_groups`, `zone_physics`, `valve_store`) vs `model` 2 (`batchmath`, `thermal_model`) and `plan` 1 (`zone_solver`), so `tests/features_surface.py` is its home seam under `features_freeze.py --check`.

### Rules and constants added

- `zone_solver.py:comfort_terms`: `chunk = max(1, 12288 // max(n, 1))` — memory-blocking cap (~96 KB per scratch buffer at `n=96`, under glibc's 128 KB `MMAP_THRESHOLD`). Without it, `lockstep.py` batches (`B=582`) allocate 14.3 MB temporaries per operation and trigger thousands of page faults.
- `valve_store.py:_flow_balance`: `@lru_cache(maxsize=4)` — matches `zone_physics._operators` cache size. Without it, `nzone_flow_set` repeats `np.linalg.solve` on identical weather every batch (~7.3 ms/batch at 32 groups behind a valve).
- `zone_physics.py:simulate_nzone` / `thermal_model.py:simulate_trajectory_batch`: `full_tracks: bool = True` — callers needing only end slabs and house summaries opt out of allocating `[B, K, n+1]` slab history and unused flow books. Without it, `objective_batch` allocates and page-faults 14.3 MB of slab history per `B=582` call at 32 groups only to discard `[:, :, :-1]`.

No threshold, gate, or special-case branch for any test row is added. No P09 removal is made.

### Combination matrix

Because every change preserves bitwise identity with the exact-step engine (and `full_tracks=False` preserves every field read by `objective_batch` bit-for-bit):

| Axis | How verified | Status |
|---|---|---|
| One zone / two floors (legacy, no `zone_groups`) | `full_tracks` is ignored when `not p.nzone_active`; `rounded_hinge` matches bit-for-bit across widths, `-0.0`, and NaN | bit-exact (unchanged) |
| Zone groups (`K=1..32`), unvalved & valved (`smart_write`) | `simulate_nzone` (`apart=None`, `apart=parted`, duplicate row, single row), `full_tracks=False` vs `True`, `nzone_flow_set` cache and immutability | bit-exact |
| Empty batch / empty horizon (`B=0`, `n=0`) | `parted()` and `simulate_nzone()` tested across `(0, 8)`, `(1, 0)`, `(3, 0)`, and `(0, 0)` with `apart=None` and `apart=parted`, `full_tracks=True/False` | clean shapes |
| Bypass vs non-bypass circuits (`any_bypass`) | `ZoneCircuits.any_bypass` True and False in `nzone_valve_delivery` | bit-exact |
| Second source (`source_lifts`) | `simulate_trajectory_batch(..., full_tracks=False)` tested with `SecondSource` (`source` book kept, non-zero, bit-exact) | bit-exact |
| Broadcast `[n]` and per-zone `[K, n]` comfort bounds, `width=0` and `width>0`, parabola interior, `B > chunk`, `-0.0`, NaN | `tests/features_surface.py` `R12-ONE-ENGINE-CPU` section | bit-exact |
| Non-breaching comfort chunks | Exact zero verified; isolated NaN propagation verified | bit-exact |
| Independent DHW/space sides | `uncoupled_dhw_tracks`, `dhw_clock_hours`, and `end_state` smoke-checked via `simulate_trajectory_with_dhw` | exact |
| Cooling, actuators, optional sensors, tariffs, DHW/combi | No rule changed; `probe/p2b-replay-where` (`e542d119cb6f0ac5396f796e7d24739bdaf4f7d5`) confirmed the replay rise sits in coordinator calls, not solver cost per evaluation | as today |

### Base and upstream refs

- Base P2 code commit: `97df6db202d8407eccdf1c917e0003940bc45a38` (previous `R12-ONE-ENGINE-CPU` head `6e1387eb316c1159e4592fe2410ebe06327e1cff`).
- `refs/heads/handoff/r12-simplify-p08` (`f6ffcce2a12cc1d80ff66453c111c8c7f0d3c53d`) is not merged here because P2 owns merging P08.
- `refs/heads/probe/p2b-replay-where` (`e542d119cb6f0ac5396f796e7d24739bdaf4f7d5`): nothing transferred here.

## Head

9b6a5a2343147a6d172022d02abacdf71f653387

## Mutation proof

Executed isolated in-memory mutant probes against the `R12-ONE-ENGINE-CPU` section of `tests/features_surface.py` (all 10 killed; `HEAD` passed 10/10):

- `zone_physics.py`: `track_flows` dropping source book when `full_tracks=False`: KILLED.
- `zone_solver.py`: under-floor skip guard `b <= -half` mutated to `b <= 0.0`: KILLED.
- `zone_solver.py`: over-ceiling skip guard `b <= -half` mutated to `b <= 0.0`: KILLED.
- `zone_solver.py`: both comfort skip guards mutated to `np.any(b > -half)` (swallowing NaN): KILLED.
- `valve_store.py`: `_flow_balance` cache dropping `ua` from key: KILLED.
- `zone_groups.py`: `_weighted_sum_last` skipping the last zone: KILLED.
- `batchmath.py`: `rounded_hinge` clobbering `over` when aliased to `scratch`: KILLED.
- `batchmath.py`: `rounded_hinge` omitting `2.0 *` in divisor: KILLED.
- `zone_physics.py`: `_scatter_end_slabs` taking `last_after[0, ...]` instead of `last_after[-1, ...]`: KILLED.
- `zone_physics.py`: `parted` dropping empty-shape guard: KILLED (`ValueError: attempt to get argmax of an empty sequence`).

## Null control

- Bitwise parity checks pass across `rounded_hinge` (in-place aliased scratch vs fresh allocation), chunked `comfort_terms` vs full-array formula, parabola-interior comfort bounds, `_weighted_sum_last` and `house_temperatures` vs `sum_groups`, `simulate_nzone` (`apart=None` vs `apart=parted` vs duplicate row vs single row), and `full_tracks=False` vs `full_tracks=True` (with and without `SecondSource`).
- On `comfort_terms`, an all-comfortable batch (`21.0 C` inside `[20.0, 22.0]`) returns exact zero cost, and adding one `NaN` propagates `NaN` only on that row.

## Unpinned sites

- `custom_components/heatpump_optimizer/batchmath.py`: `rounded_hinge` `out`/`scratch` branch (killed by `R12-ONE-ENGINE-CPU` checks in `tests/features_surface.py`).
- `custom_components/heatpump_optimizer/zone_solver.py`: `comfort_terms` chunk loop and NaN-safe skip guards (killed by `R12-ONE-ENGINE-CPU` checks in `tests/features_surface.py`).
- `custom_components/heatpump_optimizer/valve_store.py`: `_flow_balance` cache and `ZoneCircuits.any_bypass` branch (killed by `R12-ONE-ENGINE-CPU` checks in `tests/features_surface.py`).
- `custom_components/heatpump_optimizer/zone_groups.py`: `_weighted_sum_last` and `zone_loss` empty-horizon guard. Two existing ledger files (`house_temperatures.CLAMP_DROP.a25424c9.json`, `house_temperatures.CMP_BOUND.68bc7ceb.json`) reference the previous `sum_groups(...)` lines inside `house_temperatures` and should be refreshed/pruned alongside `tests/entities.py` in CI.
- `custom_components/heatpump_optimizer/zone_physics.py`: factored span walk/scatter helpers, `full_tracks=False` end-slab scatter, `parted` empty-shape guards, `dhw_clock_hours`, `end_state`, and `uncoupled_dhw_tracks`.

## Figures

All measured with `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 NUMEXPR_NUM_THREADS=1` (`Python 3.14.7`, `numpy 2.5.5`):

- `simulate_trajectory_batch` on `big(582)` (`6` random starts × `97` gradient rows), `32 groups, valve, 300 L`, `full_tracks=True` vs `full_tracks=False` (prior run on `6e1387eb`, same core loop):
  - `full_tracks=True`: `cpu=401.0 ms`, `user=94.0 ms`, `sys=307.1 ms`, `minflt=2618`
  - `full_tracks=False`: `cpu=121.6 ms`, `user=75.8 ms`, `sys=45.8 ms`, `minflt=789` (3.30x faster CPU, -85% sys CPU, -70% minor page faults, bit-exact on all fields read by `objective_batch`).
- `comfort_terms` on `big(582)`, `32 groups`:
  - At snapshot `3340000b73`: `3661.4 ms` wall (unprofiled).
  - After cache-blocking in `<=96 KB` chunks: `32.2 ms` CPU (`15.0 ms` when non-breaching), bit-exact.
- Full-solve CPU (`r12_exact_zone_step.py`, `time.process_time()`, prior run before `full_tracks=False`):
  - `4 groups, no valve`: `6.6 s` (`3340000b73`) -> `4.73 s` (`-28%`)
  - `4 groups, valve 300 L`: `7.2 s` (`3340000b73`, `10.7 s` P2) -> `5.51 s` (`-49%` vs P2)
  - `16 groups, no valve`: `25.7 s` (`3340000b73`) -> `15.65 s` (`-39%`)
  - `16 groups, valve 300 L`: `22.2 s` (`3340000b73`, `25.1 s` P2) -> `13.80 s` (`-45%` vs P2)
  - `32 groups, no valve`: `26.2 s` (P2) -> `13.57 s` (`-48%` vs P2)
  - `32 groups, valve 300 L`: `45.4 s` (P2) -> `32.54 s` (`thread=32.02 s`, `thread_factor=1.016`) before `full_tracks=False`.
- Round 2 local verification on `9b6a5a2343147a6d172022d02abacdf71f653387`:
  - `py_compile` on all 7 modified production files + `tests/features_surface.py` + `tests/features_model.py`: exit 0 (`PY_COMPILE_OK`).
  - `tests/structure.py`: 0 breaches, 2 improvements recorded (`class_excess_loc 15515 -> 15512`, `module_excess_loc 19947 -> 19946`), `dead_top_level_symbols=0`, `functions_cc_over_25=6`, `functions_cc_over_15=24`, `STRUCTURE RATCHET PASSED` (`RECORD_RC=0 RATCHET_RC=0`).
  - `dev/audit/harnesses/features_freeze.py --check`: exit 0 (`FEATURES FREEZE: HOLDS (0 refusal(s))`).
  - `node tools/policy/policy_lint.mjs`: exit 0 (`TOTAL: 0 error(s) across 58 policy file(s)`).
  - `python3 -I tools/audit/seat/ref_privacy.py --check`: exit 0 (0 refused).
  - `python3 -I tools/audit/seat/tmp_paths.py --check`: exit 0 (0 refused, 0 stale allow entries).
  - Standalone `R12-ONE-ENGINE-CPU` block (`tests/features_surface.py`): `passed=10 failed=0`; 10/10 isolated mutant probes killed; empty-shape matrix (`(0, 8)`, `(1, 0)`, `(3, 0)`, `(0, 0)`) passed; `rounded_hinge` legacy caller compatibility passed; `simulate_trajectory_with_dhw` uncoupled smoke check passed.

## Red checks

- `git merge-tree --write-tree origin/main HEAD` reports 12 inherited merge conflicts from the unmerged P1/P2 stack (`comfort_floor.py`, `coordinator.py`, `dhw_charges.py`, `early_cutoff.py`, `optimizer.py`, `slot_drivers.py`, `tests/features_cycle.py`, `tests/features_dhw.py`, `tests/features_frozen_budgets.json`, `tests/features_model.py`, `tests/features_plan.py`, `tests/features_surface.py`). Merge drivers auto-resolved `tests/structure_budgets.json`, `tests/golden/claimed_drift.txt`, and `tests/closures.json`.
- Checks left to GitHub Actions CI: full `prepr.sh`, `tests/entities.py`, full `tests/features_surface.py` and `tests/features_model.py`, `tests/env_drift.py`, `mypy`, `tools/audit/archscore/score.py --delta`, mutation sweeps, and paired full-solve CPU timing after `full_tracks=False`.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
  Third-party: none
