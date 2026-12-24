Fix review: blocked eacf481480c9ceb4c180f974d36d928c75da4b25 repository-checks-red: tests/backtest.py, a 750 L house saves less on a typical winter day than its own check demands, and the solver ships a plan its own objective scores as worse

pending-ci: gate

Reviewed: the group's one commit on a1a4c839 (#4871), against ADR-R12-052, the roster brief and the draft body.

## Blocking

**`tests/backtest.py`, "storage pays where the spread is wide", is red on this head and green on its base.** The figures are the body's; I read the check and did not run it. The gain over the flat null is 0.959 SEK a day against 1.0 on Haswell, where the base has 1.821, and it is below 1.0 on all four kernels (0.543 to 0.959, base 1.254 to 1.821).

- The flat null's rise (+0.40) is wanted: the tank is no longer charged where nothing can be saved.
- The typical day's fall (2.443 to 1.982) is not. This head's own objective scores the base's plan 104.2194 and the shipped one 104.3949, so the price is right and the solver misses the better plan. The house would pay for that.
- So the check should not be re-based: it sees a real loss. The order I propose: merge the new head of #4871, which holds the changed solver of 1a9285d3, and measure again. If it is still red, repair the starts in general, judged on every kernel and on other houses than this one. Which group does that is the orchestrator's ruling.

  Carry: #4871

## What holds

- **Tank price.** `tank_pricing.py`, the plan's own script, grid of 18 fixed charges at a flat price: the settlement credits 8 of 18 above cost at a1a4c839 (worst +1.904) and 0 of 18 here (best -0.534). This head's figure equals the script's span column within 0.001.
- The span price equals a fine quadrature of 1 / `marginal_cop` within 0.04 % over 16 spans, warming and cooling.
- **Scalar and batch terminal cost are bit-equal**: 320 of 320 random end states, one and two floors, four outdoor temperatures.
- Null: with the flow COP off, the tank's COP equals the plain curve, so the old single-sum path runs.
- **Held state** (`ev/held_state.py`): 60 random houses over valve, slab shunt, weather, sun, radiator share and pump size. One-floor houses: bit for bit the level state, all of them. Two-floor houses that need heat stay where they start within 0.0001 K over 1.25 h, but for the two below.
- **Plans do not move through the held state**: by reading, both solve paths take their starts from `_start_anchor`, and the booked reference reaches only costs and the settlement. The held-start what-if moves, as the body says.
- `REFERENCE_BASIS` goes up once, 5 to 6.

## Merge

- Clean with a1a4c839's successor 7c4039cb, apart from the claim file, which the driver settles.
- With main 29be5a78 and 0437a8e4: `optimizer.py`. With 1a9285d3: `optimizer.py` in five places and `tests/features_plan.py`, where both sides append. Two of the five are this group's to get right: `refill` and `_bought_back` now also take the plain heat (`deficit + buffer_deficit`, `stored_gap`), so the span's electricity goes in as the first argument and the heat as the second.

## Not run

- `tests/backtest.py`, `tests/physics_metamorphic.py`, `tests/features_plan.py`, `tests/features.py`, `tests/optimality.py`, `tests/env_drift.py`, `tests/stress.py`, `tests/structure.py`, the closures and every mutant. pending-ci: gate

## Findings

- Note: near zero need the reference still jumps. Two houses at 17 C outdoors in thin sun need 0.01 kW, keep level floors and drift 0.13 and 0.15 K in 1.25 h. Small, and the base does it everywhere. Carry: dismissed: about a hundredth of a kilowatt is at stake
- Note: the two-floor flat-price saving of -0.60 from the settlement's caps is explained and stays under a strict expected failure. Carry: R12-NZONE-SOLVER
