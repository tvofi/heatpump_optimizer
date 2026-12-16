head=8b0074235a1d85787da39a8371efdfc1d0cf4bac
target=8b0074235a1d85787da39a8371efdfc1d0cf4bac
main=9c6f6d93eb5e263254c10d60dbee5fc5f7f8f723
merged-tree=a245df12fa76dd335972e892fa3ef282e40ae602
run.sh rc=1 MODE: SCOPED -- 39 script(s) run, 2 scoped out.
selftests rc=0 83 steps selected by selftest_scope.py (SCOPED); launch run first; prepr/open-pr/pr-args/beatd/update-pr first failed in my replay only because $RUNNER_TEMP/selftest-scope.txt was missing (replay fault), re-run with it present: all rc=0, unread rc=0
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
(owed-reds rc=0, print only)
VERDICT: FAIL

Only failing script: tests/entities.py (3 of 3109 ENTITY CHECKS FAILED; 1028s). Other 38 scripts ok. Env cause not evident; failures include a3:roster [1 registered, 84 in roster], a4:*, a5:*, a8:*, a9:*, hb:*, a10:no_credential, a10:no_precise_location, a12:migrates, a13:currency, R11 N-confounded-learner barrier (unlisted: scenario_offer.py::async_save_offer_state), a16:debug_*.
--- last 60 lines of run.log ---
  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       1s  python3 tests/env_drift.py --claims-only 9c6f6d93eb5e263254c10d60dbee5fc5f7f8f723
       5s  python3 tests/closure.py selftest
    1011s  python3 tests/features.py
     537s  python3 tests/features_plan.py
      48s  python3 tests/features_surface.py
      26s  python3 tests/features_inputs.py
      17s  python3 tests/features_model.py
       4s  python3 tests/features_actuation.py
       1s  python3 tests/features_cycle.py
    1028s  python3 tests/entities.py
      14s  python3 tests/block_duty.py
       0s  python3 tests/boost_duration.py
     192s  python3 tests/doc_claims.py
       0s  node tests/md_tables.mjs
       1s  python3 tests/wood_advisor.py
      28s  python3 tests/config_flow_steps.py
      60s  python3 tests/cycle_lane.py
      26s  python3 tests/structure.py
      23s  python3 tests/typing_ruler.py
       0s  python3 tests/ha_contract.py
       7s  python3 tests/manual_plan.py
       0s  python3 tests/open_meteo.py
       1s  python3 tests/solar_alignment.py
       9s  python3 tests/guard_pins.py
       1s  python3 tests/debug_collect.py
     106s  python3 tests/finite_boundary.py
       8s  python3 tests/layout.py
       3s  python3 tests/deployment_shape.py
     413s  python3 tests/env_drift.py --all 9c6f6d93eb5e263254c10d60dbee5fc5f7f8f723
      64s  python3 tests/arch_score_head.py
      39s  python3 tests/validate.py
      56s  python3 tests/edge.py
      84s  python3 tests/backtest.py
     254s  python3 tests/boost_drift_replay.py
     242s  python3 tests/optimality.py
       1s  python3 tests/plan_view.py
       0s  python3 tests/frontend.py
     114s  node tests/card.mjs
       4s  node tests/card_drift.mjs 9c6f6d93eb5e263254c10d60dbee5fc5f7f8f723
     587s  python3 tests/stress.py
     148s  python3 tests/harness_headers.py
    3892s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

1 TEST SCRIPT(S) FAILED
--- FAIL lines of run.log ---
163:  [15:43:29] FAILED python3 tests/entities.py (1028s)
3093:  ok   an unresolvable recorded_at FAILS the ratchet, it is not merely noted (#361)
4579:  ok   the ratchet FAILS on an improvement instead of printing a note (#350)
5692:  ok   a pump command that FAILED is not remembered as done
12991:  FAIL a3:roster  [1 registered, 84 in the committed collect() roster; missing=['binary_sensor.heat_pump_optimizer_away_mode', 'binary_sensor.heat_pump_optimizer_external_heat_source', 'binary_sensor.heat_pump_optimizer_input_problem', 'binary_
12995:  FAIL a3:orjson  [1 failed HA json_bytes; first: ['sensor.x:ValueError:orjson rejects non-finite floats']]
12999:  FAIL a3:finite  [1 non-finite; ['sensor.x.attributes.k=nan']]
13003:  FAIL a3:device_class_state_class  [1 forbidden pair(s): ['sensor.x:energy+measurement']]
13007:  FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer:temperature=21.0']]
13008:  FAIL a3:no_constructor_defaults  [1 constructor default(s) published as available: ['climate.heat_pump_optimizer.current_temperature=21.0']]
13009:  FAIL a3:no_constructor_defaults  [3 constructor default(s) published as available: ['sensor.heat_pump_optimizer_dhw_temperature:temperature=55.0', "sensor.heat_pump_optimizer_dhw_mixed_water:available volume_storage='270.0'", 'climate.heat_pu
13010:  FAIL a3:no_constructor_defaults  [empty sweep: no published states were judged]
13024:  FAIL a4:bridged  [last_update_success=False price_feed_stale_raised=True unavailable=none]
13025:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=False unavailable=none]
13026:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=['button.b', 'sensor.a']]
13027:  FAIL a4:bridged  [last_update_success=True price_feed_stale_raised=True unavailable=none-published-before]
13030:  FAIL a4:failed  [last_update_success=True]
13033:  FAIL a4:unavailable  [0 still published: []]
13034:  FAIL a4:unavailable  [1 still published: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
13037:  FAIL a4:buttons  [clickable after fail: ['button.heat_pump_optimizer_run_optimization']]
13038:  FAIL a4:buttons  [no button entity in the enabled roster]
13041:  FAIL a4:no_stale  [stale: ['sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
13042:  FAIL a4:no_stale  [no available value before the break]
13045:  FAIL a4:recovered  [last_update_success=True stuck=['button.heat_pump_optimizer_run_optimization', 'sensor.heat_pump_optimizer_indoor_temperature_optimizer']]
13046:  FAIL a4:recovered  [last_update_success=False stuck=none-published-before]
13054:  FAIL a10:no_credential  [token(s) in payload: secret-token]
13056:  FAIL a10:no_precise_location  [1 coordinate(s) beyond 2 dp; ['config.solar.latitude=59.331234 (6 dp)']]
13065:  FAIL a5:pages_ok  [raised=['learning:KeyError'] missing=['init', 'advanced', 'setup_overview', 'find_setting', 'all_settings', 'comfort'] extra=[] not-save-or-menu=['learning:raise']]
13072:  FAIL a5:byte_unchanged  [stored bytes moved: before=65B after=7B; added=[] changed=[] dropped=['external_heat_entity']]
13074:  FAIL a5:byte_unchanged  [stored bytes moved: before=39B after=36B; added=['fresh'] changed=["moved: 'before'->'after'"] dropped=['gone']]
13078:  FAIL a5:service_examples  [1 example(s) rejected: ["set_mode: MultipleInvalid: value must be one of ['auto', 'boost', 'comfort', 'economy', 'off'] for dictionary value @ data['mode']"]]
13081:  FAIL a5:service_bounds  [1 bound(s) rejected: ["set_thermal_parameters: MultipleInvalid: value must be at least 0.01 for dictionary value @ data['house_thermal_mass']"]]
13084:  FAIL a8:register_once  [19 registered after two entries; catalog 16; extra=['apply_schedule__dup', 'restore_learned_snapshot__dup', 'set_away__dup']; missing=[]]
13087:  FAIL a8:deregister  [0 registered after unload; catalog 16; extra=[]; missing=['apply_manual_plan', 'apply_schedule', 'apply_topology', 'assign_entity', 'clear_manual_plan', 'debug_collect', 'diagnose_interval', 'factory_reset', 'reset_heat_l
13088:  FAIL a8:deregister  [17 registered after unload; catalog 16; extra=['leftover']; missing=[]]
13091:  FAIL a8:already_configured  [duplicate setup aborted as None]
13104:  FAIL a9:reload_loaded  [1 of 2 reload(s) loaded (need 5)]
13107:  FAIL a9:roster_unchanged  [before=1 after=2 only_before=[] only_after=['sensor.b']]
13110:  FAIL a9:no_growth  [ceiling tasks=1 listeners=4 stop=1; max t/l/s=3/4/3]
13126:  FAIL hb:changed_save  [max gap 1000.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
13127:  FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=False (want True)]
13129:  FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want False)]
13130:  FAIL hb:changed_save  [max gap 10.0 ms over 0 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
13132:  FAIL hb:changed_save  [max gap 10.0 ms over 50 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True); raised KeyError: x]
13135:  FAIL hb:positive_control  [a 600 ms spin read as 599.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 1 of 1 (at most 3)]
13136:  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: False; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
13137:  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
13138:  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 1 of 1 (at most 3)]
13141:  FAIL hb:positive_control  [a 600 ms spin read as 500.0 ms; dump names the spin: True; sampler rc=0 names it: True; try 2 of 2 (at most 3)]
13142:  FAIL hb:positive_control  [a 600 ms spin read as 600.0 ms; dump names the spin: True; sampler rc=0 names it: False; try 2 of 2 (at most 3)]
13290:  FAIL hb:positive_control  [a 600 ms spin read as 747.5 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
13327:  FAIL hb:positive_control  [a 600 ms spin read as 600.4 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
13349:  FAIL a6:list  [raised=True applied=False]
13350:  FAIL a6:list  [raised=False applied=True]
13352:  FAIL a6:loaded  [entry down after corrupt stores]
13356:  FAIL a11:invalid  [service no-op]
13359:  FAIL a12:migrates  [after=1 expected=7]
13363:  FAIL a13:currency  [coordinator='SEK' instance='EUR']
13935:  ok   a run whose OWN conclusion is not a passing one is FAILED, whatever its jobs say
13939:  ok   a failed lane is superseded only by a NEWER in-flight run that concluded the same job green; every other arm stays FAILED
13940:  ok   main fetches the in-flight run's jobs and grades with them: a superseded failure exits 0, a newer failed or unreadable lane stays FAILED, and a green concluded run fetches nothing
14336:  ok   after a floor-FAIL re-validation each coverage ledger holds one row per script and no `reused` row
14349:  ok   a red script whose output has no FAIL line still names its reason
14352:  ok   run_script returns the stdout whose FAIL line names the red check (#1134)
14817:  FAIL R11 N-confounded-learner barrier: the census returns 299 seams (consumer arm 137, mutator arm 110, tripwire 119), its preconditions hold, and every seam is dispositioned with its guard deciding a branch  [seams=299 live=['unlisted: scena
14818:  FAIL R11 N-confounded-learner barrier controls: a new caller of each producer, and a new function under each tripwire name, is an unlisted seam  [planted=['unlisted: planted.py::_settle_defrost', 'unlisted: planted.py::attribute', 'unlisted: 
14819:  FAIL R11 N-confounded-learner barrier controls: deleting the branch tests of each guarded seam refuses it and nothing else; a meter consumer folding a learner unguarded, a store write outside the sink arm, a route through no guarded seam and 
14825:3 of 3109 ENTITY CHECKS FAILED
14826:>>> FAILED: python3 tests/entities.py
15227:  ok   the build exits 0 with no FAIL line
15261:  ok   a minimal tree builds: its README and its one row, exit 0, no FAIL line (baseline)
15263:  ok   a build that dies without a FAIL line is red, naming its exit
18800:  FAIL a16:debug_inline  [the download 1294B against the 40000B cap; 0 row(s) inline]
18801:  FAIL a16:debug_capped  [bundle NoneB against the 40000B cap; the download 13327B]
18802:  FAIL a16:debug_inline  [TypeError('not serializable')]
18803:  FAIL a16:debug_capped  [bundle 269020B against the 40000B cap; the download -1B]
18805:  FAIL a16:debug_inline  [the download 13327B against the 100B cap; 1 row(s) inline]
18806:  FAIL a16:debug_capped  [bundle 269020B against the 100B cap; the download 1294B]
18809:  FAIL a16:debug_capped  [bundle 269020B against the 40000B cap; the download 1271B]
22172:1 TEST SCRIPT(S) FAILED
TOKENS input_tokens=148 output_tokens=22030 cache_creation_input_tokens=104108 cache_read_input_tokens=3093512 turns=75
METER started=2026-12-16T14:56:49Z finished=2026-12-16T16:27:42Z wall_s=5453 logs_bytes=2892025 model=claude-sonnet-5-5
