# State, R13-COP-LEARNER

Branch: handoff-wip/r13-cop-learner-wip (from main 4989674191b5).

Done: production repairs for all five findings; tests in tests/features_model.py (13 of 16 new checks red at the base, the others need symbols the base lacks or are controls); older learner checks ported to the heat-ask rule; finders' harnesses read at both ends; null control over 48 kinds of house (dev/audit/harnesses/r13_cop_learner.py --null, 0 moved but the arm the group changes); the external-heat limit measured on 144 real charges (0 false alarms, closest 0.628 of the threshold, as before); docs; structure re-recorded lower; archscore.

Next: the scoped gate's scripts on a frozen tree, pins (mutation_table --pin-killed, then --max 0), coordinator.py split into one last commit, body, prepr, handoff.

Ruled out: pricing the external-heat limit at the tank's reading after the rise (a pump alone came to 0.887 of the threshold, 0.628 before); refusing a map whose warmer column is lower (a frosting band does that); refusing a bump in one column (a measured map has them).
