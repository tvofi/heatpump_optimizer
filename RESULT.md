head=cad96f19b0e18a4a96f1243dcbddf14d364072bc
target=cad96f19b0e18a4a96f1243dcbddf14d364072bc
main=eb3ee676ddfb39d37e150777d3a81d7d08464617
merged-tree=82b0ea32691fc3312d5e7c7b0cd8ecc4bf2d5406
run.sh rc=1 MODE: SCOPED -- 38 script(s) run, 3 scoped out.
selftests rc=0 84 steps run (82 selected by selftest_scope.py select --base 187d6b2c + launch + unread), 0 failed
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: FAIL

owed-reds (print only): arch-score / arch-score;budget-raise-gate / budget-raise-gate;codeql / Analyze (actions);codeql / Analyze (javascript-typescript);codeql / Analyze (python);gate;governance / env-matrix;governance / policy-docs;governance / wave-script;hassfest / hassfest;pr-contract / pr-contract;tests / arch-instrument;tests / briefs;tests / browser;tests / closure-scope;tests / closures;tests / coverage;tests / coverage-ratchet;tests / fast (3.14);tests / mutation;tests / typing;validate / validate-hacs;

## run.sh failures: tests/card.mjs, tests/entities.py, tests/harness_headers.py
Note: harness_headers' third failure (round4/D6 claims.json/.md left modified) is the known gate-run rewrite of that dir; its other two are claims.py header 123 vs printed 122.

### FAIL lines (run.log)
  FAIL da.json has exactly strings.json's keys  [options.step.building.sections.plant_room.data.buffer_room_temp_entity, options.step.building.sections.plant_room.data_description.buffer_room_temp_entity]
  ok   de.json has exactly strings.json's keys
  ok   en.json has exactly strings.json's keys
  FAIL fi.json has exactly strings.json's keys  [options.step.building.sections.plant_room.data.buffer_room_temp_entity, options.step.building.sections.plant_room.data_description.buffer_room_temp_entity]
  FAIL nb.json has exactly strings.json's keys  [options.step.building.sections.plant_room.data.buffer_room_temp_entity, options.step.building.sections.plant_room.data_description.buffer_room_temp_entity]
  FAIL every flow field has a label where the frontend looks, in da.json  [1 of 389 render the raw key: options.building.sections.plant_room.data.buffer_room_temp_entity]
  FAIL every flow field has a description where the frontend looks, in da.json  [1 of 389 render the raw key: options.building.sections.plant_room.data_description.buffer_room_temp_entity]
  ok   every section has a name translation, in da.json
  ok   every flow field has a label where the frontend looks, in de.json
  ok   every flow field has a description where the frontend looks, in de.json
  ok   every section has a name translation, in de.json
  ok   every flow field has a label where the frontend looks, in en.json
  ok   every flow field has a description where the frontend looks, in en.json
  ok   every section has a name translation, in en.json
  FAIL every flow field has a label where the frontend looks, in fi.json  [1 of 389 render the raw key: options.building.sections.plant_room.data.buffer_room_temp_entity]
  FAIL every flow field has a description where the frontend looks, in fi.json  [1 of 389 render the raw key: options.building.sections.plant_room.data_description.buffer_room_temp_entity]
  ok   every section has a name translation, in fi.json
  FAIL every flow field has a label where the frontend looks, in nb.json  [1 of 389 render the raw key: options.building.sections.plant_room.data.buffer_room_temp_entity]
  FAIL every flow field has a description where the frontend looks, in nb.json  [1 of 389 render the raw key: options.building.sections.plant_room.data_description.buffer_room_temp_entity]
9 of 3073 ENTITY CHECKS FAILED
>>> FAILED: python3 tests/entities.py
  FAIL  every card language is key-for-key with en and keeps en's placeholders
        sv,de,fi,nb,da: fi: missing health.input_buffer_room_temp_entity; nb: missing health.input_buffer_room_temp_entity; da: missing health.input_buffer_room_temp_entity
  FAIL  and a planted missing key, dropped or unlisted extra placeholder, or extra key in any language fails it (null controls)
2 CARD CHECK(S) FAILED
>>> FAILED: node tests/card.mjs
  FAIL dev/audit/rounds/round4/D6/claims.py RESULT claims_true matches header  [header='123' printed='122']
  FAIL dev/audit/rounds/round4/D6/claims.py RESULT claims_false matches header  [header='0' printed='1']
  FAIL the executed harnesses leave their committed output byte-identical  [uncommitted:  M dev/audit/rounds/round4/D6/claims.json;  M dev/audit/rounds/round4/D6/claims.md]
  ok   tests/harness.py from a foreign cwd finds its catalogues and its own tree's package
  ok   tests/harness.py from a foreign cwd resolves a module the cwd's tests/ also holds to its own tests/
  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute

3 of 112 HARNESS HEADER CHECKS FAILED
>>> FAILED: python3 tests/harness_headers.py

### last 60 lines of run.log

3 of 112 HARNESS HEADER CHECKS FAILED
>>> FAILED: python3 tests/harness_headers.py

########## wall clock ##########
       1s  python3 tests/env_drift.py --claims-only 187d6b2cd1452ae5ebdc946817aab4b64d195fdd
       5s  python3 tests/closure.py selftest
    1179s  python3 tests/features.py
     225s  python3 tests/features_plan.py
      27s  python3 tests/features_surface.py
      28s  python3 tests/features_inputs.py
       4s  python3 tests/features_model.py
       4s  python3 tests/features_actuation.py
       0s  python3 tests/features_cycle.py
    1027s  python3 tests/entities.py
      18s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     209s  python3 tests/doc_claims.py
       0s  node tests/md_tables.mjs
       1s  python3 tests/wood_advisor.py
      32s  python3 tests/config_flow_steps.py
      61s  python3 tests/cycle_lane.py
      33s  python3 tests/structure.py
      34s  python3 tests/typing_ruler.py
      10s  python3 tests/manual_plan.py
       0s  python3 tests/open_meteo.py
       1s  python3 tests/solar_alignment.py
      14s  python3 tests/guard_pins.py
       2s  python3 tests/debug_collect.py
     128s  python3 tests/finite_boundary.py
       9s  python3 tests/layout.py
       4s  python3 tests/deployment_shape.py
     533s  python3 tests/env_drift.py --all 187d6b2cd1452ae5ebdc946817aab4b64d195fdd
      73s  python3 tests/arch_score_head.py
      73s  python3 tests/validate.py
     112s  python3 tests/edge.py
     116s  python3 tests/backtest.py
     321s  python3 tests/boost_drift_replay.py
     181s  python3 tests/optimality.py
       1s  python3 tests/plan_view.py
       0s  python3 tests/frontend.py
     128s  node tests/card.mjs
       6s  node tests/card_drift.mjs 187d6b2cd1452ae5ebdc946817aab4b64d195fdd
     569s  python3 tests/stress.py
     158s  python3 tests/harness_headers.py
    3785s  TOTAL (3 lane(s))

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

3 TEST SCRIPT(S) FAILED
