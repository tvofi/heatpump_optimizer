# BLOCKED: R11-OUTSIDE-HYBRID-SOURCE part 1 (#4001, Markus8510)

Question: none open on this seat's side. The re-fire's dispatch answers the earlier question with option (a): build on origin/main, keep the diff disjoint from PR #4013 (R11-OUTSIDE-COP-SOURCE), and merge origin/main once #4013 lands. Part 1's test block (8 checks, the last section of tests/features.py) moves into #4013's tests/features_model.py at that merge; until then tests/features.py is 106910 lines against the manifest's 106609 and tests/entities.py refuses the freeze. #4013 is open and unmerged at this push, so the seat waits on its merge.

State at the head below this file:
- origin/main 17c0fdfc79 merged in without conflict (ledger drivers resolved tests/structure_budgets.json and tests/closures.json).
- Gate run at that merge (GATE_SCOPE=auto, MODE: FULL): every script through tests/features_actuation.py ok, golden and card drift included; the run was cut off by the seat's time limit at tests/entities.py, which refuses on the freeze above.
- Owed before handoff, after the #4013 merge: move the block into tests/features_model.py, re-run the gate and tests/stress.py solo, then tools/pr/prepr.sh.
