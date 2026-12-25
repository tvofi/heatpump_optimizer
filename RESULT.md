
head=45ac0e077e73bd0add8dd58543e7636a575f5288
target=refs/heads/ciproxy/batchc-45ac0e07-record14
main=771c3df73733c612609bb6238f1ded5aebdfcc47
tree=0cd5752edf4267d3c82c92ba59019d70913e0436
ran=14/15

Planned commands (rc or NOT RUN):
  boost_drift_replay rc=0 seconds=240
  boost_duration rc=0 seconds=1
  cycle_lane rc=0 seconds=143
  debug_collect rc=0 seconds=2
  deployment_shape rc=0 seconds=3
  env_drift rc=0 seconds=110
  finite_boundary rc=0 seconds=120
  golden rc=0 seconds=316
  guard_pins rc=0 seconds=12
  harness_headers rc=0 seconds=189
  manual_plan rc=0 seconds=17
  solar_alignment rc=0 seconds=1
  wood_advisor rc=0 seconds=1
  card_drift rc=1 seconds=0
  entities NOT RUN

Failing output (FAIL lines with 3 after; last 40 lines of each failing log, as quoted):

== card_drift rc=1 ==
    | FAIL: plan payload /tmp/plandata-456ec4289a59.json not found -- run tests/plan_view.py first
    last 40 lines:
    | FAIL: plan payload /tmp/plandata-456ec4289a59.json not found -- run tests/plan_view.py first
VERDICT: INCOMPLETE (stopped 2026-12-25T06:32:53Z: Batch C is merged. Publish what you have, then claim the next job from the queue.)
