VERDICT: INCOMPLETE
head=631e2c4d452d2c3500db743e45a32d53ae6a71c3
target=main
main=638ef80fdb1f990188cb8d0341f410251e81b5bf
tree=e2cfec1e30c8ab35fb40959fc2643ef76cff8428

Planned commands (each with its rc, or NOT RUN):
  env PYTHONPATH=tests/hastub python3 tests/features_surface.py  -> rc=0
  env PYTHONPATH=tests/hastub python3 tests/features_actuation.py  -> NOT RUN
  env PYTHONPATH=tests/hastub python3 tests/features_model.py  -> NOT RUN
  env PYTHONPATH=tests/hastub python3 tests/manual_plan.py  -> NOT RUN
  env PYTHONPATH=tests/hastub python3 tests/boost_duration.py  -> NOT RUN
  env PYTHONPATH=tests/hastub python3 tests/block_duty.py  -> NOT RUN

Per script (name rc seconds):
features_surface rc=0 seconds=58

FAIL lines and summaries:
== features_surface
summary: ALL 1206 FEATURE CHECKS (surface) PASSED

ABSENT scripts: 
