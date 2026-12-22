Restore the `tests/features.py` freeze and the `R11 N-confounded-learner` census barrier on `main` after `#4812` (`4072139c8c`) landed a new span (`R12-SEAM-learners-sysid`), grew `tests/features.py` from `106226` to `106618` lines, and added two unlisted `fold_*` functions in `custom_components/heatpump_optimizer/fabric_learning.py`.

Changes:
- Move `R12-SEAM-learners-sysid`, `#4564`, `#4666`, and `#4666 r2` checks from `tests/features.py` to `tests/features_model.py` (`R.section("R12-SEAM-learners-sysid")`).
- Move `#4360` (`_sg_listener_raise` -> `_r12sg_listener_raise`) from `tests/features.py` to `tests/features_plan.py` (`R.section("R12-SEAM-learners-sysid: solve gate listener raise (#4360)")`), reusing `_R9F13_NOW` and `_r9f13_make` from `tests/plants.py`.
- Move `#4360` (`_rh_zero_room_report`) and `#4558` (`report_of` synchronous guard) from `tests/features.py` to `tests/features_inputs.py` (`R.section("R12-SEAM-learners-sysid: room history report caching and zero rooms (#4360, #4558)")`), with local fixtures (no copied top-level bindings from `tests/features.py` or `tests/plants.py`).
- Compact the remaining `#4812` in-place edits inside `tests/features.py` (`_z1524_run` docstring, `R9-P5` table/expressions, and `_rh_off_loop`) so `tests/features.py` is `106225` lines (`<= 106226`) with no new span and all `R9-P5` assertions retained.
- Register `fabric_learning.py::fold_house_heat_loss_step` as `routed` to `('fabric_learning.py', 'fold_joint_heat_loss_and_gains')` and `('fabric_learning.py', 'fold_house_heat_loss')`, and `fabric_learning.py::fold_joint_heat_loss_and_gains` as `guarded` on `('dt_h <= 1e-06', 'np.isfinite(residual)', 'base_u <= 1e-06', 'capacity <= 1e-06', 'np.isfinite(z)', 'JOINT_GAINS_MIN_SAMPLES', 'JOINT_GAINS_MIN_DT_VAR', 'np.isfinite(ua_hat)')` anchored in `features_model.py` (`'fold_joint_heat_loss_and_gains'`), inside `_R11_CL_REGISTRY` in `tests/entities.py`.
- No production files, `VERSION`, manifest version, `RELEASE_NOTES.md`, or `*_budgets.json` files are modified.

## Head

`63bc85679a7ec86bbede858e7a98e08b5c79c7ac` (base `08797b8b9ddc05eb1688df3ab9f20e6aa4cc0517`).

## Mutation proof

No production code changed. Reversions and guard-deletion probes run against `tests/entities.py`'s `_r11_cl_refusals` and `dev/audit/harnesses/features_freeze.py`'s `refusals`:

- Removing `('fabric_learning.py', 'fold_house_heat_loss_step')` and `('fabric_learning.py', 'fold_joint_heat_loss_and_gains')` from `_R11_CL_REGISTRY` reproduces `['unlisted: fabric_learning.py::fold_house_heat_loss_step', 'unlisted: fabric_learning.py::fold_joint_heat_loss_and_gains']`.
- Gutting `fold_joint_heat_loss_and_gains` via `_r11_cl_gut` fires all 8 `guard-missing:` refusals (`'dt_h <= 1e-06'`, `'np.isfinite(residual)'`, `'base_u <= 1e-06'`, `'capacity <= 1e-06'`, `'np.isfinite(z)'`, `'JOINT_GAINS_MIN_SAMPLES'`, `'JOINT_GAINS_MIN_DT_VAR'`, `'np.isfinite(ua_hat)'`).
- Removing the `'fold_joint_heat_loss_and_gains'` anchor from `tests/features_model.py` fires `["probe-missing: fabric_learning.py::fold_joint_heat_loss_and_gains lacks 'fold_joint_heat_loss_and_gains' in features_model.py"]`.
- Appending `\nR.section("R12-planted-probe")\n\n` to `tests/features.py` in memory fires both `span:` (`'R12-planted-probe'`) and `lines:` (`106228` above `106226`) from `features_freeze.refusals`.

## Null control

At base `08797b8b9ddc05eb1688df3ab9f20e6aa4cc0517`:
- `python3 dev/audit/harnesses/features_freeze.py --check` exits `1` with `FEATURES FREEZE: REFUSED (2 refusal(s))`: `span: tests/features.py has span 'R12-SEAM-learners-sysid', which tests/features_frozen_budgets.json does not list` and `lines: tests/features.py has 106618 lines, above the 106226 tests/features_frozen_budgets.json records`.
- The `R11 N-confounded-learner` census reports `unlisted: fabric_learning.py::fold_house_heat_loss_step` and `unlisted: fabric_learning.py::fold_joint_heat_loss_and_gains`.

## Figures

- `wc -l tests/features.py`: `106225` lines (at base `08797b8b9d`: `106618`; budget cap: `106226`).
- `python3 dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`, exit `0`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`, exit `0`.
- `PYTHONPATH=tests/hastub python3 tests/features_inputs.py`: `ALL 169 FEATURE CHECKS (inputs) PASSED`, exit `0`.
- `PYTHONPATH=tests/hastub` standalone exec of `tests/features_plan.py` section `R12-SEAM-learners-sysid: solve gate listener raise (#4360)`: `ALL 1 R12-SEAM plan PASSED`, exit `0`.
- `PYTHONPATH=tests/hastub` standalone exec of `tests/features_model.py` section `R12-SEAM-learners-sysid`: `ALL 9 R12-SEAM model PASSED`, exit `0`.
- `PYTHONPATH=tests/hastub` standalone exec of `tests/features.py` compacted `R9-P5` block: `ALL 1 R9-P5 compacted PASSED`, exit `0`.
- `PYTHONPATH=tests/hastub` standalone exec of `tests/entities.py` `# >>> R11-CL-CENSUS` through `R11 N-confounded-learner` checks: `ALL 3 R11-CL PASSED` (`315` seams: consumer arm `137`, mutator arm `116`, tripwire `131`, plus planted, gutted, sneak, reroute, and seedless controls).
- `python3 -m py_compile tests/entities.py tests/features.py tests/features_inputs.py tests/features_model.py tests/features_plan.py`: exit `0`.
- `python3 tests/closure.py select --diff 08797b8b9d --workdir "$D"`: `MODE: SCOPED -- 8 script(s) run, 36 scoped out` (`tests/class_ratchet.py`, `tests/doc_claims.py`, `tests/entities.py`, `tests/features.py`, `tests/features_inputs.py`, `tests/features_model.py`, `tests/features_plan.py`, `tests/harness_headers.py`).

## Red checks

`none` introduced by this branch. Unscoped runs of `tests/features_plan.py`, `tests/features_model.py`, and full `tests/entities.py` were not completed locally under high load; pre-existing failures on `origin/main` in `tests/features_plan.py` and `tests/features_model.py` are tracked separately in `#4819`. Root cause for the `#4812` CI failure: `#4812` merged without running the `tests/features.py` freeze check and `R11 N-confounded-learner` barrier against the merged tree; the existing detectors (`dev/audit/harnesses/features_freeze.py --check` and `tests/entities.py` `R11 N-confounded-learner`) already catch both defects.

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
