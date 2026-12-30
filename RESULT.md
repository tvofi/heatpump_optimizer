INCOMPLETE: the fix is whole and tested; the wide house table (a second report) is still running

Fix: refs/heads/handoff-wip/r12-brc-hot-water-hold at af054e7405cd5b394d5372d2131c51d4478eb58c, on 5870f5178e (it holds the settled-bend commit eba4b396f8).

1. Rule. A later step may end at most SHORTFALL_K (0.05 K) further under its need than in the best plan the walk has seen, and the misses together must still shrink. The open question is closed by construction: each step's miss is held against its own smallest miss so far, so it ends at most 0.05 K above its miss at the start of the walk, however many charges are accepted. A pin holds that: with plain SHORTFALL_K against the last plan it is red.
2. Red before, green after (features_dhw, whole solves). House 111's kind: 8.83 K missed, now 0.35 K (v11.3.5: 2.54 K). House 174's kind: 57.3 K, now 37.7 K. guard_pins: 2 red before, all green now.
3. The 54 scenarios: every plan, cost and evaluation count equals 948da55b12. The largest count against main is 1.70 times (shoulder/1z/space); stress.py's limit is 1.80. I found no limit in the tree that names seven scenarios.
4. The six layered-store cells and the two at 55 C: equal to 948da55b12 (0 K missed; 0.10 K at 55 C).
5. Suites: features_dhw 215, features_plan 689, features_model 1187, guard_pins, physics_metamorphic, optimality 116 green; env_drift --all against dfbf802919 green (57 scenarios), no claim touched.
6. Red on the base too, not from this change: structure (module_excess_loc 16696 > 16693; this change adds 0) and comment_ratchet (guard_pins.py, harness.py, one long sentence each). Nine entries of the mutation ledger on the base name lines that are gone.
