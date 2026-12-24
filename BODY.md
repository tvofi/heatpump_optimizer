The batched peak bisection reads each distinct row, and each undecided level, once. Plans, prices and evaluation counts are the same to the bit. For batch D, on batch B's work head 37ae88a3; measured on ac9c9d8b2c24, whose solver code is the same.

What an evaluation costs. Since a descent prices the peak smoothly at every spread, every gradient batch runs the bisection for each day; before, only plans at a tie did. On winter/tariff+cycle the peak charge took 0.9 of 7.0 s CPU at main 6f2a57ea and 2.6 of 12.6 s at ac9c9d8b (one profiled run each, on a loaded box). The next extra is the run-pattern search, 0.06 to 0.37 s, because it runs once per descent's end; it is not changed here. The simulation costs the same per evaluation at both.

What changed. In a gradient batch a probe moves one window of one day, so on every other day its row is the plan's own: equal rows share one reading. The weight sum falls as the level rises, so a midpoint outside a bracket whose two ends were read clear of the bisection's stop has a known side and is not read.

## Head

2206bc3650eb929d9d352888f3404fdcf182825e

## Mutation proof

19 mutants by hand over the added lines of tariff.py, each red in tests/guard_pins.py's "the batched bisection reads no more than it must" or a sibling pin; all green unmutated. The new pin is red on ac9c9d8b's production code.

| added code | check |
|---|---|
| `_logistic_weights` in one array | the pin's formula and untouched-input comparison |
| `own`, `x[own]`, the two writes to `out` | the pin's largest row count and its bit comparison with the scalar |
| `_checked_bracket`: grid, interpolation, checked ends, the full-width exit | the pin's reading counts and its bit comparison |
| the two unread branches and the read one | the pin's bit comparison |

## Null control

All 24 cells of cells.txt on probe/r12-batchb-basin, head against ac9c9d8b: both schedules, published price, evaluations, starts and simulated rows identical in 24 of 24 (45440 evaluations on each side). 960 generated batches of 1 to 130 windows, both memory orders, with plateaus, zero and negative rows and a row that is not a number: 0 differ.

## Figures

Linux x86_64, one box, other work running, the arms interleaved.

- Whole solve, winter/tariff+cycle, CPU ms, five readings each, this box: before 8244, 8196, 8066, 8787, 7781; after 8160, 7943, 7547, 7409, 8597. The medians are 8196 and 7943 and the ranges overlap: the gain is small, and no more is claimed. The reviewer's box read 8.3 to 8.6 s before and 8.2 to 8.3 s after.
- Weight readings of one gradient batch (a count, not a time): 26 to 14. A batch of unrelated plans, which a solve scores a few times: 27 to 32.

module_excess_loc unchanged. No budget is edited.

Suites at ff18f69f, since when only the pin gained a row and three ledger entries went: features.py 6488 checks, features_model.py 514, features_dhw.py 34, features_cycle.py 20, backtest.py 25 and structure.py pass. guard_pins.py 657, features_plan.py 396 and optimality.py 97 passed on 31ffeb27 and its children, whose tariff.py is the same. entities.py has two reds of this box, whose clone is shallow: the handover commit cannot be read as an ancestor. stress.py was not run; the red history was not read in this box.

## Red checks

none

## Forward-carry

- The run-pattern search runs once per descent's end; sharing its tables between ends is the next saving that would change no plan. Not measured. Carry: R12-CLASS-CLOSE-PRODUCT

## Friction

none

## Contribution licence

- [ ] I certify the three points of the contributing guide's licence section.

Third-party: none
