A plan of a house with a small tank behind a mixing valve took up to 24 minutes on a Raspberry Pi 4. Every gradient walked each sub-step of every quarter on its own, and the starts of a solve ran one after the other. Now the starts descend side by side, and a walk asks the tanks' bounds of many sub-steps at once. In the design's 48 kinds of house a plan comes 1.8 to 4.2 times sooner and no schedule or cost moves. 29 of the 50 kinds now listed still take over 60 s. They are listed with what takes the time, and their figures may only fall.

Closes #5434
Closes #5432
Closes #5508

What changed, in the order of the approved design (`design/r13-speed` 8b92cfbe50):

- **Starts side by side.** The continuation and the multi-start hand their descents to `lockstep.run_together`, four gradients to a batch. The continuation now holds BLAS to one thread; without it a 750 l tank on four threads lost the whole gain. Under a budget the starts still run in order, each on its share of what is left.
- **A speed for each kind of solve.** A unit of a shortened solve takes up to twice as long as one of a full solve. `work.Pace` keeps both speeds, so one kill is no longer followed by two hours of shortened plans. An older store's one speed is read as both.
- **One valved step, asked now or later.** The free step is `_valved_flows` itself. `_bound_at` asks the bounds afterwards by the same functions, and the walk goes back to the first sub-step in which one binds.
- **Laws folded once a step.** The COP laws are functions of the water. The pump's heat is an object, not a function with attributes written onto it. The stamp on the parameters is gone: a prepared plant is found by its compared fields.
- **Work that may only fall.** `tests/work_budgets.json` holds the exact sub-steps and function calls of one gradient in 50 kinds, a plan's seconds on a Pi 4, and the package calls of the replayed day.

Not met, and why:

- **29 kinds of house stay over 60 s.** Ruled by tvofi on 1 January 2027: they may, with the plan unchanged, and their time may only go down.
- **#5432:** the replayed day makes fewer calls than at the audit's baseline, and does not come back to December's count. What is left is spread over the hot-water model.
- **After an upgrade** a stored speed from a slow spell stands until a full solve finishes, which the retry wait bounds (2 to 24 h). It happens once.
- A very short solve pays for starting its threads: `summer/2z/dhw`, half a second on a Pi 4, takes up to 0.07 s longer.

`tools/policy/budget_raise_gate.py` learns the new file's fields, which needs a code owner's review. The gate of the base does not know them yet and reads the new file as pinned.
