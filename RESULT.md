INCOMPLETE
# x3-money: do the money designs fit together?
Read whole at: comfort-money 95fe8d3795, honest-saving 891bd3afc2, seam-objective-wip a38709f9a2 (draft), caps-and-floors 8aa37c20da, speed 8b92cfbe50, what-if-page 7c68308c94, quick-solve-wip 6f066c4653 (first text). Code read at main 33fe6194ce and the heads named per line. Nothing was run but git. What the live design reviews of seam-objective, quick-solve and caps-and-floors already hold is named, not told again.

## Contradictions, by weight
1. **The reference house changes, its stamp does not (seam-objective commit 6 against honest-saving).** `ledger.py:93` `REFERENCE_BASIS = 7`, "Bump when the booked reference changes". It is stamped at a month's first booking (`ledger.py:699`), and a row with another stamp states no saving (`ledger.py:971`). The booked `baseline_kw` is `_compute_baseline_power`'s (`optimizer.py:3483`), which commit 6 changes. The draft says "No stored data"; its prototype and every branch in flight read 7. Unbumped, months before and after carry one stamp over two references, and the fault of #5234 stays in the stated months. Bumped, every booked month and the open one state no saving, so honest-saving's "every month already booked ... shows its parts at once" ends at that release until a new month begins. **Smallest change, seam-objective:** commit 6 names the bump to 8, `ledger.py` joins its files after honest-saving, "On updating" says what the Savings page then shows. Thermostat's "the savings reference holds the same wish" is the same question: one bump, one release.
2. **The reference obeys no ceiling (caps-and-floors against seam-objective).** `_compute_baseline_power(weather, initial_state, dt, comfort_targets, start)` takes no limits; inside it only `p.max_electrical_power` bounds it. Under the new outside limit the plan is held and the reference is not, so the month books what the limit forbade as a saving. True of the fuse and silent hours today; a limit other automations set makes it common. Caps names the plan and the what-if as readers of `ceilings.fold`; the draft gives the reference "the pump's own limit" only. **Smallest change, seam-objective commit 6:** one sentence on which of the folded ceilings the reference lives under, since that commit rebuilds its limit.
3. **One answer, three words for how far to trust it (ADR-R13-007, what-if-page, quick-solve).** The decision: above the limit "the objective's second descent is dropped for that kind and the page says `rough`". What-if-page has `whole` and "first estimate"; quick-solve adds `sure`. The live review of quick-solve holds `sure` against "first estimate" (its 1). Left over: nothing at run time knows a kind is over the limit (speed's list is test rows), the draft of seam-objective drops `_smoothed` nowhere, and no answer has a field for it. **Smallest change, seam-objective:** name the test that drops the second descent and the one field that says so; what-if-page prints that field and no other word.
4. **The page's first estimate builds the settlement's inputs again (what-if-page against seam-objective and the solve record).** `settled_apart` in `prototype.patch` calls `_deferred_energy_cost` with no `source_price`, with caps made without `room_heat_kw` and with the tank capped at its setpoint, and with an end state put together from eight tracks by name. `_settle_horizon` (`optimizer.py:5914`) passes `end_price(...)`, `room_heat_kw` and its own `dhw_caps`; the solve record already carries the end (`optimizer.py:5180` on its build). Commit 5's surviving share would miss the page too. **Smallest change, what-if-page:** `settled_apart` takes two records' ends and calls the settlement's own builder of caps, prices and source price.
5. **#4658 prices the house's heat in the objective alone (seam-objective, commit 7 against its commit 5).** Under floor + 1 K at the day's median there; the settlement keeps the 25th percentile. One price again becomes two, for the house's own mass, and commit 5's test holds only "per kind of tank". **Smallest change, seam-objective:** the price is changed in the one function both ends read (the live review's F6 asks for that list in `heat_price.py`), or commit 7 says the settlement follows.
6. **Is the page's whole solve a background solve (quick-solve against what-if-page)?** Quick-solve lets a background solve start "when 60 times its last length has passed". What-if-page runs the whole answer, its second day and three ready positions "in the background". Read together, a 50 s solve comes once in 50 minutes and the lasting cost never arrives in a sitting. **Smallest change, quick-solve:** its table of who is rationed names the page's solves as a person's turn, or what-if-page says what the page shows instead. (The live review's 8 holds the rule against today's pacing.)
7. **Two designs differ from their plan lines, both say so themselves:** honest-saving has four parts where the plan names three; what-if-page shows no saving at the ready positions where the plan says honest-saving's. The edge what-if-page after honest-saving is then only the card file.

## Names and shapes all must share
| fact | one owner | who reads it |
|---|---|---|
| the home's currency | `currency.figure_currency` -> `coordinator.currency` | forms, plan, what-if; every `*_sek` key holds this currency, not SEK |
| worth of a SEK-sized unit | `currency.price_level` (exact) for the solver; `money_scale` (rounded, EUR = 1) bounds forms and the page's sliders: two tables until R13-PRICE-SOURCES | `OptimizationConfig.money_level`; `option_range` |
| comfort weight in force | `ComfortLearner.weight_in_force(learning)`, published by `_apply_comfort_weight` | `_solve_hubs`, the page's `tried` |
| what a plan spends | `OptimizationResult.predicted_cost` | `now`/`then`; the card never subtracts them |
| one plan against another | `optimizer.settled_apart` -> `more` (page); `price_tiles.monthly_deltas` (Plan tab, service without `preview`): two until R13-WHAT-IF-DAY-WARMTH | card, automations |
| heat left at the plan's end | `_refill_price` and one list of stores in `heat_price.py` | `_terminal_cost`, `_deferred_energy_cost`, `settled_apart` |
| heat left over a month | `ledger.build_savings_row` -> `stored_heat_sek`: the month's own paid price, uncapped on purpose; another fact than the line above | honest-saving's line and its cap |
| the reference house | `_compute_baseline_power`, stamped by `ledger.REFERENCE_BASIS` | plan, what-if, reference day, month row |
| the saving and its parts | `ledger.build_savings_row`: `cheaper_hours_sek`, `cooler_rooms_sek`, `stored_heat_sek`, `less_energy_sek`, `fuel_sek` | the card prints, sums nothing |
| a mean month | `price_tiles.MONTH_DAYS` 30.4, `MONTH_HOURS` | advisor, sensor, tiles |
| ceilings and reasons | `ceilings.fold` -> `SolveLimits.power_caps_extra`; those held in `OptimizationResult.ceilings_kw` | plan, what-if, `solve_lead.landed` |
| the plan in hand, cut to the first step | `SolveInputs.plan`, cut by the solver (quick-solve) | the page hands it in; `whatif.cut` goes (live review's 2) |
| starts side by side, in order under a budget | `lockstep.side_by_side`, `run_in_order` (speed build 5622f51bc1) | `_with_continuation` now, `_smoothed` and the quick solve later |

## An order in which nothing is built twice
`optimizer.py`: comfort-money, solve record, speed, hot-water step, quick-solve, seam-objective. `ledger.py`: honest-saving, then seam-objective's bump. `whatif.py` and `scratch_copies`: solve inputs, quick-solve, caps-and-floors, what-if-page. Built twice otherwise: the cut of the plan in hand; the settlement's inputs; the stage quick-solve keeps and seam-objective replaces.

## What each later builder must know
- What-if-page: `prototype.patch` calls `self._comfort_weight()`; comfort-money deleted it (built 6b675afc88: `weight_in_force`). Its answer also carries `settled`, each plan's own settlement, which the note refuses as the money shown.
- What-if-page: the second day is one more solve through the same limits. `ceilings.fold` counts the outside limit from the first step of whatever horizon it is given, so the present limit lands on tomorrow's first steps too (read, not run).
- Seam-objective: `_smoothed` calls `lockstep.side_by_side`; the budget's order is there and is not written again.
- Honest-saving: parts exist only for months on the basis in force; after finding 1's bump that is none until a month begins.

## Followed and found right
- Comfort-money's unit reaches plan and what-if through one field (`coordinator.py:4022` on its build); `comfort_sek` is energy at the reference's price, so no weight or level reaches the saving.
- Honest-saving's parts as built (`ledger.py:947` on 13a949ad93) carry the note's names; the month length has one owner.
- The carry "descent in SEK-sized money" is refused in both notes with the same figures; `settled_apart` names the result's tracks rightly.

## Unread
Build branches line by line; day-record's new field of `ledger.Piece`; stored keys of the three groups (x6's ground); zone groups in `settled_apart`.
