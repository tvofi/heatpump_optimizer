INCOMPLETE: interim reading of 948da55b12ecec673ed78b4488912f4f82f06f70, lives still running

What is measured so far (paths under custom_components/heatpump_optimizer/):

1. **A servable hot-water need is refused over 0.02 K.** `dhw_charges.py`, `hold_to_the_hour`: a charge is refused when any later step ends more than 0.001 K further under its need. House 111 of the random houses (wood tank and heating tank, hot-water tank of its own, outlet limit 50 C) misses 4.59 K against 2.55 K in v11.3.5, in every price seed tried. The charge that would cure 3.5 K is refused because a step nine hours later ends 0.02 K lower. With the planner's own tolerance (`SHORTFALL_K`, 0.05 K) in that one line the house misses 0.35 K and pays 51.07, against 51.48 in v11.3.5. Tried: `out/cure_tolerance.diff`.
2. Six cells: 0 K missed. The two at 55 C: 0.10 K in one step, which full power does not cure either. The named checks are green by the code: they now compare with the same store at full power, and that bound is tight here.
3. Sub-step rate: 0 of 240 random houses get another count, 191 whole solves are equal in every bit and in steps.
4. Memories: 0 stale walks in 240 houses, edits in place included.
5. Objectives: every rise comes from a5c8231e20 and buys a missed bath hour (0.42 to 0.56 K at step 67), light_new, typical_slab and heavy_old included. With equal hot water the head's plan is as good as or better than main's, but for winter/tariff (+0.9 %).
