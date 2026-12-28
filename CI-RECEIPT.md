# Scoped CI Receipt — PR #4961

- bus-nonce: d29f5d5e
- job: r12-post1500-w3-ci-4961-d29f5d5e
- pr: 4961
- branch: refs/heads/fix/r12-batch-tools-7
- head_sha: d29f5d5e5dc4983a8c0106814909118f8bf970bf
- Status: PASS

## Checks

| Check | Command | Exit Code | Status | Summary | Log |
| --- | --- | --- | --- | --- | --- |
| structure | `python3 tests/structure.py` | 0 | PASS | STRUCTURE RATCHET PASSED (all 25 ratchet budgets within limits) | `logs/structure.log` |
| closure | `python3 tests/closure.py no-copies` | 0 | PASS | closure: no test file defines a symbol production also defines | `logs/closure.log` |
| policy_lint | `node tools/policy/policy_lint.mjs` | 0 | PASS | TOTAL: 0 error(s) across 58 policy file(s); FIXTURE ok: 98 error(s) hold 329 pins across 12 check classes | `logs/policy_lint.log` |
