INCOMPLETE
review-brc-join-tests. Joined head a924c3d201867e011103d85e1d71e06a612e1f5f and what came after it, now 64bcdc9fa2af568b58b272f8fc2ec45964021df6. Everything but custom_components.

Early findings:

**1. tests/stress.py is red at a924c3d201 on five coverage checks, and no entry in the tree can turn it green.** (Run by probe/pre-t-brc-fin-d: 5 of 139 fail; main 1 of 140.) All 54 scenarios change their plan, so 0 are judged. `coverage_floors` takes the owner's `coverage_floor_override` only for a floor above 0, so even an override leaves 0 under 1; "the whole-solve CPU channel judged every covered scenario" also fails with nothing covered. The reds are honest, the per-scenario comparison sees nothing on this branch. This needs the owner's word before a merge, not a repair by the seat.
Carry: R12-ONE-ENGINE

**2. tests/setup_outcomes.py was red at a924c3d201 (2 of 87 arms), missed hot water in a combi house.** 64bcdc9fa2 repairs the simulated house, not the limit. Read: the new count is stricter (at the tap, behind the exchanger) and a new arm plans without the hot-water charge. Being run here.
Carry: R12-OWNER-COMBI-LAYERED

Settled: no check lost in the join; the 32 lost checks are back; structure budgets below both parents and main; claims once each; tests/guard_pins.py 1198 of 1198 at 64bcdc9fa2. Nine of eleven faults planted so far in guard_pins and features_dhw turn a check red or stop the script.
Open: the descent's softplus and the tank's rating cap (faults survive guard_pins, other scripts running), the void row of class_ratchet, claim figures.
