The month's saving was one figure nobody could take apart. Three smaller faults touched the same money: a grid fee could be booked wrong when the spot price was missing, a clock that stepped back could wipe the month's peaks, and a month's receipt could miss its last metering window.

- **The saving in parts.** Under the table on the Savings page, the newest month that states a saving is shown as cheaper hours, less electricity, cooler rooms and heat left in the house, with wood or a second heat source taken off. They add up to the saving to the cent. A part below zero has its own word: more electricity, warmer rooms, heat taken from the house. The total, the percentage and the baseline do not change, and months already booked show their parts at once.
- **Cooler rooms are never worth more than what the rooms went without**: the energy not bought and the heat kept in the house, together. Warmer rooms, by the same rule, never cost more than the energy bought beyond the thermostat's: rooms the sun warms read 0. With a pump too small for the house the line can read 0 for weeks and appear late in a month; `docs/dashboard-card.md` says so.
- **One length of a month.** The hot-water and sensor advice count 30.4 days, as the price tiles do. Their money per month rises by 1.3 %.
- **A metering window ends by the clock.** The settlement closes a window that ended before it, so the receipt is the same whichever reading comes first. A month that comes back after a wrong clock gets its peaks and their days back. `peaks/closed_days` is a new stored key; an older version ignores it.
- **The grid fee** is priced per stretch on the share bought there, with or without a spot price.

Closes #5260
Closes #5490
Closes #5492

**What stays open**, each of it on main too and none of it changed here:

- The parts carry two faults of the total, which go to a group of their own. Heat from the sun can be counted as saved, in "Heat left in the house". Warming up after a cooler night is never booked, mostly in "Cheaper hours".
- An open month scales the heat kept in the house to the whole month, though it is a level. Early in a month that line, and the total, can be far off.
- #5490 is closed for a clock that reads one other month and returns. Two other months in a row still lose the month's peaks. One settlement under a clock far ahead freezes the open month's receipt. An older month than the last loses its booked fee when the clock visits it.
- "More electricity" is what is left once the other lines are counted. In a house that is warming up it can stand though the house bought less than the thermostat.
- The recorder keeps at most 16,384 bytes of a sensor's attributes. 24 months of rows in the largest house (wood, a second heat source and scenario savings, five-figure months) grow from 14,257 to 16,273 bytes, so that house may lose this sensor's recorded attributes after two years. An ordinary house grows from 6,721 to 8,737. The card reads them live and is not affected.

Includes R13-CARD-HELPERS and R13-CARD-DRAWINGS, which go first. `coordinator.py` is edited in the last commit only.

## Head

1e42f8dc956bf58cf39e480305227a9adaa75676

## Mutation proof

Against main's code 18 of the 20 new ledger, peak and month checks fail; the two that pass are null controls that read only what main has. Seventeen hand mutants of the changed lines each turn a check red; the unmutated tree passes. Three examples:

```
cap without the stored heat   FAIL  a house that warms up after an absence shows its cooler rooms whole
close_ended > 0 to >= 0       FAIL  #5492 null control: a window still open at the settlement, or opened after it, stays open
closed_days not stored        FAIL  #5490: a month that comes back has the days of its peaks, across restarts too
```

Every site the diff adds is pinned in `tests/mutation_ledger/killed_by`: `python3 tests/mutation_table.py --scope changed --max 0` leaves none.

## Null control

- 50 golden houses (one and two zones, valve modes, tanks, wood, solar, with and without hot water), each settled as planned, at one price all day, and with a pump that draws what the thermostat would while the rooms are as the plan left them: with the three new keys off, 150 of 150 rows are as on main. The thermostat's pump reads 0.00 in every part.
- 57 golden scenarios: two move, by the new key `cost_per_month` alone. Both are claimed. Their files were patched in those 14 paths each, every value 30.4 times the recorded `cost_per_day`; a whole record belongs to the canonical machine.
- The drawn card is identical to the card-helpers branch in all 51 states whose rows carry no parts.

## Figures

| finding, its own script | main | here |
|---|---|---|
| #5260, error of the fee without a spot price | 0.15 | 0 |
| #5490, peak lost to one reading in November | 6.0 kW | 0 |
| #5492, receipt short of the ledger | 800 SEK | 0 |

The nulls of the first two read the same at both ends. The third script has no null arm; its second arm swaps the two calls and reads 0 at both ends. The scripts are on `dispatch/judge-r13`, not on main.

- Houses: `python3 dev/audit/harnesses/r13_honest_saving.py --before <a tree of main>` prints 50 houses, 150 rows, largest gap 0.0, no null part, 0 rows moved. The cap on cooler rooms cuts one house, `direct_flow_carnot`. The one on warmer rooms cuts ten, each with warmer rooms and no energy bought beyond the thermostat's: -0.02 to -3.77 a day reads 0.
- The live review's summer month (30 days, 0.00 kWh of room heat): warmer rooms -50.19 to 0.00, less electricity 118.64 to 68.45, where the energy not bought is worth 68.46. Its script is `summer_month.py` on `probe/pre-t-review-r13-honest-saving`.
- Goldens: `python3 tests/env_drift.py --all origin/main`
- Drawn card: `node tests/card_drift.mjs origin/handoff-wip/r13-card-helpers`
- Structure: `python3 tests/structure.py`, `module_excess_loc` 16625 to 16622, recorded.

## Architecture score

Architecture score: dS +1.1979 IMPROVES

All of it is the card helpers'. Against that branch this change alone reads dS +0.0000 NULL.

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [ ] I certify the three points of the contributing guide's licence section.
Third-party: none
