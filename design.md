# Architect note: R12-SEAM-actuation-feedback-P2, the power loop, a fresh design

Read at main `fa4cebecc866c65898c444af7b823637e8886d04` (the two files are the same at `5b44b10d95`); part 1 `d3cb080479f2160a16a0ce7a7cdfcaa0eff27a13` (the loop is the same code in both); verdict `85c562af6ccbfe9d013ed061958b72485a67ab1e`. Beside this note: `results.txt` (every row), `spike.patch` (a proof, never merged), the harnesses. No figure is from a real pump.

**Outcome.** With the product's own solver and house, 19 rows of 9 setups: 9 better, 7 even, **3 worse by the letter of the rule**: +0.072 +- 0.049 of 22 (hot water, twelve minutes), +0.020 +- 0.010 of 43 (hot water), +0.001 of 24 (buffer). Together 7.9 cheaper, starts 766 to 473, no hour under the minimum, hot water never under its own. So "no row worse" is not met to the letter; see Decisions.

## The cause
The pump's own loop speeds up while the target is over the temperature it controls. Three parts of today's rule keep it there:
1. A start is asked for the open-loop target, 15 to 20 K over the water: full power within a minute, then the pump's own stop.
2. The target then moves 0.2 K a minute from up there, while the pump speeds up by the minute.
3. After one stop the memory (`_note_stop`) puts the lowest target over the water for good, so every later run goes to full power. This is #4403, and it is why radiators and buffers looked unfit for a loop.

The four notes kept the open-loop target and stopped the pump when the kWh were in. This one takes the target away.

## The rule, one for every house
`target = T + offset + 1 K per kW * (level - draw)`, rounded up on the entity's step.
- **T** is the temperature the pump controls: the return on a Return unit, the supply on a Flow unit. Not read: no loop (tvofi, 25 December).
- **level** is the plan's, at least 10 % over the pump's floor. At its floor a pump stops as soon as the target is under its water. Where that level is the band's top or more (on/off), there is nothing to hold: today's target.
- **Never** more than 0.3 K under T, past a controller cut or limit, at the gate, or over the open-loop target: today's bounds.
- **A start** asks for the water plus the lift that starts the pump (the map's own floor), and for the open-loop target after today's 5 minutes.
- **offset** is what Home Assistant's reading and the pump's own differ by. It moves only when the pump did not go the way the last target asked, or stopped: by what was asked, at most 0.3 K in 5 minutes, within 1.5 K. In memory only.

Gone: `_sampled`, `_kept`, `_nudged`, `_note_stop`, the nudge rate, the stop margin, the 3-minute average, the two part-2 ideas "done" and "book". The spike is +60 / -114 lines; architecture score dS 0.0000, no metric rises.

| constant | reason | without it |
|---|---|---|
| 1 K per kW (new) | 1, 2 and 4 give the same cost | no rule; at 4 more starts |
| 1.5 K offset (new) | the largest sensor error taken as one | a broken sensor could move the target without end |
| 10 % over the floor (`FEEDBACK_DEADBAND_SHARE`, new use) | the pump's own stop | radiators 617 starts, not 505 (gain 2) |
| 0.3 K, 5 minutes (as today) | see their comments in `pump_arbiter.py` | - |
| the offset | sensors differ | Flow at +1 K: up to 50 dearer in one row |

## The verdict's five points
1. **Worse rows.** Paired, six minutes. The harness planner's 126 rows on six modulating setups: at one price **none worse, 126 better**. On 48 rows drawn after the law was frozen: none worse, 48 better, starts 1579 to 1728. With a price that moves inside a run, which that planner never sees, 28 of the 126 are worse, at most 1.37; the real solver, which does see it, is the judge of those (Outcome).
2. **Rule (3), starts.** Down in five of six setups, buffer up (612 to 736). Rows that start more: a cold return under the gate, where no heating value can be written, and pumps booked at their floor.
3. **Buffer.** No guard: with and without a valve it takes the rule.
4. **Emitter.** No guard and no reader: radiators take the rule and gain most.
5. **Matrix**, below. `D12` layouts differ to this rule only in the water loop.

| setup | behaviour | measured by |
|---|---|---|
| floor, radiators, light, heavy; buffer without valve | the rule | both harnesses |
| buffer with a throttling valve; two zones; hot-water tank | the rule | real solver |
| zones or valve shut | the rule | harness planner |
| on/off compressor | today's, to the bit | 37 rows and 2 real-solver rows, all 0 |
| Flow, supply read | the rule | 11 rows: one worse by 0.01, starts 1469 to 437 |
| sensor +1 K, -1 K, late, noisy meter | the rule | 77 rows: 5 worse, at most 0.02 |
| start programme over the booked level (3 kW, 3 min) | the rule | Return: none worse, but starts 246 to 583; Flow: 4 of 11 worse, at most 0.66 |
| entity minimum 25 C, over the room | the rule | 11 rows, none worse |
| Flow with supply not read, Return with return not read | no loop | Decisions, 1 |
| Indoor unit, no meter, option off; Observe, Off, comfort, cooling, defrost, boost, experiment, frost hold | today's | **null control**: `desired` and `_feedback_on` return first; a test each |
| `two_tank_4way`, `slab_shunt`, `valve_upper_direct_slab`, combi stores, wood, solar, second source | the rule; it reads none of them | **not measured**: the fixer's first run, before any other work |

## Decisions
1. **decision: owner.** Flow with the supply not read runs today's loop on the return. "No loop" there makes 6 of 11 rows dearer (at most 1.66 of 34) and halves the starts (2927 to 1505). That decision and "no setup worse" cannot both hold. Default: the decision as given.
2. **decision: orchestrator.** Do hot-water rows of 0.3 % and less stop the part? Recommended: no. A mean over its own error also marks about one in six rows that are truly equal. Switching the loop off in houses with hot water would be a branch made for one row.

## Shape
Owner: `pump_arbiter.py`; the record in `arbiter_record.py` (`FeedbackRun` gains `draw_kw`, `ask_k`, loses `samples`, `stopped`; `ArbiterState.offset_k` replaces `stop_gap_k`). No setting, entity or stored key. `_note_sent`, `_cut_of`, `_clamp_cut`, `pass_origin` and `duty_switch.py`'s `feedback_loop` stay.

```mermaid
sequenceDiagram
  Pump->>Arbiter: draw, T
  Arbiter->>Arbiter: did it follow the last target? if not, move offset
  Arbiter->>Pump: T + offset + 1 K/kW * (level - draw), in bounds
  Note over Solver,Arbiter: the plan and what the solver is told do not change
```

## Alternatives that lost
- "Done when the kWh are in": the four notes.
- The stop memory, capped at the water: one long radiator row 456 dearer, since a 0.5 K step rounds it over the water.
- No offset: the +1 K row. An offset from every error: it winds up while the pump slows as told, 995 starts against 515. Judged over 5 minutes: no cure. From the rounded target: a buffer row 2.8 dearer.

## Evidence for the fixer
1. After R12-SIMPLIFY-P04. Failing test first, `tests/features_actuation.py`: the finder's 12 cells on `m4_arms.py --arm ret_min15`, 2.5 kW booked, hold it within 0.25 with one start (spike 2.32 to 2.70, today 3.31 to 3.87 and 4 cells with 2 starts). The finder's cell as filed is a known limit, below. Then: a run after a stop holds its level; a start writes the lift; a level at the floor does not stop; each matrix row; the null controls.
2. `m5_level.py --arm final` in every setup and `m6_solver.py`; the reviewer's rows are seeds 5 and 6, which nobody has run.
3. Mutants: the sign and size of the gain, each bound, the rounding, the 10 %, the top, when the offset moves, its limit, the start's 5 minutes.
4. Pins that change: `tests/features.py` (`stop_gap_k`, `_feedback_bounds`, `FeedbackRun`), and the killers under `tests/mutation_ledger/killed_by`.
5. Text in the same pull request: `docs/configuration.md` (Pump duty control and the option's row), `strings.json` and its translations. All describe the nudge, the average and the 5-minute hold.

## Carries
`_note_stop`'s gap: gone with it. A closed run before a boost: `_effective` in part 1 calls `forget_closed` first; a test closes it. `drop_run` outside Control, and the extra hot-water start: not touched here, stay with part 1's owner. #4403 closes: 1 start in its cell as filed (today 5), and with the supply read all 12 cells hold the level with 1 start. **#4402 closes in part**: with a return over the set-point's minimum the level is held; its cell as filed starts with the return under that minimum (25 C) and still draws 3.56 kW of 2.5 (today 3.81), because no lower target can be written. Filed on a Flow unit with only the return read it is "no loop": 4.0. The closing text says both. #4747 closes with tvofi's sentence for installs whose controlled temperature is not read.

## Limits
A return under the set-point's minimum or the gate: the pump speeds up until its water is over it (6 of 12 cold cells off the level, 6 with a second start). Constant COP in the harness planner. The real-solver rows are 24 hours on Return, set-point minimum 15 C, two price profiles, one low-load row. The feature suites were not run on the spike.
