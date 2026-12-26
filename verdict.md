Fix review: merge c9110dfb3e4e57b07e761cea6abf70a6e0c7d8e2
pending-ci: gate

Round 1. Short root-cause review of `RESULT.md` on `refs/heads/probe/rca-r12-combi-plan-faults` (`c9110dfb3e4e57b07e761cea6abf70a6e0c7d8e2`, parent `bb113e71a625d0147772f1ef50977e09192b802e`, tag `v11.3.0`). No product code, `VERSION`, manifest, release notes, claim file, budget, or `bugclasses.json` is touched; there is no `BODY.md`. Causes, process state `(c)`, matrix counts, cost-test arithmetic, countermeasures and refusals hold under `dev/governance/roles/root-cause.md` and `dev/governance/rules/defect-root-cause.md`.

## Verified against code and git history

- **Origins and releases.** `1743a1392f` (2026-11-08) introduced `_combi_flux_exchange` and its return path in `_co_optimize`; `config_flow.py` had no `COMBI` option there. `c2cb6262d4` (2026-11-09) added `CONF_DHW_COMBI_TANK_ENABLED` to `config_flow.py`. Both are ancestors of `v7.1.11` (`50e4b1aa25`, 2026-11-11). `f75908e1ce` (2026-12-24) is absent from `v11.0.7` (`744e9a7735`) and present in `v11.0.8` (`dc1c212439`). 76 version tags span `v7.1.11`..`v11.3.0`. `CONF_HEAT_PUMP_MAX_OUTLET_TEMP` is absent in `v7.1.11` and `v10.1.0` (`f567988b51`), and present in `v11.0.0` (`8178ae9f36`), `v11.0.7` and `v11.0.8`. No ref on origin and no file on `origin/main` matches `combi-cold`.
- **#4938 mechanism.** At `v11.3.0`, `_co_optimize` (`optimizer.py:4315-4331`) bounds space heating via `duty_legs.space_headroom`, then returns `space_power, _combi_flux_exchange(..., p_max), status`; `_combi_flux_exchange` (`optimizer.py:1962-1972`) documents itself as "A feasibility repair, never a scored candidate". `archive/design/r10-combi-tank` (`a605014bff:design.md`) has no `p_max`, `maximum power`, or compressor power-sharing rule (its single `compressor` hit at line 225 is `external_heat.py`). `tests/golden.py:200-230` (`assert_invariants`) and `tests/stress.py:1364-1370` (`check_invariants`, comment `"the *sum* is what the hardware has to deliver"`) check the sum with 0 combi rows; `tests/generality_matrix.py:465-483` (`validate_optimizer_result`) checks `pw.max()` alone and DHW only for finiteness and non-negativity. The `tests/features*.py` sum checks (`features.py:19468`, `19698`) are non-combi.
- **#4939 and #4941 mechanism.** `f75908e1ce` routed `combi_dhw_net_kw` (`thermal_model.py:2250-2263` at `v11.3.0`) through `outlet_bounded_kw` (`max(ceiling - temp, 0.0) * store.capacity_kwh_per_c / dt_hours`) and `store_step` (`max(0.0, store.rating_max_temp - temp) / dt_hours`); neither subtracts space-side draw. `tank_charge_rate` (`valve_store.py:190-209`) applies `buffer_max_temp` and `pump_max_outlet_c` against net `dT_buf` (draws included). `tests/features_model.py:9021-9056` carries the quoted `D2-s1-02` helper docstring and checks verbatim. `a605014bff:design.md:165` (`legionella_eps`) sets `draw_rates` to zero over the ramp and asserts step, hour and `ready_temps[legionella_step]`. `R12-released-heat-defects.md` (`81e323646d`) counts four instances of "a check that shares the code's assumption".
- **Classes and design reference.** In `dev/audit/config/bugclasses.json`, `P2` is `barriered` (named facts in `tests/entities.py`), `P11` is `barriered` (`tests/ha_contract.py`), and `N-wrong-law` is `open` with `barrier: None`. `design/r12-owner-setup-tests` (`9b941ffa27:design.md:68`) lists `"the entered highest power, tank maximum, quiet hours and held-off hours, at every step"`.

## Matrix counts and `rows.py` re-runs

Population at `v11.3.0`: **73** rows; `CONF_DHW_COMBI_TANK_TYPE` is `external_station` 25, `internal_coil` 24, `tank_in_tank` 24; `CONF_DHW_COMBI_TANK_ENABLED` is present in 0; `combi_tank_active` is **0** as-is and **55** with `CONF_DHW_COMBI_TANK_ENABLED: True`. `tests/generality_matrix.py:92-95` sets `DEFAULT_HORIZON_H = 1.0`, `DEFAULT_STEP_MIN = 60`, `FULL_HORIZON_H = 6.0`, `FULL_STEP_MIN = 30`.

Re-run of `rows.py` from `RESULT.md` (4 parallel shards on 4 cores):

| tree | mode | horizon / step | rows | over max | wall s |
|---|---|---|---|---|---|
| `v11.3.0` (`bb113e71a6`) | combi on | 1 h / 60 min | 55 | **0** | - |
| `v11.3.0` (`bb113e71a6`) | combi on | 6 h / 30 min | 55 | **0** | - |
| `v11.3.0` (`bb113e71a6`) | combi on | 24 h / 15 min | 55 | **15** | 262.3 |
| `v11.3.0` (`bb113e71a6`) | combi off (null) | 24 h / 15 min | 73 | **0** | 217.0 |
| `ea04090baf` (`probe/d2-head`) | combi on | 6 h / 30 min | 55 | **0** | 24.7 |
| `ea04090baf` (`probe/d2-head`) | combi on | 24 h / 15 min | 55 | **0** | 391.4 |

Over rows at `v11.3.0`, 24 h / 15 min: 13 (4.8), 21 (1.332), 30 (2.674), 43 (3.713), 46 (0.075), 49 (4.8), 52 (2.008), 54 (4.8), 55 (4.8), 58 (4.8), 63 (4.8), 64 (4.8), 67 (4.777), 70 (2.674), 72 (1.965) — eight near 4.8 kW, all 15 passing the existing validator.

## Cost test, countermeasures and refusals

- `loop_ledger.py` on round 11 reads `loop unread` and `hotfix share 15 of 337 merged (4%)`.
- Exact 30-day window ending at `bb113e71a6` (`2026-11-26T10:30:58+01:00`..`2026-12-26T10:30:58+01:00`): 556 first-parent merges (`556 * 3 = 1668`).
- #3640's 313 min and the loop study's 0.3..0.5 small-patch rate (94..157 min) match `R12-released-heat-defects.md`.
- Recomputed products from the stated inputs: `527/4/60 = 2.20`, `30 * 2.2 = 66`, `30 * 527/60 = 263.5` (264), `1668 * 2.2 = 3669.6` (3670), `527/55 = 9.58`, `9.6 * 1668/60 = 266.9` (267), `1 * 1668/60 = 27.8` (28), `66 + 28 = 94`, `4/3 * 313 = 417.3` (417). On this 4-core box (262.3 s = 4.4 min/night, 783.7 s summed shard time), nightly + 1 s per gate is `132 + 28 = 160 min < 417 min` and 1668 gate runs would be `7340 min >> 417 min`, so the decisions hold on both speeds.
- Proposed countermeasures are product checks (exempt from rungs order in `root-cause.md`), mapped to state `(c)`, with red-on-defect and green-on-repair evidence plus null control. The three refusals are reasoned from measured cost, single-instance/reader cost, and coverage/canonical-machine limits.

## Findings

1. Note: wording: `RESULT.md:112` states that for `power_caps_extra` the combi path "passes `p_max` and not this limit. Read, not run." In `v11.3.0`, `_combi_flux_exchange` calls `_dhw_build(by, h, p_max, space_demand=space_power, tank_exo_kw=space_net)` (`optimizer.py:2001`), and `_dhw_build` (`optimizer.py:447-454`) does pass `run_caps=h.power_caps_extra` into `run_levels` (`dhw_planner.py:1062`, `dhw_charges.py:145-168`), bounding `p_dhw_run` alone to `min(usable)` and masking steps under the floor. What receives `p_max` instead of `power_caps_extra` is `p_total_max=p_max` in `_plan_dhw_min_cost` (`dhw_planner.py:1166`, feeding the soft `refill_premium` penalty at `dhw_charges.py:116-143`), and `space_power + dhw_power` is never capped against either limit after `_combi_flux_exchange`.
   Carry: R12-SEAM-solver-tank-credit
2. Note: unverified-release-table: The scripts on #4938, #4939 and #4941 are not in the tree and this seat does not run `gh`, so the release table (`v7.1.11`, `v10.1.0`, `v11.0.0`, `v11.0.8`, parent of `f75908e1ce`), the two `v11.3.0` control runs, the #4939 step readings, and the `ea04090baf` runs of those three scripts could not be re-run here. Ancestry, `CONF_HEAT_PUMP_MAX_OUTLET_TEMP` presence, the 76-tag count, and arithmetic of the #4939 table (`0.626 * (60.0 - 58.1) / 0.25 = 4.76 kW`, leaving ~0.15 kW to standing loss in `store_step`; `(4.91 - 4.88) * 0.25 / 0.626 = 0.012 K`) agree.
   Carry: dismissed: seat cannot run gh to read issue bodies
3. Note: figure: On the cost test (`RESULT.md:158-165`), `2 / 45 * 30 * 313 = 417.3` while the printed rounded `1.33 * 313 = 416.3` (exact 44.72 days between `v7.1.11` and `v11.3.0` gives `419.9`), and `9.6 s` for "one of those houses on every change" is the 55-row mean (`527 / 55 = 9.58 s`), not a measured single row. Neither alters any decision.
   Carry: dismissed: rounding does not change any cost decision
4. Note: unrun-partial: For `ea04090baf`'s 28 `combi_rows()` against `v11.3.0` (`RESULT.md:152-153`), `20/28` fail `house_loss_mismatch` (`want=0.15`, `TWO_ZONE_KEYS` sums `0.10 + 0.09 = 0.19`) and `0/28` exceed max at 6 h / 30 min with two-zone heat loss matched to `0.15` and `since_h=20.0`; the 24 h run and `since_h=335.0` were not re-run. Separately, `tests/generality_matrix.py:931` has a stale `--all` help string saying "24h/15m" while `FULL_HORIZON_H = 6.0` and `FULL_STEP_MIN = 30`.
   Carry: R12-OWNER-SETUP-TESTS
5. Note: citations: `RESULT.md:20` cites `handoff/rca-r12-released-heat-defects` and `probe/rca-r12-released-plan-faults`, both present on origin and not yet on `main`. `RESULT.md:174` records that the **Root cause** sections on #4938, #4939 and #4941 and release corrections on #4938 and #4939 remain owed.
   Carry: dismissed: already recorded in what was not done
