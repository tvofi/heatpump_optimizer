PR: #4955
Head: 62b51e3f1ce65566eca33b3759f5a4ebd76b1aaf
Main: 5316ce35843dce194572cc44c6ccf5796ab4b40a
Status: PASS
Gate-Status: PASS
Gate-Checks: tests / fast (3.14, 1/4), tests / fast (3.14, 2/4), tests / fast (3.14, 3/4), tests / fast (3.14, 4/4), tests / mutation, governance / policy-docs
Selftest-Status: PASS

## Scoped CI Proxy Receipt (`r12-post1500-w3-ci-4955-r6-fast`)

- Ref: `refs/heads/handoff/r12-pr4955-r6`
- Head: `62b51e3f1ce65566eca33b3759f5a4ebd76b1aaf`
- Merge-Base with `origin/main`: `5316ce35843dce194572cc44c6ccf5796ab4b40a`
- `Gate-Status`: `PASS` (all 6 scoped gate, policy, oracle, and wiring checks passed; `entities.py` and `harness_headers.py` skipped per job scope)
- `Selftest-Status`: `PASS` (`selftest_wiring.py --check`: `185` self-testing, `185` wired, `0` unwired; `5` control(s) that need a run line, `0` without one; `0` index gap(s))
- Overall `Status`: `PASS` (6/6 scoped checks exited `0`)

## Check Results

| Check | Command | Exit Code | Summary | Log |
|---|---|---|---|---|
| `structure` | `PYTHONPATH=tests/hastub python3 tests/structure.py` | `0` | `30` `ok` lines (`115 counting rules hold`); `STRUCTURE RATCHET PASSED` | `logs/structure.log` |
| `closure_no_copies` | `python3 tests/closure.py no-copies` | `0` | `closure: no test file defines a symbol production also defines` | `logs/closure_no_copies.log` |
| `regret_oracle` | `PYTHONPATH=tests/hastub python3 tools/audit/regret_oracle.py --self-test` | `0` | `SELF-TEST passed (92 arms)` | `logs/regret_oracle.log` |
| `policy_lint` | `node tools/policy/policy_lint.mjs` | `0` | `TOTAL: 0 error(s) across 58 policy file(s)`; `FIXTURE ok: 98 error(s) hold 325 pins across 12 check classes` | `logs/policy_lint.log` |
| `rules_sync` | `node tools/policy/rules_sync.mjs --check` | `0` | `RULES-SYNC ok: every generated rule is the generated form of its source` | `logs/rules_sync.log` |
| `selftest_wiring` | `python3 tools/audit/seat/selftest_wiring.py --check` | `0` | `selftest_wiring: 185 self-testing, 185 wired, 0 unwired`; `5 control(s) that need a run line, 0 without one`; `0 index gap(s)` | `logs/selftest_wiring.log` |
