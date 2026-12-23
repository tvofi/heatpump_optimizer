head=42d95295b485513948b08af6cdc625ba4ade8769
target=HEAD
main=c2f41ca8ac4ee9382702b0d19c31ab8dfb575871
merged-tree=ea067cfb84e4455b4f5642b6ca1dc6bcce8b12c7
run.sh rc=0 MODE: SCOPED -- 2 script(s) run, 42 scoped out.
selftests rc=0 launch policy-lint-mutants fragment-check probe-bridge plan-public outside-intake round-metrics owner-only-launcher leak-detectors owner-only-channel field-coverage comment-poster push-script-decisions app-push app-approval merge-main-bot dependency-graph-census app-verdict-poster verdict-bus budget-raise-gate codeql-leg-scope temp-or-machine-path bare-array-expansion push-names-the-host sweep-template orchestrator-tick selftest-wiring review-strength-enumerator critical-path-and-flow body-patch regret-oracle self-tests-outside-seat cloud-dispatcher cloud-relay post-merge-bookkeeping roster-queue-runner delivery-row-writer handoff-push plan-page ref-pruner round-closeout record-row-generator review-packet roster-editor roster-library roster-sync-reconciler seat-venv-recipe gh-call-log-shim state-doc-writer outside-contract tick-loop heartbeat-andon beat-job-rows selftest-absorb hooks-setup agy-local-ports throwaway-git-helper merge-train pin-rule ci-shards ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants unread
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS

FAIL lines in the run.sh log (the script printing them exited 0, and run.sh rc is 0), each cut at 160 characters:
FAIL a3:roster  [1 registered, 84 in the committed collect() roster; missing=['binary_sensor.heat_pump_optimizer_away_mode', 'binary_sensor.heat_pump_optimizer_
FAIL a3:orjson  [1 failed HA json_bytes; first: ['sensor.x:ValueError:orjson rejects non-finite floats']]
FAIL a3:finite  [1 non-finite; ['sensor.x.attributes.k=nan']]
FAIL a3:device_class_state_class  [1 forbidden pair(s): ['sensor.x:energy+measurement']]
FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer:temperature=21.0']]
FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['climate.heat_pump_optimizer.current_temperature=21.0']]
FAIL a3:no_constructor_defaults  [3 constructor default(s) published as available: ['sensor.heat_pump_optimizer_dhw_temperature:temperature=55.0', "sensor.heat_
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
FAIL a5:pages_ok  [raised=['learning:KeyError'] missing=['init', 'menu_overview_setup', 'menu_comfort_hot_water', 'menu_savings_energy', 'menu_heating_building'
FAIL a5:pages_ok  [raised=[] missing=[] extra=[] not-save-or-menu=['learning:refused']]
FAIL a5:byte_unchanged  [stored bytes moved: before=65B after=7B; added=[] changed=[] dropped=['external_heat_entity']]
FAIL a5:byte_unchanged  [stored bytes moved: before=39B after=36B; added=['fresh'] changed=["moved: 'before'->'after'"] dropped=['gone']]
FAIL a5:service_examples  [1 example(s) rejected: ["set_mode: MultipleInvalid: value must be one of ['auto', 'boost', 'comfort', 'economy', 'off'] for dictionar
FAIL a5:service_bounds  [1 bound(s) rejected: ["set_thermal_parameters: MultipleInvalid: value must be at least 0.01 for dictionary value @ data['house_thermal_
FAIL a8:register_once  [21 registered after two entries; catalog 18; extra=['assign_entity__dup', 'diagnose_interval__dup', 'simulate_plan__dup']; missing=[]]
FAIL a8:deregister  [0 registered after unload; catalog 18; extra=[]; missing=['apply_manual_plan', 'apply_schedule', 'apply_topology', 'assign_entity', 'clear_
FAIL a8:deregister  [19 registered after unload; catalog 18; extra=['leftover']; missing=[]]
FAIL a8:already_configured  [duplicate setup aborted as None]
FAIL a9:reload_loaded  [1 of 2 reload(s) loaded (need 5)]
FAIL a9:roster_unchanged  [before=1 after=2 only_before=[] only_after=['sensor.b']]
FAIL a9:no_growth  [ceiling tasks=1 listeners=4 stop=1; max t/l/s=3/4/3]
FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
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
FAIL hb:positive_control  [a 600 ms spin read as 744.8 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
FAIL hb:positive_control  [a 600 ms spin read as 600.4 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
FAIL a6:list  [raised=True applied=False]
FAIL a6:list  [raised=False applied=True]
FAIL a6:loaded  [entry down after corrupt stores]
FAIL a11:invalid  [service no-op]
FAIL a12:migrates  [after=1 expected=7]
FAIL a13:currency  [coordinator='SEK' instance='EUR']

Method: run.sh, the self-tests and the structure/lint/no-copies group ran at the same time in three worktrees of the one merge commit, so a self-test that writes into its checkout could not disturb the gate.

owed-reds (rc=0, for the record):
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

TOKENS input_tokens=35 output_tokens=9135 cache_creation_input_tokens=80693 cache_read_input_tokens=1532939 turns=18
METER started=2026-12-23T02:21:22Z finished=2026-12-23T03:10:36Z wall_s=2954 logs_bytes=1326803 model=withheld
