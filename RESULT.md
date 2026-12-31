INCOMPLETE: the fix is whole and tested, and the first price seed is read; price seeds 2 and 3 and the three-zone houses are still running

Fix: refs/heads/handoff-wip/r12-brc-hot-water-hold at cf0a003d5423ac22519ba3fce68712be1c5a0116, two commits on 9037914a7f (the settled-bend commit eba4b396f8 is in it).

**Named first.** No house with a tank of its own misses more hot water than v11.3.5. Four of 172 layered-store houses do, when v11.3.5's plan is played on the same model (the report before this one named only two):

| house | v11.3.5's plan, K | now, K | before this rule, K | set point, outlet limit |
|---|---|---|---|---|
| 94 | 236.9 | 297.1 | 297.1 | 52, 50 |
| 119 | 68.8 | 79.4 | 79.4 | 48, 50 |
| 170 | 162.0 | 178.9 | 178.9 | 55, 50 |
| 214 | 68.4 | 74.1 | 91.0 | 58, 55 |

The rule causes none of them: 94, 119 and 170 keep 948da55b12's plan, and 214 gets better by it. In 94 and 119 the need, read in the solve, reaches 51.2 C, over the outlet limit, so no plan serves it whole; the planner still stops short of a better plan that exists. That is older than this change and not repaired here.
Carry: brc-hot-water-hold follow-up (layered store, need over the outlet limit).

**The cold two-zone days (combi-stop-rule).** The cure changes none of them: every figure is the same with and without it, four starts each. K.h under 42 C, mean, v11.3.5 against the batch:
- separate tank 6.07 against 6.77. By start 0, +2.35, 0 and +0.46; v11.3.5 itself runs from 4.87 to 7.23. Noise; the 12.2 of the one earlier start is not there on this tree (7.23, as v11.3.5).
- layered 0.75 against 3.11, tank in tank 0.36 against 3.02. More in every start: a second cause, not found here. In the same days the batch leaves the rooms far less cold (K.h under 20.5: 45.4 against 12.4, and 45.6 against 13.1) with some 13 to 16 kWh more electricity.

1. Rule. A later step may end at most SHORTFALL_K (0.05 K) further under its need than in the best plan the walk has seen, and the misses together must still shrink. The open question is closed by construction: each step's miss is held against its own smallest miss so far, so it ends at most 0.05 K above its miss at the start of the walk, however many charges are accepted. A pin holds that: with plain SHORTFALL_K against the last plan it is red.
2. Red before, green after (features_dhw, whole solves). House 111's kind: 8.83 K missed, now 0.35 K (v11.3.5: 2.54 K). House 174's kind: 57.3 K, now 37.7 K. In guard_pins two pins are red on the old rule, and one is red on plain SHORTFALL_K without the best-so-far bound. All five mutants of the changed lines are killed.
3. 240 houses, first price seed (houses_seed0.txt). Against 948da55b12: 11 plans move, all miss less, 2659 > 2605 K in all, simulated steps 1.0008 times. Against v11.3.5, 68 houses with their own tank: 1254 > 430 K missed; where the hot water is equal (29 houses) money 432.3 > 436.2 and objective 967.1 > 965.3. Main gives the same but for the last digit. v11.3.5 and main have no layered model, so their plans are played on this one: 12776 > 2175 K over 172 houses.
4. The 54 scenarios (scenarios.txt), the 18 among them: every plan, cost and evaluation count equals 948da55b12. The largest count against main is 1.70 times (shoulder/1z/space); stress.py's limit is 1.80. I found no limit in the tree that names seven scenarios.
5. The six layered-store cells and the two at 55 C (cells.txt): equal to 948da55b12, 0 K missed; 0.10 K at 55 C.
6. Suites: features_dhw 215, features_plan 689, guard_pins and physics_metamorphic green at the head; features_model 1187 and optimality 116 green on the first commit, before the rebase over text and test changes. env_drift --all against dfbf802919 is green, with the branch's claims and with those of 3d54748ca9; no claimed figure moves and no claim file is touched.
7. Red on the base too, not from this change: structure (module_excess_loc 16696 > 16693; this change adds 0) and comment_ratchet (guard_pins.py and harness.py, one long sentence each). Nine entries of the mutation ledger on the base name lines that are gone; the two this change retired are renewed.
