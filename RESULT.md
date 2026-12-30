INCOMPLETE: interim reading of 948da55b12ecec673ed78b4488912f4f82f06f70, lives still running

What is measured so far (paths under custom_components/heatpump_optimizer/):

1. **A servable hot-water need is refused over 0.02 K.** `dhw_charges.py`, `hold_to_the_hour`: a charge is refused when any later step ends more than 0.001 K further under its need. House 111 of the random houses (wood tank and heating tank, hot-water tank of its own, outlet limit 50 C) misses 4.59 K against 2.55 K in v11.3.5, in every price seed tried. The charge that would cure 3.5 K is refused because a step nine hours later ends 0.02 K lower. With the planner's own tolerance (`SHORTFALL_K`, 0.05 K) in that one line the house misses 0.35 K and pays 51.07, against 51.48 in v11.3.5. Tried: `out/cure_tolerance.diff`.
2. Six cells: 0 K missed. The two at 55 C: 0.10 K in one step, which full power does not cure either. The named checks are green by the code: they now compare with the same store at full power, and that bound is tight here.
3. Sub-step rate: 0 of 240 random houses get another count, 191 whole solves are equal in every bit and in steps.
4. Memories: 0 stale walks in 240 houses, edits in place included.
5. Objectives: every rise comes from a5c8231e20 and buys a missed bath hour (0.42 to 0.56 K at step 67), light_new, typical_slab and heavy_old included. With equal hot water the head's plan is as good as or better than main's, but for winter/tariff (+0.9 %).
6. light_new, typical_slab, heavy_old/winter: a5c8231e20 (its parent has 22fe976d3a's figures to the last digit). The house gets 0.13 kWh more hot water and no miss at the bath hour (was 0.56 K in one step, priced 2146) for 0.40, 0.40 and 0.35 of objective. With the head's hot water, 22fe976d3a's space plan scores 32.595, 87.834 and 175.653 against the head's 32.558, 87.834 and 175.600: not a dearer plan without gain.
7. settled-bend.patch is right: error of the heat given 0.51 kW (one zone) and 0.29 kW (two) in the median before, 0 after in 408 bent cases; 1818 straight cases unchanged. No other site leaves the bend out. It moves the reference only, never a plan.
8. shoulder/tariff+pv+cycle: not new. Main stops in the same basin (no space heat, 16.40 with a missed 0.28 K); its space plan under the head's hot water scores the head's 17.454 exactly. I agree with retiring the 0.9 verdict.
