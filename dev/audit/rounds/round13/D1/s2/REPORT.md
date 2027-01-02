# D1-s2, audit round 13: store corruption (M2) and staleness (M3)

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. 3 findings, 17 non-findings.

## Method

The real coordinator on a real asyncio loop (`rig.py`), stores in the stub's JSON disk so a second boot is a restart. The fuzzer solves with the production optimizer, memoised on a digest of its inputs. The input harness solves once per configuration group and compares what the solver is handed. Healthy payloads (`seeds.json`) were written by the savers through `tests/finite_boundary.py`.

## Exposure

No earlier finding was read. The working tree differs from the baseline SHA: five modules of the package have changed content and an untracked macOS ._ sidecar file each. The seat learned this from a diff against a git archive of the SHA, made because a sidecar crashed the d1-stores enumerator, and saw the changed lines; it claims none of them, and no finding rests on them. Every finding was re-run on the clean SHA with the same value. The bug-class file was read for class_guess and names earlier instances by id.

## Coverage

| step | universe | examined | evidence |
|---|---|---|---|
| D1.M2 | 57 | 57 | h1 (25 stores, ledger v1, defrost v1), h5 (config entry v1-v6), h7, h8, h11, h12. The 24 'no earlier version' lines have no earlier record to load; their store's current record was fuzzed. In this export the enumerator raises UnicodeDecodeError on the ._ sidecars; the count is its output with --repo on a clean archive of the SHA |
| D1.M3 | 71 | 71 | h4 and h6 (68 inputs read in a cycle), h2 (weather), h14 (fault texts, away-return helper), h3 (price, clock jumps, DST), h9, h10, h13. For 27 inputs a changed value moved no compared path: cycle completion and the problem flag only |

## Findings

### D1-s2-01 (medium): With no forecast row for now, the plan ignores the weather entity's live temperature and uses 5 °C or the last one

On an install with no outdoor sensor, an empty (not raised) first forecast reply plans 7.66 kWh over 12 h where the same house with the same live -15 °C weather entity and a raised first fetch plans 46.08 kWh.

_fetch_weather_forecast fabricates the constant trajectory from the entity's live temperature only in its except arm and only while no forecast is held. An empty or None reply takes the else arm, so the state keeps the 5.0 default on every later cycle; a held forecast whose rows have all ended blocks the fallback too, so the last temperature is planned on although the entity reports another. The docstring (#4492) promises the fabricated trajectory on a first failure; an empty reply is one. The stale-hours flag is raised in both arms; the temperature used is not disclosed. The outdoor sensor entity itself shows no value on this install, so the harm is in the plan.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s2/h2_weather_fallback.py`
- Value: 38.42 kWh planned short over 12 h (46.08 - 7.66); input error 20.0 K
- Perturbation: --perturb: after the real fetch, a forecast with no row covering now is replaced by production's own _fabricated_forecast(state). Observed: empty_first 20.0 -> 0.0 K and 7.66 -> 46.08 kWh; ended_raise/ended_empty 16.0 -> 0.0 K and 36.86 -> 8.2 kWh
- Null control: healthy 0.0 K, raise_first 0.0 K, ended_healthy 0.0 K
- Property: Whenever no forecast row covers now and the weather entity reports a readable temperature, the solve horizon stands on that temperature, whatever way the fetch failed and whether or not an ended forecast is held.
- Seams: `grep -n '_weather_fetch_failed(\|_fabricated_forecast(\|covering_forecast_row(\|forecast_outdoor_now(' custom_components/heatpump_optimizer/coordinator.py`

### D1-s2-02 (medium): A power meter unreadable only at the cycle's closing read discards the interval's metered energy

A meter that reported 3 kW for 14 of 15 minutes and is unavailable at the closing read books 0.000 kWh where it had itself reported 0.700.

CycleDraw.close sets closed to the closing reading unless that reading is heard, so a None closing read throws away the time-weighted mean already accumulated. mean_kw then returns None and _accumulate_energy books the plan's ask (0 here) into the energy and cost totals. The module docstring states the rule ('A cycle whose closing read fails has no mean') without weighing the booking; a gap in the middle of the same interval keeps the mean.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s2/h10_meter_closing_read.py`
- Value: 0.0 kWh booked (0.700 metered)
- Perturbation: --perturb: close() keeps the mean of what was metered when the closing read is None. Observed: lost_at_close 0.000 -> 0.750, lost_last_5min 0.000 -> 0.750; the other arms unchanged
- Null control: steady 0.750, step_off_at_5 0.250, gap_2min_back 0.750
- Property: Energy the meter reported inside an interval is booked for that interval whether or not the meter is readable at the instant the cycle closes.
- Seams: `grep -n 'cycle_draw.mean_kw\|draw_of(self).close' custom_components/heatpump_optimizer/coordinator.py`

### D1-s2-03 (low): A lost mixing-valve target entity's last reading steers the solver with no bound

24 h after the mixing-valve target entity disappears, the solver's mixing_valve_target and the payload's configured_target still carry its last reading (2 paths).

_update_current_state publishes mixing_valve_target only when the read is ok and never returns it to the configured value, so the last reading lives until a restart, which then plans on the option instead. The solar input's lost source clears (#4491). The missing entity is flagged as an input problem.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s2/h6_lost_and_flicker.py --only CONF_MIXING_VALVE_TARGET_ENTITY`
- Value: 2 payload/solver paths carrying the last reading 24 h after the loss
- Perturbation: --clear-target: the configured value is restored before each read, so a failed read leaves it in force. Observed: 0
- Property: A live reading laid over a configured parameter stops governing the solve once its entity is lost.
- Seams: `grep -n '_publish_params(self' custom_components/heatpump_optimizer/coordinator.py`

## Non-findings

- All 25 stores survive 200 seeded mutants each through the real loaders, two cycles and a restart: no failed boot or cycle, no repeated error, every off-domain payload logged. **5000 mutants: boot=0 fail1=0 fail2=0 fail3=0 err1=0 err2=0 err3=0 silent=0; each store asserted loaded. --no-log on tank_memory: silent=24 of 30** (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s2/h1_store_fuzz.py`)
- peak_threshold_kw = inf in 16 accuracy mutants is no corruption damage: a fresh install publishes the same (no peak reference yet). **nonfinite=16, all /peak_threshold_kw; uncorrupted fresh install: inf** (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s2/h1_store_fuzz.py --stores accuracy`)
- Ledger v1 and defrost v1 records, 200 mutants each, load without a failed cycle. **0 failures and silent=0 in both** (`H1_UPGRADE=ledger_v1 (then defrost_v1) PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s2/h1_store_fuzz.py`)
- Config entries of versions 1-6 migrate and complete two cycles, 200 mutants each. **total=1200 failed=0; --no-repair at n=15 per version: failed=6 of 90** (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s2/h5_config_upgrade_fuzz.py`)
- Instants written by a clock 10 days ahead: no failed cycle, no store warns again after the second restart. **driven=17 fails=0 told=15 repeat=0; --no-bound: told=0. held=3 is a legionella clock restarted at the bound, a user-set return time, and room_source (see next)** (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s2/h7_store_clock_race.py`)
- A stove record stamped ahead restores no phantom charge. **stored 0.00 kWh honest and ahead with the surface sensor lost; 2.40 from the live reading otherwise. The --perturb arm moves nothing, as nothing is wrong** (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s2/h8_room_source_ahead.py`)
- Savers fired while the stores are being read lose nothing. **race_lost=0; --no-wait: 5 stores** (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s2/h7_store_clock_race.py`)
- set_thermal_params with a hot-water key during the profile's read keeps the learned profile. **profile_hours_lost=0 of 24; --no-wait: 24** (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s2/h12_dhw_save_during_load.py`)
- An earlier release's pump-duty and hand-back records reach the first actuator writes with no hold left. **failed_arms=0 missing_first_writes=0 over 5 records; --stuck: 10** (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s2/h11_old_record_first_write.py`)
- Stale and future-stamped readings are refused at every input with a declared limit; 68 inputs x 9 conditions. **failed_cycles=0 nonfinite_published=0; stale consumed=7 (settings, flags, the presence tracker and the holiday calendar, read without a limit), refused=31; --no-gate: consumed=40** (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s2/h4_input_staleness.py`)
- 27 of those 68 inputs moved no published or solver path under a changed value, so only cycle completion and the problem flag were judged for them. **stale_no-signal=27** (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s2/h4_input_staleness.py`)
- An input absent at a read and back 5 min later asks for a refresh. **refresh_on_return=52 of 68; the others are settings, write targets and inputs read outside the freshness reader** (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s2/h6_lost_and_flicker.py`)
- A meter off during an unmetered gap is booked at the metered mean; the truth inside the gap is unknowable. **gap_off_during=0.375 kWh for 0.05 if the pump was off throughout the gap** (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s2/h6_lost_and_flicker.py`)
- The hot-water reading held after its probe is lost reaches no available entity. **payload 48.0 against a modelled 35.7 °C at 48 h, but the only one of 84 entities carrying it is unavailable** (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s2/h9_dhw_probe_lost_null.py`)
- The price fetch bridges on held prices while they cover now and fails once they end; clock jumps and both DST nights book elapsed hours only. **ok while covered 4 of 4, after the end 0; steady 1.0, 3 h jumps 0.75, DST 3.0 and 3.0 kWh; --perturb: 2 of 4** (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s2/h3_price_clock.py`)
- A presence change between two updates asks for a refresh and flips away; an unavailable tracker reads as occupied, the comfort-safe direction. **leaves=1 returns=1 refresh, away_dropout ends away; --deaf: 0** (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s2/h13_presence.py`)
- Fault texts dropping out inside an interval make no second episode; away-return garbage fails no cycle (no positive control: a valid helper value is not adopted in this set-up either). **codes steady=1 dropout=1 failed=0; --deaf: 0** (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D1/s2/h14_fault_text_away_return.py`)

## Harnesses

- `dev/audit/rounds/round13/D1/s2/h10_meter_closing_read.py`
- `dev/audit/rounds/round13/D1/s2/h11_old_record_first_write.py`
- `dev/audit/rounds/round13/D1/s2/h12_dhw_save_during_load.py`
- `dev/audit/rounds/round13/D1/s2/h13_presence.py`
- `dev/audit/rounds/round13/D1/s2/h14_fault_text_away_return.py`
- `dev/audit/rounds/round13/D1/s2/h1_store_fuzz.py`
- `dev/audit/rounds/round13/D1/s2/h2_weather_fallback.py`
- `dev/audit/rounds/round13/D1/s2/h3_price_clock.py`
- `dev/audit/rounds/round13/D1/s2/h4_input_staleness.py`
- `dev/audit/rounds/round13/D1/s2/h5_config_upgrade_fuzz.py`
- `dev/audit/rounds/round13/D1/s2/h6_lost_and_flicker.py`
- `dev/audit/rounds/round13/D1/s2/h7_store_clock_race.py`
- `dev/audit/rounds/round13/D1/s2/h8_room_source_ahead.py`
- `dev/audit/rounds/round13/D1/s2/h9_dhw_probe_lost_null.py`
- `dev/audit/rounds/round13/D1/s2/rig.py`
- `dev/audit/rounds/round13/D1/s2/seeds.json`
- `dev/audit/rounds/round13/D1/s2/wiring.py`

## Unfinished

None. Limits are stated in the coverage evidence.
