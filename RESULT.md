Fix review: changes needed 948da55b12ecec673ed78b4488912f4f82f06f70

Production code only (`git diff d3371c25c8 948da55b12 -- custom_components`); tests, claims and documents are the other seat's (ebaa067aff). Paths are under `custom_components/heatpump_optimizer/`. x86_64, OpenBLAS Haswell, one thread. v11.3.5 (a5b4956115) and main (dfbf802919) have the same production code, so "main" below is both. One finding blocks. It is one line, and that line was tried.

## Findings, worst first

**1. BLOCKS. A charge that serves hot water is refused because another hour, many hours later, ends 0.02 K lower.** `dhw_charges.py`, `hold_to_the_hour`: `np.all(left <= short + 1e-3)`.
- House 111 of the random houses: wood tank and heating tank, hot-water tank of its own (300 l), pump outlet 50 C. It misses 4.59 K (half-hour steps) where v11.3.5 misses 2.55. Three price seeds give the same. Money 49.31 against 51.48.
- Mechanism, traced (`out/hold_111.txt`): a block at step 13 would take the miss from 4.6 to about 1.1 K. It is refused because step 31, nine hours later, ends 0.02 K further under. The tank could serve: a plan inside the same limits misses 0.36 K.
- Why now: the stall guard of a5c8231e20 takes back charges that did not help one step. In main such leftovers happened to serve the next ones. Without the guard this head misses 1.86 K here.
- House 174 (layered combi store, outlet 55 C, 80 l) has the same refusal: 57.3 K missed, and a refused block would cure 19.5 K.
- Smallest repair, tried (`out/cure_tolerance.diff`): the planner's own dead band, `SHORTFALL_K` (0.05 K), in place of `1e-3`. House 111: 0.35 K, money 51.07. House 174: 37.7 K. Over 171 houses (95 that miss something, 76 with a tank of their own): 10 miss less, none misses more, no colder room, no more time.
- Open for the building seat: several accepted charges can each cost 0.05 K. The sum rule beside it still demands that the total shrinks.
- Carry: R12-ONE-ENGINE

**2. Note. `valve_store._settled_groups` leaves out the emitters' bend; `settled-bend.patch` (3946b0024e) is right.**
- Heat it says the circuits get, against the circuits' own law at the temperatures it returns: off by 0.51 kW (one zone) and 0.29 kW (two zones) in the median. With the patch 0 in all 408 bent cases, so 40 passes suffice. 1818 straight cases keep a zero error.
- No other place leaves it out: `_valve_draw_circuits`, `circuit_heat`, `_nzone_top_equilibrium`, the batch walk and `emitters.py` all pass `bend` on.
- It feeds the thermostat reference only (`optimizer._thermostat_held_state`), so the published comparison, never a plan. The patch's pin did not apply to this head's `guard_pins.py`; I tested the production half.
- Carry: R12-ONE-ENGINE

**3. Note. Long solves on small stores behind a low outlet got longer.** Against the preview with the earlier patch 905afe72cb, houses 178 and 167 (combi, planned) take 3.0 and 2.5 times the simulated steps. Special-day row "two days" takes 84 to 108 s of CPU against 28 to 32 s on main, which leaves that store 238 K h short.
- Carry: R12-ONE-ENGINE

**4. Note. House 40 (wood tank, tank-in-tank store, 36 h) stays at 6.05 K.** The greatest charging the limits allow, block by block, misses 9.44, so the plan is not careless. Main counts 1.00 K on another store model; the two figures are not one yardstick.
- Carry: dismissed: tipping between solves, as in 112289907c

## The six questions

**1. Hot water to the hour.** The six cells: 0 K missed. The two at 55 C: 0.10 K in one step, because the pump tops out at 54.9 C; full power misses the same (`out/parts/cells_head.0`). A free search found no plan without that miss.
- The two red checks, "that house's hot water stays served" and "a day whose every price is 0", are green by both. The code took the breaches down (2653 to 246 and so on, 112289907c), and the check no longer asks for 0 but for no more than the same store at full power in every step. I accept that bound: it is what the store can do.
- Is a servable need missed? Yes, finding 1.

**2. Sub-step rate.** None of the 240 random houses gets another count; the most is 5. 191 whole solves with hot water are equal in every bit and every simulated step under both rates, so no house is slower by a tenth. With every room and slab at a fifth of its mass 1 of 240 changes; at three hundredths 19 of 120, and those walks take 1.4 to 3.4 times as long and were wrong by up to 1.4 K before. 3877 sub-steps need a room of 0.01 kWh/K: no real house.

**3. Memories.** 0 stale walks in 240 houses, each walked by one model through 15 to 18 changes, the defrost table and the hourly gains edited in place included (106 houses were stale at ba0c4087f6). Lone steps equal the batch to 2e-14 K. The horizon memory is emptied at 16 entries.

**4. 2021c46d9f** (3a12b9a971 here): 147 solves before and after it, 0 differ. By reading too: with no candidate the loop runs zero times and the same two statements follow.

**5. Lives of four days** (`out/lives_table.md`; end heat counted, a plant that takes nothing from the tree). Net money for four days, head against v11.3.5:

| house | -10 C | 2 C | 7 C | K h of tap under 45 C, head / v11.3.5 |
|---|---|---|---|---|
| field, layered (the known installation) | 175.8 / 278.8 | 84.9 / 130.0 | 63.9 / 87.9 | 0.04 at most / 0.00 |
| uniform | 224.9 / 281.0 (a) | 126.6 / 129.8 | 76.1 / 86.9 (a) | 0.07 at most / 0.00 |
| tank in tank | 177.7 / 276.3 (a) | 87.7 / 127.2 (b) | 63.8 / 90.7 (a) | 0.10 at most / 0.00 |
| separate tank | 162.9 / 165.0 | 73.7 / 76.6 | 47.5 / 48.3 | 6.87 / 7.83, 7.14 / 8.68, 6.58 / 6.58 |
| no tank | 149.2 / 149.4 | 67.9 / 68.1 | 43.2 / 43.3 | none |
| buffer, no hot water | not run | 58.0 / 57.7 | not run | none |

(a) main's life from ec9226ade3, four times its figure a day; same harness, same seed, same production code. (b) main's life here, and the uniform one at 2 C, are the files of ec9226ade3.
- No room under 20 C by day or 19.5 C by night, none over 23 C, in any life. No house is worse beyond the 5 % a price seed moves; the only dearer one is "buffer, no hot water", 0.5 %.
- **Which house kinds miss more hot water than in v11.3.5? Of 130 random houses with a tank of their own only house 111,** finding 1's: wood tank, own hot-water tank, outlet 50 C. 68 miss less; 1690 to 687 K in all (`out/tank_v1135_head.txt`). With the repair none of the 100 houses run misses more. One house (474, prices below zero, outlet 50) has an objective 0.25 higher without missing less; its bill is lower (-4.91 against -2.56), so no money is lost.
- The special-day rows 114 and 120 of 8733f482 are the combi house behind valve_upper_direct_slab. 208 and 238 K h are the figures of v11.3.5's store. This head misses 0.02 K h at most in both, with no cold room, for less money.

**6. Worse objectives.** The rise that the a5c8231e20 commit makes always buys hot water; the objective leaves the priced miss out.

| scenario | main | head | missed by main | main's space plan under the head's hot water |
|---|---|---|---|---|
| winter/cycle, +pv | 91.06 | 92.55 | 0.44 K at step 67 | 92.58 |
| winter_extreme/2z/dhw | 131.36 | 132.64 | 0.42 K | 132.99 |
| winter/tariff, +pv | 153.24 | 154.82 | 0.56 K | 153.39 |
| light_new/winter | 32.25 | 32.56 | 0.56 K | 32.60 |
| typical_slab/winter | 87.45 | 87.83 | 0.56 K | 87.83 |
| heavy_old/winter | 175.23 | 175.60 | 0.56 K | 175.66 |

- light_new, typical_slab and heavy_old: a5c8231e20, its parent still has 22fe976d3a's figures. The house gets 0.13 kWh more hot water and no miss at the bath hour, for 0.35 to 0.40 of objective. 22fe976d3a's own space plan would not be cheaper under that hot water. Not a dearer plan without gain.
- **winter/tariff +0.9 % is one draw.** Over 12 price days moved by up to a thousandth the head is 0.49 dearer in the mean (-1.01 to +2.11), and 0.36 of that is the hot water: 0.08 % is left. No loss.
- shoulder/1z/space: same objective (5.731), 910 against 536 evaluations, 1.0 against 0.7 s. No loss.
- shoulder/tariff+pv+cycle: not new. Main stops in the same basin (16.40, no space heat, 0.28 K missed); its space plan under the head's hot water scores the head's 17.454. It does not explain the winter rows. I agree with retiring the 0.9 verdict.

## Not covered
- A second price seed of the lives, and a life of "buffer, no hot water" at -10 and 7 C.
- Random houses with a combi store against v11.3.5: my generator states the store in the new form, which v11.3.5 does not read. The lives and the special-day rows compare those.
- One very long random house (31, 36 h, prices below zero), stopped after 18 minutes for five solves; it was as long on main in 112289907c.
- Whole test files, mutation table, claims, archscore, `carry_audit.py`: not run here.
- Harnesses are this review's, or grown from ec9226ade3 and 112289907c; `d12_no_worse` is 8733f482's.
