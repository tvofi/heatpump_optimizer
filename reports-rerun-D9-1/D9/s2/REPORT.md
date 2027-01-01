# D9-s2, round 13: retained bytes and payload bytes

Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Cloud seat, 4 vCPU Linux, Python 3.14. **0 findings, 18 non-findings, 5 leads.**

## Method

One config entry is set up through the real `async_setup_entry` on a real asyncio loop (`rig.py`) and driven for up to 8,000 cycles. The recording's last 24 h repeat. After the first day the solves, what-if solves included, replay the same slot's result with its instants shifted: in production they run in the worker process, which `worker_rss.py` measures unpatched. Retained bytes are a deep `sys.getsizeof` census of every coordinator attribute, entity and package module container, beside `tracemalloc`. Payload bytes are the JSON of each entity's attributes at every listener fan-out, at the 10 min interval.

Budgets: B4 (199 B per cycle, 10 MiB a year) and B6 (16,384 B per entity, 5 MB a day) of `D9-criteria.md`. No Pi extrapolation is made: bytes are not scaled.

## Findings

None.

## Non-findings

- **Retained growth levels off, plain house. Read literally, B4's slope test fails on this window (519.5 against 199 B/cycle), and the judge may rule on that reading. Not filed as a finding because the slope is a fill: SnapshotRing (8 weekly snapshots, mostly copies of the accuracy history) stops at about 1.74 MB near cycle 2,700, and a year adds that once, under B4's 10 MiB.**
  - `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s2/retained.py --arm synthetic --cycles 4032`
  - deep slope 519.5 B/cycle after 200 warm-up cycles, 223.5 B/cycle over the last half; traced slope 724.7 B/cycle, last half 332.9 B/cycle; cycles 4032 count; errors 0 count; load1 5.20, thread_factor 1.000; with the ring full, 19.4 B/cycle from cycle 2736 (3042387 B) to 4032 (3063249 B), from the run's # lines
- **Retained growth on the owner's recorded house (tests/replay/install-away.json), its debug collection on, is again a fill: collection, ring and accuracy history (C16). B4's literal slope is over here too; 23 simulated weeks end at 4.07 MB held in all, under B4's 10 MiB**
  - `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s2/retained.py --arm owner --interval 30 --cycles 1104 ; PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s2/retained.py --arm owner --interval 30 --skip-days 6 --cycles 1104`
  - consecutive: deep slope 1577.3 B/cycle after 200 warm-up cycles, 1127.8 B/cycle over the last half; traced slope 2165.1 B/cycle, last half 1442.5 B/cycle; cycles 1104 count; errors 0 count; load1 2.10, thread_factor 1.000 | one day a week, 23 weeks: deep slope 1530.4 B/cycle after 200 warm-up cycles, 341.6 B/cycle over the last half; traced slope 2220.1 B/cycle, last half 407.0 B/cycle; cycles 1104 count; errors 0 count; load1 2.10, thread_factor 1.000
- **The same fill and plateau on the features house with input drop-outs, a failing solve every 17th cycle and state events between cycles (C1-C4: power_guard, pump_schedule, open_meteo and notifier all run in it)**
  - `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s2/retained.py --arm features --stress --cycles 3300 ; PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s2/reached.py`
  - deep slope 640.0 B/cycle after 200 warm-up cycles, 506.0 B/cycle over the last half; traced slope 898.6 B/cycle, last half 736.9 B/cycle; cycles 3300 count; errors 0 count; load1 3.13, thread_factor 1.000; with the ring full, 4.9 B/cycle from cycle 2736 (3298304 B) to 3264 (3299471 B); state events delivered 99096 count; calls in 48 cycles: power_guard 1444 count, pump_schedule 949 count, open_meteo 35999 count, notifier 2390 count
- **Monthly histories are bounded: past 36 months of simulated time (one day a month) the last half's slope is under 199 B/cycle**
  - `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s2/retained.py --arm synthetic --skip-days 29 --cycles 1728`
  - deep slope 575.2 B/cycle after 200 warm-up cycles, 67.9 B/cycle over the last half; traced slope 833.1 B/cycle, last half 90.8 B/cycle; cycles 1728 count; errors 0 count; load1 2.93, thread_factor 1.000
- **Every d9-collections row is bounded (bytes at the warm and at the last sample)**
  - `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s2/retained.py --arm synthetic --cycles 4032 ; PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s2/retained.py --arm owner --interval 30 --cycles 1104`
  - synthetic: _ecl110_last_payload 64->64 B; _energy_totals 736->736 B; _immersion_events 56->56 B; _month_reports 64->11204 B; _pending_prediction 4235->4235 B; _prices 13695->13695 B; _pv_summary 64->64 B; _score_day 5277->5277 B; _solar_radiation_forecast 472->472 B; _weather_forecast 15533->15533 B | owner: _ecl110_last_payload 1405->1405 B; _energy_totals 736->736 B; _immersion_events 56->56 B; _month_reports 5856->5856 B; _pending_prediction 4644->4644 B; _prices 54191->54191 B; _pv_summary 64->64 B; _score_day 2231->2231 B; _solar_radiation_forecast 472->472 B; _weather_forecast 14103->14103 B
- **_accuracy plateaus at its cap of 672 samples, observed directly in runs past 672 cycles (C10, C15); a cap of 96 moves the plateau**
  - `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s2/retained.py --arm synthetic --cycles 4032 ; PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s2/retained.py --history 96 --cycles 1000`
  - 672 samples from cycle 720 cycle to 4032; with --history 96: 96 count from cycle 144 cycle
- **ru_maxrss of the cycling process levels off (C10, C15; provisional)**
  - `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s2/retained.py --arm features --rss --cycles 8000`
  - ru_maxrss slope 283.1 B/cycle, last half 42.4 B/cycle; current RSS last half 10.9 B/cycle; ru_maxrss 137.1 MiB; load1 4.32, thread_factor 1.000
- **The solve worker process does not grow over its solves (provisional; page-sized noise around zero), and a planted 64 KiB per solve is seen**
  - `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s2/worker_rss.py --arm synthetic --cycles 700 ; PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s2/worker_rss.py --arm owner --cycles 300 --warm 100 ; PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s2/worker_rss.py --cycles 300 --warm 100 --leak 65536`
  - synthetic VmRSS slope 306 B/solve over 700 solves (last half 1124 B/solve), VmHWM 121.5 MiB; owner -1410 B/solve, VmHWM 123.4 MiB; features VmHWM 122.8 MiB; leak arm 68371 B/solve
- **Control: the retention harness sees a leak of 2 KiB per cycle**
  - `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s2/retained.py --leak 2048 --cycles 1000`
  - deep slope 3068.1 B/cycle, of which coordinator._d9_leak 2089.5 B/cycle
- **Entry reloads retain nothing of their own: one live coordinator after 40 reloads, less growth than the same cycles without a reload; holding the dropped coordinators is seen**
  - `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s2/lifecycle.py --what reload ; ... --no-reload ; ... --hold`
  - slope 1028 B/rep against 2951 B/rep without reload; live coordinators 1->1 count; --hold 665780 B/rep, live 12->41 count
- **Setup, options and repair code retains nothing per use (C5-C9, C18: device_prefill, name_match, prefill_offer, quick_setup, repairs); the residue is the harness's own readings. The config flow's steps themselves were not driven, only the functions of these modules and the three repair flows**
  - `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s2/lifecycle.py --what prefill --reps 60 ; ... quick ; ... repairs ; each again with --hold`
  - prefill 103, quick 51, repairs 173 B/rep; with --hold 20680, 1663, 21211 B/rep
- **A finished debug collection stays in memory while the option is on, inside B4's 10 MiB: seven days at the 10 min interval with the minute trace. Off, no collector exists**
  - `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s2/debug_hold.py --interval 10 ; PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s2/debug_hold.py --interval 15 --span 2 --after 1 ; ... --interval 30 --span 1 --after 0 --off`
  - day 7 6.582 MiB, two days after the stop 6.600 MiB, after a reload 7.009 MiB (stored JSON 4318627 B); span 2 days at 15 min 1.756 MiB; off 0.000 MiB
- **heat_energy ModeDwell.segments has no cap while the heat counter is dead (prune keeps everything since the open span's start), but stays under 199 B/cycle even when the mode changes every cycle; with the counter alive it is flat**
  - `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s2/dwell.py`
  - dead_flip1_slope 120.4 B/cycle; dead_flip1_segments 2000 count; dead_flip6_slope 20.1 B/cycle; dead_flip6_segments 334 count; dead_flip24_slope 5.0 B/cycle; dead_flip24_segments 84 count; alive_flip1_slope 0.0 B/cycle; alive_flip1_segments 9 count; alive_flip6_slope -0.0 B/cycle; alive_flip6_segments 3 count; alive_flip24_slope 0.0 B/cycle; alive_flip24_segments 2 count
- **B6 holds, synthetic**
  - `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s2/payload.py --arm synthetic --days 1`
  - recorded 0.764 MB/day distinct, 0.835 MB/day counting every changed write; largest entity 917 B (ModelStatusSensor:learning_model_status; limit 16384); over 16384: 0 count; all attributes 106805 B, recorded 9955 B; _build_data_dict max 39870 B; fan-outs per cycle 4.00 count; classes swept 53 count; missing=['HybridSourceSensor', 'RoomAverageTempSensor', 'RoomSeparabilitySensor', 'RoomSpreadSensor', 'DutyStepSensor']
- **B6 holds, owner**
  - `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s2/payload.py --arm owner --days 1`
  - recorded 1.264 MB/day distinct, 1.311 MB/day counting every changed write; largest entity 2635 B (InputHealthBinarySensor:input_problem; limit 16384); over 16384: 0 count; all attributes 137041 B, recorded 15393 B; _build_data_dict max 52902 B; fan-outs per cycle 4.69 count; classes swept 54 count; missing=['HybridSourceSensor', 'RoomAverageTempSensor', 'RoomSeparabilitySensor', 'RoomSpreadSensor']
- **B6 holds, features plus hybrid source and pump duty (all 58 attribute classes swept)**
  - `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s2/payload.py --arm features --days 1 --extra '{"hybrid_source_enabled":true,"pump_duty_mode":"observe"}'`
  - recorded 1.053 MB/day distinct, 1.117 MB/day counting every changed write; largest entity 929 B (HeatPumpOptimizerClimate:heat_pump_optimizer; limit 16384); over 16384: 0 count; all attributes 123829 B, recorded 12752 B; _build_data_dict max 53547 B; fan-outs per cycle 4.00 count; classes swept 58 count; missing=[]
- **B6 holds, features, 26 months old, at a 30 min interval**
  - `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s2/payload.py --arm features --interval 30 --days 1 --age-months 26`
  - recorded 0.532 MB/day distinct, 0.554 MB/day counting every changed write; largest entity 7421 B (MonthlySavingsSensor:plan_monthly_savings; limit 16384); over 16384: 0 count; all attributes 158418 B, recorded 20732 B; _build_data_dict max 101714 B; fan-outs per cycle 4.00 count; classes swept 56 count; missing=['HybridSourceSensor', 'DutyStepSensor']
- **Control: with every _unrecorded_attributes emptied, B6 fails on both limits, so the payload harness reads the exclusion**
  - `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D9/s2/payload.py --arm synthetic --days 1 --record-all`
  - recorded 16.668 MB/day distinct, 16.749 MB/day counting every changed write; largest entity 31218 B (DHWHeatingPlanSensor:plan_dhw_heating; limit 16384); over 16384: 3 count; all attributes 106805 B, recorded 106805 B; _build_data_dict max 39870 B; fan-outs per cycle 4.00 count

## Limits

- RSS numbers are provisional: other arms ran on the box (load1 2.4 to 5.8). Byte and count results do not depend on load.
- Replayed solves mean learned state drifts from the plan it is paired with; sizes, not values, were read.
- The minute trace is fired only in `debug_hold.py`. The owner arm of `retained.py` therefore understates the collection by about 0.4 MB.
- Setup flows were measured at the modules' functions and the repair flows' steps, not through the config flow's forms.
- `retained.py`'s `traced` figure includes the harness's own small log; the deep census does not.

## Coverage

D9.M1: 68 of 68 (`d9-collections` 10, `d9-attributes` 58). Redispatched examined: C1, C2, C3, C4, C5, C6, C7, C8, C9, C10, C15, C16, C18, C19. Not reached, another seat's axes: C11, C12, C13, C14, C17.

## Leads

- D9-s1: `custom_components/heatpump_optimizer/whatif.py` `steady_pair`: C12: the owner fixture (install-away.json) does trigger the what-if path. Over 30 cycles at a 30 min step, 23 async_simulate calls and 3 steady_pair calls sent 6 full solves to the worker beside the cycle's own.
- D9-s1: `custom_components/heatpump_optimizer/open_meteo.py` `IrradianceSeries.mean_over`: A profile of the owner fixture shows about 680 mean_over calls per cycle, the largest single loop-thread item seen outside the worker wait (2.4 s of profiled time over 30 cycles).
- D9-s1: `custom_components/heatpump_optimizer/coordinator.py` `async_update_listeners`: A solving cycle fans out to the listeners four times (4.7 on the owner fixture), so about 85 entities rebuild their attributes that often; loop-thread cost not measured here.
- D9-s1: `custom_components/heatpump_optimizer/debugger.py` `DebugCollector.async_save`: The hourly save hands the whole collection to the store each time: 4.3 MB of JSON on day seven at the 10 min interval. as_dict's loop-thread cost not measured here.
- unknown: `custom_components/heatpump_optimizer/process_worker.py` `run_worker`: B5 is on no D9 seat's axis. The worker's VmHWM read 121.5 to 123.4 MiB against the 128 MB budget (provisional); in units of 10^6 bytes that is 127 to 129 MB.

## Exposure

None. No earlier round's report was read.

## Harnesses

- `dev/audit/rounds/round13/D9/s2/retained.py`
- `dev/audit/rounds/round13/D9/s2/payload.py`
- `dev/audit/rounds/round13/D9/s2/worker_rss.py`
- `dev/audit/rounds/round13/D9/s2/lifecycle.py`
- `dev/audit/rounds/round13/D9/s2/debug_hold.py`
- `dev/audit/rounds/round13/D9/s2/dwell.py`
- `dev/audit/rounds/round13/D9/s2/reached.py`
- `dev/audit/rounds/round13/D9/s2/rig.py`
