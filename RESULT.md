head=4ae5f6d3f1676f85017347f9765e6c0ba5350634
target=4ae5f6d3f1676f85017347f9765e6c0ba5350634
main=187d6b2cd1452ae5ebdc946817aab4b64d195fdd
merged-tree=d748a6dc695b5c65701b807d3caff17e6fd3858e
run.sh rc=1 MODE: SCOPED -- 38 script(s) run, 3 scoped out.
selftests rc=0 selftest_scope.py select --base origin/main: SCOPED -- 82 step(s) selected; ran those plus the ungated steps (84 steps, 0 failed) through tools/ci/selftest_step.sh, untraced
structure rc=0
policy_lint rc=0 brief_lint rc=0 (brief_lint first run hit my 100 s timeout, rc 124; rerun without a timeout: rc 0)
VERDICT: FAIL

owed-reds (print only, rc 0): tests / coverage-ratchet, tests / fast (3.14), tests / mutation, tests / typing, validate / validate-hacs (tail of output)

## run.sh: 3 TEST SCRIPT(S) FAILED: node tests/card.mjs, python3 tests/entities.py, python3 tests/harness_headers.py
(other FAIL lines in run.log are null-control output of passing scripts)

### card.mjs (2 CARD CHECK(S) FAILED)
FAIL every card language is key-for-key with en and keeps en's placeholders
  fi: missing health.input_heat_pump_duty_entity; nb: missing health.input_heat_pump_duty_entity; da: missing health.input_heat_pump_duty_entity
FAIL ...a planted missing key... fails it (null controls): planted on health.ago in sv,de,fi,nb,da

### entities.py (9 of 3073 ENTITY CHECKS FAILED)
  FAIL da.json has exactly strings.json's keys  [options.step.entities_pump.data.heat_pump_duty_entity, options.step.entities_pump.data_description.heat_pump_duty_entity]
  FAIL fi.json has exactly strings.json's keys  [options.step.entities_pump.data.heat_pump_duty_entity, options.step.entities_pump.data_description.heat_pump_duty_entity]
  FAIL nb.json has exactly strings.json's keys  [options.step.entities_pump.data.heat_pump_duty_entity, options.step.entities_pump.data_description.heat_pump_duty_entity]
  FAIL every flow field has a label where the frontend looks, in da.json  [1 of 389 render the raw key: options.entities_pump.data.heat_pump_duty_entity]
  FAIL every flow field has a description where the frontend looks, in da.json  [1 of 389 render the raw key: options.entities_pump.data_description.heat_pump_duty_entity]
  FAIL every flow field has a label where the frontend looks, in fi.json  [1 of 389 render the raw key: options.entities_pump.data.heat_pump_duty_entity]
  FAIL every flow field has a description where the frontend looks, in fi.json  [1 of 389 render the raw key: options.entities_pump.data_description.heat_pump_duty_entity]
  FAIL every flow field has a label where the frontend looks, in nb.json  [1 of 389 render the raw key: options.entities_pump.data.heat_pump_duty_entity]
  FAIL every flow field has a description where the frontend looks, in nb.json  [1 of 389 render the raw key: options.entities_pump.data_description.heat_pump_duty_entity]

### harness_headers.py (3 of 112 HARNESS HEADER CHECKS FAILED)
  ok   dev/audit/rounds/round4/D6/claims.py costs at most 50% of its CPU bound
  ok   dev/audit/rounds/round4/D6/claims.py RESULT claims_extracted matches header
  ok   dev/audit/rounds/round4/D6/claims.py RESULT claims_checked matches header
  FAIL dev/audit/rounds/round4/D6/claims.py RESULT claims_true matches header  [header='123' printed='122']
  FAIL dev/audit/rounds/round4/D6/claims.py RESULT claims_false matches header  [header='0' printed='1']
  ok   dev/audit/rounds/round4/D6/claims.py RESULT claims_stale matches header
  ok   dev/audit/rounds/round4/D6/claims.py RESULT claims_unverifiable matches header
  ok   dev/audit/rounds/round4/D6/claims.py RESULT config_defaults_compared matches header
(the third failing check was not captured in this excerpt; see 'FAIL' lines in the full log)
