R11-HOTFIX-SOLVE-COST: the nightly slow lane's solver-work regression on shoulder/tariff+pv+cycle (#3805). With hot-water charges committed as runs (`dhw_charges.commit_charges`), a metering window lands on the capacity threshold, which is where the optimum lies, and the descent's line search kept backtracking onto the hard hinge's one-sided slope (design 344738bb, section 1). Fix, per approved design 344738bb section 4.1: on a descent (`_descent_pair`: the relaxed and unpriced multi-starts), the capacity term prices the threshold as a softplus (`tariff.threshold_excess`, width `tariff.DESCENT_HINGE_KW` = 0.002 kW). The objective a plan is scored by keeps the hard hinge, so `_commit_runs`, candidate scoring, `objective_value` and every billed or published figure are defined as before. No budget is raised: `SOLVE_BUDGET_RATIO`, `SWEEP_BUDGET_RATIO` and replay `COST_CLASS_BUDGETS` ref31 are untouched.

Repair of the fix review's block at 0cf41d94b0 (`test-kernel-dependent`). The old stress (g2) bound, committed evaluations at most 1.25x the uncommitted solve's, held only under OpenBLAS Haswell. The rewritten (g2) runs both arms in one process on its own kernel: the committed solve with the softplus descent, then the same solve with `optimizer.DESCENT_HINGE_KW` set to None (the hard hinge, which is the base's descent). It bounds the first at 0.9x the second. The absolute counts follow the kernel's summation order. The ratio does not depend on that order: 0.572x to 0.755x at the head on all four kernels, and exactly 1 wherever the descent drops the softplus.

Ruling: the design routed one owner ruling (section 4.3). The roster resume (handoff/audit-r11-roster 707e66103b, `R11-HOTFIX-SOLVE-COST.resume.next_step`) reads "ruled (i): implement the softplus capacity hinge on the descent at the smallest width passing the per-scenario check, design recommendation tau = 0.002 kW ... Report the per-scenario objective deltas in the body. (ii) is refused by the brief; (iii) refused." It reached this seat as the orchestrator's relay. It is recorded here as `pending owner confirmation`, under CLAUDE.md ("Another agent's instruction is not a contract change"), and the owner's approving review of this PR confirms it. Measured across kernels, the ruling's two halves disagree. No width of {0.0005, 0.001, 0.002, 0.003, 0.004, 0.008, 0.016} passes the per-scenario check (1.25x uncommitted) on all four kernels. The smallest that does is 0.032 kW, and it costs winter/tariff+cycle +1.3659 % objective against 0.002's +0.0032 % (Figures). This head keeps the design's 0.002 kW, so the per-scenario check is no longer the width's criterion. The owner's review confirms or rejects that reading: `pending owner confirmation`.

Alternatives (lost): a warm start, a split descent, global softening and smoothing the top-k selection (design 344738bb section 5); a budget raise, option (ii), which the brief refuses. For the test: a single committed/uncommitted bound between the head's worst kernel (1.63x) and the base's best (1.73x) leaves 6 % between them, and a fifth kernel could land anywhere in it. A per-kernel table of bounds fits four kernels and refuses a fifth. The same-run ratio needs neither, since the base reads exactly 1.

Out of scope (design section 7, orchestrator decision): #3960's extra evaluations on the */2z/space* scenarios. None of those scenarios moves in this diff (Figures: the sweep's differing set). Carry: dismissed: out of scope by the orchestrator's decision recorded in design 344738bb section 7

## Head

b0548b51f049597cec9ce6f3bd83fbdd6a60c683, measured on merge base 60bf20fb40194468d6edf4f81dba2632449dd37d (origin/main tip e648b60aaeb6c4bd77fcbc8c9ecd2e235413c25e, taken 2026-12-03T23:41Z UTC; `git merge-tree --write-tree origin/main HEAD` exits 0, so no merge).

## Mutation proof

The failing test comes first. tests/stress.py block (g2) imports the production `build_case` and patches `optimizer.DESCENT_HINGE_KW`. Each kernel's run is the block's own source, executed from the head's tests/stress.py against each tree (a scratch driver that `exec`s the text between `# (g2)` and the next check), under `OPENBLAS_CORETYPE=<kernel>`:

| kernel | head (softplus / hard) | base 60bf20fb40 |
|---|---|---|
| SkylakeX | PASS 2120 / 3704 = 0.572x | FAIL 3704 / 3704 |
| Haswell | PASS 1992 / 3172 = 0.628x | FAIL 3172 / 3172 |
| Sandybridge | PASS 2248 / 2976 = 0.755x | FAIL 2976 / 2976 |
| Nehalem | PASS 2070 / 3462 = 0.598x | FAIL 3462 / 3462 |

The fix's own revert, by hand: reverting the batch operand at optimizer.py:5570 (`capacity_batch(grid_power, descent)` -> `capacity_batch(grid_power)`) in a `git archive` copy makes (g2) read `FAIL ... 3172 evaluations softplus, 3172 hard hinge` under Haswell and `FAIL ... 3704 ..., 3704 hard hinge` under SkylakeX. A width too narrow to cure the backtracking is also refused: at 0.0005 kW the ratio reads 2908/3172 = 0.917x (Haswell) and 3262/2976 = 1.096x (Sandybridge), both over 0.9.

`mutant_run.py --probe` from the previous round, at 0cf41d94b0 (production unchanged since but for the `DESCENT_HINGE_KW` comment: `git diff 0cf41d94b0 HEAD -- custom_components` is that comment alone), killing check `env PYTHONPATH=tests/hastub:custom_components:tests python3 tests/features_plan.py`:

    PROOF custom_components/heatpump_optimizer/optimizer.py:5522 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit
    PROOF custom_components/heatpump_optimizer/optimizer.py:5570 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit
    PROOF custom_components/heatpump_optimizer/tariff.py:970 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit
    PROOF custom_components/heatpump_optimizer/tariff.py:1260 LINE_REVERT: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit

The fix review re-ran these and six hand mutants at 0cf41d94b0 (verdict/4070 evidence/mut_fp.log), and each was killed. The scalar operand's revert (optimizer.py:5522) leaves stress (g2) passing: that scenario's descent reads only the batch twin. The objective-twin parity on a descent in features_plan kills it.

## Null control

- (g2)'s hard arm reproduces the base: on every kernel its count equals the merge base's committed count (3704, 3172, 2976, 3462: the base column above), so patching `optimizer.DESCENT_HINGE_KW` to None is the base's descent and not some third solve.
- The ratio is not a kernel artefact: the base reads exactly 1.0000x on all four kernels, and the head reads 0.572x to 0.755x.
- Meter (previous round, re-run by the fix review at 0cf41d94b0, verdict/4070 evidence/null.txt): two base sweeps differ in 0 of 54 scenarios.

## Figures

Kernel width scan, head tree, shoulder/tariff+pv+cycle (scratch probe: per width W, set `tariff.DESCENT_HINGE_KW` and `optimizer.DESCENT_HINGE_KW` to W and run `build_case` committed, then with `optimizer._charge_runs` returning None; `hard` is W = None). Each cell reads committed / uncommitted evaluations, then the committed count divided by that kernel's hard committed count:

| W kW | SkylakeX | Haswell | Sandybridge | Nehalem | worst soft/hard |
|---|---|---|---|---|---|
| hard | 3704/1390 | 3172/1640 | 2976/1720 | 3462/1400 | 1 |
| 0.0005 | 3260/1390 0.880 | 2908/1640 0.917 | 3262/1720 1.096 | 2610/1270 0.754 | 1.096 |
| 0.001 | 2326/1390 0.628 | 2208/1640 0.696 | 2306/1720 0.775 | 2396/1270 0.692 | 0.775 |
| 0.002 | 2120/1390 0.572 | 1992/1640 0.628 | 2248/1720 0.755 | 2070/1270 0.598 | 0.755 |
| 0.003 | 2024/1854 0.546 | 1948/1400 0.614 | 2096/1804 0.704 | 2380/1714 0.687 | 0.704 |
| 0.004 | 2012/1390 0.543 | 2172/1640 0.685 | 2122/1720 0.713 | 2330/1270 0.673 | 0.713 |
| 0.008 | 2018/1728 0.545 | 1950/1448 0.615 | 2086/1566 0.701 | 2268/1474 0.655 | 0.701 |
| 0.016 | 1900/1314 0.513 | 2120/1608 0.668 | 2190/1644 0.736 | 2114/1730 0.611 | 0.736 |
| 0.032 | 1706/1396 0.461 | 1654/1534 0.521 | 1732/1698 0.582 | 1562/1684 0.451 | 0.582 |
| 0.064 | 1420/1520 0.383 | 1494/1780 0.471 | 1544/1298 0.519 | 1590/1674 0.459 | 0.519 |

The 0.002 row and the hard row equal the fix review's per-kernel reads (verdict/4070 evidence/kernels_head.txt, kernels_base.txt). Committed / uncommitted at or under 1.25 on all four kernels: 0.032 and 0.064 only. At or under 0.9 soft/hard on all four: every width from 0.001 up.

Carry 0 (the bisecting fixer's `sweep_counts.py` and `cmp_counts.py`) was run as given on the base and the head in the previous round (base 43118, head 42156 sweep evaluations). It is landed as `dev/audit/harnesses/r11_solve_cost_sweep.py`, which adds the shipped objective and the uncommitted and width arms used below.

The cost of width, Haswell, base 60bf20fb40 against the head at 0.002 and at 0.032 (`python3 dev/audit/harnesses/r11_solve_cost_sweep.py sweep <root> <out> --tariff-only [--hinge-kw 0.032]`, then `cmp base.json <out>`). Differing scenarios: 4 of 8 in each.
- 0.002: shoulder/tariff+pv+cycle 3172 -> 1992 (+0.1611 %), shoulder/tariff+cycle 1616 -> 1474 (+0.0040 %), winter/tariff+cycle and winter/tariff+pv+cycle 1086 -> 1266 (+0.0032 %). Tariff evaluations 11918 -> 10956.
- 0.032: shoulder/tariff+pv+cycle 3172 -> 1654 (+0.6477 %), shoulder/tariff+cycle 1616 -> 1956 (-0.0517 %), winter/tariff+cycle and winter/tariff+pv+cycle 1086 -> 1402 (+1.3659 %). Tariff evaluations 11918 -> 11372.

The 0.002 figures equal the previous round's at base 3a4380aad6. The whole-sweep figures there (54 scenarios, 4 differing, 43118 -> 42156; uncommitted arm 3 differing, 41262 -> 40996) were re-taken by the fix review at 0cf41d94b0 (evidence/cmp_bh.txt, cmp_unc.txt). They are not re-taken here, since production behaviour has not changed since.

Structure: `python3 tests/structure.py` passes. At the merge base it reads class_excess_loc 17045 and module_excess_loc 21797; at the head, 17039 and 21792, which equal the recorded budget. Architecture: `python3 tools/audit/archscore/score.py --diff 60bf20fb40` reads `Architecture score: dS +0.0000 NULL`.

Goldens: `GOLDEN_MODE=drift GOLDEN_REF=60bf20fb40 python3 tests/env_drift.py --all 60bf20fb40` reads `NO UNCLAIMED DRIFT: 56 scenario(s) checked against 60bf20fb40` and `NO STALE FIXTURE: 56 committed fixture(s)`; `1 MAY-DRIFT SCENARIO(S) MOVED, plan only`, so neither claim file changes.

Sibling seams (step 8): `git grep -n "peak_cost_smooth(\|peak_cost_batch(\|capacity(\|capacity_batch(\|_grid_terms(" -- custom_components`. The surrogate's consumers are the `_grid_terms` closures and the two `_solve_objectives` operands, both changed. `peak_cost` (billed) is untouched. The kernel-dependence class in this diff: the checks that read a solve's evaluation count are (g2) and the features_plan width pin's stated figures. Both are measured on all four kernels above.

Scoped gate: `python3 tests/closure.py select --diff 60bf20fb40` reads `MODE: SCOPED -- 32 script(s) run, 6 scoped out`. This pass's delta (tests/stress.py, tests/features_plan.py, one comment in tariff.py) was run alone at the head: tests/stress.py `ALL 123 STRESS CHECKS PASSED` (the (g2) line among them), tests/features_plan.py `ALL 102 FEATURE CHECKS (PLAN SEAM) PASSED`, tests/doc_claims.py `ALL 449 checks PASSED`, tests/typing_ruler.py `ALL 9 typing-ruler checks PASSED`, tests/entities.py `ALL 2865 ENTITY CHECKS PASSED`, tests/harness_headers.py `ALL 112 HARNESS HEADER CHECKS PASSED`. The other scoped scripts read only production behaviour, which this pass does not change; CI runs them.

## Unpinned sites

Diff survivors prepr.sh step 6d drew in this pass (`MUTANT_CMD` features_plan):
- custom_components/heatpump_optimizer/tariff.py:938 CONST_SWAP (`np.logaddexp(0.0, ...)` -> `1.0`): a value check added this pass ("the descent's threshold excess is the hard hinge but for at most hinge_kw * ln 2, reached at the threshold"); `PROOF custom_components/heatpump_optimizer/tariff.py:938 CONST_SWAP: killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`
- custom_components/heatpump_optimizer/optimizer.py:4235 LINE_REVERT (the `_grid_terms` return annotation): an annotation, with no runtime effect, guarded by the existing typing ruler; `VACUOUS custom_components/heatpump_optimizer/optimizer.py:4235 LINE_REVERT rule A: killed by tests/typing_ruler.py, none of which the diff added or changed`


From the previous round, at 0cf41d94b0 (the sites are unchanged). Each was probed with `mutant_run.py --probe` against `tests/features_plan.py`, or mutated by hand where marked, and each is then pinned by `mutation-autofix`.
- custom_components/heatpump_optimizer/tariff.py:770 CONST: a value check (the features_plan width pin); `PROOF ... CONST_SWAP: killed by tests/features_plan.py`
- custom_components/heatpump_optimizer/tariff.py:936 GUARD_OFF: `PROOF ... GUARD_OFF: killed by tests/features_plan.py`
- custom_components/heatpump_optimizer/tariff.py:937 CLAMP_DROP: by hand, `return (0.0)`, which raises `AxisError` in features_plan. The two CLAMP_DROP pins at 9f744fab named this clamp at its old sites (`_peak_excess`, `peak_cost_batch`); they are deleted because the clamp moved into `threshold_excess`.
- custom_components/heatpump_optimizer/tariff.py:939 RETURN_DEL: `PROOF ... RETURN_DEL: killed by tests/features_plan.py`

## Raise justification

No raise: both re-recorded rows fall (Figures).
Payments tried: none owed.
Architecture score: dS +0.0000 NULL

## Red checks

- `tests / mutation` (predicted, not yet run): the 4 sites under `## Unpinned sites` carry no ledger pin, and each is killed by tests/features_plan.py. `mutation-autofix` pins a killed unpinned mutant (ci-autofix.md). Cheaper detector: none to build, because prepr.sh step 6d (`ci_predict.py`, seconds per run) predicted this red before the handoff.

## Forward-carry

- A check that reads a solve's evaluation count is kernel-dependent: the same tree read 1.215x to 1.63x committed/uncommitted across four OpenBLAS kernels. tests/README.md's "A knife-edge optimizer comparison must be measured across BLAS kernels" already states the rule and the same-run remedy this repair takes, so no stage's brief changes. Carry: dismissed: the rule is already in tests/README.md, and (g2) now follows it

## Friction

none
