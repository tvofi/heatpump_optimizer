PR: #4983
Head: dc8717010efbbfad6a0be0c4d481426d290452f4
Main: 5420958c86d800d4ef5b41aba8d931f875e7c0d2
Status: PASS
Gate-Status: PASS
Gate-Checks: tests / fast (3.14, 1/4), tests / fast (3.14, 2/4), tests / fast (3.14, 3/4), tests / fast (3.14, 4/4), tests / closures, tests / mutation, governance / policy-docs
Selftest-Status: PASS

## Carried Stand-In CI Proxy Receipt (from 91b422493a83 after clean main 5420958c86d8 merge)

- batch_build.py --self-test: PASS (158/158)
- sweep.py --self-test: PASS (170/170)
- merge_train.py / postmerge.py / roster_sync.py / plan_page.py --self-test: PASS
- policy_lint.mjs & --budgets: PASS (0 errors)
- brief_lint.mjs & rules_sync.mjs --check: PASS
- selftest_wiring.py --check: PASS (185/185)
