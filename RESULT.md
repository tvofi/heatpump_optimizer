ciproxy-4897-168acf8e-c, part c (group 3 of 3, GATE_SCOPE=auto vs origin/main)
head=168acf8e0e219c4e108ffa2458fdaa1f0499846e
target=168acf8e0e219c4e108ffa2458fdaa1f0499846e
main=957fc661c1dac3969162e424fc1157738c600bd5
tree=3b251de988367eaaa925ef5c4932ff55a1c9a66b
merge-of-main-into-head=83a66a380ce72135b649e98f7599b70f14409f89 (merge succeeded, no conflict)

Selection: tests/closure.py select --diff origin/main -> MODE: SCOPED, 34 scripts run, 10 scoped out (tests/stress.py left out per brief, part d).
Group split (run.sh order, 33 scripts, by count not by measured duration):
  group 1: env_drift, features, features_plan, features_surface, features_inputs, features_model, features_actuation, features_cycle, features_dhw, entities, block_duty
  group 2: boost_duration, doc_claims, wood_advisor, config_flow_steps, assistant, cycle_lane, structure, typing_ruler, manual_plan, solar_alignment, guard_pins
  group 3: debug_collect, finite_boundary, class_ratchet, deployment_shape, golden (skipped by run.sh in drift mode), arch_score_head, boost_drift_replay, plan_view, card.mjs, card_drift.mjs, harness_headers

Environment: python3 3.14.7 with numpy; PYTHONPATH=tests/hastub; GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=origin/main; OMP_NUM_THREADS=1; gate lease taken (label ciproxy-4897-168acf8e-c).
Scripts were run directly with the invocation arguments from tests/run.sh, not through run.sh itself, so run.sh's case sampling and lane wrapper were not exercised.

Commands and rc:
  python3 tests/debug_collect.py -> rc=0 (201 checks passed)
  python3 tests/finite_boundary.py -> NO RC. Still running at the time of this report (process elapsed about 52 min, no completion line in its log). Treated as not completed.
  python3 tests/class_ratchet.py -> NOT RUN (blocked behind finite_boundary in the runner)
  python3 tests/deployment_shape.py -> NOT RUN
  golden.py -> skipped by tests/run.sh gate (GOLDEN_MODE=drift), as run.sh itself does
  python3 tests/arch_score_head.py -> NOT RUN
  python3 tests/boost_drift_replay.py -> NOT RUN
  python3 tests/plan_view.py -> NOT RUN
  node tests/card.mjs -> NOT RUN
  node tests/card_drift.mjs origin/main -> NOT RUN
  python3 tests/harness_headers.py -> NOT RUN

FAIL lines: none observed. Group 3 is incomplete: 1 of 10 runnable scripts reported rc, 1 hung or running without a result, 8 never started.
Runner pid 2599 (group3.sh) and child pid 2686 (finite_boundary.py) were stopped at cleanup. The gate lease was released at cleanup.
Not checked: whether any failure would also occur on origin/main alone (no failure to compare).

VERDICT: FAIL
Reason: incomplete run. The group could not be finished in this session, so no PASS can be claimed.
