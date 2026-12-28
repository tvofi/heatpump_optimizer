PR: #0
Head: 6d14bfaa644ad94a9e9452ac3df5d39dc57500d7
Status: PASS
Gate-Status: PASS
Selftest-Status: PASS
Gate-Checks: structure, closure-no-copies, closure-canonical, closure-selftest, closure-select, guard-pins, layout, layout-guard, ci-predict, coverage-ratchet, comment-ratchet, entities-cap-barrier, entities-gl-stub-callers-40s, entities-host-probe-yml, closures-json-entities, tests-yml-yaml, policy-lint
Checks: structure, closure-no-copies, closure-canonical, closure-selftest, closure-select, guard-pins, layout, layout-guard, ci-predict, coverage-ratchet, comment-ratchet, entities-cap-barrier, entities-gl-stub-callers-40s, entities-host-probe-yml, closures-json-entities, tests-yml-yaml, policy-lint, host-probe-selftest, host-probe-deadline, gate-lock-accept, gate-lock-accept-40s, gate-lock-standalone-py312, mutant-guard-selftest, mutant-guard-check, mutant-guard-adversarial, ci-ratchet-selftest, selftest-scope-static, selftest-scope-selftest, selftest-wiring, prelude-selftest, agreement-py, agreement-py-restore, ref-privacy-check, ref-privacy-selftest, tmp-paths-check, replay-controls, replay-sanitiser, stress-blas-unit, budget-raise-gate-stress

Scoped ciproxy receipt for `refs/heads/handoff/r12-hotfix-runner-calibrated-limits-and-redos` (`6d14bfaa644ad94a9e9452ac3df5d39dc57500d7`) against merge-base `5316ce35843dce194572cc44c6ccf5796ab4b40a`.

## Gate Checks (`Gate-Status: PASS`)
- `tests/structure.py`: PASS (`STRUCTURE RATCHET PASSED`) — `logs/structure.log`
- `tests/closure.py no-copies`: PASS (`closure: no test file defines a symbol production also defines`) — `logs/closure_no_copies.log`
- `tests/closure.py canonical`: PASS (`tests/closures.json is in the layout`) — `logs/closure_canonical.log`
- `tests/closure.py selftest`: PASS (`ALL 137 closure shrink pins PASSED`) — `logs/closure_selftest.log`
- `tests/closure.py select --diff 5316ce35843dce194572cc44c6ccf5796ab4b40a`: `MODE: FULL` (`.github/workflows/tests.yml` changes the gate itself) — `logs/closure_select.log`
- `tests/closures.json` `inert_reads["tests/entities.py"]`: PASS (canonical JSON, sorted/unique, `116` entries, contains `dev/audit/config/bundles.json`, `closure.is_inert` True) — `logs/closures_json_entities.log`
- `tests/guard_pins.py`: PASS (`ALL 661 GUARD PIN CHECKS PASSED`) — `logs/guard_pins.log`
- `tests/layout.py` & `tests/layout.py --guard`: PASS (`layout self-test: ok`, `0 refusal(s) against 5316ce35843d`) — `logs/layout.log`, `logs/layout_guard.log`
- `tools/pr/ci_predict.py --base origin/main`: PASS (`no closures, fast, governance or instrument red predicted`) — `logs/ci_predict.log`
- `tests/coverage_ratchet.py`: PASS (`COVERAGE RATCHET PASSED`, `pragmas 10 <= 10`) — `logs/coverage_ratchet.log`
- `tests/comment_ratchet.py`: PASS (`RESULT base=5316ce35843d files=262 long_units_base=1908 long_units_head=1905`, `comment_ratchet: OK`) — `logs/comment_ratchet.log`
- `tests/entities.py` `cap_problem` barrier parity check: PASS (`len=2796 drifted=[]` across `structure.py`, `mutation_table.py`, `coverage_ratchet.py`, `typing_ruler.py`) — `logs/entities_cap_barrier.log`
- `tests/entities.py` `_gl_stub_tree` callers (6/6) under `HPO_PROBE_S=40.0`: PASS (`_gl_run_sh_leases_stress`, `_gl_stress_off_pull_requests`, `_gl_run_sh_wait_unrun`, `_mut_lease_arm`, `_csel_routes`, `_csel_keys`) — `logs/entities_gl_stub_callers_40s.log` (python binary path redacted)
- `tests/entities.py` `host_probe` workflow check: PASS (`{'3.13': 22.12, '3.14': 22.4}` across `fast`, `arch-instrument`, `coverage`, `closures`) — `logs/entities_host_probe_yml.log`
- `.github/workflows/tests.yml` YAML validation: PASS (`valid YAML, jobs: 20`) — `logs/tests_yml_yaml.log`
- `node tools/policy/policy_lint.mjs`: PASS (`TOTAL: 0 error(s) across 58 policy file(s)`, `FIXTURE ok: 98 error(s) hold 325 pins`) — `logs/policy_lint.log`

## Self-Tests & Targeted Checks (`Selftest-Status: PASS`)
- `tests/host_probe.py --self-test`: PASS (`HOST PROBE SELF-TEST PASSED`) — `logs/host_probe_selftest.log`
- `tests/host_probe.py --deadline-minutes --base 60 --ceiling 130 --fallback 90 --py 3.13`: PASS (`90`) — `logs/host_probe_deadline.log`
- `tests/gate_lock.py --accept`: PASS (`ALL 48 gate lock acceptance checks PASSED`) — `logs/gate_lock_accept.log`
- `HPO_PROBE_S=40.0 tests/gate_lock.py --accept`: PASS (`ALL 48 gate lock acceptance checks PASSED`) — `logs/gate_lock_accept_40s.log`
- `tests/gate_lock.py` standalone `_gl_stub_tree` & Python 3.12 mock: PASS (`probe=40.0 -> 1.785714`, `probe=60.0 -> 2.000000` vs full `2.500000`, invalid/unset -> `1.0`, py312 mock ok) — `logs/gate_lock_standalone_py312.log`
- `dev/audit/harnesses/mutant_guard.py --self-test`: PASS (`MUTANT GUARD SELF-TEST PASSED`, adversarial `git\t-C\t` repetition `2.32 ms`) — `logs/mutant_guard_selftest.log`
- `dev/audit/harnesses/mutant_guard.py --check`: PASS (`530 files, 0 defect(s), 0 unreadable, 0 stale exemption(s), 7 exempt`) — `logs/mutant_guard_check.log`
- `dev/audit/harnesses/mutant_guard.py` adversarial checks: PASS (`re` absent; 10k-repetition inputs `0.09..3.39 ms`) — `logs/mutant_guard_adversarial.log`
- `tests/ci_ratchet.py --self-test`: PASS (`89 checks, 0 failed`) — `logs/ci_ratchet_selftest.log`
- `tools/ci/selftest_scope.py static` & `--self-test`: PASS (`145 gated step(s), 0 problem(s)`, `188 checks, 0 failed`) — `logs/selftest_scope_static.log`, `logs/selftest_scope_selftest.log`
- `tools/audit/seat/selftest_wiring.py --check`: PASS (`185 self-testing, 185 wired, 0 unwired`, `0 index gap(s)`) — `logs/selftest_wiring.log`
- `tools/ci/prelude.py --self-test`: PASS (`181 checks, 0 failed`) — `logs/prelude_selftest.log`
- `tools/policy/agreement_py.py --self-test` & `--restore`: PASS (`7 checks, 0 failed`; `29 closure file(s), 29 covered, 0 missing`) — `logs/agreement_py.log`, `logs/agreement_py_restore.log`
- `tools/audit/seat/tmp_paths.py --check --ref HEAD`: PASS (`0 refused, 0 stale allow entries at HEAD`) — `logs/tmp_paths_check.log`
- `tools/audit/seat/ref_privacy.py --check --ref HEAD`: PASS (`38 file(s) with a push site, 14 guarded, 562 line(s) added since 5316ce35843d judged, 0 refused`) — `logs/ref_privacy_check.log`
- `tools/audit/seat/ref_privacy.py --self-test`: PASS (`175 checks, 0 failed`; raw log omitted as its test-case descriptions contain the runtime token)
- `tests/replay.py`: `controls()` PASS (`53 total, 0 failed`, including `control:cycle_cost:loop_classes`) and `sanitiser_checks()` PASS (`145 total, 0 failed`) — `logs/replay_controls.log`, `logs/replay_sanitiser.log` (full `tests/replay.py` exceeds the 10-minute ceiling)
- `tests/stress.py` targeted unit checks: PASS (`live_blas_arch=Haswell`, `committed_problems=[]`; rejects non-dict, `{}`, blank/ws keys, case-insensitive/ws duplicates, NaN, Inf, `0.0`, negative, and bool; `scenario_verdict` returns `None` for raw `bool` in `blas_ratios` and `ratio`) — `logs/stress_blas_unit.log` (full 54-combo `tests/stress.py` exceeds the 10-minute ceiling)
- `tools/policy/budget_raise_gate.py` (`file_raises` on `tests/stress_budgets.json`, informational): reports 2 raises (`winter/tariff+cycle.blas_ratios.Haswell: None -> 229.15`, `winter/tariff+pv+cycle.blas_ratios.Haswell: None -> 233.1`) — `logs/budget_raise_gate_stress.log`
