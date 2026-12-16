head=46f35fac17f2ad8ad9be2110aad508ef93208c73
target=HEAD
main=cf6702ac8918b9c536bd349428af251e595b3568
merged-tree=3117c6afd3c1cdbb90706b55296589b7d2d16806
run.sh rc=0 MODE: SCOPED -- 39 script(s) run, 2 scoped out.
selftests rc=1 83 steps: policy-lint-mutants fragment-check lane-skip-decision probe-bridge plan-public toolchain round-metrics session-yield plant-recall owner-only-launcher corpus-mirror owner-only-channel loop-ledger field-coverage comment-poster push-script-decisions app-push app-approval merge-main-bot figure-block dependency-graph-census app-verdict-poster verdict-bus budget-raise-gate machinery-ratchet codeql-leg-scope merge-fast-path p3-move-ledger-and temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick review-strength-enumerator critical-path-and-flow body-patch regret-oracle self-tests-outside-seat cloud-dispatcher cloud-relay obligations-ledger post-merge-record-line post-merge-bookkeeping roster-queue-runner topic-grammar mutant-driver handover-prompt pr-merger moved-path-reader plan-page open-driver ref-pruner round-closeout record-row-generator review-packet review-carry roster-editor roster-library roster-sync-reconciler seat-venv-recipe gh-call-log-shim state-doc-writer outside-contract tick-loop selftest-absorb hooks-setup agy-local-ports throwaway-git-helper merge-train carry-check-and-the pin-rule ci-prelude ci-shards gantt-and-verdict-audit survivor-list ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL
failing selftest steps: prepr open-pr pr-args beatd update-pr 
--- a-run.log FAIL lines (cap 40) ---
  ok   an unresolvable recorded_at FAILS the ratchet, it is not merely noted (#361)
  ok   the ratchet FAILS on an improvement instead of printing a note (#350)
  ok   a pump command that FAILED is not remembered as done
  FAIL a3:roster  [1 registered, 84 in the committed collect() roster; missing=['binary_sensor.heat_pump_optimizer_away_mode', 'binary_sensor.heat_pump_optimizer_external_heat_source', 'binary_sensor.heat_pump_optimizer_input_problem', 'binary_sensor.heat_pump_optimizer_mold_floor_breach', 'binary_s
  FAIL a3:orjson  [1 failed HA json_bytes; first: ['sensor.x:ValueError:orjson rejects non-finite floats']]
  FAIL a3:finite  [1 non-finite; ['sensor.x.attributes.k=nan']]
  FAIL a3:device_class_state_class  [1 forbidden pair(s): ['sensor.x:energy+measurement']]
  FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer:temperature=21.0']]
  FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['climate.heat_pump_optimizer.current_temperature=21.0']]
  FAIL a3:no_constructor_defaults  [3 constructor default(s) published as available: ['sensor.heat_pump_optimizer_dhw_temperature:temperature=55.0', "sensor.heat_pump_optimizer_dhw_mixed_water:available volume_storage='270.0'", 'climate.heat_pump_optimizer.dhw_temperature=55.0']]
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
  FAIL a5:pages_ok  [raised=['learning:KeyError'] missing=['init', 'advanced', 'setup_overview', 'find_setting', 'all_settings', 'comfort'] extra=[] not-save-or-menu=['learning:raise']]
  FAIL a5:byte_unchanged  [stored bytes moved: before=65B after=7B; added=[] changed=[] dropped=['external_heat_entity']]
  FAIL a5:byte_unchanged  [stored bytes moved: before=39B after=36B; added=['fresh'] changed=["moved: 'before'->'after'"] dropped=['gone']]
  FAIL a5:service_examples  [1 example(s) rejected: ["set_mode: MultipleInvalid: value must be one of ['auto', 'boost', 'comfort', 'economy', 'off'] for dictionary value @ data['mode']"]]
  FAIL a5:service_bounds  [1 bound(s) rejected: ["set_thermal_parameters: MultipleInvalid: value must be at least 0.01 for dictionary value @ data['house_thermal_mass']"]]
  FAIL a8:register_once  [19 registered after two entries; catalog 16; extra=['diagnose_interval__dup', 'restore_learned_snapshot__dup', 'set_away__dup']; missing=[]]
  FAIL a8:deregister  [0 registered after unload; catalog 16; extra=[]; missing=['apply_manual_plan', 'apply_schedule', 'apply_topology', 'assign_entity', 'clear_manual_plan', 'debug_collect', 'diagnose_interval', 'factory_reset', 'reset_heat_loss_learners', 'restore_learned_snapshot', 'run_optimiza
  FAIL a8:deregister  [17 registered after unload; catalog 16; extra=['leftover']; missing=[]]
  FAIL a8:already_configured  [duplicate setup aborted as None]
  FAIL a9:reload_loaded  [1 of 2 reload(s) loaded (need 5)]
  FAIL a9:roster_unchanged  [before=1 after=2 only_before=[] only_after=['sensor.b']]
  FAIL a9:no_growth  [ceiling tasks=1 listeners=4 stop=1; max t/l/s=3/4/3]
  FAIL hb:changed_save  [max gap 1000.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
  FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=False (want True)]
--- selftest prepr log tail ---
/tmp/claude-0/-home-user-heatpump-optimizer/cae06220-24fd-5a69-b2d2-4f7a644e0a72/scratchpad/st-logs/prepr.sh: line 1: /tmp/claude-0/-home-user-heatpump-optimizer/cae06220-24fd-5a69-b2d2-4f7a644e0a72/scratchpad/st-tmp/bg/lib.sh: No such file or directory
--- selftest open-pr log tail ---
/tmp/claude-0/-home-user-heatpump-optimizer/cae06220-24fd-5a69-b2d2-4f7a644e0a72/scratchpad/st-logs/open-pr.sh: line 2: /tmp/claude-0/-home-user-heatpump-optimizer/cae06220-24fd-5a69-b2d2-4f7a644e0a72/scratchpad/st-tmp/bg/lib.sh: No such file or directory
--- selftest pr-args log tail ---
/tmp/claude-0/-home-user-heatpump-optimizer/cae06220-24fd-5a69-b2d2-4f7a644e0a72/scratchpad/st-logs/pr-args.sh: line 2: /tmp/claude-0/-home-user-heatpump-optimizer/cae06220-24fd-5a69-b2d2-4f7a644e0a72/scratchpad/st-tmp/bg/lib.sh: No such file or directory
--- selftest beatd log tail ---
/tmp/claude-0/-home-user-heatpump-optimizer/cae06220-24fd-5a69-b2d2-4f7a644e0a72/scratchpad/st-logs/beatd.sh: line 2: /tmp/claude-0/-home-user-heatpump-optimizer/cae06220-24fd-5a69-b2d2-4f7a644e0a72/scratchpad/st-tmp/bg/lib.sh: No such file or directory
--- selftest update-pr log tail ---
/tmp/claude-0/-home-user-heatpump-optimizer/cae06220-24fd-5a69-b2d2-4f7a644e0a72/scratchpad/st-logs/update-pr.sh: line 2: /tmp/claude-0/-home-user-heatpump-optimizer/cae06220-24fd-5a69-b2d2-4f7a644e0a72/scratchpad/st-tmp/bg/lib.sh: No such file or directory
TOKENS input_tokens=288 output_tokens=45906 cache_creation_input_tokens=255490 cache_read_input_tokens=9990087 turns=144
METER started=2026-12-16T11:46:49Z finished=2026-12-16T13:21:49Z wall_s=5700 logs_bytes=2738568 model=claude-haiku-5-5
