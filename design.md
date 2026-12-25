# Architect note: R12-SEAM-actuation-feedback, part 2, the power loop (the re-cut)

Read at: base `ae0c5f19093cd65c19e4887262a3099140c87f99`; part 1 `d3cb080479f2160a16a0ce7a7cdfcaa0eff27a13`; revision 3 `66e84f3bb30f73ce7573d682b9195807e8358c7e`; its verdict `7c7c5a3382cd6a9e7acc4642157015663c51d444`. "Main" is the base's rule. **Assumed: part 1b**, one owner of the cycle's mean draw. All numbers are the synthetic pump's (`rows.txt`).

**Not met: "no row worse by the one number".** By the verdict's point 3 rule 30 to 44 of the 248 seen rows are worse, one by 16. No switch of this design cures it (below). The other rules hold on the runs the design acts on, but for (1a) by at most 0.08 kWh of meter standby and the one row carried to the fixer. **So the seen set does not hold and the unseen set was not opened**: `--rows unseen`, 248 rows, is drawn and unread. The reviewer's own script and rows are on no ref; `m4_bar.py` rebuilds them from the verdict's words.

**Proposal.** On a Return set-point, in a run booked at most 8 hours as it opens, write today's open-loop target until the meter has counted the run's booked kWh, then the gate.

## The three points
1. **Struck:** "a pump that stopped with less than half a shortest stretch to go is done". A run ends on its kWh only.
2. **Runs booked over 8 hours keep today's rule entirely**: no count, no closed tail, no hand-over, nothing told to the solver. The length is read once, as the run opens, and stands until it has stopped and its booked end has passed. The note claims nothing for them. The 29 such runs that open their row are main's to the digit. The 30 after a shorter run are not: the same rule starts from a house and water the shorter run left otherwise, so (1a) is passed in 3 to 9 and (2) in 3 to 9, by at most 4.11 kWh with one plan and 1.22 re-solved. The judge leaves these runs out of the rules and prints them on a line of their own.
3. **The one number** takes the verdict's rule, the largest move beside it.

Kept: at rest means at rest (the solve gets `compressor_running` False, so the start is priced again, where the gate rests the pump in a booked run); no tail under `runs.MIN_RUN` (10 min) at the run's mean draw until its booked end as it opened, also after the solver has emptied the plan; the hand-over to today's loop where the return, rising as in the last 5 minutes, would pass the target's ceiling by 8 K before the kWh are in (looked for within 8 K of the ceiling, and always once the pump has stopped itself).

## The rules on the seen set, 248 rows
Cells: how many break it (the most, past the margin). Controls red in every line: 1 of 1, 1 of 1, 20 of 20. (4) for a run over 8 hours: 0.5 K, or main's in that row past the null spread.

| setting | (1a) kWh | (1b), sum of main's | (2) | (3) starts | (4) | rows worse, price moving / one price (most) | main's moves, p95 (largest) |
|---|---|---|---|---|---|---|---|
| one plan | 0 | holds, 0.01 | 0 | 1 (1) | 0 | 0 / 0 | 861 (15591) |
| minutes mixed | 3 (0.04) | holds, 0.14 | 0 | 1 (1) | 0 | **41 / 30** (16.5) | 0.13 / 0.07 (7.1) |
| minute 10 | 3 (0.08) | holds, 0.14 | 0 | 1 (1) | 0 | **44 / 39** (16.5) | 0.13 / 0.10 (2.8) |

- (1a) is the meter's standby: with 0 kW of it in both arms (83 rows) (1a) holds; (1b) then fails in 1 row by 0.02 mixed. Carry to part 1b: its mean leaves out what the meter reads at rest.
- (3) is row 3-25 in every setting, the carry. Starts: 1102, 1038, 1035 against main's 2009, 1561, 1555.
- The 124 `check` rows, which revision 3 had read: (1b), (2), (4) hold; (1a) 3 and 4 (0.33) re-solved; **(3) 5, 3 and 4 rows, one start each**; rows worse 17 / 6 and 22 / 17 (15.8). By "a second such row fails" (3) does not hold there.

**Why rows are worse.** The open-loop target puts the kWh in early, the room runs up to 1 K warmer than the plan for some hours, and the product's comfort pull prices that. Most such rows lose 0.1 to 0.5 on a bill of 17 to 42; 142 to 163 rows are better by the same rule and the middle row by 0.18 to 0.24. Row 3-38 (+16.5) passes 23 °C by 0.15 K more than main in its long run.
**What the rule can tell.** It counts main as worse than itself: solved at mixed minutes instead of minute 10, 174 of main's rows move and 82 (85 at one price) are worse. Where a row must also pass main's own move between those two, 3-38 stays in every setting, and one more row by 1.43 with minutes mixed.

**decision: coordinator.** One of: (a) the rule stands, and part 2 stops here, since the kept open-loop target is what breaks it; (b) main's move at another solve minute counts as its noise, and `EARLY=60` is added: today's loop also takes over once the kWh are in by more than an hour of the booked draw ahead of the plan. Then one row is over, by 0.01 past that noise, 3-38 is cured, and (1a) 4 (0.11), (3) and (4) stay as above, at 57 to 140 more starts. (b) is recommended; it is not built into the proposal, because it changes a kept part.

## Combination matrix
From `enumerate.py d12-cells` and the forms. The rule needs all of: Control, Auto or Economy, unit Return, the feedback option, a power meter, a read return temperature, the gate at or under the room, both sources reporting within 2 minutes. 42 rows each, minutes mixed and 10; runs over 8 hours left out as above. "Worse": rows by the one number, price moving / one price. Each figure is the higher of the two settings, on its own. Radiators and buffer: rows at revision 3's commit.

| setup | behaviour | evidence |
|---|---|---|
| floor heating | the rule | table above |
| radiators | **today's** | measured with revision 3's rule: (2) 5 (0.78), (4) 1 (0.11), one row worse than the noise |
| buffer on the heating water | **today's** | with revision 3's rule (2) 7 (2.64): the return is under the gate while the store is cold, so the gate cannot stop the pump |
| on/off compressor | today's | 0 of 158 runs moved at minute 10, 4 mixed, none worse |
| a run booked over 8 hours, in any setup | today's | point 2 |
| zones or mixing valve shut down | the rule | (1b), (2), (4) hold; (1a) 2 (0.27), (3) 2 (1); worse 16 / 12, at most 1.34 |
| light house | the rule | (4) holds; (1a) 1 (0.45), (1b) 1 (0.11), (2) 3 (0.23), (3) 2 (1); worse 12 / 11, at most 38, main's largest move 784 |
| heavy house | the rule | (1b) to (4) hold; (1a) 2 (0.06); worse 13 / 14, at most 1.08 |
| unit Flow or Indoor, option off, no meter, return not read, slow source, gate over the room | today's | **null control**: meter or return every 3 min 0 of 119 runs moved, entity minimum 25 °C 0 of 119 |
| Observe, Off, cooling, defrost, boost, experiment, frost hold, other modes | today's | returns before the rule (`desired`, `_feedback_on`); a test each |
| hot water: tank, combi, none; a leg inside a run | the book stays open and counts space only | **not measured**: the fixer measures it before the handoff, else the rule stays off in a run with a leg |
| solar, wood, second heat source; heat meter, floor return, outdoor and other optional sensors | the rule reads none of them | a test with each absent |

**decision: owner.** Read strictly the rule stays off where a row is worse. No setting tells the product a house is heavy or light, so it cannot stay off for those alone; choice (b) is not measured on these setups.

## Shape
Owner: `pump_arbiter.py`; records in `arbiter_record.py`. No setting, entity or stored key. As in revision 2: the **book** (kWh drawn and booked, since the opening and since the last solve, the step in hand counted whole), **done**, **since a solve**, the 2-minute **slow meter** rule with its two hours, a restart forgets the book. Added on `ArbiterState`: the run's booked end, its mean draw, whether it is left to main's rule, whether the pump has stopped itself. **When** gains: floor heating in every zone (`upper_floor_emitter`, `lower_floor_emitter`, read as the model reads them), and no `buffer_is_store`.
**Invariants**: until done the write is today's open-loop target or today's loop's; a run over 8 hours takes no path of this part; the gate is the only other value; every "today's" row is byte-identical.

```mermaid
sequenceDiagram
  Solver->>Arbiter: plan (book since the solve = 0)
  Meter->>Arbiter: kW, once a pass
  Arbiter->>Pump: open-loop target, or today's loop near the ceiling, until drawn >= booked; then the gate
  Arbiter->>Arbiter: until the booked end: a tail under 10 min of draw stays shut
  Arbiter->>Solver: at rest (cure 1)
  Arbiter->>draw_range: rest of the cycle: none, part, whole
```

**`draw_range.py`**, unchanged from revision 2 (`m4_fold.py`): `Span` gains `rest`. A part cycle moves the approach's run clock only, a whole one is an idle reading too.

**Sites a resting pass touches**, unchanged: `_interval_space_power`, `judge_floor`, `CopInterval` and `_pump_idle` read part 1b's mean; `pass_origin` says gate; `duty_ledger.py` gains a verdict for a run done early; `_cut_of` and `_arm_space` need `held.feedback` cleared on the first resting pass; the capacity curve and `_observe_frequency` need nothing.

## Carries received (orchestrator, 25 December)
- **`_note_stop`** compares the target sent with the open-loop one, so a stop under a target at or above the water teaches a gap of zero or less, which holds the target over the water until a restart. In this part, since the hand-over leans on that loop: learn only from a target below the inlet. Test: a stop at inlet 40, sent 41, base 45 leaves `stop_gap_k` None.
- **A run latched closed before a boost or a disinfection**: at `d3cb0804` `_effective` calls `forget_closed` before its early return. Test first: closed run, then the boost step, then `solve_fields`; if green, that closes the carry.
- **One more hot-water start** (no mode select, 4 kW, tank from 44: 3 against 2, 42.0 against 43.2 °C): cause not traced. The fixer traces it on part 1 before touching hot water. If this part does not move it, it goes back to part 1's owner.
- **`drop_run` clears only outside Control**: a run judged open and then not judged for hours still reads open. `run_open` already drops one older than a step; the readers of the record must use the same age. Test: open, 3 h without a pass, read closed.
- **Row 3-25 starts once more than main** (2 against 1 in its first run, all settings; 5 rows of the check set do the same with one plan). The fixer looks for the cause before the first test: a slow, strong pump that stops itself before the hand-over has learnt it is the lead, not measured.

## Limits, and what closes
- Decided by the owner: no loop where the controlled temperature is not read, and the warm Return arm's one repeated extra start is accepted. #4402, #4403 and #4747 stay open and the pull request says so.
- The model's COP is constant and its house has no weather. No real pump or solver has been measured.

## Alternatives that lost
- **The tail rule on the running plan only**: no row changes, since the solver empties the plan first. **7 minutes** instead of 10: (2) fails again, by 0.14.
- **Raising the target to 0.3 K under the water**: held by the same ceiling, 88 starts to 87 on 16 hard rows. **Handing over on the 5-minute rise alone**: starts 1043 to 1303 on an earlier draw of rows.
- **For the one number**, on 83 rows re-solved, where the proposal has 16 to 20 worse: `EARLY=20`, 9 to 13, but (3) fails in 2 rows and (1a) in 8; `LONG=16`, runs over 4 h left to main, 9 to 13 and 3-38 stays. **Pacing long runs** (revision 3): (4) fails.
- Revision 1's and 2's stand: counting from the opening, the rule over main's loop, zeroing the run in `_effective`.

## Evidence for the fixer
1. After part 1 and part 1b. Failing test first, in `tests/features_actuation.py`: a run whose meter reaches the booked kWh writes the gate and holds it to the run's end. Then: a tail of 5 minutes' draw booked after an emptied plan stays shut and one of 15 opens; the same after the booked end opens; a solve in a rest gets `compressor_running` False; the hand-over; a run of 33 steps writes what main writes, pass by pass, and one of 32 does not, also where a solve shortens or empties it; **a run of one step is opened, not read as the tail of the run before** (a slip of the prototype on on/off pumps, now fixed); the matrix rows; revision 2's slow-meter and `draw_range` cases; the carries.
2. `m4_bar.py` in all settings and plants, `m4_fold.py`; then the real solver over a day, a solve every 30 minutes, with hot water.
3. Mutants: done, again, the tail's length and its end, the hand-over's three limits, the 8 hours and when they are read, both setup guards, `rest`.
4. Hot files: `pump_arbiter.py` (after R12-MOVE-M2-SOLVE-PIPELINE part 4), `arbiter_record.py`, `duty_switch.py`, `draw_range.py`, `coordinator.py`, `external_heat.py`, `duty_ledger.py`, `strings.json` and its translations, `docs/configuration.md`. `tests/structure_budgets.json` is not measured; a raise is stopped for, never pushed.
