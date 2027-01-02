Design review: revise 7c68308c94fbcae24a0b2bfeafd639c3f839a071 architecture-unsound

Group R13-WHAT-IF-PAGE, `design/r13-what-if-page`, first review. The ground holds: a setting that is only restated answers 0.00, and a home that never opens the page is untouched. Three things must change before anyone builds: the page cannot say "not sure yet", it shows more than one kind of money and the first one it shows is wrong, and the houses and the looks of the page are not written down.

Houses A to I are the note's own. Money is SEK a day. "Pi s" is processor time scaled to a Pi 4. "Lasting" is what the day costs more or less after the house has lived with the setting for some days.

## Revise

1. **No "not sure yet"** (`architecture-unsound`; design.md:18, 20, 21). The page can only say "calculating", "first estimate" and "about the same". With a second heat source and a 35 l tank the quick plan does not move, so the page says "about the same" at 18.1 °C for the 130 to 320 Pi s the whole solve takes; then the truth is 31 more a day at 19.9 °C (warmer), 22 more at 19.7 (the wish), 26 less at 16.0 (much cooler). **Fix:** one field in the answer, set in `whatif.py`, when a setting differs and neither cost (3 %) nor coldest room (0.1 °C) moved, or when a raised lowest temperature did not lift the coldest room. The page then shows no new figure: today's cost and coldest room stay, marked "now", with "Not sure yet. The quick calculation found no change; the full one takes about N s." "About the same" only from the full one. If that is cut off or fails: "Not worked out", and a way to ask again. The same at the ready positions.
2. **Not one money, and the first one is wrong** (`architecture-unsound`; design.md:18, 23, 67, 68, 95). After every slider the page shows the first estimate that line 68 keeps away from the ready positions because it is wrong. The Plan tab keeps a slider with a third figure, `monthly_steady_cost_delta`, built on `reference_day`, which line 69 finds unfit. **Fix:** one figure everywhere: the second day, always solved **quick** from where the first plan ends, once after the quick plan and once more after the whole one. The first estimate goes. I ran what line 67 leaves to the fixer (table below). Worst error over six houses: 2.6 a day after the quick plan and 5.8 after the whole one, against 7.3 with a whole second day and 20.2 for the first estimate, for 0.1 to 0.7 s of processor time where a whole second day takes 1.0 to 4.4. One owner for it in `whatif.py`; the Plan tab's slider shows the same figure, or the note says why not and until when.
3. **Houses where the money never comes** (`class-open`; design.md:11, 23, 67). Every quarter of an hour the moment ends and all starts over. The whole solve, its second day, the second day of `now` and the scheduled solve add up to about 1160 Pi s with a second source and 35 l, 1500 with joined tanks, 1790 with two tanks and 10 l (sums of the quick-solve study's times). A quarter has 900. There a ready position never shows a cost, against the brief's "cost and coldest room always together". The note names neither these houses nor `now`'s own second day. **Fix:** the whole second days go with point 2. With two tanks and 10 l the whole solve (660) beside the scheduled one (487) still does not fit, so the note says what the page shows when the full answer cannot come. It also gives, per kind of house, the time from letting go to figures: alone, during a scheduled solve, and after two sliders in a row.
4. **The setup matrix is missing** (`class-open`; design.md:80-81; `designer.md` step 5). A row each, with what the page says, for: Off, Comfort, Boost; no room sensor; a manual plan in force; a second heat source; a dead hot-water probe; solar power; cooling; a mold limit above the asked lowest; zone groups with their own temperatures; a stopped worker. Measured in A: in Off, Comfort and Boost the answer is the one of `auto` to the cent (+2.26 a day, 19.63 °C) and nothing in it says that the pump follows no plan in those modes (`coordinator.py` 3182-3189, 3829); without a room sensor the same answer, from an assumed 21.0 °C, unsaid. Worker killed during an ask: after 0.3 s the page gets an English sentence as its error, in a card with six languages. **Fix:** the rows, and reasons as keys in the answer, not sentences.
5. **No drawn views** (`harness`; design.md:83-87; `design-review.md` step 4). A new page needs previews before approval: light and dark, desktop and phone. The note has none and plans none. Wanted: at rest, calculating, not sure, waiting for a scheduled solve, no plan, Off, without hot water, two pumps; the phone also at 320 px, with the ready positions.
6. **The time it promises is wrong both ways** (`class-open`; design.md:20, 21). N is the last answer's `seconds`, and that counts waiting. Measured in D with a real worker: let go 0.2 s into a scheduled solve, figures after 24.7 s with `seconds` 24.5; alone 5.1. So the page promises 5 and takes 25, and next time promises 25 and takes 5. "The page says it waits" has no source: the service answers once, at the end. **Fix:** `seconds` is the solve alone, and the note names where the card reads that a scheduled solve is running.
7. **A seam shared with R13-SETTINGS-TABLE** (`class-open`; design.md:21, 90). "Its checks move to one function" is already under way there: `services.py` on `handoff-wip/r13-settings-table-wip` at 76ab98b615 has `_refuse_no_deadband(asked, held, key)`, `_refuse_quiet` and `_refuse_unread_zone_fields`, and a per-pump `asked` in the what-if handler. **Fix:** name it under "Read again" and build on those.

## The three questions

**Is there a state for "not sure yet"?** No; point 1. Meanwhile the page shows the quick plan's figures as "first estimate", so today's cost and today's coldest room as the answer to the wish. "The quick plan does not meet the wish" is not enough as a test: much cooler meets its lowest and still hides 26 a day, while right answers in B and D stay below the asked 20 because the house cannot get there in a day. By the rule in point 1, in the 49 asks of the quick-solve study the quick plan stands still in 22. In 7 the whole solve moves (the three above by 22 to 31 of 48 a day, the other four by at most 5 % of the day or 0.4 °C); in 15 it confirms "about the same". The quick plan alone cannot tell the two apart, so the words must be true in both cases. Not every such house stands still: in one I made myself (two zones, second source of 3 kW, 35 l) the page's own path moved for a lowest one degree up, +10.11 a day at 19.66 °C.

**Is it right to leave the saving off the ready positions?** Yes, but the two numbers quoted are of different kinds: 41.53 is a first day, 6.1 a lasting one. Both lasting, the saving at the coolest position reads 28.35 more in B where the setting costs 7.08 less, and 13.62 more in A where it costs 3.73 less. The reason is real: the thermostat the saving is measured against follows the tried night too, and gets 21.28 dearer in B and 9.89 in A, probably because it heats up again in the dear morning.

**The first-day error, cause found.** The first day pays once for warming the house up. In B the asked lowest (20) lies above the room from the first step, so the plan buys 18.8 kWh more, 15.8 of them in the first six hours, at 1.85 a kWh: 34.88. At the end of the day 25.6 kWh of that heat is still in the house, counted back at the price of the cheap hours, 0.91 a kWh: 12.64. That leaves 22.24 where the lasting figure is 2. Even at the price paid about 9 would be left, so no price on left-over heat mends it. It is not the floor's assumed starting temperature (from a settled state the error is larger, 22.24 against 17.12), and not the heavy floor alone: C, a light house, says +11.58 where the lasting figure is -0.74.

**One money figure, and is it `monthly_settled_cost_delta`?** No to both. That figure has the same fault: in B +20.68 and -16.91 where the lasting figures are +2.38 and -6.07; in G +3.59 for a setting that saves 1.06. Over the note's 50 asks its worst error is 41 % of the day, the first estimate's 23, the whole second day's 13. "Off by at most 2.7 a day" compares quick with whole, not with what the setting lastingly costs. **The builder of R13-QUICK-SOLVE should not tell the page to show it.** The better figure is the quick second day.

Warmest and coolest ready position, from a settled house (truth: the same days lived on, itself wandering by up to 9 % of the day in C and H):

| house | lasting | first estimate | `monthly_settled` kind | second day, whole | second day quick, after the quick plan | quick, after the whole plan |
|---|---|---|---|---|---|---|
| A light, mild | +2.93 -3.67 | +3.62 -3.25 | +4.09 -0.46 | +3.42 -3.30 | +3.18 -3.08 | +3.73 -3.83 |
| B slab, cold | +2.02 -5.69 | +22.24 -16.75 | +25.79 -12.88 | +1.81 -7.51 | +2.79 -8.02 | +1.02 -7.74 |
| C light, dear | -0.74 -1.87 | +11.58 -5.20 | +11.28 -4.73 | +3.42 -7.07 | -0.29 -3.15 | +2.48 -6.28 |
| D two zones | +6.85 -6.66 | +13.88 -16.16 | +13.89 -16.70 | +5.75 -13.91 | +5.30 -6.58 | +6.52 -12.45 |
| G two zones, spring | +1.53 -1.06 | +1.59 +0.63 | +2.24 +2.86 | +1.53 -1.29 | +1.53 -1.29 | +1.51 -1.30 |
| H water, flat price | +3.14 -1.91 | +5.87 -4.91 | +6.91 -5.18 | +3.75 -1.71 | +3.57 -4.53 | +3.17 -1.16 |
| worst error | | 20.2 | 23.8 | 7.3 | 2.6 | 5.8 |

What today's what-if answers as `monthly_steady_cost_delta` for the same two positions, a day: B +1.38 -0.77, D +1.47 -1.46, A +0.54 -0.14, against +2.38 -6.07, +7.28 -9.72, +3.10 -3.45. It misses most of what a lower lowest temperature saves. Not tested for the day slider.

## Decisions, routed

- `decision: owner` **The day slider stays on the Plan tab.** Pending owner confirmation: it changes the answer "The sliders leave the Plan tab | yes" (PLAN.md:188). The designer's reason is sound: without it nobody can try a day temperature until R13-WHAT-IF-DAY-WARMTH.
- `decision: owner` **Small and joined tanks are slower than what was accepted** (PLAN.md:190, 12 to 45 s on a Pi 4, aim below 10). First figures in the quick-solve study take up to 74 Pi s with a second source and 35 l, 155 with joined tanks, 260 with two tanks and 10 l, and the second day may add as much again. In my own second-source house it took 86 Pi s to open the page and 115 for one slider. ADR-R13-007 wants the word "rough" there. Recommended: build the page, show the time there, and solve no ready position by itself in those houses.
- `decision: orchestrator` Without the saving the edge from R13-HONEST-SAVING to this group has no reason left.

## Notes for the fixer

- A background what-if of pump B cut by an ask on pump A is booked as taking the whole interval and "too slow" for 24 h; cut by an ask on B it is not. `_give_way` ends every pump's, `what_if_time` looks only at its own `user_running`. Mark what is cut where it is cut; test with two pumps. Carry: R13-WHAT-IF-PAGE (item other-pump-cut)
- The whole answer is compared with the quick `now`. With nothing changed the money moves up to 0.7 % of the day, but pump hours up to 1.75 h (C) and 1.25 h (D). Carry: R13-WHAT-IF-PAGE (item whole-against-quick-now)
- Two people on one home end each other's asks. `superseded` with the sliders untouched must ask again, or the figures stay pale for good. Carry: R13-WHAT-IF-PAGE (item two-viewers)
- "Use these settings" reloads the integration, so there is no plan until the first solve. Say that the new plan is being made, not "no plan". Carry: R13-WHAT-IF-PAGE (item after-saving)
- With arrow keys every press counts as letting go: wait for a short rest before asking. The words "calculating" and "not sure yet" belong in a `role="status"`, pale alone says nothing to a screen reader. Carry: R13-WHAT-IF-PAGE (item keyboard-and-reader)
- "Under 3 %" has no meaning when a day costs about 0 or less (G costs 3.21). Carry: R13-WHAT-IF-PAGE (item near-zero-day)
- Two tanks and 10 l, the wish: quick says +14.6 a day, whole +1.2. The quick plan moves and meets the wish, so the page cannot know. Carry: R13-QUICK-SOLVE (item dear-quick-plan)

## Checked and right

- A restated setting: quick 0.00 in A, B, C, D, F, G, at 0, 7 and 14 minutes into the same step.
- Never opened: what the solver is handed is the same byte for byte in all nine houses with and without the page's patch, and so is the plan that comes out in A, D and G.
- No prices and no plan come back as `no_prices` and `no_plan`. A scheduled solve ends the page's whole solve, which answers `superseded`.
- The note's first-day numbers for the saving (41.53, 13.89) and for B's first estimate (17.12, -20.78) come out the same here.

## Not run

E, H and I in the restated check. Lasting figures in the tank houses E, F and I, so the quick second day is not shown there. The stand-still through the page's own path: point 1 rests on the quick-solve study's rows, and my own second-source house got no further than one slider. A manual plan in force. A real Pi 4. Anything in a browser: 320 px, keys, screen reader, drawing time. The machine was heavily loaded; seconds are only good against each other.
