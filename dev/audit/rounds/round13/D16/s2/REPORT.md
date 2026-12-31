# D16-s2, round 13: timing and order (M3), effect (M4)

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. exposure: none.

## Method

The production coordinator is followed minute by minute on hand-built plans (`rig.py`): cycles, the arbiter's pass and the supply tick are production's, the services behave as Home Assistant's, and the expected value of every entity is indexed from the plan's arrays. The frequency map is taught 20 Hz per kW; in `timing.py` its answer is a stand-in. `effect.py` puts a synthetic pump behind the writes.

The second session added `cells.py` (every printed site in every one of the 14 states, a fault opened and ended inside the state, the pump behind it), `effect_states.py` and `late_disinfection.py`.

## Findings

### D16-s2-01 (medium, bug): A step that changes duty keeps the old compressor frequency: the split is cut by the last cycle's mode

With frequency control and a mode select under Control, the frequency entity holds a value other than the plan's in 365 of 1410 booked minutes over 12 plan and phase cells, because _commanded_split zeroes the channel the mode read at the last cycle does not serve, although that mode is the arbiter's own write.

pump_arbiter.own marks a mode the arbiter wrote as mode_owned, which pump_signals documents as blocking nothing and space_blocked/dhw_blocked honour. _commanded_split reads signals.mode directly, from the reading taken before the step's mode was written. A hot-water step after a heating step asks 0 kW, the map answers None and nothing is written; a both step asks its space share alone.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s2/freq_split.py` gives 365 min
- Perturbation: freq_split.py --fix: in _commanded_split an owned mode (mode_owned) zeroes no channel; gives 0
- Metric: Minutes the frequency entity holds another value than the learned map's answer for the kW the plan books for the covering step.
- Property: A command cut for a step never depends on an operating mode the optimizer itself wrote for another step.
- Seams: `grep -nE '_commanded_split\(|signals\.mode\.(space_heat|dhw)\b' custom_components/heatpump_optimizer/*.py`
- Fix scope: _commanded_split keeps both channels where mode_owned holds; its learner readers (commanded_power, the accuracy pairing) share the figure and need the same rule judged for them.

### D16-s2-02 (medium, bug): A supply write lost at a step boundary is booked as made and not sent again until the next cycle

One supply-switch write that raises, or meets an unavailable switch, at a step boundary leaves the pump against the plan for 13 to 15 minutes at the default 30-minute interval and 43 to 45 at 60; a valve or frequency write skipped at an unavailable entity stays wrong for 13 minutes after it is back; a displace publish that raises, or an offset number that is away or refuses the write, likewise waits for the next step or cycle.

_supply_half records held.supply before wiring.write, and switch_supply swallows a raise and never reads the switch back, so later ticks see the same command and skip it. Home Assistant drops a call to an unavailable entity without an error. _command_valve_target and _command_frequency return False (nothing owed) for an entity that is not delivered to, so step_pending does not retry them, while a write that raises there is retried after one minute. async_publish_current_action returns nothing, so a displace that did not go out (publish False, _ecl110_last_payload emptied) is not owed to the tick: 90 minutes late over 10 states for each of cells.py's mqtt_raises, curve_raises and curve_gone, and 0 for mqtt_raises with --owe-displace. The step tail skipped while the mode reads cooling, and an OFF refused then, are not owed either (cells.py cooling, cooling_raises).

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s2/lost_write.py` gives 548 min
- Perturbation: lost_write.py --fix: a supply write the switch does not show stays held for the tick, and a skipped valve or frequency write is owed to it; gives 94
- Metric: Minutes a reachable entity holds another value than the plan books for the covering step, after one missed boundary write.
- Property: A step write that did not reach its entity is owed, and the next tick on which the entity is reachable sends it.
- Seams: `python3 -I tools/audit/enumerate.py d16-writes | grep '^write'`
- Fix scope: The supply record is made from the switch's reading after the write; the tail's writers answer owed for an entity that is away. The displace publish answers owed as well.

### D16-s2-03 (low, hygiene): The operation read counts no write made outside an arbiter pass, so supply cells can never be examined

Of 754 service calls production makes in one run of states.py, all with a plan in force, product_reads.py records 524 outside every pass and prints them as never witnessable for want of a plan; three of the five write sites called, the supply switch among them, have no call it can count.

launch() opens a pass only around pump_arbiter.apply. The supply switch, the frequency, the valve and the circulation pumps are written by the cycle's _write_supply, supply_tick and the step tail, which run outside it.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s2/reader.py` gives 524 count
- Perturbation: reader.py --fix: a copy of the reader that also holds a pass open through pump_arbiter.supply_tick; gives 244
- Metric: Service calls from printed write sites, made with a plan in force, that the read records with no pass.
- Property: Every write site the enumerator prints can witness its cell when a check drives it under that cell's state.
- Seams: `python3 -I tools/audit/product_reads.py operation --ledger dev/audit/rounds/round13/D16/s2/operation.tsv --repo . --jobs 4 | grep '^outside every pass'`
- Fix scope: The recorder opens a pass around each production entry that writes (the cycle's supply write, supply_tick, the step tail).

### D16-s2-04 (medium, bug): The disinfection switch's ON waits a cycle after a heating step: its guard asks the last cycle's mode

When the plan's disinfection step follows a space-only step, the pump's disinfection switch under Control stays off for 4 to 29 minutes at a 30-minute interval and up to 43 of the 60 commanded minutes at 60, although the arbiter has already written the hot-water mode.

DisinfectionSwitch.turn_on refuses while dhw_blocked() holds. The coordinator passes _pump_signals.makes_no_dhw, the mode as read at the last cycle, so on the boundary tick it still reads the previous step's Heating. The refusal is not owed, so the next try comes with the next cycle or step, and the next step's try reads the same stale mode. D16-s2-01 has the same stale reading in another reader; there it is the ownership that is ignored, here a live reading is wanted and an old one is used.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s2/late_disinfection.py` gives 246 min
- Perturbation: late_disinfection.py --fix: the guard's dhw_blocked asks the mode the select holds now; gives 0
- Metric: Minutes of the plan's commanded disinfection steps in which the configured switch, under control, is not on.
- Property: A guard on a step's write judges the pump by the state it holds when the write is due, not by the last cycle's reading.
- Seams: `grep -nE '_pump_signals\.(makes_no_dhw|mode\b)' custom_components/heatpump_optimizer/*.py`
- Fix scope: The guard reads the mode entity when the switch is due, or the refusal is owed to the next tick.

## Non-findings

- Every ordered pair of the six booked states, 3 set-point units x 2 mode transports x 3 cycle phases: supply, mode, hot-water and space set-points, valve and space circulation pump hold the plan's row from the first minute of the step. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s2/timing.py`: 0 wrong in 9720 plan minutes on those six surfaces (all 948 wrong entity-minutes are the frequency's, D16-s2-01).
- P1 (arbiter step selection one step late) turns the timing harness red. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s2/timing.py flow --p1`: wrong_minutes 316 -> 4319.
- P1 turns the state checks red. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s2/states.py --p1 --no-upgrade`: 46 of 46 checks failed (the two upgrade checks are skipped); unperturbed 0 failed.
- At the default minimum mode legs a both step's heating leg between two hot-water runs is served whole as hot water: duty_legs R2, a rule the planner's stop availability reads too, not a late write. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s2/timing.py indoor --default-legs`: wrong_select_mode=77, 0 with both minimums at 0.
- A re-solve inside the step (5 changes x 6 instants) and a cycle held 90 s across the end of step k (4 pairs): the supply follows the plan in force or is inside a 10-minute minimum. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s2/resolve.py`: late_minutes=0 short_runs=0 in 34 cells; --no-minimum short_runs=8.
- Reload on this release's store and on v11.3.5's, an unavailable space entity, a space boost and a disinfection hold inside the step, observe and off, the plan's end. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s2/states.py`: 48 checks, 0 failed.
- The ECL110 displace topic and the offset number carry the covering step's displace. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s2/displace.py`: wrong_topic=0 wrong_number=0 of 1620 min; --p1 1575 each.
- Water set-point effect on a simulated pump with an integrating loop and start hysteresis, flow and return targets, a 0.8 K sensor error included: starts equal the plan's runs; the draw is within 7.4 % of the plan at partial and full. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s2/effect.py`: extra_starts=0; gap 0.0 to 0.074 (partial_8h, two_runs, full_4h); --open-loop mean gap 0.131 -> 1.161.
- At the modulation floor the pump draws 26 to 30 % over the booked energy past a run's first 30 minutes: the loop aims 10 % over the floor and winds down at most 0.3 K under the water so that it does not stop the compressor (FEEDBACK_DEADBAND_SHARE, FEEDBACK_DOWN_K); a stated trade on a synthetic plant, not a defect. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s2/effect.py`: floor_8h gap 0.262 to 0.281, step_up_down 0.283 to 0.296.
- Hot-water-only steps: a tank under its start temperature is charged in every booked step, and no house heat is drawn on steps that book none. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s2/effect.py`: dhw_unstarted_cold=0 house_kwh_on_steps_booked_none=0.000.
- A booked charge on a tank above its start temperature never starts on the simulated pump; the arbiter serves it as idle (_effective) and the solve takes the start temperature, so only a hand-built plan books it. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s2/effect.py`: dhw_unstarted_above_start=16 of 16 steps.
- In all 14 states, with no fault, every written entity but the frequency holds the state's row over steps k and k+1; the 3 minutes left are the space number while the harness holds it unavailable. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s2/cells.py`: control_wrong=3 min; --p1 268.
- The holds of the price, weather, solar, PV, Tibber, off-loop worker, solve, store and AI task sites gate no pump write: opened and released inside each of the 14 states, the write sequence equals the fault-free run's. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s2/cells.py`: 0 of 14 states with a different write sequence for each of those faults; energy difference 0.000 kWh.
- A mode, set-point or circulation write that raises, or meets an absent entity, is on the plan's row again within two minutes of the fault's end in every state. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s2/cells.py`: no late_ line for mode_raises, setpoints_raise, circ_raises, mode_gone, dhw_gone, space_gone, circ_gone.
- After a failed restore, a failed release or a stop hook that raises or hangs inside an idle step, the supply stays on 10 minutes and then off 10: the minimum run and pause counted from the restore's switch-on, not a late write. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s2/cells.py`: late_restore_fails=23, late_release_raises=23, late_stop_hook_raises=20, late_stop_hook_slow=20, idle state only.
- The one-zone flow valve target, an offset entity with a wrong unit or a zero-wide range, and the 24-hour write cap refuse the write while the declaration stands; the first write after it is corrected waits for the next step or cycle. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s2/cells.py`: late_valve_flow_one_zone=165, late_curve_unit=90, late_curve_narrow=90, late_curve_cap=90.
- On an install declared without a cooling circuit, a cooling mode set by hand is written back at the next step or cycle, so a change in mid-step stands until then. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s2/cells.py`: late_cooling_mid=317 min over 12 states, late_cooling=273 over 9.
- The disinfection-state minutes after a disinfection-switch fault are the harness's own end of the cycle, not production's. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s2/cells.py`: late_disinfect_*=18 min, that state only.
- Six hours in each state on the simulated pump: no start beyond the booked runs, no house heat on steps that book none, every charge on a cold tank drawn, a reload and v11.3.5's store included. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s2/effect_states.py`: extra_starts=0 dead_steps=0 house_kwh_on_steps_without=0.000 gap_mean=0.079 gap_worst=0.265 (min-cold-tank, the modulation floor); --open-loop gap_mean=0.856.
- A both step draws less house energy than it books on this plant: the brief's both books 4.5 kW on a 4 kW pump and each heating leg starts at the plant's start programme. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s2/effect_states.py`: both_space_kwh=4.83 of 7.50 over 12 steps, starts 4 of 4 runs.
- With the space number away for an hour in a running step the drawn energy ends 13 % over the booked, the set-point standing where it was. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s2/effect_states.py`: unavailable gap=0.132, starts 1 of 1.
- A typed 30 C high limit under the entity's 32 C minimum is dropped, logged and used again once the minimum allows it; it then caps a boost at 30 C, as the limit is documented to. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s2/cells.py`: late_limit_dropped=9 min, boost-partial only.

## Coverage and what is unfinished

- D16.M3: 1022 of 1022 cells. cells.py enters every printed site on the real coordinator in every state it can run in: 983 of 1022 cells executed the site while the state was in force, 39 were driven and the site stayed closed, with the control run's writes recorded. The 39 are states in which the code has nothing to send: observe and off (the duty mode gates the arbiter's own slots and their release), a frequency in a step with no booked kW, a supply already in the commanded position, a displace after the plan's end, the disinfection switch where the mode makes no hot water (D16-s2-04), and the return from cooling past the plan's end, which lands at the next cycle, outside the window. product_reads.py operation witnesses 67 of them (RESULT read=operation universe=1022 examined=67 moved=14 reached=53, exit 0): it cannot see writers outside the arbiter pass, nor boost-partial, disinfection and upgrade (D16-s2-03). By the seat's dispatch the other cells count on this session's own harness evidence, not on that read. timing.py, resolve.py, displace.py, lost_write.py and states.py hold the first part's measurements. D16-s1-02 and D16-s1-03 were not met; D16-s1-04 was not driven (baseline is entered from a running step here).
- D16.M4: 1022 of 1022 cells. Every run of cells.py has the simulated pump behind the writes and compares its energy per step and its starts with the state's fault-free run (cells.json: kwh, starts, wrong); effect_states.py follows each of the 14 states for six hours and effect.py the booked ones. 983 cells executed their site, 39 stayed closed. A hold is graded by what the pump does while it holds and after. product_reads.py operation witnesses 67 of them (RESULT read=operation universe=1022 examined=67 moved=14 reached=53, exit 0): it cannot see writers outside the arbiter pass, nor boost-partial, disinfection and upgrade (D16-s2-03). By the seat's dispatch the other cells count on this session's own harness evidence, not on that read.

Cells driven whose site stayed closed:

- hold custom_components/heatpump_optimizer/coordinator.py:7760 HeatPumpOptimizerCoordinator._command_frequency: idle, disinfection, baseline
- hold custom_components/heatpump_optimizer/coordinator.py:7762 HeatPumpOptimizerCoordinator._command_frequency: idle
- hold custom_components/heatpump_optimizer/disinfection.py:232 DisinfectionSwitch.release: idle, baseline
- hold custom_components/heatpump_optimizer/disinfection.py:242 DisinfectionSwitch.release: idle, baseline
- hold custom_components/heatpump_optimizer/disinfection.py:303 DisinfectionSwitch._write: idle, baseline
- hold custom_components/heatpump_optimizer/disinfection.py:308 DisinfectionSwitch._write: idle, disinfection, baseline
- hold custom_components/heatpump_optimizer/disinfection.py:315 DisinfectionSwitch._write: idle, baseline
- hold custom_components/heatpump_optimizer/heat_curve.py:451 write_displace: baseline
- hold custom_components/heatpump_optimizer/heat_curve.py:496 _send: baseline
- hold custom_components/heatpump_optimizer/off_restore.py:704 _restore_key: observe, off
- hold custom_components/heatpump_optimizer/off_restore.py:707 _restore_key: observe, off
- hold custom_components/heatpump_optimizer/pump_arbiter.py:1501 _write: observe, off
- hold custom_components/heatpump_optimizer/pump_arbiter.py:1503 _write: observe, off
- hold custom_components/heatpump_optimizer/pump_arbiter.py:1917 switch_supply: disinfection, baseline
- hold custom_components/heatpump_optimizer/pump_arbiter.py:521 _space_limit_c: observe, off
- hold custom_components/heatpump_optimizer/pump_arbiter.py:537 _space_target: observe, off
- hold custom_components/heatpump_optimizer/pump_arbiter.py:547 _space_target: observe, off
- hold custom_components/heatpump_optimizer/pump_mode.py:389 write_mode: baseline
- write custom_components/heatpump_optimizer/coordinator.py:2488 _disinfection_switch: idle, baseline
- write custom_components/heatpump_optimizer/coordinator.py:7755 HeatPumpOptimizerCoordinator._command_frequency: idle
- write custom_components/heatpump_optimizer/pump_arbiter.py:1497 _write: observe, off

Nothing is unfinished.

## Harnesses

- `dev/audit/rounds/round13/D16/s2/cells.py`
- `dev/audit/rounds/round13/D16/s2/displace.py`
- `dev/audit/rounds/round13/D16/s2/effect.py`
- `dev/audit/rounds/round13/D16/s2/effect_states.py`
- `dev/audit/rounds/round13/D16/s2/freq_split.py`
- `dev/audit/rounds/round13/D16/s2/late_disinfection.py`
- `dev/audit/rounds/round13/D16/s2/lost_write.py`
- `dev/audit/rounds/round13/D16/s2/reader.py`
- `dev/audit/rounds/round13/D16/s2/resolve.py`
- `dev/audit/rounds/round13/D16/s2/rig.py`
- `dev/audit/rounds/round13/D16/s2/states.py`
- `dev/audit/rounds/round13/D16/s2/timing.py`
- `operation.tsv`, the operation ledger
- `upgrade_store.json`, the store tag v11.3.5 wrote; `cells.py` writes it again when it is missing

## Leads

- HeatPumpOptimizerCoordinator._commanded_power: The learners' commanded figure comes from the same _commanded_split: after a duty change under Control the interval's commanded kW may drop the channel the pump served. Not measured here.
