Design review: approve 891bd3afc2ad720b8c82818fc37aad4ab9b4fe07

Second review, the delta from 25fa82a828 only. Base 4989674191, each end's own prototype applied to it. Scripts and output in `review/`.

## The one point is settled
- **Line:** `ledger.py` of the prototype has `min(comfort_sek, max(fewer_kwh + stored_sek, 0.0))`. No other line of code changed; the payload comment follows it.
- **`hand.py` at both ends:** the old end repeats the first review's output byte for byte. At the new end two lines move: 30 h after an absence, cooler rooms 0.00 -> 297.60 (less electricity -148.80 -> -446.40, saving 347.20 as before), and in 600 drawn months the cuts made only because heat was stored go 87 -> 0 (all cuts 281 -> 269). The null and every other month are unchanged, every gap 0.0000.
- **Failing test:** `cap_check.py` has a house with stored heat above zero. It fails on the old prototype (exit 1) and passes on the new. Five mutants of the line (no `min`, no `max`, no stored heat, its sign turned, no cap) all fail it.
- **Reason:** "the kWh not bought, plus the heat that was bought and still lies in the house" holds for the house that warms up and for the pump that is too small. The ablation table shows both.

## The weakest point: the small pump, cooler rooms shown again
`direct_flow_carnot`, chained to one month of 30 days, as the card settles it (SEK; cheaper hours 0.00 throughout):

| days | saved | less electricity | cooler rooms | heat taken | uncapped comfort money |
|---|---|---|---|---|---|
| 5 | -217.69 | 74.16 | 0.00 | -291.85 | 344.10 |
| 21 | -1.16 | 311.46 | 0.00 | -312.62 | 1935.29 |
| 22 | 13.66 | 312.63 | 13.66 | -312.63 | 2035.40 |
| 30 | 132.27 | 312.66 | 132.27 | -312.66 | 2836.30 |

- **The sum adds up** on every one of the 30 days, in both price arms.
- **Nobody is misled.** The line comes back on day 22, when the month's saving turns positive; it is then the whole saving, and says the saving was paid for with cooler rooms. That is true: the room is far under its 21 degree target. Once the house has cooled, the plan buys 10.16 kWh a day less than the thermostat, of which 8.41 kWh is heat to the rooms and 1.75 kWh hot water (`why.py`), so the word fits about five sixths of the money. The uncapped 2836.30 would have been false.

## Notes for the fixer
- The note's 17 / 58 for the small pump adds up five separate days. The card settles one month, and those days as one month read 0 / 74. Use the month's figures in `docs/dashboard-card.md`, and say there that cooler rooms can first appear late in a month, once the heat taken from the house is paid back.
  Carry: R13-HONEST-SAVING
- The first review's notes stand: "More electricity" for a negative fourth line, now reached by a house warming up (-446.40 above), with its preview.
  Carry: R13-HONEST-SAVING

Not run: test suites, previews (the card is unchanged), architecture score.
