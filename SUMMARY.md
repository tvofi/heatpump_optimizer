STATUS: FINAL

# D12 slice 2 of 3: finder seat D12-s2 (steps M2 + M4)

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, detached worktree. Slice rule: scopes.json D12 `seats` {s1,s2,s3}; 0-based index 1 = s2 (k=2). `python3 tools/audit/check_scopes.py --repo . --ref HEAD --seat D12-s2` prints 128 cells (`M2+M4` over each production file `custom_components/heatpump_optimizer/*.py`). M2 ranges over the installation axis the brief names: every optional entity slot, mapped and omitted.

## Universe and coverage
- Enumerator: `python3 tools/audit/enumerate.py d12-cells | grep '_ENTITY=' | sed 's/level //;s/=.*//' | sort -u` gives 63 slots (126 cell levels, absent and present). **universe=126 examined=126.** The ledger is `ledger.tsv`. `enumerate.py d12-cells --ledger ledger.tsv` joins all 126 (the other 116 d12-cells levels are not M2 entity levels; they belong to s1 and s3).
- Arms: `ref` is the fully mapped reference plant: DHW, buffer, two zones, wood, hybrid, PV, away, grid-fee entity, room sources a=stove and b=air-to-air, smart_write valve, all 63 slots mapped. `minimal` is indoor and outdoor only. `loo` is ref minus slot X. `solo` is minimal plus slot X.

| harness (copy into `dev/audit/rounds/round12/D12/` of a baseline worktree; run with `PYTHONPATH=tests/hastub`) | what it checks | runs | result |
|---|---|---|---|
| `m2_slots.py --arm all` | coordinator construct, one `_async_update_data`, plan published, every property of every entity of all 6 platforms | 128 (ref, minimal, 63 loo, 63 solo) | fail_runs=0. ref and minimal both optimal; 87 and 84 entities |
| `M2_CYCLES=4 m2_slots.py --arm loo / --arm solo` | the same over 4 cycles, 30 min apart | 63 solo + 63 loo | fail_runs=0 in both (fail_cycle=0, fail_entities=0) |
| instrument control: SolarIrradianceSensor.native_value patched to raise | the harness detects a raise | 1 | fail_entities 0 -> 1 |
| `m2_dependents.py` | per slot: the published scalars that move when its reading shifts (ref), and how each reads once the slot is omitted (loo) | 63 slots x 3 snapshots | none=142, same=633, other=1167. Every same/other entity row was judged by hand (non-findings below) |
| `m4_plant.py` | ThermalParameters that change when one probe is mapped alone (invented plant) | 63 | 7 fields in 4 slots, all documented inference (non-findings) |
| `m2_setup.py` (subagent, re-run by the seat) | real `async_setup_entry`, 3 refreshes, unload, restart, writes, listeners, lever claims | ref, minimal, 63 solo, 63 loo | fail_runs=0; stray_writes=0; stray_listeners=0; lever_claims see D12-k2-2 |
| `m2_flow.py` (subagent, re-run by the seat) | config, options and reconfigure flows, each slot cleared or mapped alone | 63 | completes for all 63; D12-k2-1 |
| `m4_valve.py` | smart_write with no write entity | 2 arms x 3 cycles | D12-k2-3 |

## Findings: 3 (findings.jsonl)
- D12-k2-1 (medium): clearing a wood-tank probe on Options > Quick setup keeps the old entity id (2 slots stale; 0 under the fix).
- D12-k2-2 (low): with no displace surface, a displace command is still published as sent: lever_claims 3 on minimal, 0 on ref, 2 under a one-line fix.
- D12-k2-3 (medium): smart_write with no write entity. The plan adopts a 96-step valve hold schedule every cycle, with 0 valve writes, and counts its saving. 3 cycles adopt it, 0 under the gate; published savings fall from 33.15 to 32.27.

## Non-findings (held, with the number)
- **Crashes and missing plans:** none in any arm. 0 of 128 runs fail with one cycle. 4 cycles: 0 of 63 solo, 0 of 63 loo. Setup, unload and restart: 0 failures over all 128 runs.
- **Stray writes and listeners:** a stray write is a service call to an unmapped entity. 0 in every arm, including with every unmapped device present on the instance. The counter itself works: under a planted fallback it moves 0 -> 4.
- **Wood probes:** omitting the bottom probe gives top - 5 °C. Omitting the top probe drops the two-tank model to single-tank, and the wood tank leaves the battery capacity. Both are documented in `external_heat.wood_mean_temperature`.
- **Outdoor temperature:** omitted, it falls back to the weather forecast, and the sensor's `source` attribute says `weather_forecast` (documented).
- **Solar irradiance:** omitted with no Open-Meteo, it reads 0.0. This is the documented signal, an artefact of the harness's no-op fetch.
- **Indoor temperature:** omitted, the solve starts from ThermalState's default of 21.0 and the indoor sensor goes unavailable. `docs/setup.md` installs row "Plan starts from the measured room temperature: needs indoor sensor" discloses this.
- **DHW, buffer and floor probes:** omitted, their sensors go unavailable. The model default or plan state feeds the solve (pinned by tests/entities.py "nothing reading ... means that sensor is unavailable").
- **Probe mapped alone:** a DHW probe enables DHW (`dhw_enabled_from_config`, documented). A wood probe or flue flag sets the default 500 L wood volume, which the two-tank model uses only behind `two_tank_modelled`.
- **Price entity:** omitted under the entity source, refused by the named flow error `price_entity_required`.
- **Flow probe dependencies:** refused with named errors `flow_meter_needs_probes`, `house_flow_meter_needs_probes` and `cop_entity_needs_power`.
- **Other actuator levers omitted** (compressor frequency, space set-point, DHW set-point, heat-pump switch): nothing published claims the omitted lever. freq_control.mode reads `unconfigured`.

## Leads (out of slice or dimension; no finding filed)
- D1/D4, `flow_meter.house_probe_suggestions` (flow_meter.py:233): an untouched entities_metering save writes the valve-outlet probe into house_supply_temp_entity when the house meter is in force. The starting state is one the flow itself refuses to create.
- D4: a house probe mapped without the meter is dropped silently. A pump-probe clear is refused with a page-wide error that names a meter on another page. A room-source kind needs two submits.
- D16, coordinator.py `_command_valve_target`: in m4_valve's `write` arm, a 96-step hold schedule produced 1 write over 3 cycles. Not checked against the per-step target.
- D16: in ref, current_action has heat_pump_on False, yet switch.heat_pump gets no write over 3 cycles.
- D0/D12: omitting the observe-only compressor-frequency entity changes the plan (predicted_cost 17.17 -> 17.54) through a 2-sample learned frequency map.
- D12 (s1/s3): with no displace surface, the plan's `schedule[].displace` and `current_action.displace_value` are still computed (3.3 on minimal). Whether they move the plan was not measured.

## Coverage gaps
- The AI-assistant review path, the device-prefill (accept) path and the Modbus prefill page were read but not driven.
- The full-wizard pages carry none of the 63 slots and were not driven.
- DX0 matters: 0.
