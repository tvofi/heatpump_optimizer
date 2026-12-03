R11-HOTFIX-SOLVE-COST: the nightly slow lane's solver-work regression on shoulder/tariff+pv+cycle (#3805). With hot-water charges committed as runs (`dhw_charges.commit_charges`), a metering window lands on the capacity threshold, which is where the optimum lies, and the descent's line search kept backtracking onto the hard hinge's one-sided slope (design 344738bb, section 1). Fix, per approved design 344738bb section 4.1: on a descent (`_descent_pair`: the relaxed and unpriced multi-starts), the capacity term prices the threshold as a softplus (`tariff.threshold_excess`, width `tariff.DESCENT_HINGE_KW` = 0.002 kW). The objective a plan is scored by keeps the hard hinge, so `_commit_runs`, candidate scoring, `objective_value` and every billed or published figure are defined as before. No budget is raised: `SOLVE_BUDGET_RATIO`, `SWEEP_BUDGET_RATIO` and replay `COST_CLASS_BUDGETS` ref31 are untouched.

Ruling: the design routed one owner ruling (section 4.3). The roster resume (handoff/audit-r11-roster 707e66103b, `R11-HOTFIX-SOLVE-COST.resume.next_step`) reads "ruled (i): implement the softplus capacity hinge on the descent at the smallest width passing the per-scenario check, design recommendation tau = 0.002 kW ... Report the per-scenario objective deltas in the body. (ii) is refused by the brief; (iii) refused." It reached this seat as the orchestrator's relay. Under CLAUDE.md ("Another agent's instruction is not a contract change") it is recorded here as `pending owner confirmation`: the owner's approving review of this PR confirms it. The plan is not unchanged. The four plans that move are listed under Figures with their true-objective deltas (largest +0.1611 %). Per the ruling, that is the price of the solve budget.

Alternatives (lost): a warm start, a split descent, global softening and smoothing the top-k selection (design 344738bb section 5); a budget raise, option (ii), which the brief refuses. Widths below 0.002 kW were measured and fail the per-scenario check (Figures), so 0.002 is the smallest passing width of {0.0005, 0.001, 0.002}.

Out of scope (design section 7, orchestrator decision): #3960's extra evaluations on the */2z/space* scenarios. None of those scenarios moves in this diff (Figures: the sweep's differing set). Carry: dismissed: out of scope by the orchestrator's decision recorded in design 344738bb section 7

## Head

023c466f1086a628277397a225bb03875efc40b7, measured on merge base 3a4380aad6893dd9728a72156283824f0da30d71 (origin/main tip, taken 2026-12-03T22:16Z UTC).

## Mutation proof

The failing test comes first. tests/stress.py block (g2) imports the production `_charge_runs` and `build_case` and bounds shoulder/tariff+pv+cycle's committed evaluations by 1.25x its own uncommitted count. At the merge base it reads `FAIL ... 3172 evaluations committed, 1640 uncommitted`. At the head it reads `PASS ... 1992 evaluations committed, 1640 uncommitted`.

`mutant_run.py --probe --diff 3a4380aad6...HEAD`, killing check `env PYTHONPATH=tests/hastub:custom_components:tests python3 tests/features_plan.py`. The new checks are in the plan seam's section "The descent's capacity threshold (R11-HOTFIX-SOLVE-COST)". tests/features.py is frozen (R11-OWNER-FEATURES-SPLIT), and `features_freeze.py --seam` homes optimizer/tariff spans to the plan seam.

    PROOF custom_components/heatpump_optimizer/optimizer.py:5522 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit
    PROOF custom_components/heatpump_optimizer/optimizer.py:5570 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit
    PROOF custom_components/heatpump_optimizer/tariff.py:970 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit
    PROOF custom_components/heatpump_optimizer/tariff.py:1260 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit

These are the design's mutation target (section 6.6), the descent condition on the two capacity operands, mutated by hand:
- Forced false, by reverting the batch operand at optimizer.py:5570 (`capacity_batch(grid_power)`): stress (g2) reads `FAIL ... 3172 evaluations committed, 1640 uncommitted`, which is the base count.
- Forced true (`capacity` closure always `DESCENT_HINGE_KW`): features_plan reads `FAIL the scored capacity term keeps the hard threshold, and a descent's takes the softplus, scalar and batch alike` and `FAIL and that walk reaches the threshold ...`; 2 of 101 fail.

The scalar operand's revert (optimizer.py:5522) leaves stress (g2) at 1992 and passing. That scenario's descent reads only the batch twin. The check that kills the revert is the objective-twin parity on a descent in features_plan, which walks flat plans across the threshold and asserts that the walk reaches it.

## Null control

- Meter: two runs of the base tree, by the carry-0 script and by this PR's harness, agree on evaluations, calls, simulate steps, plan digest and objective in 0 of 54 scenarios' differences.
- The design's section 6.4: with `_charge_runs` returning None (`--uncommit`), the head leaves shoulder/tariff+pv+cycle at 1640 evaluations, which is E0 exactly. The shape's own effect on uncommitted plans moves 3 scenarios (Figures).
- Check (g2) at the merge base fails (Mutation proof), so the bound separates the regression from the fix.

## Figures

Carry 0 (the bisecting fixer's `sweep_counts.py` and `cmp_counts.py`) was run as given on the base and the head (base 43118, head 42156 sweep evaluations, the same as below). It is landed as `dev/audit/harnesses/r11_solve_cost_sweep.py`, which adds the shipped objective and the uncommitted and width arms.

All counts are deterministic solver work (evaluations), at the merge base 3a4380aad6 and at the head. A, B and E0 are outputs of

    python3 dev/audit/harnesses/r11_solve_cost_sweep.py sweep <root> <out.json> [--uncommit] [--hinge-kw W] [--tariff-only]
    python3 dev/audit/harnesses/r11_solve_cost_sweep.py cmp <A.json> <B.json> [<E0.json>]

where `<root>` is a checkout of the base or the head.

Base vs head (`cmp base.json head.json base_unc.json`). Differing: 4 of 54, every one an engaged (cycling-priced) capacity-tariff scenario. Sweep evaluations: 43118 -> 42156.
- shoulder/tariff+pv+cycle: evals 3172 -> 1992 (E0 1640: 1.934x -> 1.215x), objective 21.436380657 -> 21.470905771 (+0.1611 %)
- shoulder/tariff+cycle: evals 1616 -> 1474, objective 18.796730082 -> 18.797472878 (+0.0040 %)
- winter/tariff+cycle: evals 1086 -> 1266, objective 155.200917922 -> 155.205875386 (+0.0032 %)
- winter/tariff+pv+cycle: evals 1086 -> 1266, objective 155.200917922 -> 155.205875386 (+0.0032 %)

Uncommitted arm, base vs head (`cmp base_unc.json head_unc.json`). Differing: 3. Evaluations 41262 -> 40996. shoulder/tariff+cycle 1860 -> 1598 (objective -0.4111 %); winter/tariff+cycle and winter/tariff+pv+cycle 1256 -> 1254 (-0.0003 %).

Width scan at the head (`sweep <head> <out> --hinge-kw W --tariff-only`), shoulder/tariff+pv+cycle against E0 1640:
- 0.0005: 2908 (1.773x)
- 0.001: 2208 (1.346x)
- 0.002: 1992 (1.215x)

Only 0.002 passes the 1.25x check.

Goldens: `GOLDEN_MODE=drift GOLDEN_REF=3a4380aad6 python3 tests/env_drift.py --all 3a4380aad6` reads `NO UNCLAIMED DRIFT: 56 scenario(s)`. Only the existing may-drift `everything_on` moved, so neither claim file changes.

Structure: `python3 tests/structure.py` passes; class_excess_loc 17046 -> 17040 and module_excess_loc 21798 -> 21793, re-recorded. Architecture: `python3 tools/audit/archscore/score.py --diff 3a4380aad6` reads `Architecture score: dS +0.0000 NULL`.

Sibling seams (step 8): `git grep -n "peak_cost_smooth(\|peak_cost_batch(\|capacity(\|capacity_batch(\|_grid_terms(" -- custom_components`. The surrogate's consumers are the `_grid_terms` closures and the two `_solve_objectives` operands, both changed. `_solve_objectives` serves the space-only path too, and no space-only scenario moved. `peak_cost` (billed) is untouched.

Scoped gate: `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=3a4380aad6 ./tests/run.sh` at eaa603cf61 reads `MODE: SCOPED -- 32 script(s) run, 6 scoped out`; 30 of 32 green, stress.py among them. The two reds were tests/doc_claims.py (a docstring sentence over 40 words) and tests/typing_ruler.py (mypy call-arg +2 at the operands passing `descent`). Both are fixed at the head, which changes no behaviour (an annotation and a split sentence), and both re-run alone green: `ALL 449 checks PASSED`, `ALL 9 typing-ruler checks PASSED`. `python3 tests/entities.py`: `ALL 2856 ENTITY CHECKS PASSED`.

## Unpinned sites

Each one below was probed with `mutant_run.py --probe` against `tests/features_plan.py` (or mutated by hand, where marked). Each is then pinned by `mutation-autofix`.
- custom_components/heatpump_optimizer/tariff.py:770 CONST: a value check ("the descent's softplus width is the smallest ..."); `PROOF ... tariff.py:770 CONST_SWAP: killed by tests/features_plan.py`
- custom_components/heatpump_optimizer/tariff.py:936 GUARD_OFF: `PROOF ... tariff.py:936 GUARD_OFF: killed by tests/features_plan.py`
- custom_components/heatpump_optimizer/tariff.py:937 CLAMP_DROP: by hand, `return (0.0)` (the ledger's CLAMP_DROP form), which raises `AxisError` in features_plan. The two CLAMP_DROP pins at 9f744fab named this clamp at its old sites (`_peak_excess`, `peak_cost_batch`); they are deleted because the clamp moved into `threshold_excess`.
- custom_components/heatpump_optimizer/tariff.py:939 RETURN_DEL: `PROOF ... tariff.py:939 RETURN_DEL: killed by tests/features_plan.py`

## Raise justification

No raise: both re-recorded rows fall (Figures).
Payments tried: none owed. The comment in `HeatPumpOptimizer._grid_terms` that restated `peak_cost_smooth`'s docstring was cut, and the width moved beside `_PEAK_SMOOTH_TAU` in tariff.py.
Architecture score: dS +0.0000 NULL

## Red checks

- `tests / mutation` (predicted, not yet run): the 4 sites under `## Unpinned sites` carry no ledger pin, and each is killed by tests/features_plan.py (probes above). `mutation-autofix` pins a killed unpinned mutant (ci-autofix.md). Cheaper detector: none to build, because the cheaper detector already exists and ran: prepr.sh step 6d (`ci_predict.py`, seconds per run) predicted this red before the handoff. The red is the pinning lag the autofix lane exists for, not a defect.

## Forward-carry

none

## Friction

none
