# D16-s2, round 13: timing and order (M3), effect (M4)

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. exposure: none.

## Method

The production coordinator is followed minute by minute on hand-built plans (`rig.py`): cycles, the arbiter's pass and the supply tick are production's, the services behave as Home Assistant's, and the expected value of every entity is indexed from the plan's arrays. The frequency map is taught 20 Hz per kW; in `timing.py` its answer is a stand-in. `effect.py` puts a synthetic pump behind the writes.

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

One supply-switch write that raises, or meets an unavailable switch, at a step boundary leaves the pump against the plan for 13 to 15 minutes at the default 30-minute interval and 43 to 45 at 60; a valve or frequency write skipped at an unavailable entity stays wrong for 13 minutes after it is back.

_supply_half records held.supply before wiring.write, and switch_supply swallows a raise and never reads the switch back, so later ticks see the same command and skip it. Home Assistant drops a call to an unavailable entity without an error. _command_valve_target and _command_frequency return False (nothing owed) for an entity that is not delivered to, so step_pending does not retry them, while a write that raises there is retried after one minute.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s2/lost_write.py` gives 548 min
- Perturbation: lost_write.py --fix: a supply write the switch does not show stays held for the tick, and a skipped valve or frequency write is owed to it; gives 94
- Metric: Minutes a reachable entity holds another value than the plan books for the covering step, after one missed boundary write.
- Property: A step write that did not reach its entity is owed, and the next tick on which the entity is reachable sends it.
- Seams: `python3 -I tools/audit/enumerate.py d16-writes | grep '^write'`
- Fix scope: The supply record is made from the switch's reading after the write; the tail's writers answer owed for an entity that is away.

### D16-s2-03 (low, hygiene): The operation read counts no write made outside an arbiter pass, so supply cells can never be examined

Of 754 service calls production makes in one run of states.py, all with a plan in force, product_reads.py records 524 outside every pass and prints them as never witnessable for want of a plan; three of the five write sites called, the supply switch among them, have no call it can count.

launch() opens a pass only around pump_arbiter.apply. The supply switch, the frequency, the valve and the circulation pumps are written by the cycle's _write_supply, supply_tick and the step tail, which run outside it.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s2/reader.py` gives 524 count
- Perturbation: reader.py --fix: a copy of the reader that also holds a pass open through pump_arbiter.supply_tick; gives 244
- Metric: Service calls from printed write sites, made with a plan in force, that the read records with no pass.
- Property: Every write site the enumerator prints can witness its cell when a check drives it under that cell's state.
- Seams: `python3 -I tools/audit/product_reads.py operation --ledger dev/audit/rounds/round13/D16/s2/operation.tsv --repo . --jobs 4 | grep '^outside every pass'`
- Fix scope: The recorder opens a pass around each production entry that writes (the cycle's supply write, supply_tick, the step tail).

## Non-findings

- Every ordered pair of the six booked states, 3 set-point units x 2 mode transports x 3 cycle phases: supply, mode, hot-water and space set-points, valve and space circulation pump hold the plan's row from the first minute of the step. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s2/timing.py`: 0 wrong in 9720 plan minutes on those six surfaces (all 948 wrong entity-minutes are the frequency's, D16-s2-01).
- P1 (arbiter step selection one step late) turns the timing harness red. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s2/timing.py flow --p1`: wrong_minutes 316 -> 4319.
- P1 turns the state checks red. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s2/states.py --p1 --no-upgrade`: 36 of 36 checks failed on the 36-check version; 0 failed unperturbed (now 48 checks).
- At the default minimum mode legs a both step's heating leg between two hot-water runs is served whole as hot water: duty_legs R2, a rule the planner's stop availability reads too, not a late write. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s2/timing.py indoor --default-legs`: wrong_select_mode=77, 0 with both minimums at 0.
- A re-solve inside the step (5 changes x 6 instants) and a cycle held 90 s across the end of step k (4 pairs): the supply follows the plan in force or is inside a 10-minute minimum. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s2/resolve.py`: late_minutes=0 short_runs=0 in 34 cells; --no-minimum short_runs=8.
- Reload on this release's store and on v11.3.5's, an unavailable space entity, a space boost and a disinfection hold inside the step, observe and off, the plan's end. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s2/states.py`: 48 checks, 0 failed.
- The ECL110 displace topic and the offset number carry the covering step's displace. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s2/displace.py`: wrong_topic=0 wrong_number=0 of 1620 min; --p1 1575 each.
- Water set-point effect on a simulated pump with an integrating loop and start hysteresis, flow and return targets, a 0.8 K sensor error included: starts equal the plan's runs; the draw is within 7.4 % of the plan at partial and full. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s2/effect.py`: extra_starts=0; gap 0.0 to 0.074 (partial_8h, two_runs, full_4h); --open-loop mean gap 0.131 -> 1.161.
- At the modulation floor the pump draws 26 to 30 % over the booked energy past a run's first 30 minutes: the loop aims 10 % over the floor and winds down at most 0.3 K under the water so that it does not stop the compressor (FEEDBACK_DEADBAND_SHARE, FEEDBACK_DOWN_K); a stated trade on a synthetic plant, not a defect. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s2/effect.py`: floor_8h gap 0.262 to 0.281, step_up_down 0.283 to 0.296.
- Hot-water-only steps: a tank under its start temperature is charged in every booked step, and no house heat is drawn on steps that book none. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s2/effect.py`: dhw_unstarted_cold=0 house_kwh_on_steps_booked_none=0.000.
- A booked charge on a tank above its start temperature never starts on the simulated pump; the arbiter serves it as idle (_effective) and the solve takes the start temperature, so only a hand-built plan books it. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D16/s2/effect.py`: dhw_unstarted_above_start=16 of 16 steps.

## Coverage and what is unfinished

- D16.M3: 67 of 1022 cells. Ledger run: RESULT read=operation universe=1022 examined=67 moved=14 reached=53, exit 0. A cell counts only where that read prints moved or reached. The rest is out of its reach for three reasons: sites written or logged outside pump_arbiter.apply (D16-s2-03); boost-partial, disinfection and upgrade, whose state it does not record; and an unavailable entity, to which production sends nothing. Measured beside the ledger and not counted: the supply, frequency, valve, circulation and displace writers over all pairs of booked states (timing.py, displace.py), and boost-partial, disinfection, upgrade, unavailable (states.py). Not driven at all: the AI task call, the disinfection switch, the hot-water circulation pump, the silent switch and night registers, and the price, weather, solar and store holds, which gate no pump write. None of D16-s1-02, -03, -04 was met.
- D16.M4: 9 of 1022 cells. Ledger run: RESULT read=operation universe=1022 examined=67 moved=14 reached=53, exit 0. A cell counts only where that read prints moved or reached. The rest is out of its reach for three reasons: sites written or logged outside pump_arbiter.apply (D16-s2-03); boost-partial, disinfection and upgrade, whose state it does not record; and an unavailable entity, to which production sends nothing. Counted for effect: the write cells whose state effect.py followed on the simulated pump. Holds have no effect of their own to measure. The both, boost, disinfection and lifecycle states were not followed on the pump.

The items not reached are in REPORT.json, grouped by site.

## Harnesses

- `dev/audit/rounds/round13/D16/s2/rig.py`
- `dev/audit/rounds/round13/D16/s2/timing.py`
- `dev/audit/rounds/round13/D16/s2/freq_split.py`
- `dev/audit/rounds/round13/D16/s2/lost_write.py`
- `dev/audit/rounds/round13/D16/s2/resolve.py`
- `dev/audit/rounds/round13/D16/s2/states.py`
- `dev/audit/rounds/round13/D16/s2/displace.py`
- `dev/audit/rounds/round13/D16/s2/effect.py`
- `dev/audit/rounds/round13/D16/s2/reader.py`
- `operation.tsv`, the operation ledger

## Leads

- HeatPumpOptimizerCoordinator._commanded_power: The learners' commanded figure comes from the same _commanded_split: after a duty change under Control the interval's commanded kW may drop the channel the pump served. Not measured here.
