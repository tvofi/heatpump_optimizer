# Audit Round 13 — Dimension D2, Seat D2-s1-twin (`D2.M1`)

- **Baseline SHA**: `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`
- **Scope**: `D2-s1` (`[{"files":["**"],"steps":["M1"]}]`), twin seat `D2-s1-twin`
- **Machine**: `linux-x86_64-4cpu` (shared VM; all metrics are physical/deterministic, non-timing)
- **Enumerator**: `python3 tools/audit/enumerate.py d2-identities --cells` (587 total lines; **227** in `M1`)
- **Coverage**: `227 / 227` examined, `not_reached: []`, `unfinished: []`
- **Redispatched**: `C1` (`D2.M1`, unarchived round 12 `s1` delta pass) → `examined`
- **Exposure**: none (`""`)
- **Known open at baseline (excluded)**: `D2-s3-06` (`tariff.py`, `peak_cost`, outside `D2.M1`)

## Findings (`D2-s1-71` .. `D2-s1-76`)

| ID | Severity | Class | Symbol | Baseline Value | Perturbation |
|---|---|---|---|---|---|
| `D2-s1-71` | high | `N-wrong-law` | `valve_store:series_lift` | `negative_store_kw = 5.0000 kW` (`emit = 0.0000` vs `3.0856 kW` off) | `buf0: 24.0 -> 35.0 C` → `0.0000 kW` (`to_zero`) |
| `D2-s1-72` | medium | `N-wrong-law` | `optimizer:_with_dhw_power` | `max_buffer_gap_k = 2.7951 K` (`+0.8106 kWh`) | `dhw_charge_below: 0.7 -> 0.0` → `0.0000 K` (`to_zero`) |
| `D2-s1-73` | medium | `N-order-coupling` | `coordinator:HeatPumpOptimizerCoordinator._update_current_state` | `max_abs_delta_fr27_k = 0.0000 K` (`15/15` cells frozen) | `floor_return: 27.0 -> unavailable` → `0.0065 K` no_valve / `0.3353 K` valved (`up`) |
| `D2-s1-74` | medium | `N-wrong-law` | `heat_energy:ModeDwell.observe` | `attributed_space_kw = 3.0000 kW` (all 5 layouts; `+0.3603 K` no_valve slab) | `mode_changed_at: None -> t1` → `0.0000 kW` (`to_zero`) |
| `D2-s1-75` | medium | `N-wrong-law` | `heat_energy:unplanned_charge` | `space_draw_kw = 3.0000 kW` (`15/15` cells) | `plan_split: (0,0) -> (1e-3,0)` → `0.0000 kW` (`to_zero`) |
| `D2-s1-76` | medium | `N-wrong-law` | `valve_store:coupling_flux_kw` | `wood_minus_buf_overshoot_k = 0.8278 K` (plus `-25.2531 K` / `-8.2838 K` buffer drop on power) | `tank_coupling: joined -> separate` → `0.0000 K` (`to_zero`) |

### `D2-s1-71` — `series_lift` negative store draw and emitter delivery loss (`high`)
In `custom_components/heatpump_optimizer/valve_store.py:626-636`, `st = (t_cl - ret) / safe_sp * q < 0` whenever `t_cl = min(tank_c, lift_c) < ret`, and line 636 sets `stores = np.maximum(0.0, st + src) - src`. On `1z-floor` (`hold_temp_c=None`, `flow_set=39.21 C`, `ret=33.14 C`, `buf0=24.0 C`, `slab0=21.0 C`, `P=0`), `source=None` delivers `3.0856 kW` while `SourceStep(5.0, None, 5.0)` delivers `0.0000 kW`, dumps `5.0000 kW` into the buffer (`+3.5902 K`), and cools the slab (`21.0 -> 20.9575 C`). With `cap=inf`, `src=37.3817 kW` exceeds delivery (`25.0603 kW`, `store=-12.3213 kW`). On `1z-rad` (`buf0=28.0`, `cap=0.1`), emitter delivery drops `-85.75%` (`8.3516 -> 1.1901 kW`); on `2z valve_storage`, `-70.68%` (`1.9600 -> 0.5746 kW`); on `35L` (`buf0=22.0`, `cap=0.5`), `0.3547 -> 0.0000 kW`. Direct call returns `store=-1.0000`, `src=1.0000`, `sum=0.0000`. Harness: `h71_series_lift.py` (`rc=0`, `series_lift_calls=87`).

### `D2-s1-72` — `_with_dhw_power` static midpoint `tank_c` without `outlet_bounded_kw` (`medium`)
In `custom_components/heatpump_optimizer/optimizer.py:1705-1714`, `_with_dhw_power` computes `store_below_kw` at a fixed midpoint `tank_c = 0.5 * (store_temp_for_tap(dhw_min_temp) + dhw_max_temp)` and omits `outlet_bounded_kw`, unlike `ThermalModel.simulate_trajectory_with_dhw`. Over a 96-step combi-uniform day (`dhw_charge_below=0.7`, `250L/250L`, `pump_max_outlet_c=60.0 C`, `dhw0=58.0 C`, `buf0=35.0 C`), buffer gap peaks at `+2.7951 K` (`+0.8106 kWh`) at step 64 (`batch=25.658`, `with_dhw=22.863`, live `dhw=59.559 C`) and max room gap is `0.4717 K`. An 8-step sweep flips sign: `-1.8752 K` (`dhw0=35.0`), `+3.2158 K` (`58.0`), `+4.3290 K` (`59.5`). Harness: `h72_combi_store_below.py` (`rc=0`, `with_dhw_power_calls=5`).

### `D2-s1-73` — Switch-back cycle freezes floor-return-sensed slab across all 15 cells (`medium`)
In `custom_components/heatpump_optimizer/coordinator.py:4276`, `slab_seed.seed` runs on **prior** `self._pump_signals` (`DHW`) and rejects `floor_return=27.0 C`; line 4369 updates signals to `heat`; line 4425 calls `slab_seed.judge` on `heat` (`slab_sensed=True`); line 4433 passes `slab_unsensed=False`, so `_propagated_slab` skips `slab_temperature`. All `15/15` `(layout x combi_tank)` cells freeze at `delta = 0.0000 K` (`no_valve`: `22.8826 -> 22.8826`; all 4 valved layouts: `23.1718 -> 23.1718`). Setting `floor_return = unavailable` on `t1` unlocks propagation (`+0.0065 K` `no_valve`, `+0.3353 K` valved). Note: in the extra `valve_upper_direct_slab` (`upper_floor_emitter=floor`, `lower_floor_emitter=radiators`) check, `emitters.slabs(p)` returned `()` under default `emitter_evidence`, so neither branch had a slab field to update (`23.0000 -> 23.0000`). Harness: `h73_switchback_slab.py` (`rc=0`, `update_current_state_calls=64`).

### `D2-s1-74` — Undated `DHW -> heat` transition in `ModeDwell.observe` attributes 100% to space (`medium`)
In `custom_components/heatpump_optimizer/heat_energy.py:222`, `ModeDwell.observe` anchors an undated transition (`mode_changed_at=None`) at `seen` (start of interval). On `t0=DHW -> t1=heat` (`power=3.0 kW`, `plan_split=(0.0, 2.0)`, DHW `+2.0 K`, `floor_return=unavailable`), all 5 layouts return `split=(0.250, 0.000, True)` and `attributed_space_kw=3.0000 kW` versus `split=(0.000, 0.250, True)` and `0.0000 kW` when anchored at `t1`. On `no_valve`, slab warms `+0.3603 K` (`23.1293` vs `22.7690 C`); on valved layouts, the `42 C` buffer masks the single-step slab delta while `ModeDwell` still attributes `3.0000 kW` to space. Harness: `h74_undated_switchback.py` (`rc=0`, `mode_dwell_observe_calls=20`).

### `D2-s1-75` — Unobserved mode + `(0.0, 0.0)` plan bypasses `unplanned_charge` (`medium`)
In `custom_components/heatpump_optimizer/heat_energy.py:365`, `unplanned_charge` requires `0.0 < a.space`, so `plan_split=(0.0, 0.0)` with `mode_observed=False` and `+2.0 K` DHW rise returns `False`. `draw_range.space_share(0.0, 0.0)` (`draw_range.py:796`) then returns `1.0`, attributing `3.0000 kW` (100%) to space/slab on all `15/15` `(layout x combi_tank)` cells. Changing `plan_split` to `(1e-3, 0.0)` flips `unplanned_charge=True` and drops `space_draw_kw` to `0.0000 kW`. Harness: `h75_zero_plan_unplanned_charge.py` (`rc=0`, `unplanned_charge_calls=60`, `space_share_calls=15`).

### `D2-s1-76` — Joined two-tank coupling lets buffer end below wood and cools buffer on power (`medium`)
In `custom_components/heatpump_optimizer/valve_store.py:105-112,817-818`, `coupling_flux_kw` bounds `q_x <= C_eq * (buf_c - wood_c) / dt_hours` without accounting for emitter draw or pump heat. On `35L/500L` joined tanks (`coupling_phi=None`, `P=1.0 kW`, `buf0=55.0 C`, `wood0=25.0 C`), `buf1=24.5316 C` ends `0.8278 K` below `wood1=25.3594 C`, contradicting line 103 (`"So the buffer never ends below the wood tank"`). With zero emitter draw, turning the pump on cools the buffer: `35L/500L P=0->1 kW` drops `buf1` `55.0000 -> 29.7469 C` (`-25.2531 K`); `500L/500L` (`phi=0.5`) `P=0->3 kW` drops `buf1` `59.9348 -> 51.6510 C` (`-8.2838 K`). Total two-tank enthalpy IS strictly monotone in pump power (`799.2574 -> 801.4516 kWh`, `dE=+2.1941 kWh`). Setting `tank_coupling="separate"` zeroes all three metrics. Harness: `h76_coupled_two_tank.py` (`rc=0`, `coupling_flux_calls=111`).

## Non-Findings (Checked and Held)

- **Energy conservation (50 golden scenarios + `wood_coil` no-draw)**: `energy_conservation_fails=0`, max error `5.490e-13 kWh`; `wood_coil` no-draw residual `3.331e-16 kWh` once floored `dhw_store` ambient gain is included (`h_m1_coverage.py`).
- **dt-invariance (50 golden scenarios)**: unthrottled house nodes agree to `3.908e-14 K`, standing buffer Euler drift `5.875e-04 K`, throttled explicit-Euler `valve_upper_direct_slab` buffer gap vs `k=256` converges `[0.7522, 0.3287, 0.0723, 0.0142] K` for `k=[1,4,16,64]` (`h_m1_coverage.py`).
- **Power monotonicity (50 golden scenarios)**: `power_monotone_fails=0` over 11-point sweep (`h_m1_coverage.py`).
- **Buffer cap rate (5 layouts)**: `buffer_cap_rate_fails=0`; over-cap cools freely with `refused=0` at `P=0` and clamps charging rate without pulling down at `P=max` (`h_m1_coverage.py`).
- **Batch parity (7 input classes)**: `batch_parity_fails=0` (`space_only`, `dhw` + `dhw_only`, `valve`, `wood`, `coil` + `with_dhw`, `external_heat` all bit-exact `0.000e+00`; `pv` on full `shoulder` horizon with `pv_max=1.69 kW` agrees to `3.553e-15 K`, 1 ULP, within `1e-12 K` tolerance per `D2.md`) (`h_m1_coverage.py`).
- **Dated switch-back control (15 cells)**: `switchback_dated_cells_ok=15` (`1.00 kW` of `3.00 kW` for 5m space / 15m interval) (`h_m1_coverage.py`).
- **Store bounds (50 golden scenarios via `golden.capture`)**: `store_bounds_checked=50`, `store_bounds_series=258`, `store_bounds_fails=0` (`h_m1_store_bounds.py`, `thread_factor=1.0001`, `load1=2.96`, `swapins=0`).

## Harnesses Executed

All run from the baseline export root with `PYTHONPATH=tests/hastub`:
- `dev/audit/rounds/round13/D2/s1-twin/h71_series_lift.py` (`rc=0`, `thread_factor=1.0000`, `load1=2.26`, `swapins=0`)
- `dev/audit/rounds/round13/D2/s1-twin/h72_combi_store_below.py` (`rc=0`, `thread_factor=1.0000`, `load1=2.32`, `swapins=0`)
- `dev/audit/rounds/round13/D2/s1-twin/h73_switchback_slab.py` (`rc=0`, `thread_factor=1.0000`, `load1=2.37`, `swapins=0`)
- `dev/audit/rounds/round13/D2/s1-twin/h74_undated_switchback.py` (`rc=0`, `thread_factor=1.0000`, `load1=2.37`, `swapins=0`)
- `dev/audit/rounds/round13/D2/s1-twin/h75_zero_plan_unplanned_charge.py` (`rc=0`, `thread_factor=1.0000`, `load1=2.37`, `swapins=0`)
- `dev/audit/rounds/round13/D2/s1-twin/h76_coupled_two_tank.py` (`rc=0`, `thread_factor=1.0000`, `load1=2.37`, `swapins=0`)
- `dev/audit/rounds/round13/D2/s1-twin/h_m1_coverage.py` (`rc=0`, `thread_factor=1.0000`, `load1=2.50`, `swapins=0`)
- `dev/audit/rounds/round13/D2/s1-twin/h_m1_store_bounds.py` (`rc=0`, `thread_factor=1.0001`, `load1=2.96`, `swapins=0`)

## Leads Outside `D2.M1`

- **`D2-s2`** (`custom_components/heatpump_optimizer/thermal_model.py:2982-2983`, `valve_store.py:70-78,106`, `ThermalModel.marginal_cop / valve_store.charging_outlet_c`): On a joined two-tank plant with pump inlet on the joining pipe, `charging_outlet_c` prices pump COP at `buf_c + charge_offset_space_k` even when the pump pulls colder wood-tank water through the joining pipe.

## Unfinished

None.
