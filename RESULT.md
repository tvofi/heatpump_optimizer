head=249f4f503b7262bebe4db6baed646399026657e7
target=249f4f503b7262bebe4db6baed646399026657e7
main=13ff565ec038a724f60cce53b01092b03ed9f7e2
merged-tree=64791c0708f3c605ed51715e977378b9af10fa4d
run.sh rc=1 MODE: SCOPED -- 38 script(s) run, 3 scoped out.
selftests rc=0 selftest_scope select --base origin/main selected 82 step(s); the job's steps ran in order untraced via tools/ci/selftest_step.sh (84 run incl. ungated), 0 failed
structure rc=0
policy_lint rc=0 brief_lint rc=0
owed-reds (print only): tests / coverage-ratchet; tests / fast (3.14); tests / mutation; tests / typing; validate / validate-hacs
VERDICT: FAIL

Failing scripts: tests/env_drift.py --all (exit 1), tests/entities.py (4 of 3073 checks; the 4 are the features.py freeze: tests/features.py has 106245 lines, manifest records 106244, plus 3 null controls that read the same line count).

## run.sh log: env_drift --all
########## python3 tests/env_drift.py --all c2661b8329e35a662b0e2282c87f9cb5cbfbbfaf ##########
==========================================================================
DRIFT BASELINE CACHE MISS (no entry for this key) -- capturing c2661b8329e35a662b0e2282c87f9cb5cbfbbfaf from scratch
  key       25aad45e4b0b218b27bdded187c1f45d29158a4e2d6c6be849fc853067acc5c8
  entry     /root/.cache/heatpump_optimizer/drift-baseline/25aad45e4b0b218b27bdded187c1f45d29158a4e2d6c6be849fc853067acc5c8.json
    baseline_commit  237e6f3169d4
    baseline_tree    961d295b0b4e
    cache_format     391552c099c1
    driver_sha256    f986f99533ba
    environment      6c0b911d7e89
    interpreter      2c0d5a52c59a
    mode             5cf7504d9781
    numeric_probe    554d2f4cd907
    numpy_build      706d9da04a53
    packages         a9c7fbf15750
    platform         8e2cf95c5478
    sensitive        541346c5f2b4
==========================================================================
STAMPED WITH CLAIMS: VERSION moves 10.3.0 ->
10.3.1, so this tree is a release stamp, and a stamp moves no
fixture. tests/golden/claimed_drift.txt still claims
  config_flow

Those claims describe the diff of the release being closed, not this
commit. Leaving them makes them the next branch's inherited list and
turns main red for whoever forks it next.

Empty the claim list (keep the '# claims-for:' line at
10.3.1 and any '# may-drift:' lines). tools/release/stamp.py does
this for you, and stamping by hand is what this check exists to catch.
>>> ENDED BEFORE ITS SUMMARY: python3 tests/env_drift.py --all c2661b8329e35a662b0e2282c87f9cb5cbfbbfaf (exit 1; last line reached: this for you, and stamping by hand is what this check exists to catch.)

SKIP: tests/arch_score.py (scoped out: no changed file is in its measured closure of 166 file(s))


## run.sh log: entities.py failures
  FAIL tests/features.py keeps the freeze: every span id is in tests/features_frozen_budgets.json, its line count is at or below the manifest's, and every seam script's spans are at home  [lines: tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budget-raise-gate]
  FAIL null control (seam home): a dhw span in features_model.py is refused naming features_dhw.py; in features_dhw.py, or pinned in seam_pins, it passes; a seam header importing features.py and a script named for no seam are refused  [['lines: tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budget-raise-gate', "seam: tests/features_model.py holds span 'planted dhw span', whose home is tests/features_dhw.py"] ['lines: tests/features.py has 106245 lines, above the 106244
  FAIL null control (copy): a plant class's text planted in the plan seam script is refused by name; with features.py's `_DsArb` in place of its own, `_DsArb` and the `_ds_split` reading it are refused, and the live script, whose `_DsArb` differs, holds  [['lines: tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budget-raise-gate', 'copy: tests/features_plan.py:4516 binds _PaCoord, a copy of a top-level binding of tests/features.py or tests/plants.py; import it from test
  FAIL null control (copy, aliases): tests/plants.py's `_t2_coord` planted in the plan seam script with every global it reads imported under another alias is refused by name; reading a name the script binds by assignment instead, it is the script's own  [['lines: tests/features.py has 106245 lines, above the 106244 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budget-raise-gate', 'copy: tests/features_plan.py:4521 binds _t2_coord, a copy of a top-level binding of tests/features.py or tests/plants.py; import it from test
4 of 3073 ENTITY CHECKS FAILED
>>> FAILED: python3 tests/entities.py

## run.sh tail (60)
  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       0s  python3 tests/env_drift.py --claims-only c2661b8329e35a662b0e2282c87f9cb5cbfbbfaf
       6s  python3 tests/closure.py selftest
    1130s  python3 tests/features.py
     188s  python3 tests/features_plan.py
      24s  python3 tests/features_surface.py
      26s  python3 tests/features_inputs.py
       8s  python3 tests/features_model.py
       3s  python3 tests/features_actuation.py
       1s  python3 tests/features_cycle.py
    1007s  python3 tests/entities.py
      15s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     176s  python3 tests/doc_claims.py
       1s  node tests/md_tables.mjs
       1s  python3 tests/wood_advisor.py
      30s  python3 tests/config_flow_steps.py
      65s  python3 tests/cycle_lane.py
      29s  python3 tests/structure.py
      31s  python3 tests/typing_ruler.py
       9s  python3 tests/manual_plan.py
       0s  python3 tests/open_meteo.py
       1s  python3 tests/solar_alignment.py
      13s  python3 tests/guard_pins.py
       2s  python3 tests/debug_collect.py
     122s  python3 tests/finite_boundary.py
       8s  python3 tests/layout.py
       3s  python3 tests/deployment_shape.py
       8s  python3 tests/env_drift.py --all c2661b8329e35a662b0e2282c87f9cb5cbfbbfaf
      70s  python3 tests/arch_score_head.py
      82s  python3 tests/validate.py
      81s  python3 tests/edge.py
     100s  python3 tests/backtest.py
     268s  python3 tests/boost_drift_replay.py
     168s  python3 tests/optimality.py
       1s  python3 tests/plan_view.py
       0s  python3 tests/frontend.py
     112s  node tests/card.mjs
       6s  node tests/card_drift.mjs c2661b8329e35a662b0e2282c87f9cb5cbfbbfaf
     519s  python3 tests/stress.py
     152s  python3 tests/harness_headers.py
    3573s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 37 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

2 TEST SCRIPT(S) FAILED
