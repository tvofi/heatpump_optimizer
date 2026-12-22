Implements `R12-INSTR-CLASS-BARRIERS` (`ADR-R12-039`): makes existing class-ratchet enumerators fail closed, fixes instrument drift/locator/hold-module gaps (`D14-s2-01`, `D17-s1-06`, `D14-s2-03`, `D16-s1-05`, `D1-s1-77`, `D14-s2-02`), lands four new AST class-ratchet enumerators under `tools/audit/classes/` with `--null` and `--perturb` controls, creates the `N-record-before-send` entry in `dev/audit/config/bugclasses.json`, and records measured baseline counts at `c6dc0116ea` in `dev/audit/config/class_ratchet.json`.

None of the 16 changed files are owned by `.github/CODEOWNERS`.

### Changes
- **Fail-closed enumerators (`D14-s2-01`)**: `n_step_grid.selector_seams` raises `subprocess.CalledProcessError` when `step_grid.py` is missing or exits non-zero; `n_leaf_imports_solver.main` raises `SystemExit(1)` when `import_errors > 0`; `ratchet.count` returns `(None, [], "EXIT <rc>\n...")` on non-zero exit; `ratchet.self_test` fails on non-zero exit codes; `ratchet.main` exits `1` if any class fails.
- **Enumerator drift fixes (`D14-s2-03`)**: `n_step_grid.py` adds `on_entity_grid` to `SNAP`, propagates taint to sibling lambda parameters, and updates `--perturb-write`/`--perturb-freq` anchors; `n_uncleared_issue.py` parses `ast.AnnAssign` and resolves `module.CONST` attribute refs; `p11_write_record.py` qualifies writer call-graph nodes by `(file, qualname)`, excludes read-only `services.async_call` (`return_response=True` or domain `weather`), and recognises `delivers_to()`; `n_stale_step_actuation.py` accepts `plan_step_index` and `covering_index`; `n_staleness.py` matches `CONF_*_ENTITIES` and classifies the 12 missing `INPUT_ON_CHANGE_MAX_AGE_MINUTES` keys.
- **Instrument coverage (`D17-s1-06`, `D16-s1-05`, `D1-s1-77`)**: `enumerate.d17` walks `body.sections.<sec>.data` for config and options steps (emitting all 407 options: 210 top-level + 197 section-nested); `product_reads.HOLD_MODULES` adds `store`, `log_latch`, and `pv_forecast` and `--self-test` asserts coverage against `d16-writes`; `enumerate.d1solve` locates all 5 `_await_off_loop`/`_await_optimize` executor callers passing coordinator-owned state and fails closed if none exist.
- **Ratchet tightening (`D14-s2-02`)**: tightens `class_ratchet.json` and matching `bugclasses.json` residual strings at `c6dc0116ea`: `N-swallowed-failure` `56 -> 54`, `P11` `23 -> 2`, `N-step-grid` `3 -> 1`, `N-uncleared-issue` `11 -> 10`, `N-staleness` `25 -> 18`.
- **Four owed-class barriers (`ADR-R12-039`)**: adds `n_order_coupling.py` (`5`), `n_record_before_send.py` (`3`, plus new `bugclasses.json` entry), `n_restore_race.py` (`17`), and `n_unbudgeted_background.py` (`1`), each with `gate_self_test: true` and `--null` / `--perturb` controls.

## Head

`0a18a4471b44beba636141b1b3739a72806a465c` (base: `c6dc0116eab50cd39e96cf3ff0bc601df9ee8d00`, measured `2026-12-22T22:53:00Z`).

## Mutation proof

- `PROOF tools/audit/classes/ratchet.py:65 LINE_REVERT KILLED (baseline rc=0, mutant rc=1)` — removing `if rc != 0: return None, [], f"EXIT {rc}\n{out}"` causes the `rc=2` silent-zero probe to fail.
- `PROOF tools/audit/enumerate.py:165 LINE_REVERT KILLED (missing section-nested options, rc=1)` — removing the `body.get("sections")` loop drops all 197 section-nested option fields and fails the assertion.
- Per-class controls run via `PYTHONPATH=tests/hastub python3 tests/class_ratchet.py --self-test N-order-coupling N-record-before-send N-restore-race N-unbudgeted-background N-step-grid N-uncleared-issue P11 N-staleness N-stale-step-actuation N-swallowed-failure N-leaf-imports-solver`:
  - `N-order-coupling`: `null seams=0 rc=0 (want 0)`, `perturb seams=1 rc=0 (want 1)`
  - `N-record-before-send`: `null seams=0 rc=0 (want 0)`, `perturb seams=1 rc=0 (want 1)`
  - `N-restore-race`: `null seams=0 rc=0 (want 0)`, `perturb seams=1 rc=0 (want 1)`
  - `N-unbudgeted-background`: `null seams=0 rc=0 (want 0)`, `perturb seams=1 rc=0 (want 1)`
  - `N-step-grid`: `null seams_total=0 rc=0 (want 0)`, `perturb seams_total=2 rc=0 (want 2)`
  - `N-uncleared-issue`: `null seams=0 rc=0 (want 0)`, `perturb seams=11 rc=0 (want 11)`
  - `P11`: `null flagged=0 rc=0 (want 0)`, `perturb flagged=1 rc=0 (want 1)`
  - `N-staleness`: `null flagged=0 rc=0 (want 0)`, `perturb flagged=1 rc=0 (want 1)`
  - `N-stale-step-actuation`: `null seams=0 rc=0 (want 0)`, `perturb seams=1 rc=0 (want 1)`
  - `N-swallowed-failure`: `null seams_not_carried_not_narrow_parse=0 rc=0 (want 0)`, `perturb seams_not_carried_not_narrow_parse=55 rc=0 (want 55)`
  - `N-leaf-imports-solver`: `null leaf_seams=0 rc=0 (want 0)`, `perturb leaf_seams=1 rc=0 (want 1)`

## Null control

Unmodified `origin/main` (`c6dc0116eab50cd39e96cf3ff0bc601df9ee8d00`) readings:
- `D14-s2-01`: `$EXPORT/D14/s2/d14_s2_silent_enumerators.py` -> baseline `silent_zero_arms=2` (`step_grid_silent=1`, `leaf_import_silent=1`).
- `D14-s2-02`: `$EXPORT/D14/s2/d14_s2_ratchet_slack.py` -> baseline `total_slack=3`, `residual_mismatches=2`, `plus_one_refused=0`.
- `D14-s2-03`: `$EXPORT/D14/s2/d14_s2_enumerator_drift.py` -> baseline `misclassified_live=9`, `step_grid_broken_perturb_flags=2`, `stale_step_probe_missed=1`, `staleness_unknown_quiet=12`.
- `D17-s1-06`: `$EXPORT/D17/s1/h_enum_sections.py` -> baseline `missing_section_options=197`, `emitted_options=210`.
- `D16-s1-05`: `$EXPORT/D16/s1/d16_s1_product_reads_holds.py` -> baseline `recorded_hold_sites=0`, `unrecorded_hold_sites=5`, `total_cells_unreachable=70`.
- `D1-s1-77`: `python3 -I tools/audit/enumerate.py d1-solve-state --repo .` -> baseline returned `_solve_hubs,_solve_record` (missing all 5 executor callers).
- Pre-change enumerator baselines: `n_step_grid=3`, `n_uncleared_issue=11`, `p11_write_record=23`, `n_stale_step_actuation=30`, `n_staleness=25`, `n_swallowed_failure=54` (recorded `56`).

## Figures

- `PYTHONPATH=tests/hastub python3 $EXPORT/D14/s2/d14_s2_silent_enumerators.py` -> `silent_zero_arms=0` (`step_grid_silent=0`, `leaf_import_silent=0`, `step_grid_pos_seams=1`)
- `PYTHONPATH=tests/hastub python3 $EXPORT/D14/s2/d14_s2_ratchet_slack.py` -> `total_slack=0`, `residual_mismatches=0`, `plus_one_refused=2`
- `PYTHONPATH=tests/hastub python3 $EXPORT/D14/s2/d14_s2_enumerator_drift.py` -> `misclassified_live=0`, `step_grid_broken_perturb_flags=0`, `stale_step_probe_missed=0`, `staleness_unknown_quiet=0`
- `PYTHONPATH=tests/hastub python3 $EXPORT/D17/s1/h_enum_sections.py` -> `emitted_options=407`, `top_level_options=210`, `section_nested_options=197`, `missing_top_options=0`, `missing_section_options=0`
- `PYTHONPATH=tests/hastub python3 $EXPORT/D16/s1/d16_s1_product_reads_holds.py` -> `recorded_hold_sites=5`, `unrecorded_hold_sites=0`, `total_cells_unreachable=0`
- `python3 -I tools/audit/enumerate.py d1-solve-state --repo . | awk '{print $1}' | sort -u` -> 5 executor callers (`_hybrid_replayed`, `_recovery_off_loop`, `_replay_interval`, `_sysid_step_off_loop`, `async_run_optimization`); note that `$EXPORT/D1/s1-twin/h77_solve_state_enum_gap.py` resolves `_ROOT = Path(__file__).resolve().parents[6]` to the baseline export instead of `cwd`.
- `PYTHONPATH=tests/hastub python3 tests/class_ratchet.py --self-test N-order-coupling N-record-before-send N-restore-race N-unbudgeted-background N-step-grid N-uncleared-issue P11 N-staleness N-stale-step-actuation N-swallowed-failure N-leaf-imports-solver` -> `RESULT classes=11 controls_run=11 void=2 failed=0` (`N-order-coupling=5`, `N-record-before-send=3`, `N-restore-race=17`, `N-unbudgeted-background=1`, `N-step-grid=1`, `N-uncleared-issue=10`, `P11=2`, `N-staleness=18`, `N-stale-step-actuation=30`, `N-swallowed-failure=54`, `N-leaf-imports-solver=0`)
- `python3 -I tools/audit/enumerate.py --self-test` -> `SELF-TEST passed (167 arms)`
- `python3 -I tools/audit/product_reads.py --self-test` -> `SELF-TEST passed (87 arms)`
- `python3 tests/structure.py` -> `STRUCTURE RATCHET PASSED`
- `node tools/policy/policy_lint.mjs --budgets` -> exit 0
- `tests/derive_closures.sh --single tests/class_ratchet.py` -> exit 0 (`tests/closures.json`: 4 insertions, 742 files, 721 Linux-only entries kept via `--partial`)

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`.
