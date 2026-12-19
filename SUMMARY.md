STATUS: FINAL
# R12 pre-intake finder — D9, slice 2 of 3

Baseline `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674`, detached worktree, linux container (4 cores, Python 3.14.7).

## Slice
`dev/audit/config/scopes.json` gives D9 a `seats` map `[s1, s2, s3]`; index 1 leaves remainder k-1 = 1, so this
seat owns **s2**: files `**`, step M1, axis `retained_bytes`, `payload_bytes` (D9.md metric definitions).

## Universe and coverage
| metric | enumerator | universe | examined | not_reached |
|---|---|---|---|---|
| retained_bytes | `python3 tools/audit/enumerate.py d9-collections` | 17 | 17 | 0 |
| payload_bytes  | `python3 tools/audit/enumerate.py d9-attributes` (+ `_build_data_dict`) | 60 (+1) | 60 (+1) | 0 |

`universe=17 examined=17` is printed by `retained.py` (`RESULT universe=17 examined=17`), and
`entities=91 attr_universe=60 owners_examined=60` by `payload.py`, in every config run below.
Payload needed `room_temperature_entities`, `pump_duty_mode=observe` and `hybrid_source_enabled` to reach
RoomAverageTemp/RoomSpread/RoomSeparability, DutyStep and HybridSource; with them all 60 are reached.

## Findings: 0
`findings.jsonl` is empty. No cell of s2 fails a D9-criteria budget at the baseline.

## Non-findings (each with its command and number)
Harness files are in `harness/` of this ref; copy them to `dev/audit/rounds/round12/D9/` of a baseline worktree
and run from the root with `PYTHONPATH=tests/hastub`. Raw outputs are in `readings/`.

### N1 — B4 retained growth: within budget once the rings are full (5 cells)
`retained.py` drives a real coordinator through `HeatPumpOptimizerCoordinator._async_update_data`, clock frozen and
advanced 10 min per cycle, inputs moving, solves real for 6 cycles then replayed by function.
- all_features, 200 warm-up + 15,000 measured (104 days), deep size: every one of the 17 enumerated collections
  slope <= 1.1 B/cycle (`_month_reports`, bounded by `ledger.KEEP_MONTHS`); whole coordinator graph 24.3 B/cycle
  = 1.22 MiB/year (B4: 10 MiB). `readings/ret_15k.txt`.
- all_features, 200 + 4,000, tracemalloc (whole Python heap): series flattens at ~0.88 MB after ~1,400 cycles;
  slope 67.2 B/cycle = 3.37 MiB/year. `readings/ret_long.txt`.
- minimal / dhw / two_zone_dhw, 200 + 4,000 deep: 81.9 / 82.2 / 81.9 B/cycle (all of it ring fill, below).
- Real solves every cycle (`--real 100000 --no-trace`, 200 + 600): all 17 enumerated collections |slope| <= 0.1
  B/cycle; growth only in `_accuracy` (308.9, ring fill) and the defrost memo (58.5, bounded); whole graph 486.3
  B/cycle over this ring-filling window, the same shape as the replayed runs. Replay does not hide a
  plan-dependent collection. `readings/ret_real.txt`.
- Perturbation (`--arm leak1k`, 1 KiB appended to `_immersion_events` per cycle), 800 + 800 tracemalloc:
  clean 292.1 B/cycle, leak 1358.2 B/cycle (delta 1066 = the injected 1024 + container); the collection's own row
  0.0 -> 1066.3. The harness moves. `readings/ret_800_clean.txt`, `readings/ret_800_leak1k.txt`.
- What grows early and stops (`retained_drill.py`, 200 -> 1700 and 800 -> 1600): `AccuracyTracker.samples`
  (deque maxlen `HISTORY_LENGTH`=672, ~0.47 samples/cycle, full at ~1,430 cycles), `lead_pending` (cap 512),
  `DefrostDerate._factor_memo` (cleared at `_FACTOR_MEMO_MAX`=8192), `PriceLearner.days_seen` (90 days),
  `PeakTracker.peaks` (monthly reset), `promises` (PROMISE_DAYS=2). Module-level registries are WeakKeyDictionaries
  or bounded by distinct causes.

### N2 — B6 payload: per-entity and per-day within budget (5 cells)
`payload.py`: entities through each platform's real `async_setup_entry` against the live coordinator, recorded vs
unrecorded split by HA's rule (class `_unrecorded_attributes` | component set). 12 changes-windows per config.
| config | data_dict max B | max recorded entity B | recorded B/day (144 cycles) | entities > 16384 |
|---|---|---|---|---|
| minimal | 71,546 | 862 (ModelStatusSensor) | 593,544 | 0 |
| dhw | 84,121 | 1,016 (PlanNarrativeSensor) | 700,908 | 0 |
| two_zone_dhw | 87,356 | 1,085 (PlanNarrativeSensor) | 768,444 | 0 |
| all_features | 83,550 | 1,212 (PlanNarrativeSensor) | 662,352 | 0 |
| two_zone_dhw, quarter-hour prices (`D9_PRICE_RES=15`) | 86,883 | 963 (PlanNarrativeSensor) | 765,120 | 0 |
Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D9/payload.py --cycles 13 --rows --config <c>
--extra '{"room_temperature_entities":["sensor.r1","sensor.r2"],"pump_duty_mode":"observe","hybrid_source_enabled":true}'`.
Margins: largest recorded entity 1,212 B against 16,384 (7.4%); worst day 768,444 B against 5,000,000 (15.4%).
Counting every `async_update_listeners` call as a state write (`--listeners`, 2.75 writes/cycle): 839,448 B/day.
Perturbations: `--arm unexclude_plan` -> SpaceHeatingPlanSensor recorded 31,785 B (OVER_16384), 5,321,232 B/day
(over B6); `--arm inflate` -> ScheduleSensor 20,010 B OVER_16384. The harness moves.

## Leads (outside s2's cells; no harness claimed)
- L1 (criteria, `dev/governance/dimensions/criteria/D9-criteria.md` B4): the 200-cycle warm-up is shorter than
  the fill time of `AccuracyTracker.samples` (~1,430 cycles at 10 min). A 200 + 200 window reads 946 B/cycle
  (47 MiB/year, a B4 "fail") on a bounded ring; 800 + 800 reads 292; 200 + 4,000 reads 67. The budget's window
  decides the verdict. `readings/ret_clean.txt`.
- L2 (seat s3, M2; `tests/cycle_lane.py` `FROZEN_NOW`): the CI lane runs every cycle at one instant, so a
  collection keyed by date or hour with no trim never grows in it; its `retained_b_per_cycle` cannot see that class.
- L3 (reload retention, not per cycle): after `async_shutdown` on FakeHass the coordinator stays reachable through
  the stub entry's unload callbacks; not separated from stub behaviour, not measured on real HA.

## Coverage gaps
- Real solves were run for 800 cycles only (2.9 s/cycle in-process); the 15,000-cycle window replays recorded
  solves per worker function.
- Retained bytes per config-entry reload: not part of the per-cycle metric; L3 only.
- Payload per-day assumes 144 cycles/day and counts attribute-set changes only (the recorder deduplicates
  identical sets); state rows without attribute change are not priced (B6 prices attributes).

DX0: 0 items.
