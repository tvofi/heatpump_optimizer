Question: D0-s1-01 has no fix inside the replay CPU budget. Rule one of: (A) a raise of `tests/replay.py` COST_BUDGETS owner-2026-10-30-away cpu_ratio, so the DHW path's first space multi-start may carry the two thermostat-anchored low-energy seeds (price-ranked at 0.35x and 0.2x of the reference's energy: 7 starts against main's 5); or (B) D0-s1-01 recorded as an accepted residual of the multi-start, closed at main's five-start set.

Seat: fixer-r11-d0-solver-basins, group R11-D0-SOLVER-BASINS. Base measured: origin/main 0f62c9d2cc74fede129f514a484e58f5d0f5da92, Haswell (OPENBLAS_CORETYPE pinned by cloud-setup.sh). No production code written.

Refusing condition: the brief's precondition ("a sixth start costs about 2x per replay solve ... a fix needs a cheaper descent per added seed or a ruled raise first"). No raise is ruled. Every cheaper descent below failed to reach the winning basins.

## Reproduction at main (blocked-evidence/probe.py, output probe_main.txt)
Command: `PYTHONPATH=tests/hastub python3 blocked-evidence/probe.py .`. It records the DHW path's first `_multi_start_minimize` call with args (the #4174 `_seed_race` recorder) and refines each seed alone through the same function. Because the shared memo is evaluation-only, a set's result is the minimum over its seeds.
- winter_typical: shipped 88.534453 (winner prod3, the guess-energy 0.35x seed); thermostat 0.35x seed 87.776365, gap +0.758088. This equals the finder figure.
- winter_moderate: shipped 107.087218 (prod2, half headroom); thermostat 0.2x seed 106.856303, gap +0.230915. This equals the finder figure.
- Null control, flat two-zone: no thermostat seed beats the shipped plan (best +0.118517, `ref`). The guess-energy 0.2x seed reaches -0.173058 there, a basin the D0-s1-01 challenger does not hold either.
- The winner differs per cell: winter_typical refrank0.35, winter_moderate refrank0.2, flat prod1, flat-48h prod2, combi prod4, priced-stops prod1, wood-coil prod4. A set passes the D0-s1-01 challenger check only if it holds every winning seed, which is two added starts.

## Cheaper descent per added seed: measured, none found
1. Truncated-descent screening (blocked-evidence/screen.py, screen_main.txt; 5 of 8 cells finished before the stop). Run all 10 seeds K L-BFGS-B iterations, then fully refine the top 3 or 5 from the moved points. The short ranking does not predict the final basin. winter_moderate: +0.023 to +0.167 above the shipped plan at every K in {5,10,20}. flat: +0.061 to +0.361. CPU is 1.0-5.7 s against the production call's 0.7-2.7 s. winter_typical K=5 reaches -0.760, but by restart luck: at K=10 and K=20 it reaches -0.342 and -0.017/-0.162.
2. Iterated polish (blocked-evidence/conv.py, conv_main.txt). Each start stops on `CONVERGENCE: RELATIVE REDUCTION` after 13-41 iterations, and further restarts keep falling. Polishing to a fixed point takes the shipped winter_typical seed from 88.5345 to 88.3724 (-0.162 of the -0.758 gap) and closes nothing at winter_moderate (prod2 107.0872 -> 107.0631, against 106.8563). The descent stops early, but polishing alone does not reach the thermostat seeds' basins.

## The other two carries
- 4692015b (flat-fee null control): latent at main's set, per the carry. Its basin comes from the same seed set, so it is decided with the question above. Not re-measured.
- 476fc3b1 (`warm` winter_moderate residual; coordinator summer_negative/coord_all_features +0.4400 stage): #4174's body names no instrument for either. Both were measured on the B seed set, which is not on main. Proposed disposition: drop under (B). Under (A), re-measure at the raised set.

## Class enumeration (brief's command)
`grep -n -E "_starts|seed|multi_start|basin" custom_components/heatpump_optimizer/optimizer.py` at 0f62c9d2cc returns the space-only `_space_only_starts` set, the DHW `_solve_space` inline set, `_cap_tighten_starts` and `_warm_start_starts`. No seam is changed by this stop.
