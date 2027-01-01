Design done: 25fa82a8288d2549ab94554c6059b86923eeb3f5

Group R13-HONEST-SAVING, findings #5260, #5490, #5492. Base origin/main 4989674191. The note is design.md on refs/heads/design/r13-honest-saving, with the prototype's patch and the measuring scripts.

## Question for the owner
1. The plan names three lines for the saving: cheaper hours, cooler rooms, stored heat. They do not add up to the total. In eleven kinds of house a quarter or more of the saving is electricity that was simply not bought, for the same warmth: hot water not kept hot around the clock, heating in milder hours, wood. May the card show a fourth line, "Less electricity"? The note recommends yes. Without it that money would have to be called "cheaper hours", also in a house with one price all day.

## Measured
- The finders' own scripts, unchanged: fee error 0.15 to 0; lost peak 6.0 kW to 0; receipt short by 800 to 0.
- The parts add up to the cent in 150 settled plans (50 houses, three arms) and 776 drawn months. A pump that draws what the thermostat would: every part 0.
- December's peak survives eight kinds of wrong clock, and the receipt is the same in all orders of the calls.
- Structure: no budget breached. Architecture score 0.0000.
- Last prototype: tests/entities.py passes; features.py fails 2 of 6453 and card.mjs fails 4, all six expectations named in the note. Two goldens gain one key.

## For the design review
- One rule is added beyond the brief: cooler rooms explain no more than the electricity not bought. Reason and ablation are in the note.
- The predecessor R13-CARD-HELPERS has no branch yet; the card part is re-read against it.

## Not run
- The full gate, mypy, mutants, card_drift.mjs, a real Home Assistant.
- The earlier seat's own draft was not in its snapshot; the note is written anew and every figure in it measured again.
