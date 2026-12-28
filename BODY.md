Rebase PR `#4958` (`R12-LEDGERED-SURVIVORS`, head `daa4718179c2e3d6526ebc51a1f5f3eac98d97b4`) onto D2 `r9f` (`origin/handoff/r12-pr4952-r9f`, `f4c07fb250762703b5b09394260e68f88b897045`).

Conflict resolutions:
- `tests/features_model.py`: kept both the `#4926` learner-edit section from `r9f` and the `thermal_model` / `accuracy` survivor sections from `#4958` (zero overlapping variable names).
- `tests/mutation_ledger/killed_by/away.py/resolve.GUARD_OFF.d01e8e0a.json` and `tests/mutation_ledger/killed_by/valve_store.py/_wood_share_vec.CLAMP_DROP.f37ca9ce.json`: both branches recorded the same anchor, `killed_by` script (`tests/features_plan.py` and `tests/features_surface.py`), and `old` line; kept `r9f`'s `mutation_table.py --drain` entries.
- `tests/mutation_survivors.json`: merged to 10 open rows (the 8 remaining rows from `#4958` plus the 2 new rows added on `r9f` from run `52197858775`: `freq_control.py:FrequencyMap.observe CMP_BOUND 9ffc3787` and `sysid.py:_slab_drift_bias_halfwidth CMP_BOUND de90014a`).

Compatibility adjustments for `r9f` refactors:
- Dropped 4 ledger entries whose `old` lines moved or changed on `r9f` (`dhw_planner.py:DhwPlanner._dhw_legionella_ceilings CLAMP_DROP cb09571d`, `pump_schedule.py:space_pump_should_run CMP_BOUND af86f618`, `tariff.py:_smooth_topk_sum_batch CMP_BOUND 2a84495f`, `tariff.py:_smooth_topk_sum_batch CMP_BOUND b17b660c`). Over `r9f`, `tests/mutation_ledger/` adds 204 new files (210 from `#4958` less 2 already present on `r9f` and 4 dropped as stale).
- `tests/features_actuation.py`: updated the `space_pump_should_run` call to `r9f`'s `rails=[(19.0 + _R12A_MARGIN, 19.0)]` signature (replacing removed `zone_temps=` / `floor_temp=` kwargs).
- `tests/features_dhw.py`: removed the dropped `params=` kwarg from the three `_dhw_legionella_ceilings` calls.
- Zero production files, version files, budgets, or `tests/features.py` touched over `f4c07fb250762703b5b09394260e68f88b897045`.

## Head

6b73fcb2e20dc88a1a3705f803138b2d07da1545

Rebased onto `f4c07fb250762703b5b09394260e68f88b897045` (`handoff/r12-pr4952-r9f`), parent `f4c07fb250762703b5b09394260e68f88b897045`.

## Mutation proof

Individual mutant kills and seam proofs carry from PR `#4958` (`daa4718179c2e3d6526ebc51a1f5f3eac98d97b4`) and `r9f` (`f4c07fb250762703b5b09394260e68f88b897045`), verified at the rebased head `6b73fcb2e20dc88a1a3705f803138b2d07da1545`:

- `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONPATH=tests/hastub python3 tests/mutation_table.py --scope changed --base f4c07fb250762703b5b09394260e68f88b897045`: `544 unpinned site(s) of 12212 candidate sites, 774 at the ratchet base f4c07fb250762703b5b09394260e68f88b897045; the ledger agrees with the deterministic inventory`, `MUTATION TABLE PASSED (empty scope)`.
- `OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONPATH=tests/hastub python3 tests/mutation_table.py --routing`: `MUTATION ROUTING @2026-12-28: 10 open, 0 routed, 10 unrouted (0 past 3 d), 61 gap, 0 gap unowned, 0 gap past due`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `python3 tests/closure.py no-copies`: `closure: no test file defines a symbol production also defines`.
- `PYTHONPATH=tests/hastub python3 tests/guard_pins.py`: `ALL 668 GUARD PIN CHECKS PASSED`.
- `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`.
- `ffz_*` checks extracted from `tests/entities.py`: `DONE ffz_*: 8 ok, 0 failed` (full `tests/entities.py` hit the 10-minute command timeout under host contention).
- `PYTHONPATH=tests/hastub python3 tests/env_drift.py --claims-only f4c07fb250762703b5b09394260e68f88b897045`: `claims hygiene: f4c07fb250762703b5b09394260e68f88b897045 ok`.
- `PYTHONPATH=tests/hastub python3 tests/open_meteo.py`: `ALL OPEN-METEO CHECKS PASSED`.
- `py_compile` passed on all 8 modified test files (`tests/features_actuation.py`, `tests/features_cycle.py`, `tests/features_dhw.py`, `tests/features_inputs.py`, `tests/features_model.py`, `tests/features_plan.py`, `tests/features_surface.py`, `tests/open_meteo.py`).
- Added/rebased seam section checks executed directly (full `tests/features_model.py` ran through `R12-SEAM-modes-F` with zero failures before hitting the 10-minute command timeout on the contended 4-core host at loadavg 7.91):
  - `tests/features_model.py` (`thermal_model` + `R12-SURV-b3-accuracy`): `13 ok, 0 failed`; `_slab_drift_bias_halfwidth` hunk: `1 ok, 0 failed`.
  - `tests/features_dhw.py` (`R12-SURVIVORS-B1`): `6 ok, 0 failed`; `_dh_block` edge: `1 ok, 0 failed`.
  - `tests/features_actuation.py` (`R12-SURVIVORS-B1` + `pump_schedule`): `7 ok, 0 failed`; `space_pump_should_run` boundary + just-below control passed.
  - `tests/features_inputs.py` (`external_heat` + `R12-SURV-b3-inputs`): `10 ok, 0 failed`.
  - `tests/features_plan.py` (`freq_control` + plan seam + `R12-SURV-b3-tariff`): `9 ok, 0 failed`.
  - `tests/features_cycle.py` (`__init__`, `const`): `3 ok, 0 failed`.
  - `tests/features_surface.py` (`ledger`, `valve_store`): `2 ok, 0 failed`.
- `python3 -I tools/audit/seat/ref_privacy.py --check`: `0 refused`; `ref_privacy.py guard --ref handoff/r12-pr4958-on-d2 --commits 6b73fcb2e20dc88a1a3705f803138b2d07da1545 --over f4c07fb250762703b5b09394260e68f88b897045 --strict`: passed.
- `python3 -I tools/audit/seat/tmp_paths.py --check`: `0 refused, 0 stale allow entries at HEAD`.

## Null control

At `f4c07fb250762703b5b09394260e68f88b897045` (`r9f`), `tests/mutation_survivors.json` holds 218 open entries and `tests/mutation_table.py` reports 774 unpinned sites of 12212. At the rebased head `6b73fcb2e20dc88a1a3705f803138b2d07da1545`, open survivors drop to 10 (8 from `#4958` + 2 added on `r9f`), unpinned sites drop to 544 of 12212, and `mutation_table.py --scope changed --base f4c07fb250762703b5b09394260e68f88b897045` passes with an empty scope and exact inventory agreement. On the `space_pump_should_run` boundary check, `rails=[(19.0 + MARGIN, 19.0)]` returns `False` while `rails=[(19.0 + MARGIN - 1e-6, 19.0)]` returns `True`.

## Figures

none

## Red checks

- `tests / nightly-status` and `code-scanning alert 89 (py/redos)` / `code-scanning alert 90 (py/redos)` carry unchanged from PR `#4958` (`daa4718179c2e3d6526ebc51a1f5f3eac98d97b4`); this rebase touches zero production files or `dev/audit/harnesses/mutant_guard.py`.
- Full `tests/features_model.py` and `tests/entities.py` hit the 10-minute command timeout under host contention (loadavg 7.91 on 4 cores); GitHub CI runs both on the pull request once `#4952` lands or the stack is opened.
- `tests / mutation` at 6b73fcb2e20d: red by construction on the 496 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
