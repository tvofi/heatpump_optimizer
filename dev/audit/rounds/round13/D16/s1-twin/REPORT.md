# D16-s1-twin Audit Report (Round 13 — Full Coverage)

- Dimension: `D16` (Actuator write)
- Scope: `D16-s1` (`[{"files":["**"],"steps":["M1","M2"]}]`), independent twin (`D16-s1-71..79`)
- Baseline SHA: `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`
- Enumerator: `python3 -I tools/audit/enumerate.py d16-writes --cells` (1022 lines = 73 sites x 14 states)
- Exposure: Known-open list supplied in initial task prompt (`D16-s1-02`, `D16-s1-03`, `D16-s1-04`); read `dev/audit/config/bugclasses.json` mechanism lines only to assign `class_guess` IDs. No earlier round reports, paired finder directory, GitHub issues, PRs, or other `probe/`/`handoff/` refs read (continuation starts strictly from own prior commit `961ef5e3450799dc4d321dcf52aee5a09789e9cf`).

## Method
1. Wrote independent oracle (`ORACLE.md`) from `dev/governance/dimensions/D16.md` before reading any actuator writer implementation.
2. **D16.M1 (The universe — 1022/1022 examined):** Ran `python3 -I tools/audit/enumerate.py d16-writes --cells` (73 sites: 10 writes + 63 `log_held` sites; 1022 cells). Independently scanned `custom_components/heatpump_optimizer/*.py` via AST/regex (11 `.async_call` attributes: 10 in `d16-writes` + `coordinator.py:4574` `weather.get_forecasts`; 63 `log_held` calls: all 63 listed; zero aliases/`getattr`/`call_service`/`states.async_set`). Classified every site in `SITES.md` (10 writes: 9 actuator + 1 non-actuator `ai_task`; 63 holds: 23 gates-no-write + 40 write-gating). Preserved the 56 cells witnessed by `product_reads.py operation` on `operation.tsv` (`rc=0`, `RESULT read=operation universe=1022 examined=56 moved=25 reached=41`). Note on tool limit (stated once): `product_reads.py operation` cannot witness writers outside the `pump_arbiter.apply` pass or the states `boost-partial`, `disinfection`, and `upgrade` (a limit of the tool, not of the cell). Continuation harness `d16_s1_twin_full.py` + `full_cells.tsv` drove the remaining 966 disjoint cells (`56 + 966 = 1022/1022`, 0 overlap) on the real coordinator and a genuine `v11.3.5` store dump (`git archive v11.3.5` subprocess verifying imported package path), hitting all 63/63 `log_held` sites and all 10 write sites via live frame tracing. Also observed a second runtime await alias: `coordinator.py:7755` returns a coroutine awaited at `freq_control.py:390`.
3. **D16.M2 (Value — 1022/1022 examined):** Preserved `d16_s1_twin_findings.py` results (findings `D16-s1-71..77`, known-open checks, P2 + both null controls) and ran `d16_s1_twin_full.py` across the 966 remaining cells covering all 14 states (including `boost-partial`, `disinfection`, `unavailable` with return-to-online retry, `observe`, `off`, `coord._mode=off`, `restart`, and `upgrade` from a genuine `v11.3.5` store dump), identifying new finding `D16-s1-79`.

Redispatched items:
- `C1` (`D16.M1`): `examined` (`1022/1022`, `not_reached=[]`; 56 prior `product_reads.py operation` + 966 `d16_s1_twin_full.py`).
- `C2` (`D16.M2`): `examined` (`1022/1022`, `not_reached=[]`; 56 prior + 966 `d16_s1_twin_full.py`, genuine `v11.3.5` upgrade reload included).

## Findings (`D16-s1-71` .. `D16-s1-79`)

| id | step | severity | class_guess | site / symbol | metric value | perturbation observed |
|---|---|---|---|---|---|---|
| `D16-s1-71` | `D16.M2` | medium | `P2` | `pump_arbiter:switch_supply`, `pump_mode:write_mode` | `1` unmade ledger write, `1` async_call, `0` retries after return; `write_mode` returns `1` (`True`) on `unavailable` | `0` writes / `0` calls with sibling `delivers_to` guard |
| `D16-s1-72` | `D16.M2` | medium | `N-wrong-law` | `thermal_model:dhw_step_target_c` | `60 C` sent for `dhw_legionella_temp=62.0`, `step=5.0`, `max=65.0` (`credited=0`, instant and hold-verified) | `65 C` sent, `credited=1` when cycle rounds up |
| `D16-s1-73` | `D16.M2` | medium | `P2` | `pump_arbiter:_boost_ceiling_c` | `40 C` (`flow_heat_c=50, max=75`) / `42 C` (`flow_heat_c=55, max=75` or absent) on `boost-partial` and global `MODE_BOOST` | `50 C` when `max=65` |
| `D16-s1-74` | `D16.M2` | medium | `P2` | `pump_arbiter:_idle_row` | `50 C` DHW on `idle` with no switch or `unknown` mode; `21 C` indoor space on `idle` (`room=20 C`) | `30 C` DHW with `switch.hp='on'`; `10 C` indoor when gated |
| `D16-s1-75` | `D16.M2` | low | `P1` | `inputs:on_entity_grid`, `pump_arbiter:_write` | `0.1` below `min` (`number` `20.1..20.9 step=1` -> `20`; `climate` F `68.1..68.9 step=1` -> `68`); `0.5` below `min` (night register `min=0.5 step=0.5` -> `0`) | `0.0` below `min` when `min` is step-aligned |
| `D16-s1-76` | `D16.M2` | low | `N-wrong-law` | `heat_curve:write_persistent`, `heat_curve:write_displace` | `0.4 K` past `band_k=2.0` (`baseline=0.6` -> sent `3`, recorded `2.6`); `0.2222 K` past `band_k=2.0` on F offset (`sent=4 F`) | `0.0 K` overshoot when baseline aligned / unit `K` |
| `D16-s1-77` | `D16.M2` | low | `N-record-before-send` | `heat_curve:_write_persistent_target` | `count=1`, `written=2.0` retained when entity turned `unavailable` pre-call (`0` `async_call`) | `count=0` when rolled back |
| `D16-s1-78` | `D16.M1` | low | `N-instrument-locator` | `enumerate:d16`, `tools/audit/product_reads.py` | `1` non-actuator line (`assistant_flow.py:141` `ai_task.generate_data`); `coordinator.py:2488` listed instead of `disinfection.py:297` (`unlisted writer`) | `0` non-actuator lines with `AI_TASK_DOMAIN` resolved and excluded |
| `D16-s1-79` | `D16.M2` | medium | `P2` | `pump_schedule:space_pump_follows` | `1` `homeassistant.turn_on` call on `space_circulation_pump_entity` during warm (`10 C`) `dhw-only` step (`space=0.0, dhw=2.5, displace=0.0`, `mode='hot_water'`, `heat_pump_on=True`) | `0` calls when `heat_pump_on=False` for `hot_water` (null `idle`: `0`) |

## Perturbation P2 and Null Controls
- `p2_null_dhw_c=20 C` (`p2_null_violations=0`)
- `p2_doc_only_dhw_c=20 C` (`p2_doc_only_violations=0`)
- `p2_doc_and_code_dhw_c=50 C` (`p2_doc_and_code_violations=1`)
- `D16-s1-79` null control: `s79_null_idle_turn_on=0` (same `outdoor=10.0 C, room=21.0 C, floor=19.0 C`); perturbation `s79_pert_mode_guard_turn_on=0`.

## Known Open at Baseline & Non-Findings
- `known open D16-s1-02 still reproduces`: `min=30.0`, `tank=20.0`, GCHV no heating-only mode -> `number.dhw = 30 C` (`min=10, hyst=None -> 20 C`; `min=10, hyst=5 -> 25 C`; `min=10, tank=None -> 30 C`).
- `known open D16-s1-03 still reproduces` on global `MODE_BOOST` for indoor set-point entity (`21 C` sent vs `max_temp=23.0 C`; channel boost with `boost.apply` writes `24 C`).
- `known open D16-s1-04` did not reproduce on the direct stale-armed `idle` path (`1` `switch.turn_on` call emitted when `solved_at = T0 - 10h`).
- `min-cold-tank` / `partial` / `full` flow set-points strictly above gate and monotone: `30/42/55 C` (`nf_flow_monotonic_ok=1`).
- Disinfection step-aligned controls: `62 C step=2 -> 62 C (credited=1)`, `60 C step=1 -> 60 C (credited=1)`.
- Boost-partial flow controls: `max=55, ceil=55 -> 55 C`, `max=65, ceil=50 -> 50 C`.
- `dhw-only`, `both` (10 min DHW leg then energy-scaled Heating leg at `55 C`), `baseline`, `restart`, `observe`, `off`: `39/39` checks ok (`RESULT ledger_failures=0 count`).
- `C-A2` (`disinfecting=True` with `dhw_legionella_enabled=False`) was confirmed unreachable in production via `LegionellaGuard._close_disabled` clearing `memo`.
- `FLOW_GATE_C=25.0` is a documented/tested GCHV hardware minimum floor (`tests/doc_claims.py`, `tests/features.py`), not reported as a defect.
- All `63/63` `log_held` sites executed via live frame tracing (`hold_sites_hit=63 count`): `23` non-write holds emitted `0` actuator writes, and `40` write-gating holds triggered/cleared cleanly (known defects `D16-s1-71` and `D16-s1-77` preserved).
- `coordinator._command_frequency` (`coordinator.py:7755`, awaited at `freq_control.py:390`) stays inside `[min, max, step]` across all 14 states (`min-cold-tank=22.0 Hz`, `partial/dhw-only/disinfection/restart/upgrade/observe/off=35.0 Hz`, `full/both/boost-partial=60.0 Hz`, `idle/baseline/unavailable/coord._mode=off=0`), refuses crossed step bounds (`20.1..20.9 step=1.0`), and retries `35.0 Hz` on return. (`dhw-only` commands `35.0 Hz` because the compressor runs at `2.5 kW` for hot water.)
- `heat_curve.publish_ecl110_topics` (`heat_curve.py:287`, `:310`) publishes valid integer `/set` and `command.displace` JSON payloads (`displace=0` on `idle`/`dhw-only`, `displace=20` on `boost-partial`, `0` calls on `baseline` and `coord._mode=off`).
- `assistant_flow.async_answer_from_ai_task` (`assistant_flow.py:141`) emits `0` calls across all 14 coordinator states and calls only `ai_task.generate_data` (`return_response=True`) when invoked directly.
- Genuine `v11.3.5` store dump (`git archive v11.3.5` subprocess verifying imported package path; `v1135_store_keys=2 count`) reloads cleanly into baseline `9b111749` across arbiter (`['Heating']/[42]` on drift), circulation, disinfection (`owned` switch released cleanly), frequency (`35.0 Hz`), and MQTT.
- Note: `pump_duty_mode` (`observe`/`off`) governs arbiter slots only (per `translations/en.json`); `heat_pump_switch_entity`, circulation, frequency, valve, and ECL110 are gated by `coord._mode == MODE_OFF`, `_plan_let_go`, `_space_let_go`, and `fault_hold`.

## Harnesses
- `dev/audit/rounds/round13/D16/s1-twin/d16_s1_twin_findings.py` (prior run: findings `D16-s1-71..77`, known-open, P2, non-findings; `thread_factor=1.0000`, `load1=3.10`, `swapins=0`)
- `dev/audit/rounds/round13/D16/s1-twin/d16_s1_twin_ledger.py` + `operation.tsv` (prior run: `product_reads.py operation` witness; `RESULT read=operation universe=1022 examined=56 moved=25 reached=41`)
- `dev/audit/rounds/round13/D16/s1-twin/d16_s1_twin_enum.py` (prior run: `D16-s1-78`; `thread_factor=1.0000`, `load1=3.53`, `swapins=0`)
- `dev/audit/rounds/round13/D16/s1-twin/d16_s1_twin_full.py` + `full_cells.tsv` (continuation: 966 disjoint cells, genuine `v11.3.5` upgrade dump, 63/63 hold sites traced, `D16-s1-79`; `rc=0`, `RESULT continuation_examined=966 count`, `RESULT total_examined=1022 count`, `RESULT hold_sites_hit=63 count`, `RESULT unexpected_failures=0 count`, `RESULT wall_s=6.2803 s`, `RESULT thread_factor=1.0000 ratio`, `RESULT load1=2.56 load`, `RESULT swapins=0 count`)

## Unfinished
None (`D16.M1`: `1022/1022`, `D16.M2`: `1022/1022`, `not_reached=[]`, `unfinished=[]`).

## Leads (outside `D16-s1` cells)
- `D16-s2` (`pump_arbiter._share`): Tuya `both` step (`2.5/2.5 kW`) scales 5-min heating leg to `55 C` (`4.0 kW`); verify under integrating speed loop (M3/M4).
- `D16-s2` (`pump_arbiter._dhw_gate_c`): `tank=20 C, hyst=5.0, min=10 C` writes `25 C` (`start_below=20.0 C`); 0.1 K cooling triggers tank charge on space-only step under hysteresis (related to `D16-s1-02`).
- `D16-s3` (`pump_arbiter.switch_supply`): transition table / recovery when supply switch is `unavailable` while `SUPPLY` is armed (M5).
- `D16-s3` (`heat_curve._write_persistent_target`): dwell/budget hold release after pre-call unavailable abort leaves `count=1` and `written_at` stamped (M5).
