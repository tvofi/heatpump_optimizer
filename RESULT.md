Design review: revise 25fa82a8288d2549ab94554c6059b86923eeb3f5 architecture-unsound

Base 4989674191, prototype = the note's patch on it. Own scripts and output in `review/`. One revise point, one line of code; the peak, the fee, the month length and the sum hold.

## Revise
1. **The cap on cooler rooms leaves out the heat the house kept** (design.md "Shape" 1; prototype `ledger.py`, `build_savings_row`, the line with `max(fewer_kwh, 0.0)`). The note's reason is that a cause cannot explain more than the electricity not bought. But `fewer_kwh` is net of electricity bought and stored in the house, which the card shows on its own line. A house that warms up after a cold start or an absence therefore reads "Cooler rooms 0.00" while its rooms were under the target.
   The note's two bound houses are of two kinds, and it describes only the small pump. The other, in SEK:

   | `start_below_band` | not bought | heat stored | rooms under target, worth | card shows | with stored heat counted |
   |---|---|---|---|---|---|
   | real prices, 1 / 2 days | -10.30 / 19.12 | 28.49 / 24.46 | 13.05 / 22.88 | **0.00** / 19.12 | 13.05 / 22.88 |
   | one price, 1 / 2 days | -47.81 / -12.38 | 78.66 / 78.86 | 12.33 / 17.11 | **0.00 / 0.00** | 12.33 / 17.11 |

   An open month is published from 24 h on and scaled up. Hand-made, 30 h after an absence: rooms worth 297.60 shown as 0.00, and the same 30 h without stored heat show 297.60. In 600 drawn months the cap cuts 281, in 87 of them only because of stored heat.
   Wanted: `min(comfort_sek, max(fewer_kwh + stored_sek, 0.0))`. Tried in the prototype's builder: those 87 go to 0, the sum stays exact, the null stays 0. Over 50 golden houses for 1 to 3 chained days it cuts only the small pump (`direct_flow_carnot`), which then reads cooler 0, less electricity 14.84, heat taken -134.15 (day 1).
   With it: the reason and ablation in the note rewritten for both kinds, the payload comment, and a failing test with stored heat above zero beside the test "one with the cap".
   Carry: R13-HONEST-SAVING

## What was attacked and holds
- **Sum:** exact in every month below. Negative saving (one price -216.00, wrong hours -162.00), one price all day (cheaper hours 0.00), fixed fee 0.80 (parts as without it, to 0.01), 200 random hours missing, all nights missing. Under 24 h: no row; no saving stated: no parts.
- **Receipt:** 360 random month ends (windows 15, 60, 120 min; random cycle lengths, restarts) against a plain count over the samples: base wrong in 11, by up to 0.56 kW; prototype in 0.
- **Wrong clock:** one visit to November or 1970: base 1.0, prototype 7.0 of 7.0 kW.
- **Fee:** 3000 random intervals against the plain sum over the pieces: base off by up to 0.87, prototype 0.
- **Stored data:** a store without `closed_days`, and broken window keys, load and bill the same. Old card with new data, and new card with old data, read: no wrong money.
- **Second source:** the month length has one owner left. `comfort_sek` and `cooler_rooms_sek` differ on purpose; point 1 makes that rarer.
- **Seam and siblings:** no new writer into state another module owns. R13-DAY-RECORD's note says it applies together with this prototype.

## Decision
- The fourth line: ruled by the lead, "the card may show a fourth line, 'Less electricity'". Nothing open.

## Notes for the fixer
- "Less electricity" has no second word when it is negative, as the two lines beside it do. A one-price house that draws 8 % more reads "Less electricity -57.60". Use "More electricity" there, in six languages, with a preview of a negative row (none of the note's fixtures has one).
  Carry: R13-HONEST-SAVING
- A house that draws more than the thermostat to shift its hours, and keeps cooler rooms, still shows cooler rooms 0.00 after point 1 (3 % more kWh, comfort 58.50, less electricity -35.07). No golden house does this. Say it in `docs/dashboard-card.md`.
  Carry: R13-HONEST-SAVING
- A clock that visits two wrong months before it returns (1970, then November) still loses December: 1.0 of 7.0 kW, as on the base.
  Carry: dismissed: two wrong months in a row, no worse than today
- With a negative mean price over a whole month the words turn round ("Warmer rooms" for cooler ones).
  Carry: dismissed: needs a whole month below zero, fee included
- All 16 previews of the note's script were rendered here, and 8 of two more rows: the parts fit, and the 3 px at 375 px is as the note says. Two of the 16 are on the ref; publish the rest with the next note.
  Carry: R13-HONEST-SAVING

Not run: the test suites, the architecture score, mutants. One arm did not finish: `valve_storage_small_tank` at one price. No token count is reported here.
