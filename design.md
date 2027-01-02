# R13-WHAT-IF-PAGE: six sliders, today's plan answered as if the setting were saved

Measured on `handoff-wip/r13-solve-inputs-wip` at 019d5f8fe5 with the quick-solve group's prototype on top; nine kinds of house, built by the integration's own coordinator. Owner-reported, no findings. Decision ADR-R13-012.
Beside this note: `quick-solve.patch`, `prototype.patch` (no card, no service), the scripts named below, `results/`. "Pi s" is processor time scaled to a Pi 4.

**Owner of each fact.** `_solve_hubs(tried=...)`: what a house with other settings plans. `whatif.Moment`: what all answers of one sitting are compared with. `optimizer.settled_apart`: what one plan costs more than another. `solve_gate`: whose solve runs. `option_range` and `comfort_band`: what may be chosen. The card draws; it holds no limit, no rule and does no money.

```
page opens -> ask for nothing -> Moment (plan in hand, prices, readings; `now` = present settings, solved quick)
slider let go -> quick solve, as if saved -> figures beside `now` -> sliders rest 2 s -> the same ask solved whole, and its second day
new plan, new step or restart -> Moment gone -> figures pale, the page asks again
```

## Shape

**1. As if saved.** `scratch_copies` puts a tried setting into the stored settings first; away, economy, the open window and the learned weight go on top, as they do on a saved one. Both routes use it (the page, and the Plan tab's ask). The patch of a finished plan goes: `SolveReadings.widen_by`, the `widen_by` branch of `scratch_copies`. This settles the away case carried here from R13-SOLVE-INPUTS.
**2. One moment.** Every quick solve starts from the plan in hand, moved on to the page's step (`whatif.cut`); the answer is the difference to `now`, solved the same way. A setting restated is 0 by construction.
**3. One money.** What the setting costs a day once the house has got used to it, if the days stay like today: the same day is solved once more from where the first plan ends, for `now` (once per moment) and for the tried setting, and the second days' spend is compared. No heat has to be priced. It comes with the whole answer. Until then the "first estimate": the first day's spend plus the heat its end holds less than `now`'s end, by the existing `_deferred_energy_cost` (`more`). Under 3 % reads "about the same". Coldest room always beside it. No month, no year.
**4. Turn.** `user_slot` ends the older page ask and any pump's background what-if: they share one worker. A scheduled solve ends a page ask (`begin_solve`), since its plan ends the moment anyway. A page ask never ends a scheduled solve; the page says it waits. What a person cuts is not booked as "too slow".
**5. Waiting.** Asked when the slider is let go, not while it moves. From 0.1 s the old figures are pale and the page says "calculating, about N s": N is this house's last quick answer (`seconds`), the first time "at most" its last plan. Sliders stay live. The answer carries `tried`; the card draws it only if the sliders still stand there. The quick figure is marked "first estimate" until the whole one is in.
**6. Service.** `simulate_plan` gains `entry_id`, `compressor_cycling_cost` and `preview: quick | whole`; without `preview` it answers as before. With it, per pump: `tried`, `whole`, `seconds`, `more`, `now` and `then` (cost, coldest room, lowest hot water, pump hours, two curves), `settings` (per slider: key, value, min, max, step) and the three positions' values. `apply_schedule` gains `min_temperature`, `comfort_temp_night`, `comfort_weight`, `compressor_cycling_cost`. Its checks move to one function that a preview passes too, so the page never shows what cannot be saved. The card sends `entry_id` (`configEntryId`): today an ask solves every pump and the card takes the first.
**7. Card.** A third choice, "Try settings", beside Setup and Process, also where no plant is published. Groups: warmth or money (coldest allowed, night, strictness, cost of a start), hot water (need, highest charge; absent without hot water). Four tiles with "now", chart with today dashed. "Use these settings" (administrators; the two-press save of `WhatIfPanel`), "Back to mine". Said when true: away or a boost is on, the settings count from its end; some prices are estimated; the first day includes warming the house up; a new strictness starts its learning over.
**8. Ready positions.** They set two sliders, counted from the home's own day temperature, which the page does not touch: coldest allowed 1, 2 or 3 degrees below it, night half a degree above that. The middle one is the shipped setting. Counted from the present settings they would wander each time one is saved. One the rules refuse is not offered. Solved one at a time when nobody asks anything else: coldest room from the quick solve, money when the second day is in. Nothing is changed until "Use these settings".

**Deleted:** the hot-water slider on the Plan tab with its cap texts in six languages; `widen_by`. The day slider stays there until R13-WHAT-IF-DAY-WARMTH (question 1).

## What it rests on, measured

| | today | this design |
|---|---|---|
| nothing asked, page opened 0 to 45 min after the plan (`page.py null`) | up to 13 % of the day off (-0.42 of 3.21; -3.58 of 65.49) | 0.00 in all; a restated setting 0.00 |
| while away, own lowest temperature restated, houses A, G, D | +14.57, +1.13, +53.53 | 0.00 |
| ask against the house set up with it stored (`page.py saved`): A, G, D at home, in economy and away, H away | wrong in away | equal to the cent and 0.01 K; the Plan tab's ask too, in A, G, H |
| against whole solves, 30 min later, % of the day: median, 9 of 10, worst (`seed.py`; today `asks.py`) | 4.6, 22.5, 64 | 0.3, 1.2, 6.3; coldest room worst 0.33 K |
| of asks that move the day 3 % or more, read under 1 % or the wrong way | 15 of 70 | 2 of 72 quick; 0 of 70 whole (against the quick `now`, at most 1.3 % off) |
| ten moves 50 ms apart (`page.py turn`, A, D, E) | the 3 s limit can drop the last | only the last is answered; no slow mark, no worker fault |

Which money (50 asks, six houses, `money.py`; truth is the same day lived five times over, mean of the last two). Of 34 asks that move the cost 3 % or more:

| | error, % of the day: median, 9 of 10, worst | sign wrong |
|---|---|---|
| spend alone | 6.0, 29.4, 52.3 | 10 by 3 % or more |
| each plan's own `deferred_energy_cost`, as `monthly_settled_cost_delta` | 3.1, 18.2, 41.4 | not counted the same way |
| `more`, the first estimate | 2.7, 15.9, 22.7 | 6, all shown as under 2 %; 1 more shows 5 % dearer where the truth is 2 % cheaper |
| second day (`second.py`) | 2.1, 8.3, 13.2 | none; 2 show about 5 and 7 % where the truth is under 2 % |

Time per quick ask, Pi s, median and worst: no buffer tank 0.6 to 1.8, worst 5; with one 3 to 7, worst 9 (whole: 2 to 9; 26 to 75). The quick-solve group, on its later form: 0.3 to 5; small tanks 6 to 33; the heaviest 76. **So under 10 s holds in every kind but small and heavy tanks; there the page lives on point 5.** This group's own part (`way.py`): 0.02 s, and 0.7 s for a new worker when an ask overtakes another.
Ready positions (`positions.py`), `more` in SEK a day, whole solve, quick within 1.7; coldest room at warmest, own, cheapest:

| house (day) | A 22 | B 94 | C 53 | D 112 | E 123 | F 62 | G 3 | H 73 | I 65 |
|---|---|---|---|---|---|---|---|---|---|
| warmest | +3.5 | +17.1 | +2.8 | +19.1 | +32.8 | +18.8 | +1.4 | +6.4 | +6.1 |
| cheapest | -3.4 | -20.8 | -3.9 | -17.0 | -10.8 | -5.2 | +1.4 | -4.5 | -5.3 |
| coldest room | 20.0 19.0 18.1 | 19.3 18.9 17.8 | 20.0 19.0 18.0 | 19.5 18.5 17.5 | 19.9 18.9 17.6 | 20.0 18.8 17.9 | 19.7 19.1 18.4 | 20.0 19.0 18.0 | 19.5 18.5 17.5 |

That table is the first estimate, and it is too big where the floor is heavy. Lived (`poslived.py`, nine days, mean of the last four) beside both figures, warmest and cheapest:

| | A | B | C | D | G | H |
|---|---|---|---|---|---|---|
| first estimate | +3.5 -3.4 | +17.1 -20.8 | +2.8 -3.9 | +19.1 -17.0 | +1.4 +1.4 | +6.4 -4.5 |
| second day | +3.5 -3.7 | +3.5 -8.6 | +3.5 -1.3 | +8.3 -11.1 | +1.5 -1.4 | +4.6 -3.6 |
| lived | +3.1 -3.5 | +2.4 -6.1 | -0.3 -4.3 | +7.3 -9.7 | +1.5 -1.1 | +4.0 -3.4 |

**The saving of R13-HONEST-SAVING is not shown at the positions**, against the architect's note: its thermostat follows the tried night and lowest. In A the cheapest would read "saves 13.89 more than now" where it lastingly costs 3.5 less; in B 41.53 against 6.1. The month's saving keeps its page.

## Weakest points
- The second day was found last: it is measured with whole solves in the scripts, and is not in `prototype.patch`. It doubles the whole solve (Pi 4: E about 100 s, I about 150 s, in the background, and any ask ends it). Whether a quick second day is good enough is not run; the fixer measures that first. E, F and I are not lived.
- Ready positions therefore wait for their second day before they show money; until then only the coldest room. Otherwise B says 17 a day where the truth is 2.
- Why the first estimate is too big there is not found. It is not the settlement's caps (`caps.py`: the same without) and only partly the price (`price.py`: 14.9 instead of 17.1). `reference_day` cannot replace it: it misses the lowest temperature (`lasting.py`, B +1.0 and -0.6).
- The second day repeats today's prices and weather; the page says "if the days stay like today".
- A quick answer can stand still where the whole one moves (A "night warmer", D "strictness x3"): hence "first estimate" and the whole solve. Carry: R13-QUICK-SOLVE.
- In the scripts and results "night +1" is +1.5 K and "night -1" is -0.5 K: the shipped night is 19.5, not 20.
- Not run: the card's drawing (limit 250 ms, processor slowed six times), a real Pi 4, zone groups with own temperatures, cooling.

## Alternatives refused
- **Compare with the plan in hand**, as today: the table's first and fourth row. **Start an ask from `now`'s solve**: a restated setting read -0.72 of 93.55 in B.
- **Solve while the slider moves**: each overtaken ask costs a new worker, 0.7 s. **A second worker**: the memory of a second solver on a small computer.
- **A new action** beside `simulate_plan`: the same question with two owners. **Limits in sensor attributes**: recorded all day for a page opened once a week.

## Houses (D12)
The nine: one and two zones, slab and light house, water, buffer and valve, wood, flat price, dear winter, spring. No hot water: two sliders and a tile absent, by `settings`. Several pumps: `entry_id`. Price steps of 15, 30, 60 min: `cut` counts timestamps. Any currency: `option_range` scales the start cost, 3 % has no unit. No plan or no prices: the page says which, sliders off. Slow computer: point 5.

## Evidence plan, by file
Failing first. `tests/features_cycle.py`: away and economy, ask equals stored, both routes; nothing and restated 0 at 0 to 45 min; one pump of two asked. `tests/features_plan.py`: `settled_apart` against a hand-made pair, the second day starting where the first ends and 0 for a restated setting, `cut` at each step length. `tests/features.py`: ten asks, only the last; a scheduled solve ends the ask; a background what-if gives way and is not marked. `tests/entities.py`: preview and save refuse the same; old answers keep their keys. `tests/card.mjs`: pale at once, a late answer not drawn, limits from the answer, no plant, no hot water, six languages.
On the prototype: `features_cycle.py` 112 of 114. The two are expectations to change: a background ask with a minimum temperature (no caller makes one), and a memo table in a comparison of parameters. Not run to the end: `features_model.py`, `features_plan.py` (the quick-solve prototype breaks a stand-in there), `features_surface.py`, `features.py`, `entities.py`.
Null control: the nine houses, no ask: no plan changes, `tests/golden.py` shows no drift, no claim. `card_drift.mjs`: claim the Setup and Plan tabs. Mutants: `tried` after instead of before `solve_bands`; the sign and the store term of `more`; `< start` in `cut`; each `reschedule`; `not gate.user_running`.
**Structure.** +66 lines over what its predecessors leave, and `max_class_loc` has no room: commit 1 moves the body of `_price_ask` and the page's ask to `whatif.py`, which get the solve as a function. Not measured; `tools/audit/archscore` before and after is the fixer's.
**Commits.** (1) that move, no change in answers; (2) failing tests; (3) as if saved; (4) moment, money with the second day, turn; (5) services with `services.yaml`; (6) card, six languages; (7) `docs/dashboard-card.md`, `docs/configuration.md`, README, release note.
**Hot files.** The roster names card, `whatif.py`, `services.py`. Also needed: `coordinator.py`, `solve_gate.py`, `optimizer.py` (one method), `solve_record.py`, `tests/seam_map.json`.
**Read again.** R13-SOLVE-INPUTS at 390f304b2c: `_capture_whatif` takes `start`, `lasting()` has moved; the patch conflicts there only. R13-QUICK-SOLVE: its final entry point (here `SolveInputs.from_plan`). R13-CARD-HOUSE: chart and fields. R13-CAPS-AND-FLOORS: `scratch_copies`.
**On updating.** Nothing is stored; no setting changes by itself. After a restart the page asks again. Automations get the same answers, except while away, where they were wrong.
**Carries.** `price_tiles.monthly_deltas` settles against two thermostats (sibling of point 3, `grep -n deferred_energy_cost custom_components/heatpump_optimizer/*.py`): R13-WHAT-IF-DAY-WARMTH, which needs that figure.

## For the owner
1. **Day slider.** Both sliders were to leave the Plan tab; the day one comes to the page a later release. Recommended: leave it on the Plan tab until then. Otherwise nobody can try a day temperature in between, and "Try in what-if" on the Advisor tab leads nowhere.
2. **Ready positions.** Recommended: 1, 2 and 3 degrees below your day temperature as coldest allowed. At 21 by day, "cheapest" lets the coldest room go to about 18.
3. **No saving on them, only cost and coldest room against now.** Recommended, for the contradiction above. The saving stays on its own page.
