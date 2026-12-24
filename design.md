# Architect note: R12-SEAM-actuation-feedback, part 2, the power loop

Read at: base `ae0c5f19093cd65c19e4887262a3099140c87f99`; part 1 `d3cb080479f2160a16a0ce7a7cdfcaa0eff27a13` (leaves the loop as it is); best loop so far `ecbe81082a535d9ecbb3b067d720f104469ddc6d`; `DESIGN-INPUT.md` at `1c920a7432`. "Main" is the base. Every number is the synthetic pump of `m4_runs.py`; all rows are in `rows.txt` beside this note.

**Proposal.** On a Return set-point, stop steering the draw. Write today's open-loop target until the meter has counted the run's booked kWh, then write the gate. Where the gate cannot stop the pump, keep main's rule unchanged. Flow is a separate decision (below).

## The four questions
**1. Can a loop on the flow target keep every short run at or under main's draw? No.** `m4_floor.py` drives the pump with the lowest target that does not stop it, knowing its stop margin and with no delay. In 8 of the 36 rows of 1-hour runs that still draws more than main, up to 6.54 kW against 6.10: all have a 0.5 K margin. Main is lower there only because it stops and restarts inside the run. In the three rows that fail at `ecbe8108` the bound is under main (5.39, 5.44 and 4.30 kW in run 2 against 6.87, 6.95 and 7.02), but only for a controller whose margin is known, and a loop learns it by a stop. Even the bound is far above the 3.0 kW booked.

**2. The right measure: kWh drawn against kWh booked per run, starts over the row, and the house against the plan.** It is not a loosened bar: the proposal also passes the old one, in all 120 Return rows. The old bar compares with main, which draws 1.43 to 3.36 times the plan; the new one adds a limit main fails. To pass a row: kWh at most main's and nearer the plan; starts at most main's, pauses included; the house never more than 0.5 K under the plan's. A draw below the plan because the pump kept stopping no longer counts as better.

**3. The rule with no pump-size constant is the energy rule.** It reads the meter, the plan, the gate and the room. It needs no gain, trim, stop margin, lowest-draw share or water sensor.

**4. The smallest version never worse than today is that rule behind one guard: the gate is not above the room temperature.** A resting pump's water settles at the room, so it then cannot start by itself. Without the guard, at an entity minimum of 25 °C, 33 of 72 rows start more often than main. With it those installations get main's rule: 36 of 36 rows identical. "Nothing in the first N minutes" is not needed: the rule acts only at the end of a run.

| Return rows, entity minimum 15 °C (gate 20) | rows | worse than main | kWh / plan, main | now | starts, main | now |
|---|---|---|---|---|---|---|
| 1-hour runs, pumps 5, 6b, 8 | 36 | 0 | 2.16 to 2.67 | 1.04 to 1.06 | 256 | 144 |
| 3-hour runs, the same | 36 | 0 | 1.96 to 2.49 | 1.00 to 1.01 | 276 | 108 |
| first set, 4 kW, cold and warm | 24 | 0 | 1.43 | 0.98 | 167 | 120 |
| first set, 6 kW, cold and warm | 24 | 0 | 3.33 to 3.36 | 1.03 | 470 | 120 |

Every run has one start. The house ends 0.32 K under to 0.16 K over the plan's, main's 2.5 to 16.9 K over. The 0.32 K is the 4 kW pump, which gets 2 % less than booked: its meter also counts 0.1 kW of standby.

## Shape
Owner: `custom_components/heatpump_optimizer/pump_arbiter.py`; the record in `arbiter_record.py`. No setting, entity or stored key is added.
- **Book** (memory only, on `ArbiterState`): kWh drawn (readings at or over `ran_kw`) and kWh booked, since the run opened and since the last solve. A new plan object is a new solve. The rest of the run is the booked steps from now to the first without space power.
- **Done**: drawn since the solve >= booked since the solve plus the rest. Target: `_gate_c`. **Again**: booked >= drawn, both since the run opened.
- **When**: `_feedback_on`, a Return unit, `_gate_c` <= the room read. An unread room or meter: main's rule. A restart forgets the book, so that run draws at most what main draws.
- **Invariants**: until done the write is today's open-loop one; option off, boost, experiment, defrost and Comfort as today; the gate is the only new value written.

**Why since the solve.** The solver starts from the measured room and the metered draw, so it has already seen the surplus. Counted from the run's opening, a solver that takes off the surplus leaves the house up to 1.5 K short. Counted from the solve, re-solving every 30 minutes (24 rows): 1.00 to 1.04 of the plan, 84 starts against main's 146. Main itself is then at 1.01 to 1.26, so **in service the gain is mostly starts**. The comparison flags 18 of these rows, none for starts: mostly main's later run falls below its booking, and ours meets it, at most 5 % over (pump 5: 7 %). With a solver blind to the surplus, 4 of 24 rows are worse (8 kW, 3-hour runs, up to 6 starts against 3). The fixer must show on the real solver that it sees the surplus.

## Sites a resting pass touches
| reader | what to do |
|---|---|
| `pass_origin` | say gate for a resting pass; `draw_range.py` learns from sweeps only |
| `_observe_frequency`'s watchdog | a resting run is not "asked for the compressor": use the served power of part 1 |
| `duty_ledger.py` | books `idle-instead`; add a verdict for a run done early, in the sensor's options and texts |
| `_cut_of`, `_arm_space` | clear `held.feedback` on the first resting pass, or the gate can be read as a controller cut |
| slab replay, `_interval_space_power` | read the meter, which this rule requires: no change |
| a step with a hot-water leg (#4654) | the book stays open through the leg and counts space only; **not in the prototype, not measured** |
| a slow meter | 10-minute reports, 24 rows: none worse, 1.06 to 1.22 of the plan. Unread two minutes in three: the kWh never fill, no row worse, no gain |
| setups: no meter, indoor unit, option off, gate above the room | exactly as before (null control) |

## Flow, and what closes
`decision: owner` The rule does not reach Flow, whose gate of 25 °C is above the room. The loop at `ecbe8108` takes the 12 rows of the 4 kW pump from 450 starts to 60, and of the 6 kW pump from 853 to 108. It draws more than main in 15 of the 24: 4 kW rows still below the plan, 6 kW rows at 1.35 to 1.50 kW with 1.2 booked. It keeps `FEEDBACK_LOWEST_SHARE`: without it and the dip the 6 kW rows make 214 starts and reach 3.66 kW. Default: Return first, alone; Flow in its own pull request, judged by question 2's measure with the draw compared to the plan. Until then #4402, #4403 and #4747 stay open. #4402's own property, each step within 0.25 kW, is not met: the kWh come early in the run.

## Limits
- The run is front-loaded at high draw, as main's nearly is. The model's COP is constant; a real one is lower at full draw, so the same kWh give less heat, which the next solve corrects.
- A rest can be long: 6 kW, 6 hours at 1.2 booked, rests over 4 hours. No real pump has been measured.
- Installations whose gate is above the room gain nothing.

## Alternatives that lost
- **The rule over main's loop** (`ARM=guard`): 4 of 120 rows with one start more, 793 starts against 492. Main's nudges cause the stops.
- **The rule without the guard**: 33 of 72 rows worse, above.
- **The loop on Return** (`ecbe8108`): three rows fail, and one constant is tied to the pump.
- **Zeroing the rest of the run in `_effective`**: the step becomes idle, so the power switch may go off and the leg lease moves. More to prove for the same draw.

## Evidence for the fixer
1. Failing test first, in `tests/features_actuation.py`: a run whose meter reaches the booked kWh writes the gate, and holds it to the run's end. Then the guard, both counters over a new plan, a hot-water leg, an unread meter.
2. `m4_done.py` and `m4_runs.py` at both ends, both sets, `ENTITY_MIN` 15 and 25; `--off` as null control. Then the real solver over one day, re-solving every 30 minutes.
3. Mutants: the done comparison, the guard, the reset at a new plan, the again comparison, the origin of a resting pass.
4. Hot files: `pump_arbiter.py`, `arbiter_record.py`, `duty_ledger.py`, `strings.json` and its translations, `docs/configuration.md`. After part 1. `tests/structure_budgets.json` was not measured: the rule adds lines, and main's loop stays for the installations the guard leaves out.
