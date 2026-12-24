# Architect note: R12-SEAM-actuation-feedback, part 2, the power loop (revision 2)

Read at: base `ae0c5f19093cd65c19e4887262a3099140c87f99`; part 1 `d3cb080479f2160a16a0ce7a7cdfcaa0eff27a13`; best loop so far `ecbe81082a535d9ecbb3b067d720f104469ddc6d`; revision 1 `759bdfd6906240d42a2646928d05da1b137956b1`; its verdict `fbadffa69a8e7d21bd2a584f4546fdd230c08987`. "Main" is the base's rule. **Assumed, not designed: part 1b**, one owner of the cycle's mean draw, which the solver's floor estimate, the heat-loss learner and the cost record read; it is not published yet. Every number is the synthetic pump's; the rows are in `rows.txt`, revision 1's at its commit.

**Proposal, the rule unchanged.** On a Return set-point, write today's open-loop target until the meter has counted the run's booked kWh, then write the gate. Where the gate cannot stop the pump, or a meter is slow, main's rule stays. New in this revision: the slow-meter rule, the interval a rest leaves to `draw_range`, and what a solve within a step counts from (**since a solve**).

## The bar, and what the rule does
Booked: what the plan in force as the run opens holds for the whole run. `kwh`: a run draws at most the larger of main's and the booked, plus three minutes at the pump's highest draw. `starts`: a row at most main's, a run at most one more. `cold`: the house at most 0.5 K under the plan's. `near`: a run nearer its booked than main's to its own. Return cold and entity minimum 15 °C unless said.

| rows | solver | starts, main | now | kWh / first plan, main | now | house, now, K | rows that fail |
|---|---|---|---|---|---|---|---|
| 72: both sets, pumps 5, 6b, 8 | one plan for the day | 532 | 252 | 1.74 to 2.92 | 1.00 to 1.07 | 0.00 to +0.89 | 0 |
| 48: first set, 4 and 6 kW, cold and warm | one plan for the day | 637 | 240 | 1.27 to 4.31 | 0.98 to 1.03 | -0.12 to +1.13 | 0 |
| the 72 | solve at minute 0 | 434 | 252 | 0.99 to 1.30 | 1.00 to 1.02 | 0.00 to +0.82 | 0 |
| the 72 | at minute 10 | 420 | 252 | 0.97 to 1.28 | 1.00 to 1.01 | 0.00 to +0.85 | 0 |
| the 72 | at minute 20 | 403 | 252 | 0.98 to 1.21 | 1.00 to 1.01 | -0.03 to +0.85 | 0 |
| the 48 | at minute 10 | 413 | 240 | 0.98 to 1.09 | 0.99 to 1.00 | -0.05 to +1.03 | 0 |
| the 72, starts not priced | at minutes 10 and 20 | 429, 412 | 252 each | 0.98 to 1.28 | 1.00 to 1.01 | -0.03 to +0.85 | 0 |
| the 72, whole steps only | at minutes 0, 10, 20 | 410, 405, 389 | 252 each | 0.97 to 1.26 | 0.98 to 1.04 | -0.07 to +0.86 | kwh 4, 14, 10; starts 4, 0, 0 |
| the 72, power meter every 2 minutes | at minute 10 | 298 | 252 | 0.99 to 1.30 | 1.00 to 1.02 | 0.00 to +0.85 | 0 |
| the 72, told one reading, as today | at minute 10 | 375 | 300 | 0.54 to 1.06 | 0.53 to 0.96 | -1.30 to +0.42 | cold 60, starts 10 |

Same rows as main, value for value: power meter every 3 minutes (72 of 72), return temperature every 3 minutes (36 of 36, 1-hour runs), entity minimum 25 °C (36 of 36). `fail` counts `kwh`, `starts` and `cold`.

- `m4_solve.py` is the solver: every 30 minutes it reads the room, advances the floor by the draw it is told, and books the way back to the first plan. Solves land 0, 10 or 20 minutes into the half hour. It prices a start as two booked steps and books the step in hand from its start, as `plan_step_start` does.
- **`near`, read strictly, is not met in every run under re-solving.** Main is then often near its plan by itself. In the three priced 72-row lines 30, 14 and 61 of 252 runs are further from the booked than main's, by at most 0.17 kWh, less than the three minutes of the kWh rule. With one plan for the day every run is nearer. Whether that margin counts here too is for the reviewer.
- **Whole steps** is a solver that can only drop or add a step of 0.4 to 0.75 kWh. That is more than the three minutes allow, and it is where the `kwh` rows come from; in 3, 7 and 8 rows a run is also further from its booked than main's by more than the three minutes. The product's solver books any level in the band. The four `starts` rows are ones where main drew the next run's heat early and skipped that run: any rule that follows the plan starts once more. The same happens in 10 of 36 rows of 1-hour runs whose meter slows down for 40 minutes.
- **Told one reading, both rules leave the house short**: part 1b must merge first.

## Shape
Owner: `custom_components/heatpump_optimizer/pump_arbiter.py`; the records in `arbiter_record.py`. No setting, entity or stored key is added.
- **Book** (memory only, on `ArbiterState`): kWh drawn (readings at or over `ran_kw`) and kWh booked, since the run opened and since the last solve. A new plan object is a new solve. The rest of the run is the booked steps from now to the first without space power.
- **Done**: drawn since the solve >= booked since the solve plus the rest. Target: `_gate_c`. **Again**: booked >= drawn, both since the run opened.
- **Since a solve** counts from the start of the step in hand, because the solver books that step whole from the state it reads now. Counted from the solve itself, a solve 10 minutes into a step loses up to two thirds of a step each time: 0.96 to 0.99 of the plan and the house 0.10 K under. The solver then books the loss again as a short tail, which is the second start the verdict warned of: with starts not priced, 21 of 72 rows start too often at minute 10 and 11 at minute 20. Counted from the step's start, none.
- **When**: `_feedback_on`, a Return unit, `_gate_c` <= the room read, and neither source slow. An unread room or meter: main's rule. A restart forgets the book, so that run draws at most what main draws.
- **Slow meter** (ruled by tvofi): the power meter or the return temperature reporting slower than every 2 minutes keeps today's behaviour. State: a `MeterRate` for each on `ArbiterState`, from `arbiter_record.py` at `ecbe8108`, fed by `last_reported` on every pass. Two gaps in a row over 120 s suspend the rule; it returns after two hours of gaps all at most 108 s. After a restart it waits for two gaps of at most 120 s, not 108 as there, or a 2-minute meter would never get the rule. The answer stands while a run rests: a rest needs no meter, and ending it early is a second start. The Flow limit of 3 minutes is `METER_GAP_FLOW_S` there; it lands with Flow's own pull request, since here Flow keeps today's behaviour at any pace.
- **Invariants**: until done the write is today's open-loop one; option off, boost, experiment, defrost and Comfort as today; the gate is the only new value written.

```mermaid
sequenceDiagram
  Solver->>Arbiter: plan (a new object: book since the solve = 0)
  Meter->>Arbiter: kW, once a pass; pace checked
  Arbiter->>Pump: open-loop target, until drawn >= booked; then the gate
  Arbiter->>draw_range: rest of the cycle: none, part, whole
  Meter->>Solver: the cycle's mean draw (part 1b)
```

## `draw_range.py` learns every cycle
`coordinator.py` calls `draw_range.fold` each cycle with the write held as the cycle opened (`flow_command`) and one reading taken as it closed. A cycle can now hold both a rest and heating. `m4_fold.py`, a pump of 1.0 to 5.0 kW:

| cycle | today | with the rest named |
|---|---|---|
| opens at the gate, restarts before the reading, no long pauses | idle draw 5.0 kW; a run counts from 1.0 kW | no idle reading; from 0.5 kW, as before |
| opens heating, rests at the reading, standby 0.3 kW | a run's draw of 0.3 kW in the window | not a sample |
| the same, booked at the floor | the run's approach learns 0.3 kW | nothing learned |

So `Span` gains `rest`: none, part or whole. The arbiter sets it from its own passes and clears it where `flow_command` is captured. A part cycle moves the approach's run clock only, as `charged` does. A whole one does that and is an idle reading. Cycles without a rest fold as before (null control: first case of `m4_fold.py`).

## Sites a resting pass touches
| reader | what to do |
|---|---|
| floor estimate, `_interval_space_power`, cost and accuracy record | part 1b's mean |
| COP: `judge_floor`, `CopInterval` | compare one reading with the booked kW: read part 1b's mean where there is no heat counter |
| external heat, `_pump_idle` | one reading at rest says "compressor off" while a tank still warms from the run, which is evidence for another heat source: read part 1b's mean |
| capacity curve | one reading, from 95 % of the top on, and it keeps the highest: a rest cannot lower it, no change |
| `pass_origin` | say gate for a resting pass, not plan |
| `_observe_frequency` | its watchdog judges a frequency in the running range only: no change |
| `duty_ledger.py` | books `idle-instead`; add a verdict for a run done early, in the sensor's options and texts |
| `_cut_of`, `_arm_space` | clear `held.feedback` on the first resting pass, or the gate can be read as a controller cut |
| a step with a hot-water leg (#4654) | the book stays open through the leg and counts space only; **not in the prototype, not measured** |
| setups: no meter, indoor unit, option off, gate above the room, slow meter | exactly as before (null control) |

If part 1b does not give the COP and external-heat readers its mean, this part does; it adds no second mean.

## Limits, and what closes
- Flow is ruled out of this part; #4402, #4403 and #4747 stay open and the pull request's body says so. #4402's own property, each step within 0.25 kW, is not met: the kWh come early in the run.
- The rule needs no heat counter or floor-return sensor once part 1b is in, so it is not limited to them.
- The model's COP is constant. A real one is lower at full draw, so the same kWh give less heat, which the next solve corrects. A rest can last over 4 hours. No real pump and no real solver has been measured.

## Alternatives that lost
- **Counting from the run's opening** (`COUNT=open`): at minute 10, 31 of 72 rows start too often; at minute 0, 21 do and the house is up to 0.60 K under.
- **Keeping the book for 30 minutes over a step a solve emptied** (`KEEP=30`): 12 rows instead of 21 above, and nothing to gain once the whole step counts.
- **The rule over main's loop** (`ARM=guard`): 793 starts against 492. **Without the gate guard**: 33 of 72 rows start more often. **The loop on Return** (`ecbe8108`): three rows fail, and one constant is tied to the pump. All three measured in revision 1.
- **Zeroing the rest of the run in `_effective`**: the step becomes idle, so the power switch may go off and the leg lease moves.
- **No rest named to `draw_range`, only the closing command**: a cycle that opens heating and closes heating around a rest still teaches.

## Evidence for the fixer
1. After part 1 and part 1b. Failing test first, in `tests/features_actuation.py`: a run whose meter reaches the booked kWh writes the gate and holds it to the run's end. Then: the guard; a solve mid-step (the kWh of the whole step); a solve landing in a rest (one start); a hot-water leg before the kWh are in and one after; an unread meter.
2. Slow meter: two gaps of 180 s on the power meter, then the same on the return temperature, write main's targets pass for pass; one slow gap changes nothing; 1 h 59 min of fast gaps does not bring the rule back, 2 h does; a slow gap in a rest does not end it.
3. `draw_range`: the three cases above, and a whole rest, on the real cycle.
4. `m4_solve.py` with the table's settings, `m4_fold.py`, `m4_runs.py --off` as null control. Then the real solver over one day, a solve every 30 minutes, against the bar.
5. Mutants: the done and again comparisons, the guard, the reset at a new plan, the step's elapsed part, each pace limit, `rest` part and whole, the origin of a resting pass.
6. Hot files: `pump_arbiter.py` (after R12-MOVE-M2-SOLVE-PIPELINE part 4, which changes the step tail), `arbiter_record.py`, `draw_range.py`, `coordinator.py`, `external_heat.py`, `duty_ledger.py`, `strings.json` and its translations, `docs/configuration.md`. `tests/structure_budgets.json` is not measured: main's loop stays beside the rule, so measure before the handoff; a raise is stopped for, never pushed.
