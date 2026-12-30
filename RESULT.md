INCOMPLETE: the fix is written and tested red and green; the random houses, scenarios and long suites are running

Fix: refs/heads/handoff-wip/r12-brc-hot-water-hold at fccf6e15cee7ae65f2efbc94e560a553a98e7e9b, on 5870f5178e (holds the settled-bend commit eba4b396f8).

Rule: a later step may end at most SHORTFALL_K (0.05 K) further under its need than in the best plan the walk has seen. Several charges of one walk never add up.

House 111 as the reviewer draws it: 4.59 K missed before, 0.355 K after, v11.3.5 2.55 K; money 49.31, 51.07 and 51.48.
The house of the new check in features_dhw (same kind, whole solve): 8.83 K before, 0.35 K after, v11.3.5 and main 2.55 K; money 31.18, 33.50 and 34.49.
