# Fix Report: r12-post1500-w3-hotfix-runner-calibrated-r4

bus-nonce: d80b2376
job-id: r12-post1500-w3-hotfix-runner-calibrated-r4
topic: hotfix-runner-calibrated-r4
handoff-ref: refs/heads/handoff/r12-hotfix-runner-calibrated-limits-and-redos
base-sha: 4c07356c2c8fb30273a69956d21ff1138e9121cf
head-sha: 6d14bfaa644ad94a9e9452ac3df5d39dc57500d7
merge-tree: c5279536c85629b7ac50076b0bbe59eb4ede81b3 (rc 0, clean against origin/main)
review-ref: refs/heads/probe/rev-hotfix-runner-calibrated-c7deb54a (bb4e2246591a0cc082889d5c1c5cabc77edcf695)

## Summary of Fixes

### (a) `tests/gate_lock.py` (`_speed_scale` and line 1449 / Python 3.12 fallback)
- Added `_FALLBACK_PROBE_REF_S = 22.40` and `import math`.
- Guarded `import ci_ratchet` and `import host_probe` inside `_speed_scale()` with `try ... except ImportError:` falling back to an inline finite-number parse and clamp `[1.0, 2.0]` over `22.40` s (returning `1.0` for blank, non-numeric, non-finite, or non-positive values). Standalone copies of `gate_lock.py` + `closure.py` (as created by `tests/entities.py:20895` `_gl_stub_tree`) no longer raise `ModuleNotFoundError: No module named 'host_probe'` when `HPO_PROBE_S` is set.
- When `ci_ratchet` and `host_probe` are importable on a Python version absent from `PROBE_REFERENCE_S` (e.g. Python 3.12), `_speed_scale()` supplies `_FALLBACK_PROBE_REF_S` (`22.40`) for that `major.minor` key and `--accept` uses `PROBE_REFERENCE_S.get(major_minor, _FALLBACK_PROBE_REF_S)` (no `KeyError`).

### (b) `tests/gate_lock.py` (`--accept` wait_bound_for and standalone `_gl_stub_tree` checks)
- Saved and popped `HPO_PROBE_S` before measuring the unscaled bound in `"the bound is the recorded duration, else LEASE_SECONDS"`, restoring `saved_probe` in `finally`.
- Added explicit `HPO_PROBE_S=40.0` scaling assertion in `"wait_bound_for scales with HPO_PROBE_S and stays 1x when unset"` (`abs(scaled_40 - recorded * (40.0 / _ref)) < 1e-3`).
- Added acceptance check `"standalone _gl_stub_tree runs with HPO_PROBE_S=40.0 without host_probe"` (48th check): copies only `gate_lock.py` and `closure.py` into a temp tree, strips `PYTHONPATH`, sets `HPO_PROBE_S=40.0`, runs `gate_lock.py auto-lease --label stub --script <stress>`, verifies `rc == 0`, no `ModuleNotFoundError`, and `_speed_scale() == min(max(40.0 / 22.40, 1.0), 2.0)`.

### (c) `.github/workflows/tests.yml` (lines 1020-1023)
- Updated the stale comment in `Measure the tree` from ``the `|| true` below`` to ``the non-timeout `|| cov_rc=$?` capture below`` to match the `cov_rc` timeout capture at line 1046.
- Validated `.github/workflows/tests.yml` with `yaml.safe_load` (20 jobs, valid YAML).

### (d) `tests/stress.py` (`budget_table_problems` and `_scenario_ratio_entry`)
- Rejected empty `blas_ratios` dicts (`{}`) in `budget_table_problems` (`is not a non-empty mapping`).
- Rejected case-insensitive / whitespace-stripped duplicate arch keys in `blas_ratios` (e.g. `{"Haswell": 1.0, "haswell": 2.0}` and `{"Haswell": 1.0, " Haswell ": 2.0}`).
- Rejected raw `bool` values directly in `_scenario_ratio_entry` (returns `None` when called directly bypassing `load_budget_table`).
- Extended the `blas_ratios` check in `tests/stress.py` to cover `{}`, duplicate case-insensitive keys, and raw `bool` in `scenario_verdict`.

### Additional gate fix (`tests/comment_ratchet.py` + `tests/entities.py` parity)
- `tests/comment_ratchet.py` failed against `origin/main` because commit `56fa73cbe2` reverted `tests/coverage_ratchet.py`'s `cap_problem` docstring back to the unsplit sentence (`long_units 0 -> 1`).
- Synced the split two-sentence docstring (`every comparison against NaN is False. Neither ...`) across all four verbatim copies (`tests/coverage_ratchet.py`, `tests/structure.py`, `tests/typing_ruler.py`, `tests/mutation_table.py`), satisfying both `tests/entities.py` character-for-character parity and `tests/comment_ratchet.py` (`long_units_base=1908 long_units_head=1905`).

## Verification Results

- `PYTHONPATH=tests/hastub python3 tests/gate_lock.py --accept`: PASS (`ALL 48 gate lock acceptance checks PASSED`, rc 0)
- `PYTHONPATH=tests/hastub HPO_PROBE_S=40.0 python3 tests/gate_lock.py --accept`: PASS (`ALL 48 gate lock acceptance checks PASSED`, rc 0)
- Standalone `_gl_stub_tree` repro (`gate_lock.py` + `closure.py` only, `HPO_PROBE_S=40.0`, `PYTHONPATH` unset): PASS (`rc: 0 stdout: scale=1.785714 bound=3214.29 stderr:`)
- Python 3.12 simulation (`sys.version_info` mocked to 3.12): PASS (`scale(40.0)=1.785714, scale(100.0)=2.500000`, no `KeyError`)
- `python3 tests/host_probe.py --self-test`: PASS (`HOST PROBE SELF-TEST PASSED`, 9/9 ok, rc 0)
- `python3 dev/audit/harnesses/mutant_guard.py --self-test`: PASS (`MUTANT GUARD SELF-TEST PASSED`, adversarial `git\t-C\t` repetition: 3.10 ms, rc 0)
- `python3 dev/audit/harnesses/mutant_guard.py --check`: PASS (`530 files, 0 defect(s), 0 unreadable, 0 stale exemption(s), 7 exempt`, rc 0)
- `yaml.safe_load(open(".github/workflows/tests.yml"))`: PASS (`tests.yml valid YAML, jobs: 20`, rc 0)
- `tests/stress.py` targeted checks (`budget_table_problems` on `{}`, `{"Haswell": 1.0, "haswell": 999.0}`, `{"Haswell": 1.0, " Haswell ": 2.0}`, `scenario_verdict` with raw `bool`, committed `stress_budgets.json`): PASS (`STRESS TARGETED CHECKS PASSED`, committed problems `[]`, rc 0)
- `tests/replay.py controls()`: PASS (`replay controls: 53 total, 0 failed`, rc 0)
- `PYTHONPATH=tests/hastub python3 tests/closure.py selftest && python3 tests/closure.py no-copies && python3 tests/closure.py canonical`: PASS (`ALL 137 closure shrink pins PASSED`, `no test file defines a symbol production also defines`, `closures.json is in the layout`, rc 0)
- `tests/entities.py` under `HPO_PROBE_S=40.0`:
  - Spans 0..48 including `Release metadata` (`_gl_stub_tree` callers at lines 20930, 20989, 21062 and `gate_lock --accept`): PASS (89/89 ok in `Release metadata` through line 22286, 0 real failures across spans 0..48; full flat `tests/entities.py` exceeds the 10-minute command timeout on this host, recorded CI duration 4064.8 s)
  - Targeted `tests/entities.py` checks under `HPO_PROBE_S=40.0`: PASS (`cap_problem` verbatim parity across all 4 files, `host_probe` workflow and `PROBE_REFERENCE_S` checks, line 46290 `_mut_lease_arm` `local=(False, True) ci=(True, True)`, line 51718 `_csel_routes` 24/24, line 51766 `_csel_keys` 6/6)
- `python3 tests/structure.py`: PASS (`STRUCTURE RATCHET PASSED`, rc 0)
- `python3 tests/layout.py --guard`: PASS (`layout: GUARD: 0 refusal(s) against 5316ce35843d`, rc 0)
- `python3 tests/coverage_ratchet.py`: PASS (`COVERAGE RATCHET PASSED`, pragmas 10 <= 10, rc 0)
- `python3 tests/comment_ratchet.py`: PASS (`RESULT base=5316ce35843d files=262 long_units_base=1908 long_units_head=1905`, `comment_ratchet: OK`, rc 0)
- `node tools/policy/policy_lint.mjs`: PASS (`TOTAL: 0 error(s) across 58 policy file(s)`, `FIXTURE ok: 98 error(s) hold 325 pins`, rc 0)
- `python3 -I tools/audit/seat/tmp_paths.py --check --ref HEAD`: PASS (`0 refused, 0 stale allow entries at HEAD`, rc 0)
- `python3 -I tools/policy/agreement_py.py --restore`: PASS (`29 closure file(s), 29 covered, 0 missing`, rc 0)
- `python3 -I tools/audit/seat/ref_privacy.py guard --ref refs/heads/handoff/r12-hotfix-runner-calibrated-limits-and-redos --commits HEAD --over 4c07356c2c8fb30273a69956d21ff1138e9121cf --strict`: PASS (rc 0)
- `python3 -I tools/audit/seat/ref_privacy.py --check --ref HEAD`: PASS (`38 file(s) with a push site, 14 guarded, 562 line(s) added since 5316ce35843d judged, 0 refused`, rc 0)
- Version files (`VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`): untouched
