head=0437a8e4b41f43930f3579ec0a1f9dbbdd0ef058
main=d38f3c78617cb8970231010a68a910e42bffddb5
Run: ten steps of governance.yml job instrument-self-tests (PART test, selftail); event treated as pull_request.
Scope: selftests input empty, every gated step chosen; SELFTEST_TRACE empty (push-only trace off).
Setup, not one of the ten: step 'Start the five slowest self-tests beside the rest of the job' (writes the waiter library) is listed above as its own line.
Environment: PYTHONPATH=tests/hastub; PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 (scoped, owner ruling 2026-12-23); homeassistant not installed.
Start the five slowest self-tests beside the rest of the job rc=0 (0 s)
Show the CI predictor (tools/pr/ci_predict.py) predicting pr-contract's carry refusal rc=0 (211 s)
Show the local alert lister (tools/pr/local_alerts.py) refusing its own fixtures rc=0 (0 s)
Show the alert lister's mutants each refused by its self-test rc=0 (1 s)
Show the pre-PR self-check refusing its own fixtures rc=0 (881 s)
Show the PR opener (delivery_row.sh's and pr_args.sh's self-tests) refusing its own fixtures rc=0 (0 s)
Show the PR argument builder refusing its own fixtures rc=0 (0 s)
Show the supervised beat refusing its own fixtures rc=0 (0 s)
Show the PR updater (delivery_row.sh's and pr_args.sh's self-tests) refusing its own fixtures rc=0 (145 s)
Show the self-test scope (tools/ci/selftest_scope.py) refusing its own fixtures rc=0 (16 s)
Show the self-test scope refusing each mutant of its trace rules rc=0 (41 s)
VERDICT: PART-PASS selftail
