# Design: R11-NIGHTLY-COLD-RANK — the all-off plan as a no-descent arm (re-cut of D0-s3-02 for #4183), revision 2

Base: origin/main `d6da72aa8cd948f5033e91d65ad52e43b4f6c1d4`. Code read there and at #4183's head `7544061ff488bdf568a1498ed7c3c1116c703e47`. No predecessor in the roster; this revision adds one (part P1 below). Inputs: BLOCKED.md `b03c100996` on handoff-wip/r11-nightly-slow-lane-4183-red4; verdict/4183 `0abf9a25` (blocked `7544061f`); #4183 body `## Red checks`; design verdict `611e5b4786` (revise `3728067c71` architecture-unsound). Revision 1 at `3728067c71` stays the base text: Cause, Shape, Alternatives and the D12 matrix hold unchanged except where this note replaces them.

## Answer to the verdict

**Point 1 (architecture-unsound), accepted.** Measurement (a) no longer rests on a grader the fix edits. The check-1 re-pairing is split out as **part P1**, its own pull request from main, merged before the fix (**part P2**, on #4183's branch), which names `After: P1`. P1 is landable alone: check 1, `_lowest_arm` and `branch_descents` are all on main (tests/features.py:17742 "the wood temps the DHW planner prices the coil at", optimizer.py `_lowest_arm` at main L2144, `_lowest_arm(self, arm_through, h.branch_descents)` at main L5983), and main already has the exposure the verdict names: a branched solve that ships a non-last arm pairs the last arm's forecast. P1 changes no production line. Carry: R11-NIGHTLY-COLD-RANK (p1/p2 split: the orchestrator cuts P1 as its own group or part and sets P2's after-edge; this seat writes no roster)

**Note cost-projection, accepted** (section P2 step 1). **Note first-cache, accepted** (section P2, shape item 3).

## P1 — check 1 paired by identity, not recency (tests only)

Shape. In tests/features.py's coil-wood block (main L17670-17765) the draws spy (`_wf_pd_spy`) also keeps a copy of the `wood` argument it receives; `_wf_build_spy` stores it beside the schedule and credited draws it already stores. Check 1 then compares the wood of the build whose schedule equals the published `dhw_power_schedule` (the build check 2 already selects, `_wf_cred`) with the published coil read, instead of `_wf_priced[-1]`. Every matching entry, on either side, must be equal arrays; two matches that disagree fail the check (ambiguity is a fail, never a pick by recency). Check name, cap (0.05 K) and the "none means the check ran on nothing" guard are unchanged. Inside tests/features_frozen_budgets.json's `lines`: replace lines, add none; a net-positive diff there is a stop, not a raise.

Why the build's wood: `_dhw_planner_draws(raw, wood)` is the one call through which a forecast prices the coil inside a build (dhw_planner.py:907); the published DHW schedule is a build's output; so the forecast that priced the published plan is that build's `wood`, whichever arm, stage or order produced it.

Evidence (P1's fixer, fixer.md steps 2-4):
- **Null control, unbranched:** at main, under `bash tools/audit/seat/cloud-setup.sh --kernels` (all four kernels), the re-paired gap prints equal to the old pairing's gap to the printed precision. Unequal on any kernel is a stop with both numbers: the old pairing was then reading a forecast other than the published one already.
- **The multi-arm case (finder's harness for P1):** a new block in tests/features_plan.py: the wood-coil scenario (golden SCENARIOS `wood_coil`, the same external-heat ramp) with the priced-stop config of the `_SA_ROWS` row "each descent arm under a priced stop, branch_descents=True" (`_sa_dsc`) and `branch_descents=True` forced as that row forces it (`_hdr_with`). It first prints each arm's objective and its build-wood, and requires that the arms' build-woods differ by more than 0.05 K somewhere (else the case discriminates nothing: a stop with the configs tried). Perturbation: `_better_objective` patched to return its left argument, so the both arm (run first) ships while the unpriced arm runs last. Required: the re-paired check passes on the shipped arm, and the old last-forecast pairing, computed alongside as a control, fails there; unperturbed, both pass or the old one fails only when a non-last arm wins naturally.
- **Mutation targets:** the identity match line (replace with `[-1]` recency: must fail the multi-arm case) and the disagreement guard (STMT_DEL: a hand-built two-match fixture must fail).

## P2 — the fix, after P1 merges

Shape: revision 1's three interface items, with these two changes.
- Item 3 (first-cache): `_lowest_arm` calls the all-off arm with `first=None`, always, so it can neither read nor append the descended arms' `first[0]` cache (head L5133-5138). The arm order (all-off first) is kept for the unbranched loop's simplicity; under P1's grader it is no longer load-bearing for (a). Pin: in the `branch_descents=True` row, after the solve, the cache held exactly one entry and it came from `_relaxed_plans` on the both arm (spy on `_relaxed_plans` records its `arm`).
- The evidence plan's check-1 edit is deleted from P2: P2 touches no grader in tests/features.py.

Order a P2 fixer builds in:
1. **Cost projection before anything else** (note cost-projection). With an uncommitted counting spy, on `tests/replay/owner-2026-10-30-away.json` (`HASTUB_TZ=Europe/Stockholm PYTHONPATH=tests/hastub OPENBLAS_NUM_THREADS=1 python3 tests/replay.py --one ...`), report per cycle at merge base and at a minimal arm prototype: calls to `_dhw_build`, `simulate_trajectory_with_dhw`, `_dhw_coil_wood_forecast`, `_multi_start_minimize`, and the mean CPU per call of each. Projected added cost = Σ(added calls × mean CPU per call) − the fifth start's removed descent; projected cycle_cost = merge base's Nightly reading + that. Projection over tests/replay.py's `COST_BUDGETS` entry is a stop before the kernel sweep, reported with the counts. Expected shape, to be confirmed by the counts: the all-off arm adds zero `_multi_start_minimize` calls and per cycle one published walk, at most one `_co_optimize` re-plan build and its forecast.
2. Failing natural test at `7544061f` (revision 1).
3. Delete the cold rank; add the all-off arm to `_solve_space`.
4. `_lowest_arm` runs it with `first=None`, ranks `_better_objective(descended, all_off)`.
5. `_arm_state` trace and any restore it needs (revision 1).
6. D12 rows (revision 1's matrix) plus the first-cache pin.
7. Kernel sweep, forced (`_better_objective` returns the all-off arm) and unforced, on P1's grader as merged: (a) is check 1 and check 2 at ≤ 0.05 K and ≤ 2e-4 kW on every kernel. At #4183's head under P1's grader the forced run fails every kernel (the harness at both ends).
8. (b): owner replay as in step 1, measured end to end at merge base and fix on one box; CI's `tests / replay` and the Nightly slow lane are the authority; over budget is a stop, never a raise.
9. Goldens (`GOLDEN_MODE=drift`, claimed per dev/governance/rules/claim-files.md), mutation (revision 1's targets plus the `first=None` argument: replacing it with `first` must fail the first-cache pin), `tests/structure.py` paid by code, scoped prepr, `vacuous_probe.py` lines answered.

## Hot files and serial position

P1: tests/features.py, tests/features_plan.py; from main; after: none. P2: optimizer.py, tests/features_plan.py, docs/how-it-works.md (its #4183 paragraph is rewritten); on #4183's branch, rebased onto main after P1 merges; after: P1. Shared hot file tests/features_plan.py: P2 rebases over P1's block, which it reuses for its forced multi-arm run.

Carry: dismissed: the kernel-sweep non-reproduction (process state (d) of `cloud-setup.sh --kernels`) is recorded in #4183's `## Red checks` and is the root-cause seat's, not this design's.
