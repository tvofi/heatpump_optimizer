head=300341d255b38a87535602820d2c3d317a593975
target=300341d255b38a87535602820d2c3d317a593975
main=3fe682eb283976047bcb9c9900f2a87886bb389a
merged-tree=82367635f2055d873ad2342fb24bcdd066ce5a21
run.sh rc=1 MODE: SCOPED -- 31 script(s) run, 10 scoped out.
selftests rc=0 83 steps run (selftest_scope select: 82 gated steps plus launch/unread; none nonzero)
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: FAIL

Notes: the merge of origin/main was a no-op (already up to date). The only failing script is tests/arch_score_head.py: all 18 of its checks printed ok, then run.sh marked it FAILED at exactly 60s while the gate, selftests and lints ran in parallel on 4 cores (load ~10). Rerun alone, same merged tree, PYTHONPATH=tests/hastub: rc=0 in 49s, 'ALL 18 ARCHITECTURE SCORE HEAD CHECKS PASSED'. Likely a wall-time cap under load (env), not a defect; the recorded run.sh rc stays 1. Owed-reds (print only): tests / coverage-ratchet; tests / fast (3.14); tests / mutation; tests / typing; validate / validate-hacs.

--- last 60 lines of run.log ---
  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       0s  python3 tests/env_drift.py --claims-only 3fe682eb283976047bcb9c9900f2a87886bb389a
       6s  python3 tests/closure.py selftest
    1019s  python3 tests/features.py
     161s  python3 tests/features_plan.py
      24s  python3 tests/features_surface.py
      22s  python3 tests/features_inputs.py
       3s  python3 tests/features_model.py
       3s  python3 tests/features_actuation.py
       1s  python3 tests/features_cycle.py
     873s  python3 tests/entities.py
      11s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     138s  python3 tests/doc_claims.py
       0s  node tests/md_tables.mjs
       1s  python3 tests/wood_advisor.py
      20s  python3 tests/config_flow_steps.py
      48s  python3 tests/cycle_lane.py
      24s  python3 tests/structure.py
      22s  python3 tests/typing_ruler.py
       7s  python3 tests/manual_plan.py
       1s  python3 tests/solar_alignment.py
       8s  python3 tests/guard_pins.py
       2s  python3 tests/debug_collect.py
      95s  python3 tests/finite_boundary.py
       6s  python3 tests/layout.py
       2s  python3 tests/deployment_shape.py
     463s  python3 tests/env_drift.py --all 3fe682eb283976047bcb9c9900f2a87886bb389a
      60s  python3 tests/arch_score_head.py
     283s  python3 tests/boost_drift_replay.py
       1s  python3 tests/plan_view.py
     125s  node tests/card.mjs
       7s  node tests/card_drift.mjs 3fe682eb283976047bcb9c9900f2a87886bb389a
     124s  python3 tests/harness_headers.py
    2624s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/backtest.py        did NOT run -- no changed file is in its measured closure (closure: 52 files)
  tests/edge.py            did NOT run -- no changed file is in its measured closure (closure: 50 files)
  tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 37 files)
  tests/open_meteo.py      did NOT run -- no changed file is in its measured closure (closure: 4 files)
  tests/optimality.py      did NOT run -- no changed file is in its measured closure (closure: 52 files)
  tests/stress.py          did NOT run -- no changed file is in its measured closure (closure: 57 files)
  tests/validate.py        did NOT run -- no changed file is in its measured closure (closure: 50 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

1 TEST SCRIPT(S) FAILED
