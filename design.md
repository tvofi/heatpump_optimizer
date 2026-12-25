# Architect note: R12-SEAM-actuation-feedback, part 2, the power loop (revision 3)

Read at: base `ae0c5f19093cd65c19e4887262a3099140c87f99`; part 1 `d3cb080479f2160a16a0ce7a7cdfcaa0eff27a13`; revision 2 `8be84903f983c6800b993d12992469aa7a59bcc0`; its verdict `d159b42679000f8edc47ef36d4967fa8af22c21b`. "Main" is the base's rule. **Assumed: part 1b**, one owner of the cycle's mean draw. All numbers are the synthetic pump's (`rows.txt`).

**Hand-in condition, not met as written.** The brief wants every rule to hold on the seen set under the judging script itself. That script and its rows are on no ref (asked for on the comms ref, no answer). `m4_bar.py` rebuilds the five rules and the controls from the verdict's words, on 248 rows: the design's 120, 64 drawn at random, 64 with long low bookings. On these a few rows still fail, listed below.

**Proposal.** As in revision 2: on a Return set-point write today's open-loop target until the meter has counted the run's booked kWh, then the gate. New are the verdict's two cures, and two additions it did not ask for, because its rules (3) and "no setup worse" fail without them.

## The two cures
1. **At rest means at rest.** The arbiter tells the solve when the gate rests the pump inside a booked run (not where the gate is over the room and cannot); `duty_switch.solve_fields` then gives `compressor_running` False, so the start is priced again. Alone it changes none of 48 long rows, and the start price is 0 by default: cure 2 is what holds without one.
2. **No tail under the pump's shortest stretch.** `ArbiterState` keeps the run's booked end as it opened, and the run's mean draw. Until that end a rest is ended, or a run booked anew is opened, only for at least `runs.MIN_RUN` (10 min) at that mean draw. It must outlive a plan the solver has emptied: that is where the verdict's 0.6 kWh came from (row 3-44: rest at minute 1165, two steps booked at 1570). A tail not opened stays in the room's need, which the next solve reads.

## The two additions
3. **The pump's own stop.** A fast pump heats the water past its own stop before the kWh are in, and starts again; revision 2 does this with one plan for the day too. Where the return, rising as in the last 5 minutes, would pass the target's ceiling by 8 K before the kWh are in, today's loop, which turns the pump down, writes until they are. This is looked for within 8 K of the ceiling, and always once the pump has stopped itself. A pump that stopped with less than half a shortest stretch to go is done.
4. **Runs booked over 8 hours** are paced by today's loop from the start; the count and cure 2 still end them. Otherwise the heat comes hours early and the room passes 23 °C.

Each has a switch, so either can be struck: `AHEAD=0 SELF=0 LEARN=0`, `LONG=9999`. The 8 K, 5 min and 8 h were chosen on the seen rows. The 124 check rows were drawn beforehand and read once, after the last change.

## The rules, revision 2 then 3
Cells: how many break it (the most, past the margin). Controls red in every line: 1 of 1, 1 of 1, 20 of 20.

| rows, setting | (1a) kWh | (1b) kWh | (2) kWh | (3) starts | (4) K | rows worse by the one number |
|---|---|---|---|---|---|---|
| seen, one plan | 0, 0 | 0, 0 | 0, 0 | 7 (4), **1 (1)** | 0, **1 (0.03)** | 0, 0 |
| seen, minutes mixed | 12 (0.64), **4 (0.04)** | 1 (0.42), **1 (0.26)** | 8 (0.70), 0 | 14 (4), **4 (1)** | 0, 0 | 7, 0 |
| seen, minute 10 | 14 (0.64), **8 (0.08)** | 1 (0.23), **1 (0.04)** | 10 (0.78), 0 | 14 (4), **3 (1)** | 0, 0 | 10, 0 |
| check, one plan | 0, 0 | 0, 0 | 0, 0 | 10 (4), **5 (1)** | 1 (0.09), **1 (0.14)** | 0, 0 |
| check, mixed | 14 (0.76), **5 (0.33)** | 3 (0.09), 0 | 13 (1.09), 0 | 18 (3), **7 (5)** | 0, 0 | 0, 0 |
| check, minute 10 | 12 (0.92), **5 (0.33)** | 4 (0.85), **1 (0.21)** | 12 (0.94), 0 | 20 (3), **6 (1)** | 0, 0 | 4, 0 |

- (1b)'s sum is 0.01 of main's with one plan and 0.16 to 0.20 re-solved. Starts, seen: 1026, 1053, 1051 against main's 2009, 1561, 1555.
- **Most of (1a) is the meter's standby**: the harness adds 0.1 kW, the solver is told it as heat, the judged kWh leave it out. With 0 in both arms (1a) fails in 1 run, by 0.01. Carry to part 1b: its mean leaves out what the meter reads at rest.
- (3): slow, strong pumps stop themselves once before the rule has learnt it. In 2-53 main drew the next run's heat early and skipped that run. In 4-26 a paced run of 33 steps starts 9 times, main's 4.
- **The one number** (`number` in `m4_solve.py`): bill, the product's comfort terms at its defaults, end heat at the refill price; hot water is not modelled. Noise is the largest move of a row of main's under other meter noise: 3 and 7 on the seen rows, **24 and 134 on the check rows, where one erratic row sets it** and rows of +12 and +16 pass under it. The middle row is 0.25 to 0.58 better.
- Starts not priced (62 rows, minute 10): (1a) 1 (0.03), (1b) 1 (0.18), the rest holds.

## Combination matrix
From `enumerate.py d12-cells` and the forms. The rule needs all of: Control, Auto or Economy, unit Return, the feedback option, a power meter, a read return temperature, the gate at or under the room, both sources reporting within 2 minutes. 42 rows each, minutes mixed and 10.

| setup | behaviour | evidence |
|---|---|---|
| floor heating | the rule | table above |
| radiators | **today's** | measured with the rule: (2) 5 (0.78), (4) 1 (0.11), one row worse than the noise |
| buffer on the heating water | **today's** | with the rule (2) 7 (2.64): the return is under the gate while the store is cold, so the gate cannot stop the pump |
| on/off compressor | today's | 0 of 158 runs moved at minute 10, 4 mixed, none worse |
| zones or mixing valve shut down | the rule | (2) holds; (1a) 4 (0.27), (3) 6 (3); 4 and 8 rows cost up to 0.26 more at one price (noise 0.06), 8 and 12 up to 0.69 with it moving (noise 0.18) |
| light house; heavy house | the rule | light: (1a) 1 (0.45), (2) 6 (0.71), (3) 4 (2), none worse. Heavy: (1a) 2 (0.06), (3) 1; 9 rows cost up to 0.11 more at one price (noise 0.06), 8 up to 1.08 with it moving (noise 0.26) |
| unit Flow or Indoor, option off, no meter, return not read, slow source, gate over the room | today's | meter or return every 3 min: 0 of 119 runs moved; entity minimum 25 °C, 0 of 119 |
| Observe, Off, cooling, defrost, boost, experiment, frost hold, other modes | today's | returns before the rule (`desired`, `_feedback_on`); a test each |
| hot water: tank, combi, none; a leg inside a run | the book stays open and counts space only | **not measured**: the fixer measures it before the handoff, else the rule stays off in a run with a leg |
| solar, wood, second heat source; heat meter, floor return, outdoor and other optional sensors | the rule reads none of them | a test with each absent |

**decision: owner.** Zones shut and the heavy house have rows dearer by more than main's own noise, by the small amounts above, while their middle row is cheaper. Read strictly, the rule stays off there as well, and no setting tells the product a house is heavy.

## Shape
Owner: `pump_arbiter.py`; records in `arbiter_record.py`. No setting, entity or stored key. As in revision 2: the **book** (kWh drawn and booked, since the opening and since the last solve, the step in hand counted whole), **done**, **since a solve**, the 2-minute **slow meter** rule with its two hours, a restart forgets the book. Added on `ArbiterState`: the run's booked end, its mean draw, whether it is paced, whether the pump has stopped itself. **When** gains: floor heating in every zone (`upper_floor_emitter`, `lower_floor_emitter`, read as the model reads them), and no `buffer_is_store`.
**Invariants**: until done the write is today's open-loop target or today's loop's; the gate is the only other value; every "today's" row is byte-identical.

```mermaid
sequenceDiagram
  Solver->>Arbiter: plan (book since the solve = 0)
  Meter->>Arbiter: kW, once a pass
  Arbiter->>Pump: open-loop target, or today's loop (additions 3, 4), until drawn >= booked; then the gate
  Arbiter->>Arbiter: until the booked end: a tail under 10 min of draw stays shut
  Arbiter->>Solver: at rest (cure 1)
  Arbiter->>draw_range: rest of the cycle: none, part, whole
```

**`draw_range.py`**, unchanged from revision 2 (`m4_fold.py`): `Span` gains `rest`. A part cycle moves the approach's run clock only, a whole one is an idle reading too.

**Sites a resting pass touches**, unchanged: `_interval_space_power`, `judge_floor`, `CopInterval` and `_pump_idle` read part 1b's mean; `pass_origin` says gate; `duty_ledger.py` gains a verdict for a run done early; `_cut_of` and `_arm_space` need `held.feedback` cleared on the first resting pass; the capacity curve and `_observe_frequency` need nothing.

## Carries received (orchestrator, 25 December)
- **`_note_stop`** compares the target sent with the open-loop one, so a stop under a target at or above the water teaches a gap of zero or less, which holds the target over the water until a restart. In this part, since additions 3 and 4 lean on that loop: learn only from a target below the inlet. Test: a stop at inlet 40, sent 41, base 45 leaves `stop_gap_k` None.
- **A run latched closed before a boost or a disinfection**: at `d3cb0804` `_effective` calls `forget_closed` before its early return. Test first: closed run, then the boost step, then `solve_fields`; if green, that closes the carry.
- **One more hot-water start** (no mode select, 4 kW, tank from 44: 3 against 2, 42.0 against 43.2 °C): cause not traced. The fixer traces it on part 1 before touching hot water. If this part does not move it, it goes back to part 1's owner.
- **`drop_run` clears only outside Control**: a run judged open and then not judged for hours still reads open. `run_open` already drops one older than a step; the readers of the record must use the same age. Test: open, 3 h without a pass, read closed.

## Limits, and what closes
- Decided by the owner: no loop where the controlled temperature is not read, and the warm Return arm's one repeated extra start is accepted. #4402, #4403 and #4747 stay open and the pull request says so.
- The model's COP is constant and its house has no weather. No real pump or solver has been measured.

## Alternatives that lost
- **The tail rule on the running plan only**: no row changes, since the solver empties the plan first. **7 minutes** instead of 10: (2) fails again, by 0.14.
- **Raising the target to 0.3 K under the water**: held by the same ceiling, 88 starts to 87 on 16 hard rows. **Handing over on the 5-minute rise alone**: starts 1043 to 1303 on an earlier draw of rows.
- **Runs over 6 h left to main entirely**: (2) fails in 4 runs, by main's own draw. **Pacing from 4 h**: also none worse, but (2) fails in 3 and (3) in 5 rows.
- Revision 1's and 2's stand: counting from the opening, the rule over main's loop, zeroing the run in `_effective`.

## Evidence for the fixer
1. After part 1 and part 1b. Failing test first, in `tests/features_actuation.py`: a run whose meter reaches the booked kWh writes the gate and holds it to the run's end. Then: a tail of 5 minutes' draw booked after an emptied plan stays shut and one of 15 opens; the same after the booked end opens; a solve in a rest gets `compressor_running` False; the hand-over; a run of 33 steps is paced and one of 32 is not; the matrix rows; revision 2's slow-meter and `draw_range` cases; the carries.
2. `m4_bar.py` in all settings and plants, `m4_fold.py`; then the real solver over a day, a solve every 30 minutes, with hot water.
3. Mutants: done, again, the tail's length and its end, the hand-over's three limits, the 8 hours, both setup guards, `rest`.
4. Hot files: `pump_arbiter.py` (after R12-MOVE-M2-SOLVE-PIPELINE part 4), `arbiter_record.py`, `duty_switch.py`, `draw_range.py`, `coordinator.py`, `external_heat.py`, `duty_ledger.py`, `strings.json` and its translations, `docs/configuration.md`. `tests/structure_budgets.json` is not measured; a raise is stopped for, never pushed.
