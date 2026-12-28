Fix review: merge 64052f9ed263caa00cc3b0f92fb45b1674ad0684

Round: r7 delta review (PR #4967, head 64052f9ed263caa00cc3b0f92fb45b1674ad0684, prior r6 head 58b322feeedad01367a2644984560484c45f4f52, merge-base 2386678fec1195e252a556ede50afa058df8235b, origin/main ae18a63e4df35cc7dcfc8ab00ca944a005c95529).

All 6 blocking findings from r6 (`origin/probe/rev-4967-a8db3f07:verdict.md`) are resolved and independently verified from a detached worktree on CT 121.

## Prior r6 findings verified

1. **Monotonicity across `tank_c = lift_c`**: RESOLVED. `_step_series_lift` replaces `_series_step_tank` with an 8-substep smooth integrator. Test parameters (`fl=40.484375`, `alpha=2.0690`): `max_drop_tp=+0.000000`. Two-zone (`tc=40.45..40.50`): monotonic. 2 L..500 L sweep (`alpha=2.06..515.92`): `worst_drop_0=0.000000`, `worst_drop_p=0.000000`. `stv_store_combi_hybrid` (`tc=35.0..38.0`): monotonic (`err_p=-0.0344..+0.0000`).
2. **Continuity across `alpha = 1.0`**: RESOLVED. Exact bracketing across `alpha=0.990..1.010`: `hold=50.0` gives constant `err=-0.003746..-0.003745 K`; `hold=None` (`lit=1042.24..1021.60L`) gives `err=-0.001761..-0.001797 K`. Zero jump discontinuity.
3. **`thermal_power` and `q_buf_loss` accuracy**: RESOLVED. Against 1000-substep `series_lift` reference: `(0, 0)` err `-0.0014..+0.0014 K`, `(12, 0)` err `-0.0410..-0.0000 K`, `(12, 2.5)` err `-0.0222..-0.0000 K`, `(4, 1.5)` err `-0.0020..+0.0008 K` (down from `+3.07 K` in r6).
4. **`source.capacity_kw` clipping**: RESOLVED. Asymmetric two-zone (`z_rad=20.0`, `z_floor=35.0`, `fl=45.0`, `tc=35.0`, `cap=1.0 kW`): `r7 st=-0.902410 kW, src=+1.000000 kW, tout=36.555879` vs 1000-substep `ex st=-0.901775 kW, src=+1.000000 kW, tout=36.554785` (`err=-0.000635 kW / +0.001094 K`, no sign flip).
5. **Merge conflicts against `origin/main` & `.github/workflows/tests.yml` union**: RESOLVED. `git merge-tree --write-tree origin/main 64052f9ed263caa00cc3b0f92fb45b1674ad0684` exits 0 (`LEDGER-MERGE: resolved tests/closures.json`, tree `fcffeedb8636de41779a48a0468015cc8f408d23`). True merge-base diff `2386678fec..64052f9ed2` on `.github/workflows/tests.yml` cleanly retains `install_replay.py --self-test` and adds `setup-outcomes` with no reverts of main.
6. **CLI flag shadowing (`tests/setup_outcomes.py`)**: RESOLVED. Mocked probe of `--curated-only --probe-combi` runs both lanes (`load_curated`, `load_described`, `c24`, `c42`, `c39`) and propagates `rc=1` when curated fails and combi passes.

## Independent checks

- RESULT scalar-vs-batch parity: `max_diff=0.000000000000e+00`
- RESULT tests/structure.py: rc=0 STRUCTURE RATCHET PASSED (`module_excess_loc 19615 <= 19615`, `in_function_copies 0 <= 0`, 0 raises)
- RESULT tests/closure.py no-copies: rc=0 no test file defines a symbol production also defines
- RESULT tests/guard_pins.py: rc=0 ALL 667 GUARD PIN CHECKS PASSED
- RESULT tests/physics_metamorphic.py: rc=0 ALL 38 PHYSICS METAMORPHIC ORACLES PASSED (7.34s)
- RESULT tests/features_model.py: rc=0 ALL 755 FEATURE CHECKS (MODEL SEAM) PASSED
- RESULT tests/mutation_table.py --scope changed --base 58b322feeedad01367a2644984560484c45f4f52 --max 0: rc=0 MUTATION TABLE PASSED (empty pool; 762 unpinned sites vs 775 at r6 base)
- RESULT tests/env_drift.py --claims-only origin/main: rc=0 claims hygiene: origin/main ok
- RESULT version-files-untouched: 0 diff on VERSION, manifest.json, RELEASE_NOTES.md vs merge-base 2386678fec
- RESULT budgets: structure_budgets.json and coverage_budgets.json moved down only vs merge-base 2386678fec

## Notes

Note: 2 L ultra-stiff tank (`alpha=515.92`) retains `max_abs_err_p=1.0318 K` due to 8-substep discretization (monotonic with `worst_drop=0.000000`). Realistic 50 L..500 L tanks are `0.0357..0.3436 K`.
