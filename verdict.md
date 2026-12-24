Fix review: merge ff18f69f20afd4e04d86dd5a0dbf437a42403f97

pending-ci: gate

Cheaper peak-charge bisection for batch B. Judged at ff18f69f, the live head. Beside batch B's final head 37ae88a3 it holds `tariff.py` and `tests/guard_pins.py` alone, and both are the same bytes as at 31ffeb27, the first head of this branch. The merge added nothing by hand.

**The plans are the same to the bit. The saving is real but small on my machine: about 6 to 8 % of the scenario's solve, not the 53 to 58 % of extra time the change is said to take back.** The number has to be shown before anyone writes it down.

## Same plans

Every charge the solver asks for was computed by both versions in the same run and compared byte for byte, input included (ev/calls.py). A plan can only move through such a charge.

| what was solved | batched charges | rows | differing |
|---|---|---|---|
| the 8 stress scenarios with a peak tariff | 10,926 | 1,052,831 | 0 |
| the 5 golden scenarios that ask for one | 3,287 | 282,094 | 0 |
| 13,500 made-up tables: gradients, ties, spreads of 15 decades, not-a-number and infinite values, signed zeros | 13,500 | 360,101 | 0 |

- The scalar's weights, 7,574 arrays in those solves, do not differ either.
- The other 45 golden scenarios ask for no such charge, nor do the 46 stress scenarios without a peak tariff and my combi ceilings: the changed functions have no caller outside the peak charge.
- winter/tariff+cycle solved whole in both trees gives the same plan hash and the objective 154.17220125943555.
- Production between ac9c9d8b and 37ae88a3 differs in the climate, switch, config-flow and entity files only, so one reading serves both bases.

**No value outlives its use.** That was the fault in the tank-credit group tonight. The function keeps nothing between calls. Its bracket is built from this call's rows, and each row's ends are checked on that row before they decide a midpoint: an end that does not read clear is no end. The margin of 2e-6 stands over the stop of 1e-6, so a skipped midpoint can neither have stopped the bisection nor taken the other side. A row already stopped blocks both shortcuts.

## What it saves

winter/tariff+cycle here, processor time, base against head in turn: 8.34 and 8.63 s against 8.27 and 8.16 s. Inside the solve the batched top-k takes 1.85 and 1.95 s at the base and 1.29 and 1.24 s here, of 8.2 to 9.2 s (ev/time.txt). So even at no cost at all this function could not give back half of the solve on this machine. The cloud machine may read otherwise. No body is on origin yet; it owes that reading, against main and against batch B.

## Notes

- The new pin catches six of the eight faults I planted. One of the two it passes is no fault: a stopped row stops again. The other is one: the lower end taken without its check. It changes the answer in 75 of 400 random tables and in none of the pin's own. A table whose first row lies 3 kW above the others shows it. One more row in `_mts_pin_bisection_reads` closes that. Carry: R12-NZONE-SOLVER
- Batch D holds another version of `tariff.py` (M3's shared guard and excess rule). The two touch different functions; join this one after M3. Carry: R12-NZONE-SOLVER

## Not run

`tests/stress.py`, `tests/guard_pins.py` as a script, `tests/features.py`, `tests/entities.py`, `tests/structure.py`, the golden comparison and the mutants. Whether batch B's red on this scenario's cost budget goes green is for the cloud to show.
