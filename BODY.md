Closes #4491. Closes #4492. Closes #4446. Closes #4487. Closes #4495. Closes #4488. Closes #4490. Closes #4563. Closes #4493. Closes #4494. Closes #4764. Closes #4754.

R12-SEAM-inputs-freshness: every live value the cycle reads passes `InputReader`'s age, on-change, future-stamp, unit and range gates, and a source that is lost is reported missing instead of held or replaced by an invented value. Implements `design/r12-seam-inputs-freshness-r3` (`9cbd4e89a7`, approved), Option B: the three electric-heat flags keep their 30 min on-change limit.

- **Lost irradiance (#4491)** clears to `None` in the payload and `0.0` in the state; Open-Meteo still fills in.
- **No forecast (#4492, #4446):** an unavailable weather entity fabricates no 5.0 °C rows, and the pyranometer supplies step 0 only.
- **Grid fee entity (#4487):** unreadable reads `None`, so no price is formed and no fee, savings or scenario line is booked. An absent `grid_fee` key still reads 0.0.
- **PV export price (#4495), compressor frequency (#4488), heat-pump meter (#4490), DHW inlet (#4563)** are read through `InputReader`. `StateLookupHass` lets the callers without a `hass` use it too.
- **Room sources (#4493):** power has no on-change limit, surface has the 360 min quiet-store bound.
- **External heat (#4494)** is read before the health snapshot and the return watch are taken.
- **Options form:** an empty valve-outlet slot is now provably the same as an absent one, since #4494 publishes its read, so saving an untouched page no longer stores it. `config_flow.py`'s exclusion list drops that key, as `tests/config_flow_steps.py` requires.
- **Future stamps** are refused on every read, including keys with no age limit.

**Refresh onto main.** The conflicts were `coordinator.py`, `quiet_windows.py` and `tests/features_inputs.py`. Main's `cap_reasons` and this group's `reader` are now both passed through `compose_with_silent` and `compose`. Main had fixed none of the issues: the group's tests are red on main's production code (Null control). Added here: a check driving the meter gate through the scheduled and the what-if solve, which no earlier test pinned, and a check per supported setup.

`#3774` (the round-11 roll-up of the same class) is met at the same count; it is not under `Closes` because it is listed under round 11's `issues[]`, which `pr-contract` refuses there.

**Departures from the approved design**, each forced by a check in `tests/entities.py` or `tests/config_flow_steps.py`:

- The compressor frequency is read under one key, `compressor_freq_entity`, whichever entity supplies it, not under a second `compressor_freq_sensor` key. The card has one label for that input and the check refuses an input without one. The `_SENSOR` widening of `n_staleness.py` is then unnecessary and is not made.
- `_entity_price` takes a reading instead of a key, so each call site names the option it reads.
- `config_flow.py` loses one line, described above.

**Behaviour per supported setup.** Each row is one check in `tests/features_inputs.py`, driven lost, live and unconfigured.

| setup | inputs lost | inputs live | no key configured |
|---|---|---|---|
| no DHW, one zone | irradiance, fee, price and frequency read missing; export price is the static one; savings are not booked | read | unchanged numbers |
| separate tanks, one zone | same, and the inlet falls back to the seasonal model | read, inlet from the probe | unchanged |
| separate tanks, two zones | same as one zone | same | unchanged |
| combi tank | same as separate tanks | same | unchanged |
| hybrid | same as separate tanks, and no savings settlement while the fee is missing | same | unchanged |
| several rooms | same as one zone | same | unchanged |

The inlet value is computed on every setup; only one with hot water consumes it. No cell differs by setup beyond that, because the reads sit above the plant.

## Head

`9a3da4e156a9fd5b7f72aa78a6321610424813f0` (merge base `7aaeca63f4714c93fc586e68efb0b3bde8ec762a`, measured `2026-12-23T02:09Z`).

## Mutation proof

`PROOF custom_components/heatpump_optimizer/inputs.py:1223 LINE_REVERT: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit`

Two older `tests/features.py` checks asked for the refusal of an inlet probe that is merely quiet for two days, which #4563 keeps; both now drive a source that polls and stops.

Hand mutants, each applied alone to a copy of the tree and run against this group's section of `tests/features_inputs.py` (`tests/features_cycle.py` for #4492 and #4446). The section is green unmutated; all 38 mutants turn it red:

- #4491: hold the last irradiance `coordinator.py:6587`; drop the fallback `:6585`; drop the configured test `:6583`
- #4492: restore the 5.0 row `:3175`; 48 solar entries for an empty forecast `:6889`
- #4446: repeat the reading over the horizon `:7092`. A clamp on that slice changed nothing at any count and was removed
- #4487: `:2922`, `:2927`, `:6668`, `:7347`, `:10093` (an install with no fee books no fee line), `ledger.py:437`, `scenario_savings.py:303`, `:304`
- #4495: drop `reading.ok` `:2932`; drop the age entry `const.py:1994`
- #4488: read the raw state `freq_control.py:132`; prefer the number over the sensor `:131`; drop the missing-entity guard `:120`
- #4490: drop the reader at `quiet_windows.py:423`, `:586`, `coordinator.py:6212`, `:10978`, `running_signal.py:95`. The two coordinator mutants survived the earlier tests; the added solve-path check kills each at its own arm (`fresh: [None, 3.0]`, `fresh: [3.0, None]`, unmutated `[3.0, 3.0]`)
- #4563: `:2988`, `:2992`
- #4493: `const.py:2018`, `:2015`
- #4494: take the snapshot from another reader `:6676`
- Future stamps: `inputs.py:1150`, `:1223`

## Null control

The group's tests on `7aaeca63f4714c93fc586e68efb0b3bde8ec762a`'s production code: `tests/features_cycle.py` 2 red (#4492, #4446), its forecast-present and available-entity controls green; `tests/features_inputs.py` red on #4491, the future-stamp gate, #4493, #4563, #4495, #4487 and #4488, then stops on the missing `reader` argument (#4490).

The finders' harnesses, unmodified, main -> head:

| harness | defect arm | null arm |
|---|---|---|
| `solar_holdover.py` `fe5e9dba` | held 25 -> 0, sunlit in the dark 25 -> 0 | 0 -> 0 |
| `weather_fabricated_default.py` `09d6bdde` | invented steps 92 -> 0, mean 4.17 -> -15.00 C | 0 -> 0, -14.04 C |
| `a_solar_sensor_horizon.py` `d1f6bd28` | night steps 28 -> 0 | 0 -> 0 |
| `export_price_age.py` `6b7c5b8d` | future 1 -> 0, stale 1 -> 0 | fresh 1 -> 1 |
| `freq_stale.py` `251bfc7d` | folds, reported, latch: 1 -> 0, dead and future | live 1, 1, 0 at both |
| `meter_age_bypass.py` `b786bc3c` | stale seams 2 -> 0 | fresh 2 -> 1, see below |
| `room_source_power_onchange.py` `7404ddd9` | power 13 -> 0, surface 13 -> 3 (past 360 min) | 0 -> 0 |
| `return_watch_scope.py` `876defb9` | room-source slots watched and flagged 0 -> 1 | solar 1 -> 1 |
| `flag_held_on.py` `80a289cd` | 12 of 18, 8 of 12 at both ends: Option B leaves it | 0 -> 0 |

- `meter_age_bypass.py` freezes its clock on a past date and calls `silent_cap_kw` with no reader, so that call reads the real clock and its fresh arm falls out. The design's verification contract names this; the solve-path check drives the same two states through the coordinator: stale caps neither solve, fresh caps both at 3.0 kW.
- `fee_unavailable.py` (`a168cf2e`) reads a published fee of 0.0000 for an unavailable entity on main, and raises at the head on `round(None)`: the fee it rounds is now `None`. The #4487 checks and the setup rows read the same seam.

`GOLDEN_MODE=drift` against the merge base: no unclaimed drift.

## Figures

- `RESULT seams=46 flagged=21` (main: 43, 25), controls `null flagged=0`, `perturb flagged=1`: `python3 tools/audit/classes/n_staleness.py`
- `ALL 189 FEATURE CHECKS (inputs) PASSED`: `python3 tests/features_inputs.py`
- `ALL 3254 ENTITY CHECKS PASSED`: `python3 tests/entities.py`
- `NO UNCLAIMED DRIFT: 57 scenario(s)`: `python3 tests/env_drift.py --all <merge base>`
- `ALL 6488 FEATURE CHECKS PASSED`: `python3 tests/features.py`
- `ALL 7 FEATURE CHECKS (CYCLE SEAM) PASSED`: `python3 tests/features_cycle.py`
- `ALL 614 GUARD PIN CHECKS PASSED`: `python3 tests/guard_pins.py`
- `ALL 138 FINITE BOUNDARY CHECKS PASSED`: `python3 tests/finite_boundary.py`
- `ALL 1041 checks PASSED`: `python3 tests/config_flow_steps.py`
- `STRUCTURE RATCHET PASSED`: `python3 tests/structure.py`
- `dS +0.0000 NULL`: `python3 tools/audit/archscore/score.py --diff origin/main`
- 21 unpinned sites: `python3 tools/pr/ci_predict.py`
- Ages taken outside `inputs.py` (#4563), 0 sites: `grep -nE 'age_of\(|state_age\(|state_stamp\(|max_age_minutes *= *[^U]' custom_components/heatpump_optimizer/*.py`
- Class sweep for #4754, which has no enumerator:
  - the held irradiance as a horizon, 0 sites: `grep -nE '_solar_radiation\]' custom_components/heatpump_optimizer/*.py`
  - `_fabricated_forecast`, its definition and one caller, no 5.0 row: `grep -n '_fabricated_forecast' custom_components/heatpump_optimizer/*.py`
  - `pending`'s `grid_fee`, 3 sites (`coordinator.py`, `ledger.py`, `scenario_savings.py`), none turning an explicit `None` into 0.0: `grep -nE 'pending\.get\("grid_fee"\)|pending\["grid_fee"\]' custom_components/heatpump_optimizer/*.py`
  - `current_fee(`: the published fee returns `None` first; `fee_vector` stays finite, so the solve's price array holds no NaN: `grep -nE 'current_fee\(' custom_components/heatpump_optimizer/*.py`
- Ungated meter reads (#4490), one left: the state-change event handler in `coordinator.py`, which is handed the new state itself: `grep -nE '[^_]state_power_kw\(' custom_components/heatpump_optimizer/*.py`

- `PRE-PR: 9a3da4e156a9fd5b7f72aa78a6321610424813f0 0000000000000000000 rc=0`: `tools/pr/prepr.sh <this body>`, scoped (`PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`), which writes no receipt trailer

## Architecture score

`Architecture score: dS +0.0000 NULL`. No budget row is raised; `class_excess_loc`, `max_class_loc`, `module_excess_loc` and `seam_cut_total` are lowered.

## Unpinned sites

The 21 sites `tools/pr/ci_predict.py` lists. Each is killed by the check named here and left for `mutation-autofix` to record:

- `custom_components/heatpump_optimizer/coordinator.py:2922 RETURN_DEL: return _entity_price(entry_reader(hass, EntryConfig.from_map`: killed by `tests/features_inputs.py`; left for `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:2927 BOOLOP: return None if schedule.mode == MODE_ENTITY and entity_value`: killed by `tests/features_inputs.py`; left for `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:2927 RETURN_DEL: return None if schedule.mode == MODE_ENTITY and entity_value`: killed by `tests/features_inputs.py`; left for `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:2932 RETURN_DEL: return None if not reading.ok or reading.value is None else `: killed by `tests/features_inputs.py`; left for `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:2988 GUARD_OFF: if not entity_id:`: killed by `tests/features_inputs.py`; left for `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:2992 RETURN_DEL: return reading.value if reading.ok else None`: killed by `tests/features_inputs.py`; left for `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:3175 RETURN_DEL: return [r for r in rows if r["temperature"] is not None]`: killed by `tests/features_cycle.py`; left for `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:5213 GUARD_OFF: if not reading.ok or reading.text is None:`: killed by `tests/features_inputs.py`; left for `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:6583 GUARD_OFF: if solar.problem != "not_configured" or om is not None:`: killed by `tests/features_inputs.py`; left for `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:6585 BOOLOP: if irradiance is None and om is not None:`: killed by `tests/features_inputs.py`; left for `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:6585 GUARD_OFF: if irradiance is None and om is not None:`: killed by `tests/features_inputs.py`; left for `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:6668 GUARD_OFF: if GridFeeSchedule.from_config(ctx._config).mode == MODE_ENT`: killed by `tests/features_inputs.py`; left for `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:7347 RETURN_DEL: return None if spot is None or (fee := self._current_grid_fe`: killed by `tests/features_inputs.py`; left for `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:10093 BOOLOP: if np.isfinite(fee) and fee != 0.0:`: killed by `tests/features_inputs.py`; left for `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:10093 GUARD_OFF: if np.isfinite(fee) and fee != 0.0:`: killed by `tests/features_inputs.py`; left for `mutation-autofix`
- `custom_components/heatpump_optimizer/freq_control.py:120 GUARD_OFF: if num_state is None:`: killed by `tests/features_inputs.py`; left for `mutation-autofix`
- `custom_components/heatpump_optimizer/freq_control.py:132 RETURN_DEL: return (reading.value if reading.ok else None, hz_min, hz_ma`: killed by `tests/features_inputs.py`; left for `mutation-autofix`
- `custom_components/heatpump_optimizer/inputs.py:1150 RETURN_DEL: return None if age is None else age.total_seconds() / 60.0`: killed by `tests/features_inputs.py`; left for `mutation-autofix`
- `custom_components/heatpump_optimizer/inputs.py:1223 BOOLOP: self.enabled and future,`: killed by `tests/features_inputs.py`; left for `mutation-autofix`
- `custom_components/heatpump_optimizer/quiet_windows.py:383 RETURN_DEL: return r.read_state_power_kw(CONF_POWER_ENTITY, entity_id=po`: killed by `tests/features_inputs.py`; left for `mutation-autofix`
- `custom_components/heatpump_optimizer/scenario_savings.py:304 GUARD_OFF: if fee is None:`: killed by `tests/features_inputs.py`; left for `mutation-autofix`

## Red checks

- `tests/class_ratchet.py`: `N-stale-step-actuation` reads 31 against its recorded 30 (#3764). The new row is `_freq_view`, a publication that writes to no device. The enumerator joins calls by bare name, so `InputReader.read` -> `log_held` -> `logger.error` is taken for `sysid.py`'s `error` and from there reaches `write_setpoint`; a second such route runs through `record`. Cheaper detector: resolving a call's receiver before joining it in `tools/audit/classes/n_stale_step_actuation.py`, at no standing cost. Pending ruling: that change, or a recorded 31. Neither is in this diff. Moving `_freq_view` into `freq_control.py` would also clear it, and was not done because the architecture scorer's planted fixtures rewrite that method by its text.
- `tests / mutation`: red until `mutation-autofix` records the sites above.
- `tests/stress.py`, `tests/harness_headers.py`: not run locally; both need the machine to themselves and are left to CI.

## Round 12 carries

Kept outside `## Forward-carry` because the body lint reads the round-11 roster, which holds none of this round's groups. Checked with `python3 tools/audit/carry_audit.py --roster-ref origin/handoff/audit-r12-roster check --body <this body>`: 2 routed, 0 unrouted, 0 bad destinations.

- `custom_components/heatpump_optimizer/sensor.py`: `SolarIrradianceSensor.extra_state_attributes` turns a missing `solar_heat_gain` into `0.0`. Carry: R12-SEAM-entity-metadata
- Round-12 register findings `D1-s2-03`, `D1-s2-04`, `D1-s2-11`, `D1-s2-77` and `D1-s2-78`: not built. The plan and register on origin hold their ids, class and severity and no claim, so there is nothing to reproduce; plan revision 11 also asks for a reviewed design addendum where one falls outside the approved note. Carry: R12-SEAM-inputs-freshness

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
