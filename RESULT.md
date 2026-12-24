# ciproxy-4897-517410fc-a1y RESULT
head=517410fc8fe15f92ed50c49b35715d6ae8eb7867
target=517410fc8fe15f92ed50c49b35715d6ae8eb7867
main=0bd38e01a5251f362eaae2743c6cb3df727f6787
tree=b129f8237f2bd0cee219221c50339edc27540611 (tested merge c2bbcb4b24a7098cb8c9d3541b6d72a3ea97b6f8: PR head merged with origin/main, no conflict)
gate: GATE_SCOPE=auto, python3 tests/closure.py select --diff origin/main -> MODE: SCOPED, 34 run, 10 skipped; all 8 tests/features*.py RUN
this seat ran the second half (sorted by name): tests/features_inputs.py tests/features_model.py tests/features_plan.py tests/features_surface.py
first half, not this seat's: tests/features.py tests/features_actuation.py tests/features_cycle.py tests/features_dhw.py
finished: tests/features_inputs.py tests/features_model.py tests/features_plan.py tests/features_surface.py
not run: none
commands (rc):
  python3 tests/features_inputs.py rc=0
  python3 tests/features_model.py rc=0
  python3 tests/features_plan.py rc=0
  python3 tests/features_surface.py rc=0
FAIL lines:
  none
VERDICT: RUNNING tests/features_surface.py
