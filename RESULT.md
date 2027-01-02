Design ready: c132a69c226624867b07098c3b4015b2cc7dfcb3
R13-SAVING-HOUSE, third round: it can be built, with the bound below. Note `design.md` on refs/heads/design/r13-saving-house; prototype refs/heads/design/r13-saving-house-wip 0772de33aa943d1101219c2c327db666dbfd02e7 (main 8cc5845e0b merged in). SEK; "off" is shown less true.

1. **Airing.** A window opened for air follows the clock, one opened for warmth follows the room. So each room counts how often a window is open when it is as warm as where its windows open; only above a quarter is the loss the warmer house's own. Airing 1 to 5 times a day, 25 rows, one zone: was -258 to +19, now -19 to +22; two floors -90, -69, now +4, +5. Solver's plan, eight January days: -9, -13, -18, now +1, +5, +3. Windows opened for warmth stay as they were. `harness/test_airing.py` is red on 851de85b61 by 67 (one zone) and 66 (two), green now. The trial limit of 5 degrees fails in a mild coastal winter (-3 for 49) and in January with windows at 22 (+52 on 137).
2. **The cut.** No rule holds where windows stand open every night in a house heated ahead. So a month that lost over 15 % of its heat in ways the model does not know states no saving: July, such nights from March to October, most of April with windows opened for warmth. It also hides some savings that were right (airing five times a day; a house 25 % leakier than learned).
3. **The bound, every row.** A month: within 5 % of the bill in 50 of 52 stated rows without open nights, worst +49 on 166 and +44 on 70 (6 %); pump a fifth or quarter better than learned +160 on 926, +62 on 125 (8 %). **Still stated and wrong: January, windows open every night, heated 2 K ahead, +201 on 111 (13 %).** A week: +41 on 205 (30 %) to -80 on 130 (44 %), May -23 on 33 (60 %). The docs sentence says this.
4. **Small points.** Rain sits beside the diagnosis's inputs, so "unexplained" reads as today. A raising step books the energy and no saving (49.905 kWh with and without). What a person sees at the update is written out.

Run: every row at 0229e10210; later commits move one line into a function and change comments, 19 rows repeated equal. `features_cycle`, `finite_boundary`, `doc_claims` pass; expectations to change are listed in the note.

Open:
- January nights with open windows, heated ahead: stated 200 too high, nothing in the data tells them. Carry: dismissed: said in the docs sentence, no third rule
- At cycles of 15 minutes windows for warmth reach only 24 to 31 % against the limit of 25. Carry: R13-SAVING-HOUSE
- The card's text for a withheld month in six languages, and `notifier.py`: not in the prototype. Carry: R13-SAVING-HOUSE
- Not run: restart through the real store, a detected fire in the whole cycle, the scoped gate, the archscore, `features_model.py` past its first removed key. Carry: R13-SAVING-HOUSE
- `class_excess_loc` +9, `max_class_loc` +2, to be paid, no raise asked. Carry: R13-SAVING-HOUSE
- The COP is most of what is left of the excess. Carry: R13-COP-LEARNER
- An open month scales "heat left in the house" to a whole month. Carry: R13-HONEST-SAVING
