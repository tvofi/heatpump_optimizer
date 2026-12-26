Fix review: merge 12331b7992d4ed6a182f8f968810c605e2ff4c9a

Delta review of `R12-OWNER-COMBI-LAYERED` r2 (`12331b7992d4ed6a182f8f968810c605e2ff4c9a`, `origin/handoff/r12-owner-combi-layered`) over prior blocked head `c86794fcd91d83cc76ff5f66b7d6b6427775bede` (prior verdict `c6e223fca97d932de7c43ab98fa652be339e9db3`) and `origin/main` `aa618b5ad1461b66b60f3ced11609eff1dbfab0d`. Delta scope: 14 files, 173 insertions, 33 deletions (single commit `12331b7992d`). Fast-local checks only; heavy EOF, null-control, and 194-install gate runs remain under `## Pending external verification`.

## Verified delta fixes

1. **B1 (`thermal_model.py:4187-4188, 4211`) — fixed.** `simulate_trajectory_with_dhw` clips `charge` with `outlet_bounded_kw` when `pump_max_outlet_c is not None` before calling `charge_below_kw` / `buffer_charged`, and passes the same clipped `charge` to `simulate_dhw_step` (whose repeat `outlet_bounded_kw` call is idempotent). Reproduced on `uniform` (`dhw_charge_below=0.7`, 150 L + 150 L, `pump_max_outlet_c=55.0`, `heat_pump_max_power=5.0`, `outdoor=0.0`, `dw=4.0`):
   - `charge_offset_dhw_k=5.0, dt=1.0, dhw_T=50.0`: `raw=2.3481 kW`, `bnd=0.8700 kW`, `dhw_e=0.870000 kWh`, `buf_e=2.030000 kWh`, `want_buf_e=2.030000 kWh`, `share=0.7`, `_step_store_below_refused=0.0`.
   - `charge_offset_dhw_k=0.0, dt=0.25, dhw_T=54.5`: `raw=2.3660 kW`, `bnd=0.3480 kW`, `dhw_e=0.087000 kWh`, `buf_e=0.203000 kWh`, `want_buf_e=0.203000 kWh`, `share=0.7000000000000003`, `_step_store_below_refused=0.0`.
   - `charge_offset_dhw_k=0.0, dt=0.25, dhw_T=56.0`: `raw=2.3132 kW`, `bnd=0.0000 kW`, `dhw_e=0.000000 kWh`, `buf_e=0.000000 kWh`, `_step_store_below_refused=0.0`.

2. **B2 (`optimizer.py:1931-1936, 5553`, `thermal_model.py:4107`, `zone_physics.py:321`) — fixed.** `objective_batch` passes `space_power_kw=heat_matrix`. `_with_dhw_power` adds `space_power_kw + dhw_power_kw` only when `space_power_kw is not None and not weather.dhw_alone and p.cop_partload_derate`, calls `dhw_heat_kw(p, model.marginal_cop(...), ...)` directly without duplicating `dhw_charge_kw`, and emits `np.zeros_like(lev)` when `kw <= 0` so all-zero DHW with 2D `space_power_kw` returns shape `(B, T)`. `simulate_trajectory_batch` and `simulate_nzone` slice `weather.store_below_kw[:, i]` when 2D and `float(weather.store_below_kw[i])` when 1D. Verified `objective` vs `objective_batch` and batch vs scalar buffer tracks (`atol=1e-12, rtol=1e-12`, observed `max_diff=0.000e+00`):
   - `sim_space_dhw_derate` (`cop_partload_derate=0.25`, `dhw_charge_below=0.7`, `dhw=[1.5, 0.0, 2.0, 0.0]`, `B=1` and `B=3`).
   - `zero_dhw_derate` (all-zero DHW with 2D `space_power_kw`, `store_below_kw.shape=(B, 4)`).
   - `sim_space_dhw_no_derate` (`cop_partload_derate=0.0`, `store_below_kw.shape=(4,)`).
   - `dhw_alone_derate` (`dhw_alone=True`, `store_below_kw.shape=(4,)`).
   - `two_zone` and 2-group `nzone_2g` (both `nonzero` and `allzero` DHW).
   - Prior verdict scenario (`dhw=[1.5, 0.0, 2.0, 0.0]`, `space=[2.0, 2.0, 1.5, 0.0]`): `scalar=batch=[1.7732, 0.0, 2.3643, 0.0]`, `diff=0.000e+00`.

3. **B3 (`config_flow.py:3760`, `tests/generality_matrix.py:396`) — fixed.** Both gate `combi_store_max_below_dhw` on `params.one_store and params.buffer_max_temp < params.dhw_setpoint`. Verified 10/10 cases matching both `_plumbing_errors` and `generality_matrix.expected_refusals`:
   - Inactive (`dhw_enabled=False`, `mixing_valve_mode="none"`, tiny volume 10 L + 10 L, `combi_store="separate"`, and active wood coil under `two_tank_4way` with `dhw_coil_active=True, one_store=False`): allowed (`None`).
   - Active (`uniform`, `layered`, `unasked`, `tank_in_tank`) with `buffer_max_temp=40.0 < dhw_setpoint=55.0`: refused (`combi_store_max_below_dhw`); `buffer_max_temp=55.0 == dhw_setpoint=55.0`: allowed (`None`).

4. **B4 (`coordinator.py:5847-5848`) — fixed.** `_dhw_learner.async_learn_dynamics` is guarded by `not (dp.dhw_charge_below > 0.0 or (dp.one_store and not dp.combi_read_lower_probe))`. Verified across 7 modes at `sensor.tank=48.0`:
   - Learns (`[48.0]`): `separate`, `layered`, `unasked`.
   - Skips (`[]`): `uniform`, `uniform_zero_share` (`combi_store="uniform", combi_charge_below=0.0`), `tank_in_tank`, `direct_below` (`one_store=True, dhw_charge_below=0.7, combi_read_lower_probe=True`).
   - `_legionella.async_observe` still receives `[48.0]` in all 7 cases.

5. **N1 (`assistant.py:17, 65`) — fixed.** `_FALLBACK_SELECT_OPTIONS[CONF_COMBI_STORE]` is `(COMBI_STORE_SEPARATE, *COMBI_STORE_VALUES)` (`separate`, `layered`, `uniform`, `tank_in_tank`, `unasked`), matching `entry_config.py:444`.

6. **N2 (`translations/{da,de,fi,nb,sv}.json`) — fixed.** Exact JSON key parity (`missing=[] extra=[]`) across all 6 languages (`en`, `da`, `de`, `fi`, `nb`, `sv`) against `strings.json`, and exact sentence-count parity (`4` sentences on `options.step.building.sections.combi.data_description.combi_store`; `1` sentence on `issues.combi_store_layered.fix_flow.step.confirm.data_description.combi_store`).

## Isolated mutation checks

Temp symlinked package overlay (`sys.path` prepended after `harness`, module paths verified inside overlay; worktree remained clean): `NULL: SURVIVED`, 7/7 `KILLED`:
- `b1_drop_preclip` (`thermal_model.py`) — `buf_e=5.4789` vs `0.8700`
- `b2_omit_space_in_batch` (`optimizer.py`) — `obj=[9.0432, 9.3133]` vs `batch=[8.9829, 9.2454]`
- `b2_nzone_force_scalar_below` (`zone_physics.py`) — row 1 buffer mismatch
- `b3_raw_config_check` (`config_flow.py`) — inactive combi refused
- `b4_drop_below_guard` (`coordinator.py`) — `direct_below` got `[48.0]`
- `b4_drop_probe_guard` (`coordinator.py`) — `tank_in_tank` got `[48.0]`
- `n1_drop_separate_fallback` (`assistant.py`) — missing `separate`

## Fast-local checks

- `tests/features_dhw.py`: `ALL 81 FEATURE CHECKS (DHW SEAM) PASSED` (17 s).
- `tests/structure.py`: all 25 budget keys printed and `<= tests/structure_budgets.json` (`over=[]`, `raised=[]`, 2 lowered vs `structure_budgets.json`: `class_excess_loc` 15340->15337, `module_excess_loc` 19550->19544; timed out at 180 s right after printing the ratchet header, matching r1 behavior).
- `python3 -I tools/audit/seat/tmp_paths.py --check`: `0 refused, 0 stale allow entries at HEAD`.
- `python3 -I tools/audit/seat/ref_privacy.py --check --ref 12331b7992d4ed6a182f8f968810c605e2ff4c9a`: `38 file(s) with a push site, 14 guarded, 1369 line(s) added since d8f38327b872 judged, 0 refused`.
- `git merge-tree --write-tree origin/main HEAD`: exit `0` (`44ebe9237b88e0eda841d21fe385aaacf0da3fe9`).
- Protected files diff (`c86794fcd91d83cc76ff5f66b7d6b6427775bede..HEAD`): empty for `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, `tests/golden/claimed_drift.txt`, `tests/golden/card_claimed_drift.txt`, and `*_budgets.json`.

## Carried non-blocking notes (from r1 `c6e223fc`)

- `Note: body-count: r1 BODY.md listed 88 unpinned site warnings while mutation_table.py reported 91 added (3 bullets collapse CLAMP_DROP*2 into one).`
- `Note: process-view-part0: process_plant.py intentionally draws two separate tanks in part 0; single combi vessel rendering remains forward-carried to part 2.`
- `Note: claim-files: tests/golden/claimed_drift.txt and card_claimed_drift.txt are byte-identical to base; 7 changed golden scenarios remain to be claimed at PR landing.`

## Pending external verification

- `ciproxy-combi-layered-null-and-eof`: full 478-install non-combi null control + EOF runs of `tests/entities.py`, `tests/doc_claims.py`, `tests/features.py`, and `tests/features_plan.py`.
- `ciproxy-combi-layered-gate-194`: design section 6 / verdict `ce4fcc18` settled pre-merge gate at 30 min and 2 h across all 194 active combi installs + second plant with 25 Dec single-number scores, null-noise spreads on both plants/intervals, and quiet-machine N10 solve times.
- Deferred under the fast-local constraint (to CI / `ciproxy`): `tests/env_drift.py`, full `tests/features_model.py`, `tests/features_surface.py`, `tests/features_inputs.py`, `tests/config_flow_steps.py`, `tests/plan_view.py` + `tests/card.mjs` + `tests/card_drift.mjs`, and `tests/mutation_table.py`.
