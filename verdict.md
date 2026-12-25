Fix review: blocked 79ddea0d1ea25951cb6ca6ca799dd565880310de false-statement: the Plan Narrative sensor still says a later minimum temperature holds on plans that miss it, in all six languages
pending-ci: gate

Second review of this group, a delta from 8dd9bac60c. Blocks 1 and 3 are resolved. Block 2 is resolved on the card and open on one other surface. The remaining fix is seven strings of text; nothing else stands in the way.

## Blocking

### 1. The sensor's label still promises the minimum (rest of the earlier block 2)

The repair reworded the reason's label in the card ("Heating ahead of a later minimum temperature"). The narrative's own sentence already had the neutral wording. The label Home Assistant shows for the same reason did not follow. `entity.sensor.plan_narrative.state.later_floor` reads:

- strings.json and translations/en.json: "Heating ahead so a later minimum temperature holds"
- sv "... så att en senare lägstatemperatur hålls", de "... damit eine spätere Mindesttemperatur hält", fi "... jotta myöhempi vähimmäislämpötila pysyy", nb "... så en senere minstetemperatur holdes", da "... så en senere mindstetemperatur holder"

This is the state of the Plan Narrative sensor, which is enabled by default. It shows the reason that costs most in the plan. The body says "the reason label no longer says the minimum holds"; that is true of the card only.

It is reached by ordinary plans. 144 plans: one and two zones, pumps of 1, 1.5 and 2 kW, 0 to -15 C, start 20 to 22 C, target 21, minimum 19, the reported price shape and a flat price. The sensor's state is `later_floor` in 8 of them, and the plan misses that minimum in all 8:

| pump | zones | outdoor | start | minimum | plan | without the run |
|---|---|---|---|---|---|---|
| 1.0 kW | one | -5 | 21 | 19.0 | 18.7 | 15.8 |
| 1.0 kW | one | -10 | 22 | 19.0 | 17.6 | 15.2 |
| 1.0 kW | two | -5 | 21 | 19.0 | 18.3 | 14.8 |
| 1.5 kW | one | -10 | 21 | 19.0 | 18.2 | 14.7 |
| 1.5 kW | one | -10 | 22 | 19.0 | 18.7 | 15.2 |
| 1.5 kW | two | -10 | 22 | 19.0 | 18.3 | 13.9 |
| 2.0 kW | one | -15 | 22 | 19.0 | 17.8 | 14.1 |
| 2.0 kW | two | -10 | 20 | 19.0 | 18.8 | 12.9 |

All 8 have the reported price shape. In these plans the card says "falls less far below 19 C" and the sensor says the minimum holds.

Fix: give the seven strings the wording the card's `reasons.later_floor` now has in each language. No condition is needed. A check that the two labels of this reason agree would have found it.
Carry: r12-outside-why-now

## The three earlier blocks

1. Direction: resolved. Two zones, reported prices, -10 C, start 19.5: energy cost -137.35, weight -0.3, direction idle (it was neutral). 162 plans of nine house kinds, 215 judged runs, 1540 rows: no row with a cost of 0.01 or more reads neutral, and no arrow points against its cost. 477 rows with a cost of 1 or more would have been neutral under the old share.
2. Missed minimum: resolved on the card, open on the sensor (above). 50 space runs in the 162 plans carry `later_floor`; the plan misses the minimum in 19, and the card picks "falls less far below" in each. In none of the other 31 is the plan more than 0.05 K under. `with_c` equals the plan's own temperature at that time in all 205 published minimums, to rounding. The matrix has the row, with a test in tests/features_surface.py and one in tests/card.mjs. The 19 include eleven combi-store plans, where the minimum is the hot water's; that kind has no row of its own for a missed minimum, but the same code and sentence serve it correctly.
3. Finnish: resolved. The card's own function in Chromium, six languages, today, tomorrow and a weekday, held and missed: one clock word each time ("klo 14.00", "huomenna klo 14.00", "maanantai klo 14.00"), no page error.

## Notes

- Note: body-figure: the sentence on the reason label holds for the card only; correct it with the fix.
  Carry: r12-outside-why-now
- Note: zero-percent: a row with a small share now reads "↓ 0 % pushes toward idle". The arrow is right and the money is not shown.
  Carry: dismissed: true as worded and asked for by the earlier review
- Note: screenshots: the earlier note is answered; the body says the plan-why pictures were made again and are byte-identical. That was not repeated here.
  Carry: dismissed: answered in the body

## Generality and simplicity

The repair removes a threshold (`NEUTRAL_BELOW_PCT`) and adds no number and no special case. A direction is the sign of the published cost. The choice of sentence is one comparison of two published temperatures.

No setup is worse: 0 of 81 plans moved between main 659aa761 and this head in the sweep, compared as bits of the schedules, the room temperature, the cost and the objective. The repair does not touch the solver. An independent plant would compare a schedule with itself, so none was run.

## What was re-run, at this head

- Mutants, one tree each: a neutral band put back in `_direction`, killed by tests/features_surface.py; `with_c` never under the minimum, killed there by one check; the card always promising, killed by tests/card.mjs; "kello" back in Finnish, killed by tests/card.mjs.
- tests/features_surface.py (1340 checks), tests/card.mjs and tests/structure.py: exit 0.
- tests/card_drift.mjs against 659aa761: 1 state moved and claimed, 49 identical.
- tests/env_drift.py --all against 659aa761: 57 scenarios, no unclaimed drift, no stale fixture.
- Architecture score against 659aa761: dS +0.0000.
- VERSION, the manifest version and the notes heading are untouched. The merge with origin/main is clean. The merge commit in the range has no hand-made resolution.

## Not verified

- tests/entities.py, the mutation table and the check runs are left to the gate. The red history was not read here.
- The body's figures for 124 plans, the added time and the 73 pairwise rows were not re-derived.
- Cooling plans were not swept; the account covers heating runs only.

The sweeps and the renderer are the reviewer's own, rebuilt from the inputs the earlier verdict gives; no finder's harness exists for an outside report.
