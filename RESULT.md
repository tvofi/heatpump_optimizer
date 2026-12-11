head=83b46847f888701361375f281b0da48905aa514e
target=83b46847f888701361375f281b0da48905aa514e
main=9fcab2c0e8157314b64b189c7b084859d300a86b
merged-tree=a0166d1dd47ef564f99466647d8e22cac4a2a915
run.sh rc=1 MODE: SCOPED -- 35 script(s) run, 6 scoped out.
selftests rc=0 selftest_scope.py select --base origin/main: MODE: SCOPED -- 82 step(s) run; 85 driven steps incl. scope, launch, unread, all rc 0
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: FAIL

Failing script: python3 tests/env_drift.py --all faedc1c7cf8d660f5900faee71f22c4015e18f80 (rerun alone, rc=1, same result): 5 UNCLAIMED DRIFTS.
Cause: sensor_advisor.candidates label 'Buffer tank temperature' vs baseline 'System water temperature' in coord_all_features, coord_dhw, coord_grid_fee, coord_minimal, coord_two_zone (dhw_heating_plan and space_heating_plan attrs). Not in tests/golden/claimed_drift.txt.
Other gate scripts all ok. merge_train owed-reds (print only): tests / coverage-ratchet, tests / fast (3.14), tests / mutation, tests / typing, validate / validate-hacs
FAIL lines in run.log other than the env_drift FAILED line are self-test negative-control prints (a3:/a4:), not failures.

--- last 60 lines of run.log ---
  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       0s  python3 tests/env_drift.py --claims-only faedc1c7cf8d660f5900faee71f22c4015e18f80
       5s  python3 tests/closure.py selftest
    1055s  python3 tests/features.py
     217s  python3 tests/features_plan.py
      26s  python3 tests/features_surface.py
      21s  python3 tests/features_inputs.py
       5s  python3 tests/features_model.py
       4s  python3 tests/features_actuation.py
       0s  python3 tests/features_cycle.py
     904s  python3 tests/entities.py
      13s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     152s  python3 tests/doc_claims.py
       1s  python3 tests/wood_advisor.py
      23s  python3 tests/config_flow_steps.py
      44s  python3 tests/cycle_lane.py
      23s  python3 tests/structure.py
      22s  python3 tests/typing_ruler.py
       7s  python3 tests/manual_plan.py
       1s  python3 tests/solar_alignment.py
       9s  python3 tests/guard_pins.py
       1s  python3 tests/debug_collect.py
      99s  python3 tests/finite_boundary.py
       7s  python3 tests/layout.py
       2s  python3 tests/deployment_shape.py
     456s  python3 tests/env_drift.py --all faedc1c7cf8d660f5900faee71f22c4015e18f80
      58s  python3 tests/arch_score_head.py
      53s  python3 tests/validate.py
      86s  python3 tests/edge.py
      90s  python3 tests/backtest.py
     297s  python3 tests/boost_drift_replay.py
     152s  python3 tests/optimality.py
       1s  python3 tests/plan_view.py
     106s  node tests/card.mjs
       7s  node tests/card_drift.mjs faedc1c7cf8d660f5900faee71f22c4015e18f80
     440s  python3 tests/stress.py
     127s  python3 tests/harness_headers.py
    3211s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 37 files)
  tests/md_tables.mjs      did NOT run -- no changed file is in its measured closure (closure: 10 files)
  tests/open_meteo.py      did NOT run -- no changed file is in its measured closure (closure: 4 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

1 TEST SCRIPT(S) FAILED
--- env_drift tail ---
  may-drift winter_two_zone_dhw: did not move here (#1207 keep-gate (2e-2 -> 2e-5), owner)
  may-drift winter_two_zone_no_dhw: did not move here (#1208 polish-every-candidate, owner)
  may-drift wood_coil: did not move here (machine-sensitive; the DHW plan can reach it, per local optimum)
  may-drift wood_two_tank: did not move here (machine-sensitive; the DHW plan can reach it, per local optimum)
  may-drift wood_two_tank_smart_write: did not move here (machine-sensitive; the DHW plan can reach it, per local optimum)

5 UNCLAIMED DRIFT(S) vs faedc1c7cf8d660f5900faee71f22c4015e18f80
This branch moved scenarios the baseline does not move in
this environment: a regression, or a change that must be
claimed in tests/golden/claimed_drift.txt and justified in
the PR. Never re-record the five sensitive fixtures on a
machine where golden.py already reports them as DIFF.
