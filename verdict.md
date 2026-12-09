Design review: revise da1848617ad7cf6f71dcde68a0d35474c0c5aff7 class-open

Round 3, the last round (`design-review.md`: the designer now re-cuts to the minimal shape a fixer can start from, and the points below become carries). I reviewed design.md at da18486175 from a detached worktree. I read the code at da79d963bd, the base the brief names. Nothing in optimizer.py, dhw_planner.py, tests/features.py, tests/features_plan.py or tests/entities.py changed between the note's base d6da72aa8c and da79d963bd, so the note's line numbers hold.

Status of each round-2 item (451c9557a2, point 1, (a)-(d)):
- (a) Both checks paired by one rule: closed (design.md:21, P1 step 4).
- (b) An unambiguous match key: closed **across arms** only. Arms are matched by object identity (`_better_objective` returns one of its arguments, optimizer.py:2157-2163), and so is the walk (`shipped.walk`, optimizer.py:5967). **Within the shipped arm and `entry`, builds are still matched by schedule value** (design.md:21). Points 1 and 2 below cover what is still open.
- (c) Check 2 under a perturbation, with its `[-1]` pairing as control: closed by the hand-built fixture (design.md:27).
- (d) A mutation target on the pairing line: closed (design.md:28).

1. class-open, design.md:19 and :21 (P1 steps 2 and 4). The candidate set ("the shipped arm or `entry`, schedule equal") contains builds priced at the zero-space-power forecast `planner._dhw_coil_wood_forecast(h)`. There are two such sites:
   - the entry build at optimizer.py:5888-5889;
   - `_avoid_priced_switches`'s switch candidate at optimizer.py:491-493, which is published at :516-518.
   The entry build's schedule is also published by `_co_optimize` on each path that returns `dhw_power` (optimizer.py:4171, :4180, :4189-4192). These are the paths design.md:9 names itself. Main's check 1 compares only solved-space forecasts. It filters them at tests/features.py:17716 (`_wf_priced = [... if s and f is not None]`). P1 swaps in each build's own wood without naming that change in filter and without enumerating these sites.
   On every such path, P1's check 1 compares a forecast made with zero space power against the walk's coil read. The note gives no prediction for that comparison. The null control at design.md:25 ("Unequal is a stop") leaves the outcome to the fixer instead of answering it.
   Fix wanted:
   - Enumerate every `_dhw_build` site whose schedule can be published: 5889, 492 and 4174.
   - For each, state what (a) requires and the gap predicted at main.
   - If a published schedule priced at zero power is a real gap at main, that is a production defect a tests-only P1 cannot land over. Name its owner: P2's shape, or a carry to the seam's owner.
   - Otherwise, state the filter the re-paired check keeps, and why.
   - Make the null control a stated prediction per path, not a stop.

2. class-open, design.md:21 (the within-arm residual of round-2 (b)). The entry build and a later build in the shipped arm can carry equal schedules: `_co_optimize`'s replan at optimizer.py:4174, or the switch build at :492. The replan case is the allclose path at :4180, which returns the entry's schedule. When the replan is exactly equal, both builds match. Equal schedules are the same whole-charge coincidence (dhw_planner.py:1242-1249) that round 2 named across arms.
   Their woods differ: one is the zero-power forecast, the other the space-aware one. "Every candidate within cap" then fails check 1 on a plan whose schedule the correctly priced build reproduces. The hand-built fixture (design.md:27) covers only the cross-arm pair.
   Fix wanted, either of:
   - Pick the published build by identity inside the arm as well. The designer should verify which object survives `_avoid_priced_switches` and `_realize_joint` (optimizer.py:5956-5957) before keying on it.
   - Keep value matching, state the required outcome for an entry-and-same-arm equal-schedule pair, and add that pair to the hand-built fixture with a control that would move under it.

Routed, not revise points:
- decision: orchestrator. The P1/P2 split and P2's `after: P1` (design.md:44) are still open. No P2 fixer is dispatched before that ruling is quoted on an approving verdict.

Checked, and not revise points:
- Seam (step 1): P1 is tests-only. The `_lowest_arm` wrapper works because optimizer.py:5983 calls it as a module global. P2's items stay in optimizer.py's `_lowest_arm`/`_solve_space`.
- Freeze: the move to a seam script is the route the freeze rule names (tests/entities.py:46588-46592). The `home()` the note cites is at dev/audit/harnesses/features_freeze.py:153 (the note leaves its path unqualified).
- Siblings in flight (step 5): design/R11-DHW-CANDIDATE-STAGE (e71dd640e2) routes its Carry 22 to `_co_optimize` as a decision for the orchestrator and edits nothing in the coil-wood block or `_lowest_arm`. No seam is claimed twice.
- Cost (step 6): P1 moves one block and adds no net lines to tests/features.py. P2 is unchanged from revision 2. This fits the group.
- D12: P1 touches no custom_components/** line. P2 keeps revision 1's matrix.
- vacuous_probe.py: not run. There is no code at this SHA (role: rerun nothing).

Notes for the fixer:
- P2 step 7 depends on point 1's answer. The all-off arm also runs `_avoid_priced_switches`, so it can publish the build priced at zero power from optimizer.py:492. Carry: R11-NIGHTLY-COLD-RANK (item zero-power-builds)

Seat token count: not reported by this harness.
