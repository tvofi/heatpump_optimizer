A plan starts at the beginning of the running quarter and did not count how long its solve takes. Hot water booked in that first quarter was never run when the plan was published after the quarter had ended, and the next plan booked it there again. On a computer that solves in 14 minutes, a tank read cold at 17:00 spent 78 to 98 minutes of its evening window under 45 °C. With this change it is 20 to 33.

Closes #5065

**The repair.** In the quarters that will be over when the plan is published, each leg, hot water and heating, is held to what the plan in force runs there. What is booked there is then only what really happens, and the charge goes to the next quarter. The rule is one small module, `solve_lead.py`. The solve pipeline calls it once; the optimizer reads it through the two doors it already had, the ceiling on heating and the mask of steps hot water may not use.

- **How long the solve will take** is the median of the last three measured solve times (`solve_gate.expected_s`). A quarter with less than half of it left counts as over.
- **A solve expected to take under a minute holds nothing**, so the plan is the one main makes. All 57 golden scenarios are unchanged.
- **No estimate yet** (the first solve after a start): that one plan is made as on main and can still lose its first quarter. The next one knows the time.
- **Estimate too short**: the same, once. **Too long**: the charge waits one quarter more; the plan still starts at the running quarter, so there is no gap.
- **A solve that is shortened** counts with its own time. **One that fails** leaves the plan in force running; one that fails at once does not change the median.
- A step the user forces on is not held.

**Where the too-high temperature came from.** Only from the plan's first step. Every plan starts from the tank as measured; the next value in its curve already had the charge of the first quarter in it, which never ran.

**Alternatives.** Starting the plan at the expected publication leaves a gap when the solve is faster than expected, and needs a guessed start state for house and tank. A ban on hot water alone leaves the same fault in heating. Letting the pump control run what a late plan still owes moves a planning decision into the control, and the next plan would not know of it.

**What it does not change.** A solve under a minute that crosses a quarter's end can still lose one charge, as on main. With 21-minute solves one plan lost 0.29 kWh, because a charge in force at part power counts as running. At the window's end both trees read about the same temperature, since a later plan catches up; the gain is the hours before. In one of the fifteen main rows (4 minutes, second phase) the tank is under 45 °C for 14 minutes against 7 on main.

**Who it reaches.** The rule is checked through the coordinator in houses without hot water, with two zones, with a commanded and a hand-set valve on a store, with levels held to the pump's floor, and with a main fuse guard.

## Head

20957512e7bdebd43e19da6d48e842a208ad6b78

## Mutation proof

`tests/guard_pins.py` kills all 23 mutants the mutation table draws on the added lines; they are pinned here, 0 survive, and `--max 0` accepts.

The fix reverted by hand (the pipeline solves the record it built, not the held one) turns 6 of the 10 checks of the new section in `tests/features_plan.py` red, among them:

```
FAIL a solve of 8 minutes across a quarter's end: the cold tank is charged in the quarter the plan lands in or the next  [[0.0, 0.0] [3.7, 0.0, 0.0, 1.1, 0.0]]
FAIL the quarter that is over carries no charge, and no more heating than the plan then in force ran there  [3.739 1.261 4.4]
```

With only the ceiling on heating removed, the second of these and the check over the kinds of house are red.

## Null control

With solves of 20 seconds (0.3 min) the closed loop prints the same rows on main and here, and every limit the optimizer gets is the one it got before. On the unmodified tree the first two checks of the new section fail by name, with no hot water in the quarter of publication or the next; the check with a 20-second solve passes on both.

Closed loop, a 200 l tank cold at 44 °C at 17:00, window 17:00 to 21:00, 15-minute interval, real solves, the package's own thermal model as the house. Each cell is the three phases 0, 5 and 10 minutes past the quarter.

| Solve, min | 18:00 °C, main | 18:00 °C, here | 21:00 °C, main | 21:00 °C, here | Min under 45 °C, main | Min under 45 °C, here | Hot water lost, kWh, main | Hot water lost, kWh, here |
|---|---|---|---|---|---|---|---|---|
| 0.3 | 53.0 / 50.5 / 48.8 | 53.0 / 50.5 / 48.8 | 45.2 / 46.1 / 47.3 | 45.2 / 46.1 / 47.3 | 2 / 3 / 3 | 2 / 3 / 3 | 0.00 | 0.00 |
| 4 | 53.4 / 48.7 / 48.1 | 53.5 / 55.0 / 52.6 | 46.5 / 46.3 / 46.4 | 46.3 / 45.4 / 46.5 | 7 / 7 / 44 | 7 / 14 / 9 | 1.69 | 0.00 |
| 8 | 49.8 / 47.2 / 46.4 | 55.0 / 54.9 / 55.0 | 46.7 / 46.1 / 46.5 | 46.3 / 46.1 / 46.6 | 19 / 60 / 42 | 20 / 15 / 13 | 2.25 | 0.00 |
| 14 | 47.7 / 44.9 / 46.0 | 53.8 / 55.0 / 50.8 | 46.5 / 47.3 / 46.5 | 46.4 / 47.9 / 46.5 | 89 / 98 / 78 | 20 / 20 / 33 | 7.67 | 0.00 |
| 21 | 45.8 / 46.7 / 47.1 | 49.6 / 53.6 / 51.7 | 46.4 / 46.5 / 47.3 | 45.5 / 46.5 / 46.0 | 90 / 82 / 52 | 32 / 34 / 32 | 7.04 | 0.29 |
| 7, 21, 12, 4 in turn | 47.2 / 49.0 / 46.4 | 47.7 / 55.0 / 55.0 | 48.5 / 46.5 / 46.5 | 47.2 / 45.4 / 46.3 | 59 / 50 / 88 | 53 / 18 / 18 | 5.33 | 0.00 |
| 21, then 0.3 three times | 53.3 / 52.5 / 52.6 | 54.6 / 52.5 / 52.6 | 46.1 / 45.3 / 45.0 | 46.2 / 45.3 / 46.2 | 2 / 3 / 6 | 2 / 3 / 3 | 0.82 | 1.26 |
| 0.3 three times, then 14 | 53.3 / 48.1 / 50.9 | 53.3 / 48.1 / 50.9 | 46.7 / 46.2 / 46.5 | 46.7 / 46.2 / 46.5 | 2 / 3 / 23 | 2 / 3 / 23 | 0.18 | 0.18 |
| 14, every third fails | 46.0 / 42.4 / 41.0 | 46.2 / 46.4 / 43.8 | 36.7 / 46.2 / 40.6 | 46.2 / 46.8 / 46.3 | 190 / 116 / 167 | 57 / 62 / 53 | 10.21 | 0.00 |
| 8, first solve after a start | 52.5 / 47.3 / 43.3 | 51.4 / 51.1 / 47.3 | 46.4 / 46.1 / 46.3 | 46.5 / 46.1 / 46.5 | 19 / 59 / 121 | 16 / 35 / 62 | 3.96 | 1.00 |
| 14, first solve after a start | 47.1 / 42.2 / 46.9 | 47.7 / 46.9 / 47.3 | 40.9 / 47.1 / 45.6 | 46.5 / 47.7 / 46.2 | 202 / 96 / 60 | 79 / 49 / 43 | 9.72 | 2.00 |

## Figures

- closed loop, the table above, same production code as the head: `python3 dev/audit/harnesses/late_plan_closed_loop.py`, with `--mixed`, `--fail-every 3` and `--warm-cycles 0` for the last six rows; the same file run from a tree at the merge base for main
- heating booked in lost quarters, all 15 main rows: 6.74 kWh on main, 0.00 here, same command
- goldens, 57 scenarios, no unclaimed drift and no stale fixture: `python3 tests/env_drift.py <merge base> --all`
- mutants, 23 pinned, 0 left: `python3 tests/mutation_table.py --scope changed --base <merge base> --pin-killed --scripts tests/guard_pins.py`
- structure, no budget raised: `python3 tests/structure.py`

The scoped gate selects 41 scripts and all 41 pass here with this production code, `tests/entities.py` and `tests/stress.py` included. `tests/typing_ruler.py` passes without its type census, which needs pinned packages this box does not have: with the census it reads 29 errors in four files this change does not touch, and the same 29 on main. The red history of the commits between main and this head was not read here. No real heat pump or Home Assistant was used.

## Architecture score

dS +0.0000: no metric rises. `class_excess_loc` falls from 13989 to 13988.

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.

Third-party: `none`
