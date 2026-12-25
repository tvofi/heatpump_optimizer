VERDICT: PASS

Job: ciproxy-hf1111-be5aa443-features-plan (hotfix v11.1.1, features-plan)
head=be5aa4437ae31386e44875b48d9158d59637fa10
main=638ef80fdb1f990188cb8d0341f410251e81b5bf

Planned commands:
- PYTHONPATH=tests/hastub python3 tests/features_plan.py   rc=0   seconds=n/a

Checks: 469 ok lines; 0 FAIL lines.
Tracebacks in the log (3) are the injected-fault cases (number.set_value failure, device timeout, reshape error in a listener test); each is followed by its passing check.
Final line: ALL 469 FEATURE CHECKS (PLAN SEAM) PASSED
Log: logs/features_plan.log (host paths replaced).
