Design review: revise d9cc2de04d6189ea01fe799814a12850514ee199 class-open

Round 2. Reviewed design.md at d9cc2de04d from a detached worktree, against revision 1 (3728067c71) and verdict 611e5b4786. Code read at base d6da72aa8c.

1. class-open — design.md:13 (P1 shape) and design.md:35 (P2 step 7). Point 1 of round 1 was recency pairing: a grader paired with the published plan by call order, not by the build that produced it. P1 re-pairs check 1 only. Check 2, which P2 step 7 also uses for (a) (≤ 2e-4 kW), keeps the same recency pairing at tests/features.py:17754-17756 (main): `_wf_cred[-1]`, the last build whose `schedule` equals `dhw_power_schedule`, and `_wf_pubrun[-1]`. Under P2 the all-off arm runs first and the descended arm second. So when the all-off arm ships and a descended-arm build has the same DHW schedule, check 2 compares the descended arm's credited draws against the shipped walk's applied draws. The result then depends on arm order, the same exposure round 1 named. That coincidence is plausible in this scenario: the schedule is built from whole charges masked by `covered` (dhw_planner.py:1242-1249), so two space plans with different coil woods can give equal schedules. The same coincidence breaks P1's own rule for check 1. Matching on schedule *value* (design.md:13) is not matching on *identity* (design.md:11, :15). Two arms' builds that have the same schedule but woods more than 0.05 K apart are "two matches that disagree", so check 1 fails on a correct fix. P1's multi-arm case (design.md:19) requires the woods to differ but does not require the schedules to differ, so it can hit this case by construction. Fix wanted:
   (a) P1 pairs check 2's credited draws and applied run by the same rule as check 1.
   (b) The match key must stay unambiguous across arms. Either key on the build the shipped arm's restored state holds (for example the object `_arm_state(opt, shipped.kept)` restores into `_dhw_requirement`), not on value equality; or have P1's multi-arm case print each arm's published-candidate schedule and assert that the shipped build's schedule equals no other arm's build. Without (b), value matching is not identity in the measured case.
   (c) Check 2 runs under the multi-arm perturbation beside check 1, with its old `[-1]` pairing as the control that fails there.
   (d) Add a mutation target on check 2's new pairing line.
   All of this stays inside tests/features_frozen_budgets.json `lines` (main: 106382 of 106383): replace, never add. Where it cannot fit, the re-paired checks move to a seam script and the old ones are deleted, per the freeze rule at tests/entities.py:46588-46592. Moving the checks is not a raise.

Routed, not revise points:
- decision: orchestrator — cutting P1 as its own group or part and setting P2's `after: P1` edge (design.md:7). No P2 fixer is dispatched before that ruling is quoted on the approving verdict.

Checked and not revise points:
- Seam (step 1): P1 touches no production line. P2's three interface items and the `first=None` call on the all-off arm sit in optimizer.py's `_lowest_arm`/`_solve_space` (main L2144-2156). They add no write path outside the module.
- Round-1 point: answered in shape. P2 no longer edits a grader (design.md:26), and P1 merges first.
- P1's perturbation is sound against main: `_lowest_arm` runs `_BOTH` first and folds `_better_objective(shipped, through(arm, first))` (main L2148-2152), so patching it to return its left argument ships the both arm while `_UNPRICED` runs last. `_SA_ROWS`, `_sa_dsc` and the "each descent arm under a priced stop, branch_descents=True" row exist (tests/features_plan.py:2805-2826 at main).
- Siblings in flight (step 5): design/r11-owner-features-split freezes tests/features.py in place, and P1's no-growth constraint is consistent with it. design/r11-hotfix-solve-cost and R11-SEAM-solver-coopt touch the descent operand and their own features.py blocks, not the coil-wood block or `_lowest_arm`'s order. No seam is claimed twice.
- D12: P1 is tests-only. P2 keeps revision 1's matrix and adds the first-cache pin row.
- Cost (step 6): P1 changes two test files with no net line growth; P2 is unchanged from revision 1. This fits the group.
- vacuous_probe.py: not run. There is no code at this SHA (role: rerun nothing).

Notes for the fixer:
- P2 step 1's projection subtracts "the fifth start's removed descent". That start's cost is already gone at #4183's head, so take the baseline from the head as well as from merge base, or the projection double-counts it. Carry: R11-NIGHTLY-COLD-RANK (item cost-baseline)

Seat token count: not reported by this harness.
