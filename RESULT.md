VERDICT: FAIL nightly_ha.py rc=1 (docker daemon absent on this box: 4 of 11 checks failed, the container never started) and replay.py rc=1 (2 of 233 checks failed, both cycle_cost budget overruns on install-away.json and synthetic-dhw-only.json; the synthetic one was re-measured once and was still over budget); the timing ratios may be box noise, not proven

head=32ae616ba0b6417f140332b352d3b14cf1afbd12
main=638ef80fdb1f990188cb8d0341f410251e81b5bf
tree=58034eacc8e68512ea78c38030f36e536b3b2253
brief=ciproxy-d1m-clos-c (closures part c of batch D1), recorded with derive_closures.sh --scripts-from --record-only, GOLDEN_REF=638ef80f, strace present
selection: tests/closure.py select reported MODE FULL (tests/closures.json changed), so the list is the changed tests/*.py scripts minus entities, features, features_plan (22 scripts, in scripts_paths.txt)

Per script (rc from derive.log; seconds not measured per script):
tests/assistant.py rc=0 seconds=n/a
tests/config_flow_steps.py rc=0 seconds=n/a
tests/cycle_lane.py rc=0 seconds=n/a
tests/debug_collect.py rc=0 seconds=n/a
tests/doc_claims.py rc=0 seconds=n/a
tests/dst_checks.py rc=0 seconds=n/a
tests/features_actuation.py rc=0 seconds=n/a
tests/features_cycle.py rc=0 seconds=n/a
tests/features_dhw.py rc=0 seconds=n/a
tests/features_inputs.py rc=0 seconds=n/a
tests/features_model.py rc=0 seconds=n/a
tests/features_surface.py rc=0 seconds=n/a
tests/finite_boundary.py rc=0 seconds=n/a
tests/golden.py rc=0 seconds=n/a
tests/guard_pins.py rc=0 seconds=n/a
tests/harness.py rc=0 seconds=n/a
tests/manual_plan.py rc=0 seconds=n/a
tests/nightly_ha.py rc=1 seconds=n/a
tests/plan_view.py rc=0 seconds=n/a
tests/plants.py rc=0 seconds=n/a
tests/replay.py rc=1 seconds=n/a
tests/solar_alignment.py rc=0 seconds=n/a

replay.py seconds=1825.1 (recorded wall time)

FAIL reasons (each script with rc != 0, last lines of its log in logs/derive.log and rec/<name>.py.out):
nightly_ha.py: "failed to connect to the docker API at unix:///var/run/docker.sock"; run:driver_reported and run:all_checks_ran FAIL; 11 checks ran, 4 failed.
replay.py: FAIL install-away.json: cycle_cost (loop_cpu_ratio 0.4492 over budget 0.2503); FAIL synthetic-dhw-only.json: cycle_cost (cpu_ratio 3.563 over 2.708, loop_cpu_ratio 0.3736 over 0.1838); 2 of 233 checks failed.

Caveat: derive.log line 27 shows golden.py recorded with --only __no_such_scenario__, so rec/golden.py.out may hold no real golden results.
Not run: none. Files: rec/ holds 44 files (out and json for each of 22 scripts). Closure table tests/closures.json not touched.
