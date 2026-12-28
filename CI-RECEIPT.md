PR: #0
Head: 11731e3db048007b8f37828df842173a33dd9cc6
Status: FAIL
Gate-Status: FAIL
Selftest-Status: PASS
Checks: structure, closure-no-copies, guard-pins, layout, ci-predict, host-probe, mutant-guard, gate-lock, ci-ratchet, ref-privacy, selftest-scope, selftest-wiring, prelude, agreement-py, replay-controls, stress-blas-unit

Scoped ciproxy receipt for `origin/handoff/r12-hotfix-runner-calibrated-limits-and-redos` (`11731e3db048007b8f37828df842173a33dd9cc6`) against merge-base `5316ce35843dce194572cc44c6ccf5796ab4b40a`.

## Gate Checks (`Gate-Status: FAIL`)
- `tests/structure.py`: PASS (115 counting rules hold; all 25 ratchet metrics within `tests/structure_budgets.json`) — `logs/structure.log`
- `tests/closure.py no-copies`: PASS (`closure: no test file defines a symbol production also defines`) — `logs/closure_no_copies.log`
- `tests/guard_pins.py`: PASS (`ALL 661 GUARD PIN CHECKS PASSED`) — `logs/guard_pins.log`
- `tests/closure.py select --diff 5316ce35843dce194572cc44c6ccf5796ab4b40a`: `MODE: FULL` (`.github/workflows/tests.yml` changes the gate itself) — `logs/closure_select.log`
- `tests/layout.py` & `tests/layout.py --guard` (and `tools/pr/ci_predict.py`): **FAIL** (`rc=1`, 1 refusal: `.github/workflows/tests.yml` modified line cites retired path `tools/audit/w5-partition/` instead of `tools/coverage/`; `ci_predict.py` predicts `tests / fast (3.14)` red) — `logs/layout.log`, `logs/layout_guard.log`, `logs/ci_predict.log`

## Self-Tests & Modified Test Coverage (`Selftest-Status: PASS`)
- `tests/host_probe.py --self-test`: PASS (`HOST PROBE SELF-TEST PASSED`) — `logs/host_probe_selftest.log`
- `tests/host_probe.py --deadline-minutes --base 60 --ceiling 130 --fallback 90 --py 3.13`: PASS (`90`) — `logs/host_probe_deadline.log`
- `dev/audit/harnesses/mutant_guard.py --self-test`: PASS (`MUTANT GUARD SELF-TEST PASSED`) — `logs/mutant_guard_selftest.log`
- `dev/audit/harnesses/mutant_guard.py --check`: PASS (`530 files, 0 defect(s), 0 unreadable, 0 stale exemption(s), 7 exempt`) — `logs/mutant_guard_check.log`
- `tests/gate_lock.py --accept`: PASS (`ALL 47 gate lock acceptance checks PASSED`) — `logs/gate_lock_accept.log`
- `tests/ci_ratchet.py --self-test`: PASS (`89 checks, 0 failed`) — `logs/ci_ratchet_selftest.log`
- `tools/audit/seat/ref_privacy.py --check`: PASS (`38 file(s) with a push site, 14 guarded, 475 line(s) added since 5316ce35843d judged, 0 refused`) — `logs/ref_privacy_check.log`
- `tools/audit/seat/ref_privacy.py --self-test`: PASS (`175 checks, 0 failed`; raw log omitted from commit as its test-case descriptions reference the tool runtime token)
- `tools/ci/selftest_scope.py static` & `--self-test`: PASS (`145 gated step(s), 0 problem(s)`, self-test passed) — `logs/selftest_scope_static.log`, `logs/selftest_scope_selftest.log`
- `tools/audit/seat/selftest_wiring.py --check`: PASS (`185 self-testing, 185 wired, 0 unwired`) — `logs/selftest_wiring.log`
- `tools/ci/prelude.py --self-test`: PASS (`181 checks, 0 failed`) — `logs/prelude_selftest.log`
- `tools/policy/agreement_py.py --self-test`: PASS (`7 checks, 0 failed`) — `logs/agreement_py.log`
- `tests/replay.py`: `controls()` (all 51 checks including `control:cycle_cost:loop_classes`), `sanitiser_checks()`, and `synthetic_reproduces()` PASS — `logs/replay_controls.log`, `logs/replay_sanitiser.log` (full `tests/replay.py` and `--one install-away.json` exceed the 600s command ceiling)
- `tests/stress.py` & `tests/stress_budgets.json`: `live_blas_arch` (`Haswell`), `budget_table_problems` (`[]`), `blas_ratios` unit assertions, and both modified scenarios (`winter/tariff+cycle`, `winter/tariff+pv+cycle`) PASS — `logs/stress_blas_unit.log`, `logs/stress_modified_scenarios.log` (full 54-combo `tests/stress.py` exceeds the 600s command ceiling)
