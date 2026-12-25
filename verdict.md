Fix review: blocked 8dd9bac60c14986f0221645672f8d21f9837012c false-statement: Why now says "no effect now" of the run's own cost in 15 of 24 ordinary plans, promises a minimum the plan itself misses, and garbles the Finnish time
pending-ci: gate

First review of this head. The own diff was read from 04188eb4b5 (batch D1 merged with main). The judgement itself is sound and moves no plan. The three blocks are in what the card then tells the user; each has a small fix.

## Blocking

### 1. A row with a real cost is published as "no effect now"
`slot_drivers._direction` calls a row neutral under 0.5 % of all rows' magnitudes. The share was made for six rows of like size. The rows are now objective terms, and the minimum's penalty is hundreds to thousands per run, so it pushes the others under 0.5 %. The card then greys the row and writes "· 0% no effect now"; docs/dashboard-card.md says "· where nothing changes".

Measured with stock parameters, target 21, minimum 19, 24 h; one zone, two zones, two zones with 500 L; the reported price shape and a flat price of 1.5; 0 and -10 C outdoors; start 19.5 and 21 C:

- Energy row neutral in 15 of 24 plans, 14 of them among the 16 two-zone plans.
- Its published `cost` in those plans is -31.56 to -138.48.
- Two zones, reported prices, -10 C, start 19.5: energy cost -137.35, weight -0.3, direction neutral. The heat left at the end and the closeness to the target are neutral there too, each with a cost of 1 or more.
- The reported house itself just clears it: energy -0.8 % at a cost of -19.47.

The body names the energy row as the place where the run's bill is now told, and says the threshold only hides "a rounding remnant". 138 is not a remnant. The new checks take a synthetic -0.4 and the reported house, so neither sees it.
Fix: decide the direction from the row's own cost (its published rounding is enough to drop solver dust), not from its share beside the penalty. Check it on a two-zone house in the cold.
Carry: r12-outside-why-now

### 2. "Heating now so the upper floor stays above 18 C" where the plan does not keep it above
`_missed_floor` returns the limit and the temperature without the run, never whether the kept plan holds the limit. The `whynow.later_floor` sentence promises it regardless. A sweep of 7 house kinds, 4 price shapes, 3 outdoor temperatures and 3 starts read the kept plan at the published time (0.05 K tolerance). In 4 of 18 space runs labelled `later_floor` the plan itself is under the limit there:

- two zones, 1 kW pump, -15 C, start 19: limit 18.0, plan 13.37, without the run 11.1
- two zones, 1 kW pump, -15 C, start 21: limit 19.0, plan 14.36, without the run 12.1
- combi store, -15 C, start 19: hot water, limit 51.2, plan 44.65, without the run 27.6
- combi store, -15 C, start 21: hot water, limit 51.2, plan 31.69, without the run 28.6

A pump too small for the coldest day is a supported house, and there the card tells its owner that the minimum will hold. The body's matrix has no such row. The owner's order of 25 December blocks a supported combination that is served wrongly or missing.
Fix: publish the temperature with the run beside the one without, and say "less far below" where the plan misses the limit. Add the row to the matrix with a test. The second sentence ("Without this run ...") was true in every plan of the sweep.
Carry: r12-outside-why-now

### 3. The Finnish sentences double the clock word for any later day
`fmtExpiry` already returns "huomenna klo 14.00"; the Finnish strings put "kello" before it. Rendered in Chromium at this head: "pysyy yli 18 C:n lämpötilassa kello huomenna klo 14.00" and "kello lauantai klo 16.00", in both `whynow.later_floor` and `whynow.without`. A minimum missed tomorrow is the reported case. The same-day form is right, and so are the other five languages on the same day, the next day and a weekday. The language check in tests/card.mjs looks only for unfilled placeholders.
Fix: word the Finnish strings so the time carries its own clock word, and check one next-day rendering per language.
Carry: r12-outside-why-now

## Notes

- Note: screenshots: docs/img/card/plan-why-light.png and plan-why-dark.png still show the old six rows, and docs/dashboard-card.md shows them beside the new text. No screenshot of the new view is in the handoff.
  Carry: r12-outside-why-now
- Note: old-shape: a `why_now` in the old shape reads "No data" on the new card, without an error. That is the right outcome for one cycle after an update.
  Carry: dismissed: already handled and tested in the card suite

## What was re-run, at this head

- No plan moves: the committed harness at base 04188eb4b5 and at the head, plans_moved=0; the judgement is 0.108 % of the solve. It is the fixer's own instrument; no finder's harness exists for an outside report. Since the plans are bit-identical, no row of the matrix can get worse in bill, comfort or hot water.
- Mutants, one tree each, against tests/features_surface.py, which is green unmutated: later_floor put back to scheduled, killed by two checks; the shortfall of the kept plan dropped from `_missed_floor`, killed; the hot-water score dropped, killed, by a KeyError that stops the script and not by a named check.
- tests/features_surface.py, tests/features_actuation.py, tests/card.mjs and tests/structure.py: exit 0.
- tests/env_drift.py --all against the merge base 381da76e: 57 scenarios, no unclaimed drift, no stale fixture. tests/card_drift.mjs: 1 state moved and claimed, 49 identical.
- Architecture score against 04188eb4b5: dS +0.0000. The three structure rows go down with deleted code.
- VERSION, the manifest version and the notes heading are untouched. The merge with origin/main 659aa761 is clean.
- `later_floor` is in every list of reasons, in all six languages. Rendered at 900 and 390 px, light and dark: no overflow, no page error. The rendering used a hand-made payload in the published shape.

## Not verified

- tests/entities.py had not finished when this was written; it is left to the gate.
- The mutation table was not re-run (CI's own run is cited for that), so the 23 unpinned sites are the body's figure.
- The added-time maximum of 6.6 % in one plan was not re-derived.
- Check runs and the red history were not read here.
- No independent plant was run: with identical plans it would compare a schedule with itself.
- Cooling plans were not swept. The account covers heating runs only.

The two sweeps and the renderer are the reviewer's own, not a finder's; their inputs are given above so they can be rebuilt.
