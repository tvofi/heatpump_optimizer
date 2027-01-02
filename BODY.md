The month's saving was one figure nobody could take apart. Three smaller faults touched the same money: a grid fee could be booked wrong when the spot price was missing, a clock that stepped back could wipe the month's peaks, and a month's receipt could miss its last metering window.

- **The saving in parts.** Under the table on the Savings page, the newest month that states a saving is shown as cheaper hours, less electricity, cooler rooms and heat left in the house, with wood or a second heat source taken off. They add up to the saving to the cent. A part below zero has its own word: more electricity, warmer rooms, heat taken from the house. The total, the percentage and the baseline do not change, and months already booked show their parts at once.
- **Cooler rooms are never worth more than what the rooms went without**: the energy not bought and the heat kept in the house, together. With a pump too small for the house the line can read 0 for weeks and appear late in a month; `docs/dashboard-card.md` says so. **Warmer rooms never cost more than the room heat bought**, so a house the sun warms in summer reads 0.
- **One length of a month.** The hot-water and sensor advice count 30.4 days, as the price tiles do. Their money per month rises by 1.3 %.
- **A metering window ends by the clock.** The settlement closes a window that ended before it, so the receipt is the same whichever reading comes first. A month that comes back after a wrong clock gets its peaks and their days back. `peaks/closed_days` is a new stored key; an older version ignores it.
- **The grid fee** is priced per stretch on the share bought there, with or without a spot price.

Closes #5260
Closes #5490
Closes #5492

Includes R13-CARD-HELPERS and R13-CARD-DRAWINGS, which go first. `coordinator.py` is edited in the last commit only.

## Head

@HEAD@

## Mutation proof

Against main's code 20 of the 22 new ledger, peak and month checks fail; the two that pass are null controls that read only what main has. Eighteen hand mutants of the changed lines each turn a check red; the unmutated tree passes. Three examples:

```
cap without the stored heat   FAIL  a house that warms up after an absence shows its cooler rooms whole
close_ended > 0 to >= 0       FAIL  #5492 null control: a window still open at the settlement, or opened after it, stays open
closed_days not stored        FAIL  #5490: a month that comes back has the days of its peaks, across restarts too
```

@PINS@

## Null control

- 50 golden houses (one and two zones, valve modes, tanks, wood, solar, with and without hot water), each settled as planned, at one price all day, and with a pump that draws what the thermostat would: with the three new keys off, 150 of 150 rows are as on main. The thermostat's pump reads 0.00 in every part.
- 57 golden scenarios: two move, by the new key `cost_per_month` alone. Both are claimed. Their files were patched in those 14 paths each, every value 30.4 times the recorded `cost_per_day`; a whole record belongs to the canonical machine.
- The drawn card is identical to the card-helpers branch in all 51 states whose rows carry no parts.

## Figures

| finding, its own script | main | here |
|---|---|---|
| #5260, error of the fee without a spot price | 0.15 | 0 |
| #5490, peak lost to one reading in November | 6.0 kW | 0 |
| #5492, receipt short of the ledger | 800 SEK | 0 |

The nulls of the first two read the same at both ends. The third script has no null arm; its second arm swaps the two calls and reads 0 at both ends. The scripts are on `dispatch/judge-r13`, not on main.

- Houses: `python3 dev/audit/harnesses/r13_honest_saving.py --before <a tree of main>` prints 50 houses, 150 rows, largest gap 0.0, no null part, 0 rows moved. The cap on cooler rooms cuts one house, `direct_flow_carnot`. The one on warmer rooms cuts the two that bought no room heat, `summer_dhw_only` and `negative_prices`.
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
