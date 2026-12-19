STATUS: FINAL

# D12 slice 3 of 3: seat s3, steps M3 (heat-pump axes) and M5 (null control)

Baseline `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674`, read in a detached worktree. Every harness runs from the tree root with `PYTHONPATH=tests/hastub`. The harnesses are in this commit under `dev/audit/rounds/round12/D12/k3_*.py`; copy them into an export of the baseline to re-run.
Slice rule: `scopes.json` gives D12 the seats `s1,s2,s3`. Seat index 2 leaves remainder 2 (k-1) when divided by 3, so this seat is `s3`, which owns M3 and M5.

## Coverage

| step | enumerator | universe | examined | not_reached |
|---|---|---|---|---|
| M3 | `python3 tools/audit/enumerate.py d12-cells \| cut -f1 \| grep -E "$RE"`, where `$RE` is the `RE` constant in `k3_sweep.py` (heat-pump levels: compressor_modulation, frequency, switch, Tuya/pump signal slots, meters, COP, space set-point and limits, heat-curve displace, heat_curve_target_kind, space_setpoint_unit, pump_duty_mode, operation_mode) | 58 | 58 | 0 |
| M5 | same 58 cells, `ref` arm (`coord_all_features` + indoor/outdoor) | 58 | 58 | 0 |

`ledger.tsv` joins all 58 cells: `python3 tools/audit/enumerate.py d12-cells --ledger ledger.tsv | grep -vc "not run"` prints 58.

### Sweep result

Command: `k3_sweep.py`. Each cell gets setup plus 2 real `_async_update_data` cycles on two arms.
- Arm `min` (coord_minimal) and arm `ref` (null control).
- Fail means any one of: a raise, no `space_plan` (fixed modes must name a reason instead), a write to an unconfigured entity, or an ERROR log from the package.
- Baseline: `RESULT fail_min=0 cells` and `RESULT fail_ref=0 cells`.
- Sensitivity arm `--perturb noplan`: fail_min=55 and fail_ref=55. The 3 fixed modes (off, comfort, boost) name a reason and stay ok.
- `--perturb drop_indoor` stays 0/0: the plan still publishes without an indoor sensor.

### Surface harnesses beyond the level cells

| harness | cells | baseline | perturbation | null control |
|---|---|---|---|---|
| `k3_A_cells.py` (modulation, frequency entity, switch, set-point, duty) | 709 (420 modulation, 288 duty, 1 null) | fail_cells=0 | `--perturb`: 236 | coord_all_features passes |
| `k3_B_surfaces.py` (switch/climate/input_boolean, ECL110 topics, heat-curve displace number, space set-point and limits, Tuya mode, defrost/fault/online/caplim/backup/booster) | 39 | fail_cells=0, foreign_writes=0, unreached_surfaces=0 | default_topic: 34; space_default: 10; drop_switch: 3 | coord_all_features passes |
| `k3_C_meter_cells.py` (no meter, power, energy only, heat only, heat+energy, COP only, COP+heat+energy, power+COP) | 8 | bad_cells=0 | observe_cycle raises: 8 | n/a |
| `k3_C_short_boost.py` (15-minute boost on space and DHW channels, 5 plants) | 5 | bad_cells=0 | has_hot_water forced: 2 | all_features passes |

## Findings: 3 (findings.jsonl)

- **D12-k3-1 (medium).** On a counter-metered pump with no tank probe, a DHW charge the mode entity misses is booked as space heat for the house learner and the COP learner. Reading: 4.000 kW absorbed, and -0.217 kW under the perturbation.
- **D12-k3-2 (medium).** `InstallCapability.can_duty_cycle` is not monotone. A switch-only plant under `auto` gets sub-p_min steps switched ON. Readings: 2 steps (cold) and 4 steps (mild); 0 under each of the three perturbations and in the null control.
- **D12-k3-3 (low).** With no heat-curve surface configured, the climate entity and the action sensor still publish `ecl110_*` displacement values. Reading: 6 fields, and 0 under the gate perturbation and in the null control.

Each finding was reproduced by this seat at both readings before being recorded. The seat also re-ran the surface sweeps at FINAL: k3_A_cells fail_cells=0 (709 cells), k3_B_surfaces fail_cells=0 (39 cells).

## Non-findings (examined, held)

**Every one of the 58 level cells** passes on both arms.

**Compressor modulation and frequency:**
- `auto` resolves as documented in all 280 auto, absent and legacy cells.
- Declared `on_off` never plans a sub-minimum level: 0 of 96 steps, in all 70 cells.
- Without a frequency entity or sensor, no frequency is invented.
- No `number.set_value` goes to the frequency entity unless freq_control_mode is `control`.
- A missing or unavailable frequency entity causes no crash.

**Duty paths:** the duty entity is never written. `control` writes `select_option` only when a mode entity is mapped.

**Control surfaces:**
- **Switch:** only its own domain's `turn_on` is called, and it is restored on unload.
- **ECL110:** publishes go only to the configured topics. With no ECL110 configured there are 0 MQTT calls and no default topic is invented.
- **Displace number:** both offset and persistent kinds are written. A range excluding 0 gets a named refusal, and so does an unavailable entity.
- **Space set-point:** written only under pump_duty_mode=control, with the high and low limits honoured.
- **Tuya mode select:** written under control. A read-only sensor gets 0 writes.
- **Plan follows the mode signal:** under Cooling and DHW the space plan is blocked, with the reason named.

**Meters:** all 8 meter cells publish a plan, 3/3 cycles each. With a tank probe, a pump's own charge is refused by the house learner. A charge the mode entity sees is subtracted.

**Energy-counter-only pump:** books the commanded kW and ignores the counter, as documented in docs/configuration.md:720.

**Short boost:**
- A 15-minute boost on a DHW-absent plant invents no DHW.
- The plan publishes after the boost.
- A boost that ends mid-step is lifted at the next step boundary, so the overrun is at most one step.

**Fixed modes:** comfort, boost and off publish no `space_plan` by design, and name `space_reason`.

## Coverage gaps (named, with reason)

- **Frequency control with a learned FrequencyMap:** not driven. It needs a seeded map over several cycles, and one cycle with an empty map cannot write.
- **`duty_switch` learning episodes and fault-hold latching:** not driven. They need running-signal edges and last_changed age over several cycles, and the clock is frozen.
- **ECL110 state-topic subscription:** not driven, because MQTT is stubbed.
- **Persistent-kind daily write cap:** not driven.
- **The actual-duty-entity variant of D12-k3-1:** not run.
- **The house-loss scale itself:** it did not move in any arm, the no-charge arm included. The D12-k3-1 number therefore rests on the value delivered to the learner.
- **Boost via the operation_mode select and the button entity:** not driven. Boost was driven through `boost.set_channel`; operation_mode=boost was swept through `coord._mode`.
- **Pairs:** `--pairs` crossings of heat-pump axes with installation axes are not run, because the brief assigns pairs to M1/M2 seats.

## Leads (other dimensions, no harness)

- **D16:** the switch arm (`pump_arbiter.switch_supply` via `coordinator._write_supply`) sends `turn_on` on every cycle, even while the switch reads on or is unavailable. The other arms gate on `delivers_to`.
- **D16:** on a `modulating` install with frequency control, `FrequencyMap.recommend` returns the lowest evidenced bucket for a sub-minimum target.
- **D4/D16:** `silent_mode.no_level_left` refuses a silent ceiling below p_min only for a declared `on_off` compressor, not for one that `auto` resolves to on/off.
- **D5/D6:** const.py:134-135 says the pump signals are "READ ONLY", but pump_arbiter and supply_hold write `heat_pump_mode_entity`. Separately, the const.py:114-116 comment on energy meters for cost accounting contradicts docs/configuration.md:720.
- **D8/D17:** the ECL110 legacy payload's `context.mode` reads "boost" in optimizer auto mode.
- **D8:** a space set-point whose minimum is 20 °C, declared as an indoor unit, is refused with a log line.

## Security/privacy

1 matter observed. It is kept owner-only and off every ref, per FIND.md.
