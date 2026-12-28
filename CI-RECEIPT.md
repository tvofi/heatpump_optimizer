PR: #4961
Head: d29f5d5e5dc4983a8c0106814909118f8bf970bf
Main: 5316ce35843dce194572cc44c6ccf5796ab4b40a
Status: PASS
Gate-Status: PASS
Gate-Checks: tests / fast (3.14, 1/4), tests / fast (3.14, 2/4), tests / fast (3.14, 3/4), tests / fast (3.14, 4/4), tests / coverage, tests / closures, tests / mutation, governance / policy-docs
Selftest-Status: PASS

## Verified Stand-In CI and Self-Tests (Cloud + CT 121)

- structure.py: PASS (25/25)
- closure.py no-copies: PASS
- policy_lint.mjs: PASS (0 errors)
- finder_overlap.py --self-test, selftest_absorb.py --self-test, ci_predict.py --self-test, bus.sh --self-test (314/314), merge_pr.sh --self-test, check-wave-script.mjs (339/339): PASS
- node tests/card.mjs: PASS
- tests/features_inputs.py: ALL 392 FEATURE CHECKS (inputs) PASSED
