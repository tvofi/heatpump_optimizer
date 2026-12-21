Fix review: blocked 54b6a58aeb0d824fe3180659b9ea6c2f4df5e9d0 tests-red: tests/features.py:12210-12218 still asserts pre-fix single-zone combi counts in DHW term (0.0 vs expected 34.7072)

Round: 3 (delta review of PR #4807 from R2 head 872e317d56205b34a7a5863fa8ef2a3a550db58f to R3 head 54b6a58aeb0d824fe3180659b9ea6c2f4df5e9d0; note: a fourth round owes a re-cut per fix-review.md).
Base: 8178ae9f363ace2c6a66a59ee2322d0c08012cb7 (origin/main at base; VERSION 11.0.0).
Head: 54b6a58aeb0d824fe3180659b9ea6c2f4df5e9d0 (confirmed via git ls-remote origin refs/pull/4807/head and refs/heads/fix/r12-seam-solver-publish).
Role diff (merge-base...origin/main -- dev/governance/roles/): empty.
Merge tree (git merge-tree --write-tree origin/main 54b6a58aeb0d824fe3180659b9ea6c2f4df5e9d0): 47a435047ea006533c222ed962efe3ce44778ff5 (clean, rc=0).

## Blocking findings

1. `tests-red`: `tests/features.py:12210-12218` (`R10-COMBI-TANK-STORE`, added in `89ab7e7f48`).
   - That existing check asserts the pre-fix single-zone valved combi contract:
     `"combi settlement: two-zone counts the store once, as the buffer; single-zone counts it as the DHW term at the store's capacity; off, the separate tank's"`
     with `abs(_ct_terms_st[1] * _ct_off.dhw_tank_thermal_mass - _ct_terms_st[2] * _ct_s.capacity_kwh_per_c) < 1e-12`, where `_ct_stored(p)` is `_stored_thermal_energy(include_dhw=True) - _stored_thermal_energy(include_dhw=False)` and `_ct_p = _ct_params()` (`two_zone_enabled=False`, `mixing_valve_mode="smart_write"`, `buffer_tank_volume=504.0`, `dhw_enabled=True`, `dhw_combi_tank_enabled=True`, `combi_potable_volume_l=40.0`).
   - Because `optimizer.py:6642` now correctly excludes single-zone valved combi stores from the DHW term (moving them solely into the buffer term guarded at line `6640`), `_ct_stored(_ct_p)` is now `0.0` instead of `34.7072`, breaking `tests/features.py:12210-12218`.
   - Measured (`evidence/features-12210-regression.txt`):
     - `HEAD 54b6a58aeb0d`: `_ct_terms_st = (0.0, 0.0, 12.759999999999991, 12.759999999999991)`, `lhs=0.0`, `rhs=8.052070399999995`, `abs(lhs-rhs)=8.052070399999995`, `PASS=False`.
     - `R2 872e317d5620` (where line `6642` double-counted and falsely masked this check): `_ct_terms_st = (0.0, 34.7072, 12.759999999999991, 12.759999999999991)`, `lhs=8.0520704`, `rhs=8.052070399999995`, `abs(lhs-rhs)=5.329070518200751e-15`, `PASS=True`.
     - `BASE 8178ae9f363a`: `_ct_terms_st = (0.0, 34.7072, 12.759999999999991, 12.759999999999991)`, `PASS=True`.
   - No other `combi` test in `tests/*.py` asserted the old single-zone DHW-term contract (`tests/features.py:12210-12218` is the sole hit).
   - Required change: update `tests/features.py:12210-12218` in place (keeping `tests/features.py` at or under `tests/features_frozen_budgets.json` `lines: 106226`; currently `106226` with `tree_refusals=[]`) so it asserts both `_ct_terms_st[0] == 0.0` and `_ct_terms_st[1] == 0.0` (single-zone and two-zone valved combi both excluded from the DHW term, with `_ct_terms_st[2] > 0.0` and `_ct_terms_st[3] == _ct_terms_st[2]` preserving separate-tank `GUARD_OFF` kill coverage).

## Prior R2 blocking finding status

1. R2 `regression` (`optimizer.py:6406,6642`, single-zone valved combi store 2.0x double-count): RESOLVED in production code.
   - `optimizer.py:6406` (`_deferred_energy_cost`) and `optimizer.py:6642` (`_stored_thermal_energy`) both now read:
     `if include_dhw and not (p.dhw_store.combi and mixing_valve.buffer_modelled(p.two_zone_enabled, p.mixing_valve_mode)):`
     matching the buffer guards at `optimizer.py:6402` and `optimizer.py:6640`.
   - Measured (`evidence/combi-probes.txt`, verified imported `optimizer.__file__` in isolated overlay):
     - Across `manual`, `smart_read`, and `smart_write`, with `combi_potable_volume_l` in `{0.0, 40.0}`, `tz=False` matches `tz=True` identically:
       - `pot=0`: `gap=gap_no_dhw=want=2.320000`, `dc=dc_no_dhw=0.629686`, `iso_gap=0.000000`, `iso_dc=0.000000` (vs R2 `tz=False`: `gap=4.640000`, `dc=1.259372`, `iso_gap=2.320000`, `iso_dc=0.629686`).
       - `pot=40`: `gap=gap_no_dhw=want=2.784000`, `dc=dc_no_dhw=0.755623`, `iso_gap=0.000000`, `iso_dc=0.000000` (vs R2 `tz=False`: `gap=5.568000`, `dc=1.511247`, `iso_gap=2.784000`, `iso_dc=0.755623`).
     - R2 end-state isolation (`buf 30.271 -> 46.414`, `dhw 55.0 -> 46.414`, `caps={"buffer": 60.0, "dhw": 51.176}`): `HEAD` `tz=False` and `tz=True` both return `dc_true=-1.168978`, `dc_false=-1.168978`, `diff=0.000000` (vs R2 `tz=False`: `dc_true=-0.865174`, `diff=0.303804`).
     - Full `optimize()` executes cleanly on both `tz=False` (`predicted_cost=21.056493`, `buf_len=49`) and `tz=True` (`predicted_cost=25.266146`, `buf_len=49`).
     - Null controls preserved: `35L_valved_combi_flag` (`combi=False`, `bm=True`, `gap=2.726000`, `dhw_share=2.320000`), `200L_unvalved_combi_flag` (`combi=False`, `bm=False`, `gap=2.320000`, `dhw_share=2.320000`), `1z_valved_sep_dhw` and `2z_valved_sep_dhw` (`combi=False`, `bm=True`, `gap=4.640000`, `dhw_share=2.320000`).
     - Note on test probe: `2z_valved_wood_coil` used a non-coil config key in the probe script (`combi=True`); excluded from null-control claims.
   - Mutation proofs on `tests/features_plan.py` `R12-SEAM-solver-publish` block (`evidence/mutation-proofs.txt`, verified overlay import path):
     - `HEAD_unmodified`: `rc=0` (`ALL 8 FEATURE CHECKS (PLAN SEAM) PASSED`).
     - `NULL_comment_6406`: `rc=0` (`ALL 8 FEATURE CHECKS (PLAN SEAM) PASSED`).
     - `MUT_revert_6406_only` (`p.two_zone_enabled`): `rc=1` (`1 of 8 ... FAILED`, `dc=1.802974/1.363478`).
     - `MUT_revert_6642_only` (`p.two_zone_enabled`): `rc=1` (`1 of 8 ... FAILED`, `gap=5.336000/2.668000`, `dc=2.287461/1.363478`).
     - `MUT_revert_both_6406_6642`: `rc=1` (`1 of 8 ... FAILED`, `gap=5.336000/2.668000`, `dc=2.726957/1.363478`).
     - `MUT_drop_not_6642`: `rc=1` (`1 of 8 ... FAILED`, `gap=5.336000/5.336000`, `dc=2.287461/2.287461`).
     - `MUT_revert_6402`: `rc=1` (`2 of 8 ... FAILED`).
     - `MUT_revert_6640`: `rc=1` (`3 of 8 ... FAILED`).
     - `MUT_guard_off_6406`, `MUT_guard_off_6642`, `MUT_drop_not_6406`: `rc=0` inside `R12-SEAM-solver-publish` alone because that block only constructs combi installs (`combi=True`); separate-tank DHW checks live in `tests/features.py:12210` and `tests/features.py:29775`.
   - Two deleted ledger pins (`HeatPumpOptimizer._deferred_energy_cost.GUARD_OFF.f5c46daf.json` and `HeatPumpOptimizer._stored_thermal_energy.GUARD_OFF.f5c46daf.json`) both anchored the rewritten line `"        if include_dhw and not (p.dhw_store.combi and p.two_zone_enabled):"` and are legitimately removed.

## Notes (non-blocking)

Note: ci-pending: at verdict snapshot (`evidence/closure-agreement-ci.txt`), CI for `54b6a58aeb0d` was queued/running: `prelude`, `cancel-superseded`, and `budget-raise-gate / budget-raise-gate` pending; `arch-score / arch-score` passed; `codeql`, `governance`, `hassfest`, `kernel-points`, `tests`, and `validate` skipping on the superseded/earlier run snapshot.
Note: carry-missing: `card_drift.mjs` `execFileSync` 1 MiB buffer failure remains dismissed in `## Forward-carry` (unchanged from R1/R2).
Note: pre-existing: `optimizer.py:5869` (`_replay_end_state`) still passes shipped `optimal_power` instead of received `heat_space` (unchanged from R1/R2).

## Verified checks

- `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, and `RELEASE_NOTES.md`: untouched (`git diff merge-base...HEAD` empty).
- `python3 tests/structure.py`: `rc=0` (`STRUCTURE RATCHET PASSED`).
- `python3 tests/env_drift.py --claims-only origin/main`: `rc=0` (`claims hygiene: origin/main ok`).
- `python3 -I tools/audit/seat/ref_privacy.py --check --ref HEAD`: `rc=0` (`396 line(s) added since 8178ae9f363a judged, 0 refused`).
- `python3 -I tools/audit/seat/tmp_paths.py --check`: `rc=0` (`0 refused, 0 stale allow entries`).
- `python3 tests/closure.py no-copies`: `rc=0`.
- `python3 -I tools/policy/agreement_py.py --run`: `rc=0` (`RESULT divergent=0 unregistered=0 dead=0 refused=0`).
- `tests/features.py` frozen budget: `106226` lines (`<= 106226`), `features_freeze.tree_refusals == []`.
- `git grep -n "combi" custom_components/heatpump_optimizer/*.py` and `git grep -n "buffer_modelled" custom_components/heatpump_optimizer/`: no other unguarded `p.dhw_store.combi and p.two_zone_enabled` site exists.
- No new actuator hold, latch, or refusal added in the R2->R3 delta.
- `tests/features.py` full run, `tests/features_plan.py` full run, `tests/golden.py`, and `tests/mutation_table.py` full run were not re-run locally (selective/isolated runs executed; CI runs full scoped suite).
