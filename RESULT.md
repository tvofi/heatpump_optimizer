batch=17698a70849641fc1d08944d3e5efbb77951b885
tree=7da55d3992a61f414aed7f71cb606de6e55c2836
base=3938f8d7d18771a3200b4f18f1765b1f9e280caf
part=a
run.sh HPO_FAST_SHARD=1/4 rc=1 seconds=1235
  MODE: FULL -- every test script runs, nothing is scoped out.
  SHARD: 1/4
stress.py (batch tree, after run.sh, solo under gate_lock) rc=1 seconds=unmeasured
stress.py (plain BASE checkout, solo under gate_lock) rc=1 seconds=unmeasured
structure.py rc=0 seconds=unmeasured
policy_lint.mjs rc=0 seconds=unmeasured
brief_lint.mjs rc=0 seconds=unmeasured
closure.py no-copies rc=0 seconds=unmeasured
env_drift.py --claims-only <BASE> rc=0 seconds=unmeasured
entities.py (standalone) rc=1 seconds=unmeasured
VERDICT: FAIL -- stress.py sweep-budget check is red on the batch tree (72.69x and 76.78x against a 68.54x budget) and red on plain BASE (70.64x), so it is not batch-only; no pull request can be named from this run. entities.py reports 3 of 3257 checks failed (rc=1); attribution of those 3 not established here.

## FAIL lines (run.sh stress shard, solo re-run, BASE re-run, entities)
  [13:32:15] FAILED python3 tests/stress.py (1235s)
  FAIL every scenario's solve costs what it should, in CPU, for this machine  [shoulder/tariff+pv+cycle used 16147 ms of CPU = 403x the 40.0 ms reference measured beside it (budget 387x)]
  FAIL the sweep as a whole costs what it has always cost, relative to this machine  [151.9 s of solver CPU vs 2.1 s of reference CPU = 72.69x, over the 68.54x budget]
2 of 133 STRESS CHECKS FAILED
>>> FAILED: python3 tests/stress.py
1 TEST SCRIPT(S) FAILED
  FAIL the sweep as a whole costs what it has always cost, relative to this machine  [193.3 s of solver CPU vs 2.5 s of reference CPU = 76.78x, over the 68.54x budget]
1 of 133 STRESS CHECKS FAILED
  FAIL a real per-call regression read once inside the kernel doubt band is re-solved on both trees and confirmed by the rule the sweep applies (round-5 D9-07)  [no worktree to re-solve ['winter/1z/space'] in: 3938f8d7d18771a3200b4f18f1765b1f9e280caf IS this commit (3938f8d7d187). A tree compared against itself reports no drift whatever it did, so there is nothing to learn here; run with GOLDEN_RE
  FAIL ...and one whose single reading is over the factor -- the nightly null's 2.13x (#1947) -- takes the same real re-solve and is confirmed on the medians, not waved through  [no worktree to re-solve ['winter/1z/space'] in: 3938f8d7d18771a3200b4f18f1765b1f9e280caf IS this commit (3938f8d7d187). A tree compared against itself reports no drift whatever it did, so there is nothing to learn here; r
  FAIL this tree's solver work has a baseline to be judged against  [no baseline was captured, so the checks below compared nothing: 3938f8d7d18771a3200b4f18f1765b1f9e280caf IS this commit (3938f8d7d187). A tree compared against itself reports no drift whatever it did, so there is nothing to learn here; run with GOLDEN_REF=HEAD^1.]
  FAIL the baseline capture carries simulate counts, kernel seconds and solve CPU this meter can read (#1229, round-5 D9-07, R10 D9-s3-01)  [no baseline was captured (3938f8d7d18771a3200b4f18f1765b1f9e280caf IS this commit (3938f8d7d187). A tree compared against itself reports no drift whatever it did, so there is nothing to learn here; run with GOLDEN_REF=HEAD^1.)]
  FAIL the whole-solve CPU channel judged every covered scenario (R10 D9-s3-01)  [0 of 0 judged]
  FAIL production calls were captured on this tree and the baseline  [no capture, so the production-call check compared nothing: 3938f8d7d18771a3200b4f18f1765b1f9e280caf IS this commit (3938f8d7d187). A tree compared against itself reports no drift whatever it did, so there is nothing to learn here; run with GOLDEN_REF=HEAD^1.]
  FAIL the solver-work check still covers most of the sweep  [only 0 of 54 scenarios are judged, against a floor of 40: there was no baseline at all, so nothing could be judged: 3938f8d7d18771a3200b4f18f1765b1f9e280caf IS this commit (3938f8d7d187). A tree compared against itself reports no drift whatever it did, so there is nothing to learn here; run with GOLDEN_REF=HEAD^1.. The check above says 
  FAIL the sweep as a whole costs what it has always cost, relative to this machine  [194.5 s of solver CPU vs 2.8 s of reference CPU = 70.64x, over the 68.54x budget]
8 of 124 STRESS CHECKS FAILED
  ok   R11-HOTFIX-10416: scenario-savings entry first load: unload returns True, ends NOT_LOADED (not FAILED_UNLOAD) and drops the runtime
  ok   R11-HOTFIX-10416: scenario-savings entry reload: unload returns True, ends NOT_LOADED (not FAILED_UNLOAD) and drops the runtime
  ok   R11-HOTFIX-10416 harness fidelity: a truthy non-coroutine on_unload return raises TypeError, skips the earlier-registered callback and ends FAILED_UNLOAD
  FAIL a3:roster  [1 registered, 84 in the committed collect() roster; missing=['binary_sensor.heat_pump_optimizer_away_mode', 'binary_sensor.heat_pump_optimizer_external_heat_source', 'binary_sensor.heat_pump_optimizer_input_problem', 'binary_sensor.heat_pump_optimizer_mold_floor_breach', 'binary_sensor.heat_pump_optimizer_open_window_detected', 'binary_sensor.heat_pump_optimizer_wood_cheaper', '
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
  FAIL a5:pages_ok  [raised=['learning:KeyError'] missing=['init', 'menu_overview_setup', 'menu_comfort_hot_water', 'menu_savings_energy', 'menu_heating_building', 'menu_sensors'] extra=[] not-save-or-menu=['learning:raise']]
  FAIL a5:pages_ok  [raised=[] missing=[] extra=[] not-save-or-menu=['learning:refused']]
  FAIL a5:byte_unchanged  [stored bytes moved: before=65B after=7B; added=[] changed=[] dropped=['external_heat_entity']]
  FAIL a5:byte_unchanged  [stored bytes moved: before=39B after=36B; added=['fresh'] changed=["moved: 'before'->'after'"] dropped=['gone']]
  FAIL a5:service_examples  [1 example(s) rejected: ["set_mode: MultipleInvalid: value must be one of ['auto', 'boost', 'comfort', 'economy', 'off'] for dictionary value @ data['mode']"]]
  FAIL a5:service_bounds  [1 bound(s) rejected: ["set_thermal_parameters: MultipleInvalid: value must be at least 0.01 for dictionary value @ data['house_thermal_mass']"]]
  FAIL a8:register_once  [21 registered after two entries; catalog 18; extra=['apply_manual_plan__dup', 'apply_topology__dup', 'reset_heat_loss_learners__dup']; missing=[]]
  FAIL a8:deregister  [0 registered after unload; catalog 18; extra=[]; missing=['apply_manual_plan', 'apply_schedule', 'apply_topology', 'assign_entity', 'clear_manual_plan', 'debug_collect', 'diagnose_interval', 'export_tuning_brief', 'factory_reset', 'reset_heat_loss_learners', 'restore_learned_snapshot', 'run_optimization', 'set_away', 'set_boost', 'set_mode', 'set_thermal_parameters', 'simula
  FAIL a8:deregister  [19 registered after unload; catalog 18; extra=['leftover']; missing=[]]
  FAIL a8:already_configured  [duplicate setup aborted as None]
  FAIL a9:reload_loaded  [1 of 2 reload(s) loaded (need 5)]
  FAIL a9:roster_unchanged  [before=1 after=2 only_before=[] only_after=['sensor.b']]
  FAIL a9:no_growth  [ceiling tasks=1 listeners=4 stop=1; max t/l/s=3/4/3]
  FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=6/1/1]
  FAIL a9:no_growth  [ceiling tasks=1 listeners=1 stop=1; max t/l/s=4/1/1]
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
  FAIL hb:positive_control  [a 600 ms spin read as 743.5 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
  FAIL hb:positive_control  [a 600 ms spin read as 600.6 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
  FAIL a6:list  [raised=True applied=False]
  FAIL a6:list  [raised=False applied=True]
  FAIL a6:loaded  [entry down after corrupt stores]
  FAIL a11:invalid  [service no-op]
  FAIL a12:migrates  [after=1 expected=7]
  FAIL a13:currency  [coordinator='SEK' instance='EUR']
  FAIL inert_reads: the audit-hook record files LICENSE, the fold writes and clears per script, a --partial merge writes it, and check refuses a table missing it (R9-F10.9d)  [(hook inert_reads, fold, merge rc, merged table, check missing, check listed) -> (['LICENSE'], {'tests/old.py': ['x'], 'tests/harness_headers.py': ['LICENSE']}, 0, ['LICENSE'], 1, 1)]
  FAIL no file is both INERT and inside a recorded closure  [these are declared unread and recorded as read at once: .claude/workflows/audit-fix.js, .claude/workflows/audit-wave.js]
  FAIL and is accepted when it does  [the scoped path records only what the diff can reach]
  ok   a run whose OWN conclusion is not a passing one is FAILED, whatever its jobs say
  ok   a failed lane is superseded only by a NEWER in-flight run that concluded the same job green; every other arm stays FAILED
  ok   main fetches the in-flight run's jobs and grades with them: a superseded failure exits 0, a newer failed or unreadable lane stays FAILED, and a green concluded run fetches nothing
3 of 3257 ENTITY CHECKS FAILED

## last 60 lines of partA-run.log
  ok   the interned-table fill perturbation lands: without the probe's headroom step a nearly-full table charges the solve its rebuild
  ok   a probe's traced peak does not depend on where the runner's import fill left the interned-string table
  retained growth (summer/1z/space, one process, after 200 untraced + 180 traced solves): 57.9 B/solve over 60 solves; 2131.6 B/solve with 2048 B retained per optimize(); B4 199.5 B/solve; 470 optimize() calls
  ok   the retention arm's perturbation lands: 2048 B retained per solve reads over B4
  ok   the retention arm solved in one process: every warm-up, window and perturbed solve reached optimize()
  ok   a long-lived process retains no more per solve than B4 (10 MiB over a year of 10-minute cycles)
  parent RSS watermark growth over the memory pass: 0.7 MiB (ru_maxrss is a high-water mark; growth here means the pass itself retained memory)
  ok   the memory pass probes every recorded row
  attributable RSS: 54 of 54 probe(s) read at this platform's import floor, so the stale arm says nothing about them (probe watermark not below the record): flat/1z/dhw; flat/1z/space; flat/2z/dhw; flat/2z/space; heavy_old/shoulder; heavy_old/winter; light_new/shoulder; light_new/winter; shoulder/1z/dhw; shoulder/1z/space; shoulder/2z/dhw; shoulder/2z/space; shoulder/cycle; shoulder/pv; shoulder/p
  ok   the probed scenarios' memory peaks stay within their recorded budgets
  ok   no probed scenario's memory got dramatically cheaper without a re-record
  ok   every memory-pass scenario has recorded peaks
  ok   the memory pass retains less than 512 MiB of RSS in the parent
  whole sweep: 151.9 s of solver CPU against 2.1 s of reference CPU = 72.69x; budget is 68.54x
  FAIL the sweep as a whole costs what it has always cost, relative to this machine  [151.9 s of solver CPU vs 2.1 s of reference CPU = 72.69x, over the 68.54x budget]
  detection against the RECORDED costs: per-scenario ceiling 1.38x, sweep budget 1.48x, per-scenario table 3.00x -- the smallest of those is the smallest UNIFORM regression this gate can see where it was recorded; a regression confined to one scenario is seen at 1.80x of that scenario's recorded solver work instead, or at 1.80x of the kernel CPU the baseline spent beside it (round-5 D9-07)
  detection for MEMORY: attributable-RSS budget 1.50x, traced budget 1.50x of the recorded peak, over the 54 scenario(s) this pass probes -- a regression smaller than these multiples passes the memory section green
  detection on THIS machine: per-scenario ceiling 0.96x (352x x 1.1 wobble), sweep budget 0.94x -- these move with the machine because the reference solve does not scale with the real ones (measured 1.7x of ratio compression between an M1 and a CI runner); re-record here to get the figures above
  ok   the budgets are tight enough to see a 2x regression, uniform or confined to one scenario
  thread factor (process CPU / this-thread CPU): reference 1.000, scenarios 1.000 -- these must match for the ratio above to be a pure work ratio that travels to another machine
  ok   the reference and the scenarios are parallelised alike, so the thread factor cancels in the ratio
  ok   no scenario hits the absolute pathological-solve ceiling

-- Economics
  ok   winter: cheaper than holding the setpoint
  ok   winter_extreme: cheaper than holding the setpoint
  ok   shoulder: cheaper than holding the setpoint
  ok   a flat price curve produces no fictitious saving
  ok   a flat price curve still respects comfort
  ok   a wider price spread yields a larger saving
  ok   a higher comfort weight is warmer, across the documented range
  ok   a higher comfort weight saves less, across the documented range
  ok   the README's comfort-weight table still holds
  ok   solver noise under an economically nil perturbation stays small
  ok   a capacity tariff lowers the projected peak
  ok   and does not wreck comfort doing it
  ok   a cycling cost reduces compressor starts
  ok   PV surplus is self-consumed
  ok   a more efficient heat pump is never worse, and is better somewhere
  ok   a leakier, larger house costs more to heat

-- Edge conditions
  ok   all 17 edge conditions produce a sound plan
  ok   an undersized pump runs flat out rather than giving up
  ok   negative prices are exploited rather than ignored
  ok   the baseline scenario plans electric hot water inside the 2 h horizon
  ok   an external heat source suppresses electric hot water
  ok   suppression lowers total electric DHW energy, not just moves it

2 of 133 STRESS CHECKS FAILED
>>> FAILED: python3 tests/stress.py

SKIP: tests/harness_headers.py (fast shard 3/4 runs it)

########## wall clock ##########
    1235s  python3 tests/stress.py
    1236s  TOTAL (3 lane(s))

1 TEST SCRIPT(S) FAILED
RUNSH_RC=1

## last 60 lines of partA-stress2.log
  winter_mild/1z/dhw                 RSS peak   126.5 MiB, attributable   0.5 MiB, traced   3.3 MiB (recorded 84 / 8 / 3.5)
  winter_mild/1z/space               RSS peak   126.5 MiB, attributable   0.5 MiB, traced   1.8 MiB (recorded 78 / 3 / 1.8)
  winter_mild/2z/dhw                 RSS peak   126.5 MiB, attributable   0.5 MiB, traced   3.4 MiB (recorded 85 / 9 / 3.3)
  winter_mild/2z/space               RSS peak   126.5 MiB, attributable   0.5 MiB, traced   2.2 MiB (recorded 77 / 1 / 2.2)
  ok   no probed solve imports a module inside the traced window (first-call setup is the import's cost, not the scenario's)
  interned-table fill (summer/1z/space): 39508 interns to the rebuild; filled to 1 short: traced 1.10 MiB, 4.77 without the probe's headroom step, 1.10 clean
  ok   the interned-table fill perturbation lands: without the probe's headroom step a nearly-full table charges the solve its rebuild
  ok   a probe's traced peak does not depend on where the runner's import fill left the interned-string table
  retained growth (summer/1z/space, one process, after 200 untraced + 180 traced solves): 56.4 B/solve over 60 solves; 2094.3 B/solve with 2048 B retained per optimize(); B4 199.5 B/solve; 470 optimize() calls
  ok   the retention arm's perturbation lands: 2048 B retained per solve reads over B4
  ok   the retention arm solved in one process: every warm-up, window and perturbed solve reached optimize()
  ok   a long-lived process retains no more per solve than B4 (10 MiB over a year of 10-minute cycles)
  parent RSS watermark growth over the memory pass: 0.7 MiB (ru_maxrss is a high-water mark; growth here means the pass itself retained memory)
  ok   the memory pass probes every recorded row
  attributable RSS: 54 of 54 probe(s) read at this platform's import floor, so the stale arm says nothing about them (probe watermark not below the record): flat/1z/dhw; flat/1z/space; flat/2z/dhw; flat/2z/space; heavy_old/shoulder; heavy_old/winter; light_new/shoulder; light_new/winter; shoulder/1z/dhw; shoulder/1z/space; shoulder/2z/dhw; shoulder/2z/space; shoulder/cycle; shoulder/pv; shoulder/p
  ok   the probed scenarios' memory peaks stay within their recorded budgets
  ok   no probed scenario's memory got dramatically cheaper without a re-record
  ok   every memory-pass scenario has recorded peaks
  ok   the memory pass retains less than 512 MiB of RSS in the parent
  whole sweep: 193.3 s of solver CPU against 2.5 s of reference CPU = 76.78x; budget is 68.54x
  FAIL the sweep as a whole costs what it has always cost, relative to this machine  [193.3 s of solver CPU vs 2.5 s of reference CPU = 76.78x, over the 68.54x budget]
  detection against the RECORDED costs: per-scenario ceiling 1.38x, sweep budget 1.48x, per-scenario table 3.00x -- the smallest of those is the smallest UNIFORM regression this gate can see where it was recorded; a regression confined to one scenario is seen at 1.80x of that scenario's recorded solver work instead, or at 1.80x of the kernel CPU the baseline spent beside it (round-5 D9-07)
  detection for MEMORY: attributable-RSS budget 1.50x, traced budget 1.50x of the recorded peak, over the 54 scenario(s) this pass probes -- a regression smaller than these multiples passes the memory section green
  detection on THIS machine: per-scenario ceiling 1.13x (352x x 1.1 wobble), sweep budget 0.89x -- these move with the machine because the reference solve does not scale with the real ones (measured 1.7x of ratio compression between an M1 and a CI runner); re-record here to get the figures above
  ok   the budgets are tight enough to see a 2x regression, uniform or confined to one scenario
  thread factor (process CPU / this-thread CPU): reference 1.000, scenarios 1.000 -- these must match for the ratio above to be a pure work ratio that travels to another machine
  ok   the reference and the scenarios are parallelised alike, so the thread factor cancels in the ratio
  ok   no scenario hits the absolute pathological-solve ceiling

-- Economics
  ok   winter: cheaper than holding the setpoint
  ok   winter_extreme: cheaper than holding the setpoint
  ok   shoulder: cheaper than holding the setpoint
  ok   a flat price curve produces no fictitious saving
  ok   a flat price curve still respects comfort
  ok   a wider price spread yields a larger saving
  ok   a higher comfort weight is warmer, across the documented range
  ok   a higher comfort weight saves less, across the documented range
  ok   the README's comfort-weight table still holds
  ok   solver noise under an economically nil perturbation stays small
  ok   a capacity tariff lowers the projected peak
  ok   and does not wreck comfort doing it
  ok   a cycling cost reduces compressor starts
  ok   PV surplus is self-consumed
  ok   a more efficient heat pump is never worse, and is better somewhere
  ok   a leakier, larger house costs more to heat

-- Edge conditions
  ok   all 17 edge conditions produce a sound plan
  ok   an undersized pump runs flat out rather than giving up
  ok   negative prices are exploited rather than ignored
  ok   the baseline scenario plans electric hot water inside the 2 h horizon
  ok   an external heat source suppresses electric hot water
  ok   suppression lowers total electric DHW energy, not just moves it

1 of 133 STRESS CHECKS FAILED
STRESS2_RC=1
released
RELEASE_RC=0
STEP-DONE

## last 60 lines of partA-post.log
  ERROR   [no-resume] path: tests/no_such_probe_file.py: not in the tree, and no tag SHA is cited alongside it
  -- 10 error(s), 0 warning(s)

FIXTURE ok: 10 error(s) pin the shape-defects acceptance (10 required)

== tools/policy/fixtures/count-drift.json ==
  ERROR   [stale-count] counts: states 999 for metrics in tests/structure_budgets.json; derived 21. Derive the count, do not carry one. (brief line 1)
  -- 1 error(s), 0 warning(s)

COUNTS ok: 1 error(s) and 0 warning(s) on count-drift.json; 8 of 9 shared rule(s) run over a brief

GUARD ok: an unexpected throw is reported as that roster's own error

EXCLUDE ok: 1 symbol-search exclusion(s), each naming a prefix the tree has, none of the load-bearing ones dropped

LOCATE ok: tools/audit/briefs/COMMON.md is read there beside a copy at dev/governance/roles/COMMON.md; a moved file and a directory resolve to the new path

ISSUELESS ok: a live group with no issue warns; one with an issue, a done group and another schema do not

ROSTER ok: rosterIssues indexes one int and two numeric-string issues by value, nothing for a non-numeric one, nothing a done group alone covers, and the live group where a done one also covers

== tools/policy/fixtures/carry-990001.json ==
  -- 0 error(s), 0 warning(s)

== tools/policy/fixtures/carry-990002.json ==
  ERROR   [carry-990002.json] carry: `issue` is 990009 but the filename says 990002; a seat looking for its own stage opens the filename
  ERROR   [carry-990002.json] carry: `stage` is missing or is not a non-empty string; the issue number alone does not say what the stage is
  ERROR   [carry-990002.json] carry: carry 0: `from` is missing or is not a non-empty string
  ERROR   [carry-990002.json] carry: carry 0: `control` is missing or is not a non-empty string
  ERROR   [carry-990002.json] carry: carry 0: `remeasure` is missing or is not a non-empty string
  ERROR   [carry-990002.json] carry: carry 0: `effect` is "worth knowing", not one of narrows/invalidates/removes. The rule carries a finding on those three effects and refuses a threshold of importance; free text here is that threshold.
  ERROR   [carry-990002.json] carry: carry 1: `brief` is missing or is not a non-empty string
  ERROR   [carry-990002.json carry 0] path: tests/no_such_carry_probe.py: not in the tree, and no tag SHA is cited alongside it
  -- 8 error(s), 0 warning(s)

== tools/policy/fixtures/carry-990003.json ==
  ERROR   [carry-990003.json] carry: `carries` is empty; a destination that exists and holds nothing reads exactly like a carry that was never written
  -- 1 error(s), 0 warning(s)

== tools/policy/fixtures/carry-990004.json ==
  ERROR   [carry-990004.json] carry: issue 990004 already has a live roster group (wave-probe-groups.json PROBE-G1), whose `brief` is that stage's destination. Two destinations is the failure this file replaces: carry it to the group instead.
  -- 1 error(s), 0 warning(s)

CARRY ok: 10 error(s) pin the carry acceptance across three malformed fixtures, and the correct one produces no finding of any severity

CONTROL ok: a carry control with no path, or an unresolvable one, is refused; one naming an existing harness is not; the legacy files are left out

LEGACY-CONTROL ok: the default roster refuses a live-group collision and accepts an uncovered carry; the legacy set is within its cap and each member still needs the exemption

LEGACY-LISTED-CLEAN ok: a listed carry that lints clean is refused, so is one held only by a stale path:line citation, one that needs the exemption otherwise is not, and the vacuous check is told apart

TREEREV ok: treeListing lists the named revision (adds and deletes), differs from the checkout, and throws on an unresolvable one

PLAYBOOK ok: the renamed fixture is refused for its 7 moved instruments and the null fixture lints clean

REPIN ok: a moved pin warns with its line and is re-pinned; an ambiguous or lost anchor stays an error; a pin in place is untouched
BRIEF_LINT_RC=0
closure: no test file defines a symbol production also defines
NOCOPIES_RC=0
POSTDONE

## last 60 lines of partA-entities.log
  ok   a heavy fork point resolves to itself alone, and the walk stops at its limit (#3885 null control)
  ok   a checkout whose closure for env_drift differs from the fork point's never walks (#3885)
  ok   the lookup takes the entry the heavy push warmed, under the key that push wrote; the fork point alone misses and keeps its own key (#3885)
  ok   the default rule is tests/closure.py's selection: a file outside the capture's closure does not reach it, one inside does (#3885)
  ok   the walk stops at the first ancestor that reaches and never steps past it to one whose diff reverts the change (#3885 M6)
  ok   --cache-keys prints the light fork point's key, then its light ancestor's and the heavy push's, nearest first; --cache-key and a heavy ref print one (#3885 M8)
  ok   the run's lookup (main()) hits the heavy push's entry from a light fork point and reports the inputs it was written under; an empty cache keeps the fork point's (#3885 M7, M9)
  ok   a change to tests/closures.json is measured against the older commit's closures: equal ones do not reach the capture, a moved env_drift entry does (#3885 M10)
  ok   under tests/closure.py's rule a tree-identical ancestor continues the walk, it does not end it (#3885 M15)
  ok   main()'s run from a light fork point hits the heavy push's entry, ref -> heavy commit; an empty cache misses under the fork point's key (#3885 M11)

-- The per-span table is INERT (R11-CI-CASE-SELECT-P3)
  ok   a diff touching only tests/case_closures.json scopes to no script (the table is INERT, no gate file), while the same diff with tests/case_select.py runs every script

-- The tests/features.py freeze (R11-OWNER-FEATURES-SPLIT)
  ok   tests/features.py keeps the freeze: every span id is in tests/features_frozen_budgets.json, its line count is at or below the manifest's, and every seam script's spans are at home
  ok   the freeze manifest is its recorder's shape: an integer `lines`, a `seam_pins` map of span-id lists, and unique span ids covering every span case_select.split yields from tests/features.py
  ok   null control (span ids): a section appended, inserted mid-file, or repeating an existing title is refused by name; the live text under the same manifest is not
  ok   null control (lines): one line added inside an existing span is refused on `lines` alone; one line removed passes, so the freeze never refuses a move down
  ok   null control (seam home): a dhw span in features_model.py is refused naming features_dhw.py; in features_dhw.py, or pinned in seam_pins, it passes; a seam header importing features.py and a script named for no seam are refused
  ok   null control (copy): a plant class's text planted in the plan seam script is refused by name; with features.py's `_DsArb` in place of its own, `_DsArb` and the `_ds_split` reading it are refused, and the live script, whose `_DsArb` differs, holds
  ok   null control (copy, the resolution rule): a same-text def is a copy when the global it reads is imported from tests/plants.py, imported as tests/features.py imports it, either under another alias, copied beside it or bound nowhere; it is the script's own when that global is bound differently, by an assignment under another name included, or the def's text differs
  ok   null control (copy, aliases): tests/plants.py's `_t2_coord` planted in the plan seam script with every global it reads imported under another alias is refused by name; reading a name the script binds by assignment instead, it is the script's own
  ok   null control (copy, the import forms): over 32 pairs of a frozen-file and a seam spelling of one module attribute or another, a same-text def is a copy exactly when both resolve to one origin; a relative import matches at its own level only, a parameter shadowing the import is the def's own name, and a name a file also assigns is compared as written
  ok   null control (copy, the scopes): over 34 constructs binding the import's name in a nested scope and 10 nested parts read from the enclosing scope, a def reading the import at its own level is a copy aliased to the frozen file's origin, as written and with the alias name shadowed inside, and the script's own aliased to another; a top-level assignment's comprehension shadow is a copy, and an 
  ok   null control (copy, a class body's order): over 17 class-body reads of a name the class binds, a read the module answers is a copy aliased and as written, one the class or an unknown order answers is a copy as written only, and every one aliased to another origin is the script's own; an unknown read of an import from another origin must resolve, and a read of the class's own def need not
  ok   census (a class body's order against CPython): 7918 class-body reads of X over generated bodies (21 binding forms, 18 read positions), every read the guard decides is the one CPython made, each form is decided as the order rule states, and the guard decides reads both ways
  ok   null control (copy, the tree read): a seam script's copy of a binding only tests/plants.py holds is refused once that file is in the tree, and not before
  ok   null control (laundering): the manifest has its own budget-raise-gate SCHEMA entry, `lines` a cap and `spans` and every `seam_pins` list frozen, so a span appended and the manifest re-recorded in the same diff is a raise on both, a new pin and a dropped span id are raises, `lines` re-recorded down is routine, and an unchanged manifest is none
  ok   mutpin: the solver status, next and last optimisation sensors publish the payload's own value
  ok   mutpin: the solar irradiance sensor merges the published solar diagnostics into its attributes, and an empty block adds nothing
  ok   mutpin: predictive insight reads normal on exactly 0.8 solar reduction and exactly 0.5 urgency, solar_anticipation below 0.8 and pre_heating above 0.5
  ok   mutpin: both plan sensors read 'no plan' before the first refresh (data None), 'heating now' on an active plan, and the slot count on an inactive one
  ok   mutpin: the contract comparison sensor without a configured comparison waits for its configuration, not for a settled month
  ok   mutpin: the plan narrative reads no state from items that are not a list, skips an item that is not a mapping, and reads idle on an all-idle list
  ok   mutpin: a waits-for-evidence subclass with no _waiting_for raises NotImplementedError on available, and every in-tree subclass overrides it

-- R11 N-confounded-learner barrier: the census of learner, fold and split-consumer seams, each dispositioned
  ok   R11 N-confounded-learner barrier: the census returns 315 seams (consumer arm 137, mutator arm 116, tripwire 131), its preconditions hold, and every seam is dispositioned with its guard deciding a branch
  ok   R11 N-confounded-learner barrier controls: a new caller of each producer, and a new function under each tripwire name, is an unlisted seam
  ok   R11 N-confounded-learner barrier controls: deleting the branch tests of each guarded seam refuses it and nothing else; a meter consumer folding a learner unguarded, a store write outside the sink arm, a route through no guarded seam and a missing seed each refuse

-- R11-OUTSIDE-SOLAR-FORECAST-SENSOR: registry, age limits and D12 population
  ok   pv_forecast_entities is registered in const, age maps, _FLOW_OPTIONAL_ENTITY_KEYS and FACTORY_KEPT
  ok   enumerate.py d12-cells lists both absent and present levels for CONF_PV_FORECAST_ENTITIES

-- R12-SEAM-dead-state (#4674): test-oracle and dead name-kept symbols absent
  ok   const.PLATFORMS is absent from production
  ok   __init__._LAZY_ATTRS is absent from production
  ok   __init__._lazy is absent from production
  ok   __init__.__getattr__ is absent from production
  ok   config_flow.HeatPumpOptimizerOptionsFlow._MENU_LABELS is absent from production
  ok   config_flow.HeatPumpOptimizerOptionsFlow._TOP_MENU is absent from production
  ok   config_flow.HeatPumpOptimizerOptionsFlow._OPTIONAL_ENTITY_KEYS is absent from production
  ok   climate.HeatPumpOptimizerClimate._enable_turn_on_off_backwards_compat is absent from production
  ok   coordinator.HeatPumpOptimizerCoordinator.dhw_temperature is absent from production
  ok   pump_signals.PumpSignals.dhw is absent from production
  ok   climate entity keeps TURN_ON and TURN_OFF supported features

3 of 3257 ENTITY CHECKS FAILED

TOKENS input_tokens=108 output_tokens=24157 cache_creation_input_tokens=80474 cache_read_input_tokens=3918095 turns=54
METER started=2026-12-23T13:05:59Z finished=2026-12-23T14:46:57Z wall_s=6058 logs_bytes=440474 model=withheld
