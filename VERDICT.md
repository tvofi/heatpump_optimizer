Fix review: blocked 0cf41d94b0797c67e2c1578f906a480f815c8b1d test-kernel-dependent: stress.py (g2) passes 1.25x only under OpenBLAS Haswell; head reads 1.525x SkylakeX, 1.307x Sandybridge, 1.63x Nehalem

bus-nonce: dfcb08b8dbe64ce8d6d7ee0b0d6daf32

## Block

The new stress.py check (g2) bounds shoulder/tariff+pv+cycle's committed descent evaluations by 1.25x its uncommitted count. Evaluation counts follow the OpenBLAS kernel's summation order, and the bound and DESCENT_HINGE_KW = 0.002 were both fitted on one kernel, Haswell, which this environment pins and where the head reads 1992/1640 = 1.215x. CI's tests jobs leave OPENBLAS_CORETYPE unset (kernel-points.yml: `native`, "the one the `fast` job's ... run sees"), so the runner's own CPU picks the kernel. Under `cloud-setup.sh --kernels` the same probe (ev/g2_kernel_probe.sh: harness sweep --tariff-only, committed vs --uncommit) reads at the head:

- SkylakeX 2120/1390 = 1.525x (FAIL)
- Haswell 1992/1640 = 1.215x (pass)
- Sandybridge 2248/1720 = 1.307x (FAIL)
- Nehalem 2070/1270 = 1.63x (FAIL)

So (g2) is red on any runner whose native kernel isn't Haswell-class, e.g. an AVX-512 Intel host, which selects SkylakeX. As a gate test it turns red by host rather than by code, and a full push to main lands on whatever runner it gets. The body's "smallest width passing the per-scenario check" holds on Haswell only: no width in {0.0005, 0.001, 0.002} passes on the other three kernels. Under Haswell the scan is also not monotone above 0.002 (0.004 reads 2172 = 1.324x), so the width is a point fit, not a threshold.

The production change itself is sound under every kernel. At the base the ratio is 2.665x SkylakeX, 1.934x Haswell, 1.73x Sandybridge and 2.473x Nehalem; the head lowers each (ev/kernels_base.txt, ev/kernels_head.txt). What blocks is the test's bound, and the "smallest passing width" claim and the constant pin (features_plan "_hz_w == 0.002") that rest on it. A fix keeps the regression detector honest across kernels: a bound that every kernel CI can land on meets at the head and the base fails (the base's best kernel is 1.73x, the head's worst 1.63x), or a per-kernel derivation. The width is then re-justified across kernels. The kernel-points lane (label `kernel-points`) can measure the runner's native kernel.

## Findings

- Residual: the structure figures quoted in the body (class_excess_loc 17046 -> 17040, module_excess_loc 21798 -> 21793) are the authored head's. At 0cf41d94b0797c67e2c1578f906a480f815c8b1d, `tests/structure.py` reads 17039 and 21792, which equal the re-recorded budget, and at 3a4380aad6 it reads 17046 and 21798. The downward re-record is earned: the comment cut in `_grid_terms` and no raise. Carry: dismissed: paperwork; the head's numbers are re-derived here and the ratchet passes at the head

## Evidence

RESULT merge-tree: `git merge-tree --write-tree origin/main 0cf41d94b0797c67e2c1578f906a480f815c8b1d` exit 0, no conflict.
RESULT version: VERSION, manifest.json, RELEASE_NOTES.md and tests/golden/ are unchanged in the three-dot diff from 60bf20fb40.
RESULT mutation proof (ev/mutants.py, ev/mut_fp.log): each mutant is killed by tests/features_plan.py. Batch operand revert (optimizer.py:5570): 1 FAIL. Scalar operand revert (5522): 2 FAIL. Hard hinge in _peak_excess (tariff.py:970): 4 FAIL. Hard hinge in peak_cost_batch (1260): 3 FAIL. Hinge forced on in the scalar closure: 2 FAIL. Hinge forced on in both closures: 2 FAIL. The head itself reads ALL 101 FEATURE CHECKS (PLAN SEAM) PASSED (ev/features_plan_head.log). The tree was restored afterwards.
RESULT sweep base vs head, Haswell (ev/cmp_bh.txt): 4 of 54 scenarios differ, evals 43118 -> 42156. shoulder/tariff+pv+cycle 3172 -> 1992 (E0 1640), objective +0.1611 %; shoulder/tariff+cycle +0.0040 %; winter/tariff+cycle and winter/tariff+pv+cycle +0.0032 %. These match the body.
RESULT uncommitted arm (ev/cmp_unc.txt): 3 scenarios differ, 41262 -> 40996, matching the body.
RESULT null control (ev/null.txt): two base sweeps, 0 of 54 differ.
RESULT width scan, Haswell (ev/widths.txt): 0.0005 2908 (1.773x), 0.001 2208 (1.346x), 0.002 1992 (1.215x), 0.004 2172 (1.324x).
RESULT kernels (ev/kernels_head.txt, ev/kernels_base.txt): as under Block.
RESULT class rule: `git grep` over custom_components finds the surrogate's consumers only in `_grid_terms` and the two `_solve_objectives` operands, all in the diff. `peak_cost` (billed) is untouched. The scored objective keeps the hard hinge, as the features_plan "scored ... keeps the hard threshold" check shows, and the mutant that forces the hinge on in the scored path kills it.
RESULT harness: dev/audit/harnesses/r11_solve_cost_sweep.py is the fixer's, landed in this PR. No finder's harness is named. The finder's own instrument is the stress sweep, and the harness wraps it.
RESULT CI at review: `merge_train.py classify 0cf41d94b0797c67e2c1578f906a480f815c8b1d --pr 4070` printed WAIT throughout (ev/classify.log; last: "WAIT 0cf41d94b0797c67e2c1578f906a480f815c8b1d pending: gate red: none"). This block does not depend on CI.
RESULT env_drift: not re-run (a heavy golden run, which CI's gate covers). No claim file changes in the diff.
Round: first.
