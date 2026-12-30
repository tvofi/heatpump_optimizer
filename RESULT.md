COMPLETE. brc-tests-last: every script runs to its last line; 13 of 15 green, two red for the frozen program: optimality (1 of 116) and structure (+3 lines)

Code: 4fed66ae6f6611963f663709678ae1833100a6ca on refs/heads/handoff-wip/r12-brc-tests-last, eight commits on 948da55b12, files under tests/ only. No claim file touched.

## Whole runs

Python 3.14.7, one BLAS thread, OPENBLAS_CORETYPE=Haswell. features and entities on 4fed66ae6f. The others on b68290cbdb: after it only
tests/features.py and mutation-ledger rows changed.

    features rc=0 1279s ALL 6433 FEATURE CHECKS PASSED
    entities rc=0 1399s ALL 3495 ENTITY CHECKS PASSED
    features_actuation rc=0 216s ALL 738 FEATURE CHECKS (ACTUATION SEAM) PASSED
    features_surface rc=0 111s ALL 1474 FEATURE CHECKS (surface) PASSED
    features_inputs rc=0 44s ALL 391 FEATURE CHECKS (inputs) PASSED
    config_flow_steps rc=0 58s ALL 1445 checks PASSED
    optimality rc=1 177s 1 of 116 OPTIMALITY CHECKS FAILED
    guard_pins rc=0 27s ALL 1095 GUARD PIN CHECKS PASSED
    generality_matrix rc=0 18s RESULT generality_matrix rows=73 passed=73 failed=0 accepted=11 expected_refused=62 levels=240/240 pairs=28425/28425 missing_levels=0 missing_pairs=0 horizon_h=1 step_min=60 elapsed_s=16.94
    physics_metamorphic rc=0 8s ALL 38 PHYSICS METAMORPHIC ORACLES PASSED
    typing_ruler rc=0 24s ALL 12 typing-ruler source checks PASSED
    structure rc=1 42s message: main's history keeps it and never a pull-request body.
    features_model rc=0 395s ALL 1190 FEATURE CHECKS (MODEL SEAM) PASSED
    features_plan rc=0 1153s ALL 689 FEATURE CHECKS (PLAN SEAM) PASSED
    features_dhw rc=0 98s ALL 211 FEATURE CHECKS (DHW SEAM) PASSED

## What stays red, both in the frozen program

1. **optimality, `dhw|one|winter_narrow|shoulder`:** the plan stands 0.1468 % above the best the ladder finds, limit 0.1 %.
   - 0.0278 of 18.9314 in the objective, 0.023 SEK a day of it money. The same on Haswell, SkylakeX and Prescott.
   - 0.0000 % at 7f44d775a5, first red at da370ea4b4 (hot water held to the hour in every solve). At the merge base the cell stood at 0.2392 % and passed as a claimed cell.
   - I did not give the cell a limit of its own: that loosens a check, and the gap is the program's. The new plan is still cheaper than the old one (18.931 against 19.050).
   - Carry: R12-ONE-ENGINE
2. **structure, module_excess_loc 16696 against 16693:** pump_arbiter.py +6 (7f44d775a5), dhw_planner.py -3 net.
   - Item 7 is therefore not done: `--record` refuses the whole table while one row is worse. Waiting to be recorded downward: class_excess_loc 14010 (14013), methods_over_150 7 (8).
   - Record once the seat that has these three lines is done.
   - Carry: R12-ONE-ENGINE

## The items

1. **Scripts that stopped.** harness.SEPARATE_TANK takes the three fields from the real ThermalParameters; every stand-in the arbiter reads adds it.
   features_plan, features_inputs and features run to the end. features stopped twice (near 65771, then at 65892); seven more stand-ins in features.py had the same gap.
   A second run with a probe in pump_arbiter that logs every missing field logged none. guard_pins no longer stopped at 948da55b12.
   - Behind the stops: features_plan and features_inputs no red. features 4 red of 6433, all of them before the stop and all from da370ea4b4 (logs/features-before-cure.log):
     - coil off, 7.082905 kWh: the old plan reached 54.44 of the 55 C due at the evening window. Now 7.209834 kWh, and the check asks for no miss.
     - three mutation checks (floor repair, whole-tail bound twice): hold_to_the_hour now cures the planted faults too. Each has a case of its own where the
       fault alone still breaks the plan, and also asks that the shipped repair is clean there. With the fault not planted all three are red.
       The thinnest margin is the last: 0.61 C against a bar of 0.5 C, on one BLAS kernel.
   - entities, 3 red, cured: the two probe reads of pump_arbiter._effective are listed with their reason; two spans moved to their home file, no check changed.
2. **el core:** the pin, not the program. e9e40a3857 put back an exactly singular matrix that 385c07a030 had replaced, so the first estimate was the BLAS kernel's:
   red on SkylakeX, green on Haswell. With the solvable input it is green on Haswell, SkylakeX, Prescott and Sandybridge, and red with the guard's bound changed or the guard removed.
3. **Finding F:** the published target on a combi store is held to inlet + (45 + 4 - inlet) / 0.85, to the store's maximum where lower, and to the user's number on a separate tank.
   With `published_plan.py:204` put back to the user's number the check is red.
4. **Finding D:** the six cells without an outlet limit must ship a breach of exactly 0 again, and do.
   - No plan without a miss exists under 55 C: the least is 0.084 K at the step of the need, full power leaves 0.105 K, the plan 0.102 K. There the check keeps the bound of full power.
   - Not done: the least itself as the bound. It would be red (254.87 against 209.98 in the priced miss), for 0.018 K.
   - Carry: dismissed: 0.018 K at the tank is no hot water anyone misses
5. **anc_ok:** dropped with its set-up. _start_anchor is gone since a5b4956115. Its one false clause wanted an unvalved buffer to stand at 40.0 C; it loses
   standing heat since c04937a6c2. That loss and the cycle's cap are pinned elsewhere in the file.
6. **Ledger:** 8 stale rows out, 102 observed kills in (guard_pins 59, config_flow_steps 19, validate 17, features_dhw 7).
   - 66 sites new against the merge base survive every driver tried: zone_physics 47, valve_store 10, thermal_model 6, sysid 3. So `mutation_table.py --scope changed`
     still refuses. List with the drivers each survived: logs/remaining_unpinned.txt. They need a check or a triage.
   - Carry: R12-ONE-ENGINE
7. See the structure red above.

## Not covered

- The gate (`run.sh`), stress.py, goldens and drift, and the merge with main.
- Each script whole on the SkylakeX kernel; only guard_pins was, before the el core cure.
- dst_checks is red bare (8 of 162) and green with HASTUB_TZ=Europe/Stockholm, which features.py sets when it runs it: this is the eight of the early review.
- Helpers ran measurements and drafted edits; the judgements are this seat's.
