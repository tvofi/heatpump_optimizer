Fix review: merge eca5da7a7fc262bbb5b7618703f6c4b154496985

bus-nonce: 21b12dc730ba8a5567bd1cc69c8ed156
Round: 1

## Summary

Independent adversarial `fix-review` of PR `#4293` (`fix/r11-d0-guess-energy-seed-r2`, `R11-D0-GUESS-ENERGY-SEED`) at pinned head `eca5da7a7fc262bbb5b7618703f6c4b154496985` against merge base `240838661218ac7ac4f571b86baad9beb1ffc4a0` passes all verification checks cleanly.

- Scope: 3 files changed (`custom_components/heatpump_optimizer/optimizer.py` +14 lines diff, `tests/optimality.py` +95 lines diff, `dev/programme/delivery/4293.md` +1 line; total `67 insertions(+), 43 deletions(-)`). Authored diff over `custom_components/` and `tests/` matches the post-merge head identically.
- Production change: `_dhw_space_starts` (`custom_components/heatpump_optimizer/optimizer.py:2293-2298`) adds `ranked(energy * _DEEP_LOW_ENERGY_START_FRACTION)` (`0.20x` guess energy seed) gated under `if two_zone else ()` alongside `ranked(ref_kwh * _LOW_ENERGY_START_FRACTION)`, while shifting the unconditional trailing seed to `ranked(ref_kwh * _DEEP_LOW_ENERGY_START_FRACTION)`. Single-zone solves remain at 5 unique starts; two-zone solves expand from 6 to 7 unique starts inside headroom.

## Evidence

### Code and Harness Verification

- `ev/harness_probe_flat.log` (`dev/audit/harnesses/r11_d0_solver_basins.py probe flat`):
  - Base `240838661218ac7ac4f571b86baad9beb1ffc4a0` (`ncand=6`):
    - `Haswell`: `prod=108.632169`, `guessdeep refined=108.459112 (d=-0.173058)`
    - `Sandybridge`: `prod=108.641316`, `guessdeep refined=108.868056 (d=+0.226739)`
    - `Nehalem`: `prod=108.646299`, `guessdeep refined=108.462872 (d=-0.183427)`
  - Head `eca5da7a7fc262bbb5b7618703f6c4b154496985` (`ncand=7`):
    - `Haswell`: `prod=108.459112`, `guessdeep refined=108.459112 (d=+0.000000)`
    - `Sandybridge`: `prod=108.641316`, `guessdeep refined=108.868056 (d=+0.226739)`
    - `Nehalem`: `prod=108.462872`, `guessdeep refined=108.462872 (d=+0.000000)`
  - Host CPU (`Intel(R) Xeon(R) CPU @ 2.30GHz`) exposes `avx2=True`, `avx512f=False`; `OPENBLAS_CORETYPE=SkylakeX` aborts with `SIGILL` (`SkylakeX_rc=132`, `ev/gates.log`).
- `ev/optimality_haswell_full.log` (`tests/optimality.py` full file on `Haswell`): `ALL 97 OPTIMALITY CHECKS PASSED`.
- `ev/optimality_slice_kernels.log` (scoped `#921`, `#3881`, `D0-s1-01` slice across `Haswell`, `Sandybridge`, `Nehalem`): `ALL 24 OPTIMALITY CHECKS PASSED` on every kernel:
  - `#921`: `stop-prod : obj 106.47 space 80.22 viol 0.000` vs `stop-rule: obj 108.72 space 78.47 viol 0.000` on `Haswell`, `Sandybridge`, and `Nehalem`.
  - `#3881` (`continuation_low_tank`): `regression=+0.000000` (`Haswell` `105.640213`, `Sandybridge` `105.647294`, `Nehalem` `105.647614`).
  - `D0-s1-01` (`gap=+0.000000` across all 9 cells and all 3 kernels; `candidates=7` / `challenger_candidates=10` on two-zone, `5` / `7` on `flat-48h`, `away-setback`, `combi`):
    - `winter_typical`: `87.493397` (`Haswell`), `87.931122` (`Sandybridge`), `87.873200` (`Nehalem`)
    - `winter_moderate`: `106.867625` (`Haswell`), `106.631031` (`Sandybridge`), `106.875485` (`Nehalem`)
    - `flat`: `108.459112` (`Haswell`), `108.641316` (`Sandybridge`), `108.462872` (`Nehalem`)
    - `flat-48h`: `166.536965` (`Haswell`), `166.536965` (`Sandybridge`), `166.536958` (`Nehalem`)
    - `away-setback`: `90.494588` (`Haswell`), `90.494587` (`Sandybridge`), `90.494576` (`Nehalem`)
    - `combi`: `88.123771` (`Haswell`, `Sandybridge`, `Nehalem`)
    - `priced-stops`: `88.607258` (`Haswell`), `88.607265` (`Sandybridge`), `88.607263` (`Nehalem`)
    - `wood-coil`: `103.291312` (`Haswell`), `103.297819` (`Sandybridge`), `103.186307` (`Nehalem`)
    - `wood-coil-unsensed`: `111.156621` (`Haswell`), `111.156650` (`Sandybridge`), `111.156661` (`Nehalem`)

### Premise Re-derivation and Null Controls

- `ev/probe_921_premise.log` (`#921` on production full objective across `Haswell`, `Sandybridge`, `Nehalem`, `breach=2385.988161`, `viol=0.0000`):
  - `prod_1e-6`: `obj=106.468948` (`Sandybridge`: `106.468947`), `def=14.298550..52`, `space=80.2228`
  - `both_1e-5` / `both_1e-4`: `obj=108.332559`, `def=15.467134`, `space=80.7528` (`0.358%` below `1e-3`, inside the `1.03%` upper bound)
  - `both_1e-3`: `obj=108.722029`, `def=19.185053..56`, `space=78.4703` (`+2.072%` above `prod_1e-6`)
  - `both_1e-2`: `obj=110.262289`, `def=15.500322`, `space=83.0998`
  - `ms_only_1e-3`: `108.127405` (`Haswell`), `108.722029` (`Sandybridge`, `Nehalem`); `ms_only_1e-4`: `108.127405` (`Haswell`), `108.332559` (`Sandybridge`, `Nehalem`); `restart_only_1e-3`: `106.468948` (`Sandybridge`: `106.468947`).
- `ev/ftol_cell_search_check.log` (`r10_ftol_cell_search.py` spot check): old `1:winter_narrow:shoulder` cell flips sign (`min_gap=+1.730` `Haswell`, `-1.685` `Sandybridge`, `-5.209` `Nehalem`) and `1:winter_moderate:winter_cold` is `-2.233` on all 3 kernels, confirming the `#921` premise shift to the DHW two-zone full-objective test.
- `ev/probe_d12_extra.log`: 7 extra D12/D0 cells (`twozone_combi_504l`, `twozone_flow_sp_valve`, `twozone_manual_valve_buf`, `twozone_dhw_cold_tank`, `twozone_dhw_large_tank`, `twozone_zero_evidence_sched_off`, `twozone_zero_evidence_learned`) all report `gap=+0.000000` and `ncand=7`.
- `ev/two_descent_arm_scan.log` (`r11_two_descent_arm_scan.py scan`): `branch=True` across `-10..+10 degC`; shipped arm equals the lowest arm (`excess=+0.0000` on 9/11 rows, `+0.1234` at `t=+6`, `+0.2356` at `t=+8` where `shipped` matches the unpriced/operand arm).

### Mutations, Drift, and Gates

- `ev/mutant_probe_ftol.log` and `ev/mutant_probe_seed_fast.log` (`tools/audit/seat/mutant_run.py --probe --diff 240838661218ac7ac4f571b86baad9beb1ffc4a0...HEAD`): all 7 mutant probes `PROOF`-killed by `tests/optimality.py` (`ftol_1e5`, `ftol_1e4`, `ftol_1e3`, `ftol_1e2`, `ungate_guess_020_single_zone`, `custom_components/heatpump_optimizer/optimizer.py:2297 LINE_REVERT`, `custom_components/heatpump_optimizer/optimizer.py:2295 STMT_DEL`).
- `ev/gates.log`:
  - `tests/mutation_table.py --pin-killed --base 240838661218ac7ac4f571b86baad9beb1ffc4a0`: `475 unpinned site(s) of 9473 candidate sites, 475 at the ratchet base`, `PIN KILLED -- 0 new unpinned site(s)` (matches CI `tests / mutation` job `151832160837`).
  - `ev/env_drift_sensitive.log` & `ev/env_drift_all.log`: `NO UNCLAIMED DRIFT: 56 scenario(s) checked against 240838661218ac7ac4f571b86baad9beb1ffc4a0`, `NO STALE FIXTURE: 56 committed fixture(s)` (`54` byte-identical, `2` `MAY-DRIFT` plan-only: `shoulder_two_zone` 435 leaves, `tariff_plus_two_zone` 814 leaves).
  - `tests/structure.py`: `STRUCTURE RATCHET PASSED` (21/21 `ok`; `class_excess_loc 16606 <= 16606`, `module_excess_loc 21579 <= 21579`, `seam_cut_total 415 <= 415`, `max_cc 44 <= 44`). PR body `## Figures` reflects pre-merge `3d7b9f6f88..82f3e59aab` (`16746`/`21648`/`9479`); post-merge at `eca5da7a7fc2` against `240838661218` all ratchets pass with zero raises.
  - `tests/comment_ratchet.py`: `comment_ratchet: OK` (`files=229 long_units_base=2262 long_units_head=2261`).
  - `tests/doc_claims.py`: `ALL 473 checks PASSED`.
  - `tests/env_drift.py --claims-only origin/main`: `claims hygiene: origin/main ok`.
  - `tools/policy/budget_raise_gate.py`: `RESULT budget_raises=0 count`, `PASS: no budget raise; no owner review is owed`.
  - `tools/audit/archscore/score.py`: `Architecture score: dS +0.0000 NULL` vs merge base `240838661218ac7ac4f571b86baad9beb1ffc4a0` (and vs `518e7d94ee78`; later `origin/main` `8f9ebc55344d` reduced `coord_footprint` `2493->2489` in `coordinator.py` outside `#4293`'s diff).
  - `tools/audit/carry_audit.py pr 4293`: `CARRY-AUDIT #4293: 0 finding item(s): 0 routed, 0 unrouted, 0 bad destination(s)`.
  - `VERSION` (`10.4.9`), `custom_components/heatpump_optimizer/manifest.json` (`10.4.9`), `RELEASE_NOTES.md` (`## v10.4.9`), and `dev/governance/roles/` untouched (`0` diff lines).
  - `git merge-tree --write-tree origin/main eca5da7a7fc262bbb5b7618703f6c4b154496985`: clean (`089a3cbff6192e158580891af9cfabfd66b3729d` prior, `176b410cbd753f780959ae640b593884a3f1bd9b` on updated `origin/main`).
  - `tools/audit/seat/merge_train.py classify`: `GREEN eca5da7a7fc262bbb5b7618703f6c4b154496985 pending: none red: none stage: verdict ready cause: none reds: tests / nightly-status=introduced`. Live CI runs `49339656422` and `49339669590` pass `gate`, `tests / fast (3.14, 1-4/4)`, `tests / replay`, `tests / closures`, `tests / coverage`, `tests / mutation`, `budget-raise-gate`, `arch-score`, `pr-contract`, and `governance/*`; only non-blocking `tests / nightly-status` fails (`17s`).
