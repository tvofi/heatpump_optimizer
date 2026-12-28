PR: #batch-r-r4
Head: c1787e589087af995bcca2d2b505d379509fe024
Status: PASS
Checks: tests/structure.py, tests/closure.py no-copies, tests/guard_pins.py, tests/features_dhw.py, tests/features_model.py, tests/physics_metamorphic.py, tests/env_drift.py --all b1664ef07e3fa44f15db86339a46a1a063e71bfd, tools/policy/brief_lint.mjs
Main: b1664ef07e3fa44f15db86339a46a1a063e71bfd
Gate-Status: PASS
Gate-Checks: tests/structure.py, tests/closure.py no-copies, tests/guard_pins.py, tests/features_dhw.py, tests/features_model.py, tests/physics_metamorphic.py, tests/env_drift.py --all b1664ef07e3fa44f15db86339a46a1a063e71bfd, tools/policy/brief_lint.mjs
Golden-Ref: b1664ef07e3fa44f15db86339a46a1a063e71bfd

## Stand-In Scoped CI Receipt (`r12-post1500-w2-ci-batch-r-r4`)

- Ref: `refs/heads/handoff/r12-batch-r-r4`
- Head: `c1787e589087af995bcca2d2b505d379509fe024`
- Env-Drift Reference: `b1664ef07e3fa44f15db86339a46a1a063e71bfd` (`origin/main`: `0a62438dcd9d91bc81b0dd6e1fba6a5999b3b1af`, merge-base: `4b559714ef6ed1d2aa1876036241ed89a947bfb3`)
- Generated: `2026-12-28T17:35:39Z`
- Verdict: `PASS` (8 of 8 checks passed, 0 failed)

## Check Results

| Check | Command | Exit Code | Elapsed | Verbatim Tally | Log |
|---|---|---|---|---|---|
| `tests/structure.py` | `PYTHONPATH=tests/hastub python3 tests/structure.py` | `0` | `38s` | `STRUCTURE RATCHET PASSED` (`30` `ok` checks; `25` ratchet checks vs `4b559714ef6e`) | `logs/structure.log` |
| `tests/closure.py no-copies` | `python3 tests/closure.py no-copies` | `0` | `11s` | `closure: no test file defines a symbol production also defines` | `logs/closure_no_copies.log` |
| `tests/guard_pins.py` | `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` | `0` | `52s` | `ALL 667 GUARD PIN CHECKS PASSED` | `logs/guard_pins.log` |
| `tests/features_dhw.py` | `PYTHONPATH=tests/hastub python3 tests/features_dhw.py` | `0` | `665s` | `ALL 152 FEATURE CHECKS (DHW SEAM) PASSED` | `logs/features_dhw.log` |
| `tests/features_model.py` | `PYTHONPATH=tests/hastub python3 tests/features_model.py` | `0` | `605s` | `ALL 763 FEATURE CHECKS (MODEL SEAM) PASSED` | `logs/features_model.log` |
| `tests/physics_metamorphic.py` | `PYTHONPATH=tests/hastub python3 tests/physics_metamorphic.py` | `0` | `13s` | `ALL 38 PHYSICS METAMORPHIC ORACLES PASSED` (`runtime: 11.42s`) | `logs/physics_metamorphic.log` |
| `tests/env_drift.py` | `PYTHONPATH=tests/hastub python3 tests/env_drift.py --all b1664ef07e3fa44f15db86339a46a1a063e71bfd` | `0` | `428s` | `NO UNCLAIMED DRIFT: 57 scenario(s) checked`; `NO STALE FIXTURE: 57 committed fixture(s) still match what this tree computes` (`1` may-drift: `direct_flow_carnot`) | `logs/env_drift.log` |
| `tools/policy/brief_lint.mjs` | `node tools/policy/brief_lint.mjs` | `0` | `196s` | `45` roster/carry files `0 error(s), 0 warning(s)`; all `7` acceptance checks `ok` | `logs/brief_lint.log` |
