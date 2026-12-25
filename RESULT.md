VERDICT: INCOMPLETE
head=631e2c4d452d2c3500db743e45a32d53ae6a71c3
target=main
main=638ef80fdb1f990188cb8d0341f410251e81b5bf
tree=e2cfec1e30c8ab35fb40959fc2643ef76cff8428

Planned commands (each with its rc, or NOT RUN):
  env PYTHONPATH=tests/hastub python3 tests/features_surface.py  -> rc=0
  env PYTHONPATH=tests/hastub python3 tests/features_actuation.py  -> rc=0
  env PYTHONPATH=tests/hastub python3 tests/features_model.py  -> rc=0
  env PYTHONPATH=tests/hastub python3 tests/manual_plan.py  -> rc=0
  env PYTHONPATH=tests/hastub python3 tests/boost_duration.py  -> rc=0
  env PYTHONPATH=tests/hastub python3 tests/block_duty.py  -> rc=0

Per script (name rc seconds):
features_surface rc=0 seconds=58
features_actuation rc=0 seconds=65
features_model rc=0 seconds=108
manual_plan rc=0 seconds=12
boost_duration rc=0 seconds=1
block_duty rc=0 seconds=12

FAIL lines and summaries:
== features_surface
summary: ALL 1206 FEATURE CHECKS (surface) PASSED
== features_actuation
summary: ALL 325 FEATURE CHECKS (ACTUATION SEAM) PASSED
== features_model
summary: ALL 639 FEATURE CHECKS (MODEL SEAM) PASSED
== manual_plan
summary: ALL 187 manual plan checks PASSED
== boost_duration
summary: ALL 72 BOOST DURATION CHECKS PASSED
== block_duty
summary: ALL 286 BLOCK DUTY CHECKS PASSED

ABSENT scripts: 
