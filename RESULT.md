head=6dc14ad891ec7ecaf1a8dd8756d500773fac6617
target=HEAD
main=884ac91c80b41cb9b7d40d73830bf97e43f94684
merged-tree=dbfc62c4d49bf4fa4ce8a2e4c1f790e500cbc0ef
run.sh rc=0 MODE: SCOPED -- 3 script(s) run, 38 scoped out.
selftests rc=0 43 steps selected by tools/ci/selftest_scope.py select (45 run with launch and unread; 0 failed): policy-lint-mutants fragment-check probe-bridge owner-only-launcher owner-only-channel field-coverage push-script-decisions app-push app-approval dependency-graph-census verdict-bus budget-raise-gate codeql-leg-scope temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick critical-path-and-flow body-patch regret-oracle self-tests-outside-seat record-row-generator review-packet roster-library seat-venv-recipe gh-call-log-shim outside-contract tick-loop selftest-absorb hooks-setup throwaway-git-helper merge-train pin-rule ci-shards ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants 
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

NOTES
- Tested at HEAD (live PR head equals HEAD). Merge of origin/main 884ac91c merged cleanly; merged worktree tree dbfc62c4.
- run.sh final summary as printed: '7 TEST SCRIPT(S) PASSED; 36 SCOPED OUT AND NOT RUN'. tests/entities.py took 1007 s, ALL 3074 ENTITY CHECKS PASSED.
- Self-tests run by a local emulation of governance.yml instrument-self-tests: each selected step's run text, via tools/ci/selftest_step.sh, untraced. Not the CI job itself. A first attempt lacked the scope file the launch step reads; its prepr, open-pr, pr-args, beatd, update-pr waiters failed for that reason and were discarded. The rerun above is clean.
- owed-reds (print only), rc=0:
    arch-score / arch-score
    budget-raise-gate / budget-raise-gate
    codeql / Analyze (actions)
    codeql / Analyze (javascript-typescript)
    codeql / Analyze (python)
    gate
    governance / env-matrix
    governance / policy-docs
    governance / wave-script
    hassfest / hassfest
    pr-contract / pr-contract
    tests / arch-instrument
    tests / briefs
    tests / browser
    tests / closure-scope
    tests / closures
    tests / coverage
    tests / coverage-ratchet
    tests / fast (3.14)
    tests / mutation
    tests / typing
    validate / validate-hacs
- run.sh lines beginning FAIL (54), all printed by negative-control checks inside passing scripts (run.sh rc=0):
      FAIL a3:roster  [1 registered, 84 in the committed collect() roster; missing=['binary_sensor.heat_pump_optimizer_away_mode', 'binary_sensor.heat_pump_optimizer_external_heat_sour
      FAIL a3:orjson  [1 failed HA json_bytes; first: ['sensor.x:ValueError:orjson rejects non-finite floats']]
      FAIL a3:finite  [1 non-finite; ['sensor.x.attributes.k=nan']]
      FAIL a3:device_class_state_class  [1 forbidden pair(s): ['sensor.x:energy+measurement']]
      FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer:temperature=21.0']]
      FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['climate.heat_pump_optimizer.current_temperature=21.0']]
      FAIL a3:no_constructor_defaults  [3 constructor default(s) published as available: ['sensor.heat_pump_optimizer_dhw_temperature:temperature=55.0', "sensor.heat_pump_optimizer_dhw
      FAIL a3:no_constructor_defaults  [empty sweep: no published states were judged]
      FAIL a4:bridged  [last_update_success=False price_feed_stale_raised=True unavailable=none]
      FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=False unavailable=none]
      FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=['button.b', 'sensor.a']]
      FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=none-published-before]
      FAIL a4:failed  [last_update_success=True]
      FAIL a4:unavailable  [0 still published: []]
      FAIL a4:unavailable  [1 still published: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
      FAIL a4:buttons  [clickable after fail: ['button.heat_pump_optimizer_run_optimization']]
      FAIL a4:buttons  [no button entity in the enabled roster]
      FAIL a4:no_stale  [stale: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
      FAIL a4:no_stale  [no available value before the break]
      FAIL a4:recovered  [last_update_success=True stuck=['button.heat_pump_optimizer_run_optimization', 'sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
      FAIL a4:recovered  [last_update_success=False stuck=none-published-before]
      FAIL a10:no_credential  [token(s) in payload: secret-token]
      FAIL a10:no_precise_location  [1 coordinate(s) beyond 2 dp; ['config.solar.latitude=59.331234 (6 dp)']]
      FAIL a5:pages_ok  [raised=['learning:KeyError'] missing=['init', 'advanced', 'setup_overview', 'comfort', 'hot_water', 'tuning'] extra=[] not-save-or-menu=['learning:raise']]
      FAIL a5:byte_unchanged  [stored bytes moved: before=65B after=7B; added=[] changed=[] dropped=['external_heat_entity']]
      FAIL a5:byte_unchanged  [stored bytes moved: before=39B after=36B; added=['fresh'] changed=["moved: 'before'->'after'"] dropped=['gone']]
      FAIL a5:service_examples  [1 example(s) rejected: ["set_mode: MultipleInvalid: value must be one of ['auto', 'boost', 'comfort', 'economy', 'off'] for dictionary value @ data['mo
      FAIL a5:service_bounds  [1 bound(s) rejected: ["set_thermal_parameters: MultipleInvalid: value must be at least 0.01 for dictionary value @ data['house_thermal_mass']"]]
      FAIL a8:register_once  [19 registered after two entries; catalog 16; extra=['apply_schedule__dup', 'assign_entity__dup', 'restore_learned_snapshot__dup']; missing=[]]
      FAIL a8:deregister  [0 registered after unload; catalog 16; extra=[]; missing=['apply_manual_plan', 'apply_schedule', 'apply_topology', 'assign_entity', 'clear_manual_plan', 'deb
      FAIL a8:deregister  [17 registered after unload; catalog 16; extra=['leftover']; missing=[]]
      FAIL a8:already_configured  [duplicate setup aborted as None]
      FAIL a9:reload_loaded  [1 of 2 reload(s) loaded (need 5)]
      FAIL a9:roster_unchanged  [before=1 after=2 only_before=[] only_after=['sensor.b']]
      FAIL a9:no_growth  [ceiling tasks=1 listeners=4 stop=1; max t/l/s=3/4/3]
      FAIL hb:changed_save  [max gap 1000.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
      FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=False (want True)]
      FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want False)]
      FAIL hb:changed_save  [max gap 10.0 ms over 0 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
      FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True); raised KeyError: x]
      FAIL hb:positive_control  [a 600 ms spin read as 599.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 1 of 1 (at most 3)]
      FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: False; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
      FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
      FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
      FAIL hb:positive_control  [a 600 ms spin read as 500.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 2 of 2 (at most 3)]
      FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 2 of 2 (at most 3)]
      FAIL hb:positive_control  [a 600 ms spin read as 741.6 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
      FAIL hb:positive_control  [a 600 ms spin read as 600.3 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
      FAIL a6:list  [raised=True applied=False]
      FAIL a6:list  [raised=False applied=True]
      FAIL a6:loaded  [entry down after corrupt stores]
      FAIL a11:invalid  [service no-op]
      FAIL a12:migrates  [after=1 expected=7]
      FAIL a13:currency  [coordinator='SEK' instance='EUR']

TOKENS input_tokens=106 output_tokens=23488 cache_creation_input_tokens=83758 cache_read_input_tokens=5277991 turns=53
METER started=2026-12-13T01:28:53Z finished=2026-12-13T02:29:38Z wall_s=3645 logs_bytes=1179891 model=unnamed-withheld
