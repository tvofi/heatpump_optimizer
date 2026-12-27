Fix review: merge 97df6db202d8407eccdf1c917e0003940bc45a38

Review of `R12-ONE-ENGINE-P2` (`origin/handoff/r12-one-engine-p2`, stacked on `origin/handoff/r12-one-engine-p1` at `1ddb1da33f2b6f308417bd1cb553607bc7cea85b`). Round 1 on this head.

Scope (`1ddb1da33f..97df6db202d`, 5 files):
- `M custom_components/heatpump_optimizer/zone_physics.py`
- `A dev/audit/harnesses/r12_exact_zone_step.py`
- `M tests/closures.json`
- `M tests/features_surface.py`
- `D tests/mutation_ledger/killed_by/zone_physics.py/step_air_slab.RETURN_DEL.4ce48fa8.json`

## Summary

The replacement of the coupled backward-Euler air/slab step with the exact symmetric eigendecomposition step (`C^-1/2 G C^-1/2`) is mathematically sound, numerically accurate across ordinary and extreme regimes, bit-for-bit batch-invariant under `np.einsum`, well-tested, and runtime-neutral under `_operators` caching. No code, test, or harness blocker was found.

## Verification

1. **Math and edge-case probe vs independent `scipy.linalg.expm` augmented matrix**:
   - Checked `all_direct_k1`, `all_direct_k4`, `all_slab_k4`, `mixed_dt0`, `zero_loss_disc_coupled`, `tiny_loss_1e-12`, `tiny_loss_1e-300`, `mass_ratio_1e6`, `mass_ratio_1e8`, `mass_ratio_1e12`, `huge_cond_1e6`, `huge_cond_1e10`, `tiny_cond_1e-16`, `large_dt_1000`, `huge_loss_1e6`, and random `dense_32_mixed`.
   - Ordinary and dense 32-group mixed cases: `phi_err <= 2.22e-15`, `gain_err <= 1.94e-16`, `sym <= 4.60e-18`, detailed balance `<= 7.37e-16`, row-sum `<= 1.31e-14`, semigroup `<= 1.78e-15`.
   - Extreme ill-conditioned cases (`mass_ratio_1e12`, `huge_cond_1e10`): finite, non-negative, symmetric, semigroup-consistent (`semi <= 4.29e-16`), `mass_ratio_1e12` energy conservation error `-4.547e-13` (unheated) and `-6.077e-13` (heated).
   - Zero-rate limit `-np.expm1(-decay) / decay`: exact `1.0000000000000000` across `1e-320` to `1e-16`.
   - All-direct (0 slabs) preserves slab array identically. Non-contiguous `u_eff` hits cache. Mutating caller `u_eff` after `build_step_operators` does not mutate `ops.u_eff`.
   - Batch-vs-single invariance: `0/17` mismatches between 17-row batch and single-row steps.
   - `zone_physics.py` runs clean under `np.errstate(all="raise", under="ignore")` even on zero-loss, `mass_ratio_1e12`, and `huge_cond_1e10`.
   - No stale references to removed `StepOperators` fields (`s_inv`, `k_slab_eff`, `dt_hours` on `StepOperators`) remain anywhere in `custom_components/` or `tests/`.

2. **Targeted mutation kills on changed `zone_physics.py` lines** (against the `R12-NZONE-PHYSICS` and `R12-ONE-ENGINE-P2` sections of `tests/features_surface.py`, baseline green): **11/11 killed**:
   - `M1_drop_lru_cache` (drop `@lru_cache(maxsize=4)`): killed (cache identity check)
   - `M2_drop_decay_floor` (remove `np.finfo(np.float64).tiny` clamp): killed (`FloatingPointError: invalid value encountered in divide`)
   - `M3_euler_gain` (`dt_hours` instead of `-expm1(-decay)/decay * dt_hours`): killed (5 fails)
   - `M4_wrong_root_ratio` (invert `root / root[:, None]`): killed (5 fails)
   - `M5_drop_phi_nonneg_clamp`: killed (32-room chain non-negativity check)
   - `M6_drop_gain_nonneg_clamp`: killed (32-room chain non-negativity check)
   - `M7_keep_slab_emitter_in_air` (omit `to_air[:, ops.slabs] = 0.0`): killed (2 fails)
   - `M8_drop_slab_writeback` (omit `new_slab[:, ops.slabs] = after[:, k:]`): killed (4 fails)
   - `M9_omit_k_slab_diag` (omit `+ zones.k_slab` on diagonal): killed (5 fails)
   - `M10_transpose_einsum_phi` (`"bj,jk->bk"`): killed (4 fails)
   - `M11_omit_exp_minus_decay` (`np.exp(decay)`): killed (`FloatingPointError: overflow encountered in exp`)

3. **Harness `dev/audit/harnesses/r12_exact_zone_step.py`**:
   - `run 0/1 2 2` + `read`: row 0 (`d12-installs F | 4 groups`, manual) `new - old = -2.3819` (spread `1.8455 / 1.7985`, `better`); row 1 (`two tank + every part at 3000 L | 1 groups`, manual) `new - old = -0.0002` (spread `0.0008 / 0.0012`, `equal`). Summary: `{'better': 1, 'equal': 1}`, sum number `177.697 -> 175.315`, sum bill `64.884 -> 63.714`, cold/hot K.h `0.000 / 0.000`, median solve time ratio `1.05`.
   - `time 1 4` (`RESULT thread_factor=1.03`): 1 group no valve `0.97x` (6.6 -> 6.4 s), 1 group valve 300 L `0.84x` (15.3 -> 12.8 s), 4 groups no valve `1.02x` (15.2 -> 15.6 s), 4 groups valve 300 L `1.07x` (22.6 -> 24.2 s).

4. **Test suites and policy checks**:
   - `tests/features_surface.py`: `ALL 1327 FEATURE CHECKS (surface) PASSED`
   - `tests/structure.py`: `STRUCTURE RATCHET PASSED` (`class_excess_loc 15515 <= 15515`, `module_excess_loc 19947 <= 19947`, `seam_cut_total 402 <= 402`; unchanged from P1)
   - `tests/class_ratchet.py`: `RESULT classes=27 controls_run=24 void=1 failed=0`
   - `tests/typing_ruler.py` (source-only, `HPO_TYPING_PYTHON` unset): `ALL 11 typing-ruler source checks PASSED`
   - `closure.is_inert("dev/audit/harnesses/r12_exact_zone_step.py")` is `True`; `tests/closures.json` adds it only under `inert_reads` for `tests/class_ratchet.py` and `tests/harness_headers.py`.
   - All 28 remaining ledger pins under `tests/mutation_ledger/killed_by/zone_physics.py/` still match present lines in `zone_physics.py`.
   - `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, `*_budgets.json`, and `tests/golden/*` are untouched in `1ddb1da33f..97df6db202d`.
   - Zero privacy hits in commit diff and log.

## Notes (non-blocking)

1. Note: api-mutability: `StepOperators` returned from `@lru_cache(maxsize=4)` leaves `phi`, `gain`, and `slabs` writeable (`u_eff` is read-only via `np.frombuffer`), unlike `ZoneArrays` in `zone_groups.py` which sets `write=False`. No in-tree caller mutates them.
2. Note: api-dtype-unvalidated: `build_step_operators` passes `u_eff.tobytes()` to `_operators`, which reads it via `np.frombuffer` assuming `float64`; a non-`float64` caller (e.g. `float32` of shape `(2, K)`) would misinterpret bytes as `(1, K)` `float64`. In-tree caller `zone_loss` always produces `float64`.
3. Note: negative-input-clamping: if called outside validated paths with `u_eff < 0` or `dt_hours < 0`, `decay = np.maximum(rate * dt_hours, tiny)` clamps growing/negative modes to `tiny` instead of raising, and zero mass yields `nan` with divide-by-zero warning.
4. Note: test-self-quadrature: `_nz_step_gap` in `tests/features_surface.py` integrates `loss * (air(t) - T_out)` using Gauss-Legendre over `step_air_slab` itself; this review independently checked `phi` and `gain` against `scipy.linalg.expm`.
5. Note: ledger-unpinned-sites: deleted `step_air_slab.RETURN_DEL.4ce48fa8.json` matched the removed backward-Euler `return`; newly drawn `np.maximum`/`return` sites in `_operators` and `step_air_slab` are left to `mutation-autofix`.
6. Note: inherited-conflicts-and-ci: stacked on `1ddb1da33f`, which carries inherited `origin/main` merge conflicts (`comfort_floor.py`, `coordinator.py`, `dhw_charges.py`, `early_cutoff.py`, `optimizer.py`, `slot_drivers.py`, `tests/closures.json`, `tests/features_cycle.py`, `tests/features_dhw.py`, `tests/features_frozen_budgets.json`) and the inherited `hub_solve_writes` memory issue in `entities.py`. `tests/entities.py` has no direct references to `zone_physics` or `StepOperators`; `entities.py`, `harness_headers.py` (dispatches unrelated round-4 harnesses), full gate, `mutation`, and `stress` are left to CI.
7. Note: no-review-packet: no `review-packet:` or `bus-nonce:` was supplied; verdict published directly to `probe/pre-one-engine-p2-97df6db2-local`.
