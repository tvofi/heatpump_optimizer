head=49003f02508d7129030521f93d6811f4ea8621d9
target=HEAD
main=0670a3b6a6a679b8580595934506a2aaf8a6e9b8
merged-tree=f2b0fadeca3991eb2df4effcbb1ec2e8bb8efcfe
run.sh rc=0 MODE: FULL -- every test script runs, nothing is scoped out.
selftests rc=0 133 steps selected by selftest_scope.py select (MODE: FULL -- every step runs; gate file tools/ci/selftest_closures.json changed), plus the launch step: policy-lint-mutants fragment-check lane-skip-decision probe-bridge plan-public outside-intake bottleneck-alert scorecard toolchain replay_draws round-metrics token-ledger session-yield plant-recall finder-overlap owner-only-launcher corpus-mirror leak-detectors owner-only-channel loop-ledger field-coverage day-chart comment-poster record-predicate-sweep push-script-decisions app-push app-approval merge-main-bot superseded-run-canceller figure-block dependabot-merge-decision dependency-graph-census app-verdict-poster verdict-bus budget-raise-gate machinery-ratchet codeql-leg-scope merge-fast-path p3-move-ledger-and temp-or-machine-path bare-array-expansion push-names-the-host sweep-template orchestrator-tick selftest-wiring review-strength-enumerator critical-path-and-flow body-patch regret-oracle self-tests-outside-seat ci-watcher cloud-dispatcher cloud-relay obligations-ledger post-merge-record-line post-merge-bookkeeping roster-queue-runner owed-line-reader topic-grammar detached-launcher delivery-row-writer failure-log-reader features-block mutant-driver handoff-push handover-prompt pr-merger moved-path-reader plan-table gantt-drift plan-page dispatch-cap ci-priority open-driver seat-gen proof-watcher ref-pruner round-closeout programme-pulse record-row-generator gh-read-run resume-renderer review-packet review-carry roster-editor roster-ops-mutation-harness stamp-round-close-mutation ledger-mutation-harness mandate-guard-mutation-harness roster-library roster-sync-reconciler twin-run-reader seat-venv-recipe gh-call-log-shim cloud-setup-profile state-doc-writer outside-contract tick-loop heartbeat-andon beat-job-rows selftest-absorb hooks-setup offline-spy throwaway-git-helper merge-train head-readiness carry-check-and-the train-launcher figure-check figure-census pin-rule github-rest-client ci-prelude ci-shards gate-predicate gate-sweep code-scanning-alert-lister ruleset-cut-over-instrument sweep-driver gantt-and-verdict-audit survivor-list ci-probe-instrument code-scanning-wait ci-predictor local-alert-lister alert-lister-mutants prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS

Notes:
- Gate: ALL TEST SCRIPTS PASSED, RC=0, 3762 s over 3 lanes. The FAIL lines below are negative-control arms that print FAIL by design; the run exited 0.
  FAIL a3:roster  [1 registered, 84 in the committed collect() roster; missing=['binary_sensor.heat_pump_optimizer_away_mode', 'binary_sensor.heat_pump_optimizer_external_heat_source', 'binary_sensor.heat_pump_optimizer_in
  FAIL a3:orjson  [1 failed HA json_bytes; first: ['sensor.x:ValueError:orjson rejects non-finite floats']]
  FAIL a3:finite  [1 non-finite; ['sensor.x.attributes.k=nan']]
  FAIL a3:device_class_state_class  [1 forbidden pair(s): ['sensor.x:energy+measurement']]
  FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer:temperature=21.0']]
  FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['climate.heat_pump_optimizer.current_temperature=21.0']]
  FAIL a3:no_constructor_defaults  [3 constructor default(s) published as available: ['sensor.heat_pump_optimizer_dhw_temperature:temperature=55.0', "sensor.heat_pump_optimizer_dhw_mixed_water:available volume_storage='270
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
  FAIL a5:service_examples  [1 example(s) rejected: ["set_mode: MultipleInvalid: value must be one of ['auto', 'boost', 'comfort', 'economy', 'off'] for dictionary value @ data['mode']"]]
  FAIL a5:service_bounds  [1 bound(s) rejected: ["set_thermal_parameters: MultipleInvalid: value must be at least 0.01 for dictionary value @ data['house_thermal_mass']"]]
  FAIL a8:register_once  [19 registered after two entries; catalog 16; extra=['debug_collect__dup', 'factory_reset__dup', 'simulate_plan__dup']; missing=[]]
  FAIL a8:deregister  [0 registered after unload; catalog 16; extra=[]; missing=['apply_manual_plan', 'apply_schedule', 'apply_topology', 'assign_entity', 'clear_manual_plan', 'debug_collect', 'diagnose_interval', 'factory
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
  FAIL hb:positive_control  [a 600 ms spin read as 740.9 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
  FAIL hb:positive_control  [a 600 ms spin read as 600.8 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
  FAIL a6:list  [raised=True applied=False]
  FAIL a6:list  [raised=False applied=True]
  FAIL a6:loaded  [entry down after corrupt stores]
  FAIL a11:invalid  [service no-op]
  FAIL a12:migrates  [after=1 expected=7]
  FAIL a13:currency  [coordinator='SEK' instance='EUR']
  FAIL a16:debug_inline  [the download 1294B against the 40000B cap; 0 row(s) inline]
  FAIL a16:debug_capped  [bundle NoneB against the 40000B cap; the download 13327B]
  FAIL a16:debug_inline  [TypeError('not serializable')]
  FAIL a16:debug_capped  [bundle 269020B against the 40000B cap; the download -1B]
  FAIL a16:debug_inline  [the download 13327B against the 100B cap; 1 row(s) inline]
  FAIL a16:debug_capped  [bundle 269020B against the 100B cap; the download 1294B]
  FAIL a16:debug_capped  [bundle 269020B against the 40000B cap; the download 1271B]
- Self-tests, first pass: 94 of 133 went red for runner reasons, not checks. Steps that write to $RUNNER_TEMP ran with it unset; the launch step (which starts the detached self-tests that prepr/open-pr/pr-args/beatd/update-pr read) had not run first; the regret-oracle step's env PY is a ${{ }} expression the local runner cannot evaluate. Each self-test printed its own 'N checks, 0 failed' line before failing on the write.
- Self-tests, final: reran in workflow order with RUNNER_TEMP set, launch first, the chosen-ids file written from `selftest_scope.py ids`, PY left unset (the step's own fallback to python3). Result: 134 of 134 rc 0 (133 selected steps plus launch). Logs under the session scratchpad ci/steps and ci/steps2.
- cloud-setup.sh --check: OK (python3 /opt/hpo/venv-ci/bin/python3).
- merge with origin/main was already up to date (MAIN is an ancestor of HEAD); merged tree equals HEAD's tree.
- owner-check owed-reds (print only): validate / validate-hacs.
- No nonzero rc in the final run, so no log tails.
TOKENS input_tokens=212 output_tokens=44237 cache_creation_input_tokens=112915 cache_read_input_tokens=11952960 turns=106
METER started=2026-12-13T04:59:55Z finished=2026-12-13T07:01:15Z wall_s=7280 logs_bytes=3999282 model=claude-haiku-5-5
