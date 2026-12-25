# R12 special-case audit, part A1: solver and price

Range: v11.0.0 (`8178ae9f`) to v11.1.0 (`638ef80f`), product code of part A1. Nothing in the product was changed.

**Result: 383 items examined of 383 in the census, in 58 mechanisms. Keep 225 items (34 mechanisms), merge 109 (11), remove 31 (11), unproven 18 (2).** A further 97 items only moved from another place in the package; they are in `census.tsv` and are not judged.

The range is mostly sound. The one real thicket is the pump with a part-load derate: five mechanisms and six tests of the derate, of which three earn their place, one does harm and one is copied. The capacity tariff has two rules for one question.

## In, out and the null

`in` is the released code, `out` is the same code with the item taken out, `null` is the released code run again. The figure is the solver's objective plus the price of missed hot water, on the row the item moves most, averaged over up to three price draws (noise of 0.1 %). The null moved 0 plans in every pair. Its CPU ratio ranged from 0.70 to 1.41 over 292 pairs, so CPU time under that spread says nothing.

| item| rows, solves| plans moved| row moved most| in| out| null| mean of rows, out| verdict| 
|---|---|---|---|---|---|---|---|---|
|M05 no_serve_solved|12, 36|18|winter_two_zone_dhw+part3legs|127.80|143.85|127.80|+1.18 %|KEEP|
|M05b serve_one_round|12, 36|0|winter_single_dhw+legs|1759.85|1759.85|1759.85|+0.00 %|REMOVE|
|M07 no_beside|8, 24|21|shoulder_two_zone+part3legs|11.78|859.80|11.78|+2551.64 %|KEEP|
|M08 lp_unmapped|8, 24|18|winter_single_dhw+part3|798.80|97.48|798.80|-10.93 %|REMOVE|
|M09 rank_at_walk|8, 24|4|shoulder_two_zone+part3legs|11.78|773.12|11.78|+1315.43 %|KEEP|
|M10 no_shared_replan|8, 24|11|shoulder_two_zone+part3legs|11.78|1012.45|11.78|+2229.19 %|KEEP|
|M01 winner_only|24, 72|24|shoulder_two_zone+tariff_cycle|56.09|56.62|56.09|+0.06 %|REMOVE|
|M03 no_free_batch|30, 72|6|winter_two_zone_no_dhw+out40|78.04|78.40|78.04|+0.02 %|REMOVE|
|M29 no_today_floor|4, 12|12|winter_two_zone_dhw+today|2257.40|2345.03|2257.40|+2.01 %|KEEP|
|M31 exact_score|15, 45|37|shoulder_two_zone+tariff|1789.33|1790.08|1789.33|+0.07 %|MERGE|
|M32 descent_plateau|15, 45|15|shoulder_two_zone+tariff_cycle|56.09|55.79|56.09|-0.02 %|MERGE|
|M15 no_midway_cop|46, 138|0|winter_two_zone_dhw|2238.60|2238.60|2238.60|+0.00 %|REMOVE|
|M06 no_leg_tolerance|12, 36|1|shoulder_two_zone+legs_min|1260.43|1260.42|1260.43|-0.00 %|KEEP|
|M22 no_coil_debit|9, 9|0|wood_coil|2172.71|2172.71|2172.71|+0.00 %|REMOVE|
|M13 no_continuation|42, 42|3|wood_two_tank+out50|77.86|78.33|77.86|+0.02 %|KEEP|
|M07 gates derate_gates_off|12, 36|0|winter_single_dhw|2220.15|2220.15|2220.15|+0.00 %|see text|
|planted planted_branch|7, 21|0|wood_two_tank|90.25|90.25|90.25|+0.00 %|see text|

`M07 gates` always carries the space draw, also at derate 0: nothing moves, so the derate test in `beside_series` and two of its copies are not needed. A large relative figure in the M07, M09 and M10 rows is hot water missed, priced at the shortfall price; the coldest tank is 4.8 to 4.9 K colder without M07 or M10.

M31 and M32 change what a descent or a score is computed on, so their figures mix a small change of scale with the change of plan.

## The ten heaviest

| item | what was measured | verdict |
|---|---|---|
| M07 hot water sized beside its step's heating draw | out: 21 of 24 plans move, tank up to 4.83 K colder | KEEP |
| M10 shared steps re-plan hot water | out: tank up to 4.91 K colder | KEEP |
| M05 a heating draw no leg serves is not planned | out: +7 to +21 % on the derated two-zone house, +0.6 % without a derate | KEEP |
| M09 arms ranked on hot water at its own draw | out: running cost +13.7 to +14.4 % in the shoulder two-zone house, in all three draws | KEEP |
| M29 today's billed peak shields today's windows | out: objective +2.0 % mean, energy cost +1 to +19 % | KEEP |
| M08 headroom mapped through the derate (D2-s2-05) | out: `winter_single_dhw` at derate 0.3 goes from 798.80 to 97.48, its tank 0.7 K warmer; at most 0.32 % worse elsewhere, though the lowest tank temperature on the rows with commanded legs falls by up to 2.19 K, so a fixer should check the hot-water windows there | REMOVE |
| M04 descent memo | 0.51 s of 193.66 s saved over 52 rows (0.26 %), no plan moves | REMOVE |
| M03 descents with the supply ceiling lifted first (#4859) | 30 rows at five ceilings: mean 0.02 %, best row 0.73 %, worst -0.44 % | REMOVE |
| M01 every descent end is a candidate | mean 0.06 %; +2.50, +0.33 and 0.00 % on the row it was built for | REMOVE |
| M31 and M32 two smoothings of the peak | tie blend out: +0.07 % mean; smooth descents out: -0.02 % mean | MERGE into one |

## Proposed work, one fixer per group

Lines marked `measured` are from a patch in `patches/`; the others are counted from the item's own lines.

| group | what | saves |
|---|---|---|
| G1 solver leftovers | remove the descent memo (M04) and the second and third re-solve rounds (M05b): `patches/removal-memo-rounds.patch` | 41 lines, measured |
| G2 descents | remove the lifted-ceiling descent (M03), the many ends (M01) and the midpoint price (M15) | about 40 lines, 9 branches |
| G3 part-load derate | remove the program's headroom mapping (M08) and the planner's coil limit that never binds (M22); drop the derate test in `beside_series`, `_combi_flux_exchange.short` and the ranking (M11) | about 10 lines, 5 branches |
| G4 capacity tariff | one smoothing: smooth in the descents, exact in the score; the tie blend goes (M31, M32) | about 25 lines, 4 branches |
| G5 grid fee | the mean of the point fee over the interval's minutes replaces `coverage` and its two helpers (M35); `settled_fee` goes (M36) | about 47 lines, 17 branches |
| G6 dead guards | `patches/removal-small-guards.patch` (M26, M30, M36, M50) | 7 lines, measured |
| G7 manual pins | `apply_fixed_pin` writes the duty into the row; `space_held` and `fixed_duty` go (M46b) | about 14 lines, 7 branches |
| G8 one owner each | the buffer predicate as a property (M14); breach causes on padded caps with one tolerance (M40, M41); scenario rows judged once (M55); the ledger's own fee rule (M57); one `entity kept` helper (M52) | about 25 lines, 12 branches |

G5's rule was tested against the present one on 6000 random intervals over both clock changes: the largest difference is 3.2e-15 SEK/kWh. It costs 0.1 to 0.2 ms a call against 0.01 to 0.02 ms.

The two patches together change the architecture score by 0.0000. No other group was scored.

**What the tests say.** With G1 applied, `features_model` passes; `features_plan` fails 2 checks and `features_surface` 3, all of which pin the memo or the count of three rounds. With G6 applied, `features_cycle` passes `features_plan` fails 1 check, on the removed bool test; `guard_pins` fails 2 of 656, both on the removed guards; `features_surface` stops at a check that asks for the target unit `bar`, which no caller uses. No user loses anything by those checks going.

## Unproven

| item | why | command |
|---|---|---|
| M16 why an idle step is idle (9 items) | display text; it moves no plan, so no 0018 term reads it | `PYTHONPATH=tests/hastub:. python3 tests/features_plan.py`, then compare the reasons in the golden rows with the older classifier |
| M56 heat covered by the sun keeps its export price (9 items) | the effect needs a ledger with solar cells and a backfill, which the solver bench does not build | `PYTHONPATH=tests/hastub:. python3 tests/features_surface.py` with `_pre_covered` returning zeros |

## Controls

- Five items believed sound passed the same bar: M05, M07, M10, M29 (figures above) and M18, the start-gap debit. Without M18 the published saving goes from 45.3 to 61.7 % after a warm start and from 25.1 to -9.9 % after a cold one.
- A needless branch was planted (one more solver iteration for houses with a wood tank). It moved 0 plans in 21 solves and comes out as REMOVE.

## Limits

- No golden row has a combi store, a part-load derate, commanded legs or an outlet ceiling. Those rows were built for this audit by changing one setting of a golden row.
- KEEP and MERGE for items outside the solver bench (services, text, parsing, scenario savings) rest on reading the code and on small direct tests, not on a bench. M24 was measured directly: one price row at -1000 costs 5.4 % more and publishes -1469 SEK a day.
- Items marked `carrier` are functions or classes whose only change is an item inside them or a signature. They have no rule of their own to judge.
- M13 was read as added by the census, but its body already stood in the solver at v11.0.0.
- G2 to G5, G7 and G8 were tested one item at a time, never together. G4's combination is the measured `exact_score` arm. The replacement in G7 and G8 was not written.
- Each solver arm replaces a function in the running program; only G1 and G6 were tried as edits of the source.

## Also seen, not from this range

- **A combi store is planned beyond the pump's maximum.** With `dhw_combi_tank_enabled` on a 750 l valved store and a 6 kW pump, the plan asks for 10.74 kW (heating 5.94, hot water 4.80), over the maximum in 37 of 96 steps, and reports `optimal`. The tank falls to 31.5 C against a floor of 45 C. The same store without the setting stays at 6.00 kW. v11.0.0 and v11.1.0, which is also main at `638ef80f`, give the same figures. Command: `python3 combi_peak.py`; logs `combi-peak*.log`.
- The golden row `flat_prices` publishes a saving of 20 %. Decision 0018 puts a saving on a flat price at zero. The cause was not examined.
- `series_error`, the form's price check, reads the entity without the VAT, surcharge and currency the cycle uses.

## Run it again

From a tree at `638ef80f`, with `OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub:.`:

    python3 -I census.py <base tree> <head tree>          # 383 items added or changed, 97 moved
    python3 bench5.py out.tsv <arm,arm> serving 3         # any arm of ARMS over the rows it serves
    python3 effects.py logs                               # the figures above
    python3 memo_count.py; python3 unit_effects.py; python3 start_gap.py; python3 coil_binds.py; python3 combi_peak.py
