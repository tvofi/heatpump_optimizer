Question: T3 (tests/features_plan.py) is red on every CI runner without AVX512 (AMD EPYC 7763), and so is the descended arm's P1 pairing that tests/features_model.py pins. The root is the open zero-power-builds carry (R11-NIGHTLY-COLD-RANK, roster carry 6, design.md:116 at `5c457b70`): the descended arm's `_co_optimize` coil replan is priced at a wood forecast taken before its own space re-solve. Fixing that is an L change in the `_co_optimize` seam. It has no approved design and no live owner (R11-SEAM-SOLVER-COOPT is `done`). The descended arm cannot be withdrawn the way the all-off arm is, and its other fallback (the entry build) is mispriced as well. So no hotfix fixes this at the root without weakening T3. Do you want a designer dispatched on zero-power-builds (fixer.md step 17, designer.md), or another ruling for the interim red on main?

Seat: fixer-r11-hotfix-features-plan-t3, base origin/main `e5dc864180498dc38d105172055287418fed6427` (main had not moved at 2026-12-13 ~17:40Z). No code pushed: nothing below is a fix.

## Findings, each with its command and control

1. **The culprit is #4183 (3a96a018), which introduced T3. T3 has been red since that merge, not since a later one.** It is not #4275: that PR's only tests/requirements-ci.txt change is idna 3.20 -> 3.21 (`git diff 5c7dbfa97d e5dc864180 -- tests/requirements-ci.txt`). The figures are bitwise identical at every tree tested, with numpy's AVX512 dispatch off (env below):
   - 3a96a018 (#4183): `max |priced - published coil read| 1.1728 K ... max |credited - applied| 0.009930 kW`, FAIL
   - 98f4f5e8 (#4175): the same figures, FAIL
   - e5dc8641 (main): the same figures, FAIL. CI run 49127794534 job 151124550979 prints exactly these figures.
2. **The trigger is the CPU's SIMD dispatch in numpy. It is not BLAS and not a dependency version.** CI's red job ran on AMD EPYC 7763 with `blas Haswell` and numpy 2.5.5 / scipy 1.18.1. This container has the same stack, Python 3.14.7, OPENBLAS_CORETYPE=Haswell, and an AVX512 Intel CPU. Here T3 passes: the whole script exits 0 (`ALL 303 FEATURE CHECKS (PLAN SEAM) PASSED`), with gap 0.0164 K / 0.000084 kW. The gap moves with the BLAS kernel alone and stays under the 0.05 K cap: SkylakeX 0.0000, Sandybridge 0.0002, Haswell 0.0164, Nehalem 0.0430. Turning numpy's AVX512 dispatch off reproduces CI bit for bit: `NPY_DISABLE_CPU_FEATURES="X86_V4 AVX512F AVX512CD AVX512VPOPCNTDQ AVX512VL AVX512BW AVX512DQ AVX512VNNI AVX512IFMA AVX512VBMI AVX512VBMI2 AVX512BITALG AVX512FP16 AVX512BF16 AVX512_SKX AVX512_CLX AVX512_CNL AVX512_ICL AVX512_SPR GFNI VPCLMULQDQ VAES"` gives 1.1728 K / 0.009930 kW. Runner census for #4154's run 49127019587:
   - shard 3/4 on EPYC 7763 (Zen3, no AVX512): T3 FAIL
   - shard 4/4 on EPYC 9V74 (Zen4, AVX512): features_model P1 ok
   - shard 4/4 at main's run, on Xeon 8573C (SkylakeX): ok
   tools/audit/seat/cloud-setup.sh `--kernels` varies only OPENBLAS_CORETYPE. It cannot see this axis.
3. **The failing arm is the descended (both) arm, whatever happens to the all-off arm. T3's off-arm withdrawal is correct.** All of the following were run with AVX512 dispatch off, on the same fixture (`_cr_solve`):
   - T3 itself: `loops [None]` (the off arm is withdrawn), `ranked 0`, the descended arm ships, P1 is 1.1728 K
   - the off arm withdrawn with no loop builds at all (a `_published_walk` stub returning None for it): 1.1728 K, `P=_co_optimize`
   - unforced, with real `_better_objective`: 1.1728 K, `P=_co_optimize`
4. **tests/features_model.py's merged P1 live checks are red under the same dispatch.** These are "the wood temps the DHW planner prices the coil at are the published plan's" and "and the draws it credits ...". The block was run alone: lines 1-62 plus 2019-2096 of tests/features_model.py at e5dc8641.
   - AVX512 on: `True True 0.0164 K ... 0.000084 kW`
   - AVX512 off: `False False 1.1728 K ... 0.009930 kW, P=_co_optimize B=_co_optimize Q=_co_optimize`
   They stay green on CI only while shard 4 draws an AVX512 CPU. Any shard-4 job on an EPYC 7763 turns main red with the same defect.
5. **Mechanism.** In `HeatPumpOptimizer._co_optimize` (optimizer.py), the coil replan is built at `planner._dhw_coil_wood_forecast(h, space_power, dhw_power)`. That is the pre-replan pair, and not even its walk inputs W. The replan is then adopted on score together with `candidate_space`, a new space descent. The published walk reads the coil under `candidate_space`, so the gap is however far the re-descent moved the space plan: 0.0164 K on the AVX512 path and 1.1728 K on the AVX2 path. The #4183 design names this row and leaves it out of P2. It also records the const-8 fixture reaching it naturally at main (1.5657 K / 0.013257 kW).

## Fixes considered, and why each stops here

- **Change T3 so it does not assert the descended arm's P1 caps, or pick a fixture where it holds.** This weakens or loosens T3 (refused by the brief). It would also leave features_model.py's P1 checks red on a Zen3 draw.
- **Pin numpy's dispatch in CI (NPY_DISABLE_CPU_FEATURES on every runner).** This hides a production mispricing that users' CPUs reach, and it moves every value-bearing golden recorded on AVX512. It is not a root fix.
- **A self-pricing loop for the descended arms, with the replan adopted only when converged.** On non-convergence the arm falls back to the entry build, which is priced at zero-power wood: the :5909 row, itself mispriced. Withdrawal is not available: the both arm is the solve's fallback. Choosing between a bounded gap, more rounds, or a different fallback is a design decision in an L seam (designer.md), and it moves coil goldens on every descended arm.

## Reproduce (about 45 s per tree)

The T3-only runner is lines 1-61 of tests/features_plan.py, plus that file's `R.section("The all-off arm prices its hot water at its own walk ...")` block up to the `# T5: clamped` comment. Run it from `tests/` with `PYTHONPATH=hastub:.`, with and without the NPY_DISABLE_CPU_FEATURES value above.

Carry: R11-NIGHTLY-COLD-RANK (item zero-power-builds is the root of main's T3 red and of the CPU-bound P1 checks in tests/features_model.py; it needs a designer in the `_co_optimize` seam; the seat stopped for the orchestrator's ruling)
Friction: seat identity. The fire body pins `hpo-fixer`, while PROMPT.md's standing terms say `tvofi`. This commit uses the fire body's `hpo-fixer`, pending owner confirmation. Carry: dismissed: recorded for the relay, no code depends on it
