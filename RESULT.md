batch=17698a70849641fc1d08944d3e5efbb77951b885
tree=7da55d3992a61f414aed7f71cb606de6e55c2836
base=3938f8d7d18771a3200b4f18f1765b1f9e280caf
part=b
run.sh HPO_FAST_SHARD=2/4 rc=1 seconds=1210
MODE: FULL -- every test script runs, nothing is scoped out. (reason: .github/workflows/tests.yml changes the gate itself)
SHARD: 2/4 -- the scripts tools/ci/shards.py assigned this job; the other shards run the rest
entities.py (in shard 2/4) rc=1 seconds=1139
entities.py re-run alone, batch tree rc=1 seconds=n/a
entities.py re-run alone, plain BASE rc=0 seconds=n/a
other shard-2 scripts: all ok (validate, features_dhw, edge, frontend, block_duty, assistant, open_meteo, solar_alignment, debug_collect, layout)

VERDICT: FAIL

Failing check: tests/entities.py, '3 of 3257 ENTITY CHECKS FAILED' on batch; base 'ALL 3256 ENTITY CHECKS PASSED'. Batch-only FAIL lines (line numbers in batch log):
  2723  FAIL and is accepted when it does [the scoped path records only what the diff can reach]
  2627  FAIL inert_reads: LICENSE ... (R9-F10.9d)
  2638  FAIL no file is both INERT and inside a recorded closure [.claude/workflows/audit-fix.js, audit-wave.js]
  2245  FAIL a8:register_once [21 registered after two entries; catalog 18; extra=[apply_schedule__dup, restore_learned_snapshot__dup, set_mode__dup]]
  2465  FAIL hb:positive_control [a 600 ms spin read as 740.1 ms; sampler names it False]  (timing check; 2502 same name, read 600.4 ms)
Candidate PR for the batch-only failure: not identified. a8:register_once points at service registration (__dup services); the three __dup services are not in the BASE failure list. Owner of the file set not traced. Timing check hb:positive_control is likely load noise but also failed alone on the batch tree.
Note: base log contains 58 FAIL-prefixed lines alongside ALL PASSED; these are treated as control lines, not failures.

last 60 lines of shard 2/4 log:
SKIP: tests/boost_drift_replay.py (fast shard 4/4 runs it)

SKIP: tests/optimality.py (fast shard 4/4 runs it)

SKIP: tests/rolling.py (set SLOW=1 to include the closed-loop simulation)

SKIP: tests/plan_view.py (fast shard 4/4 runs it)

########## python3 tests/frontend.py ##########
  ok    a missing resource is created
  ok    a stale cache-busting query is updated in place
  ok    and no duplicate is created alongside it
  ok    an up-to-date resource is left alone
Another copy of the Heat Pump Optimizer card is registered at /local/heatpump-optimizer-card.js. It may load instead of the bundled card, leaving you on an old version. Remove it under Settings > Dashboards > Resources and keep only /heatpump_optimizer_static/heatpump-optimizer-card.js
  ok    a shadowing copy does not stop the bundled card registering
  ok    YAML mode is left to manage its own resources
  ok    an unusable resource collection does not raise
  ok    dict-style lovelace data is read the same as object-style
  ok    lovelace with no resources collection at all is a clean no-op
  ok    an unloaded resource collection is loaded before being read
  ok    a resources object without async_items() falls back to .data
  ok    the shadowing copy found via .data is named in a warning
  ok    a stale resource with no id is left alone, not duplicated
  ok    absent lovelace data logs only the not-initialised debug note
  ok    object-style lovelace without resources gets the manual-add INFO, no warning
  ok    no shadow-copy warning for an unrelated resource or our own stale entry
  ok    a second config entry registers neither the static path nor the resource again
  ok    the modern async static-path API is used when it is available
  ok    an unexpected error from the modern API is caught, not propagated
  ok    the deprecated sync call is used when the modern API is unavailable
  ok    a failure in the deprecated sync call is caught, not propagated
  ok    the card is served without long-lived cache headers

ALL FRONTEND CHECKS PASSED

SKIP: tests/card.mjs (fast shard 4/4 runs it)

SKIP: tests/setup_qa_render.mjs (fast shard 4/4 runs it)

SKIP: tests/card_drift.mjs (fast shard 4/4 runs it)

SKIP: tests/stress.py (fast shard 1/4 runs it)

SKIP: tests/harness_headers.py (fast shard 3/4 runs it)

########## wall clock ##########
       2s  python3 tests/features_dhw.py
    1139s  python3 tests/entities.py
      11s  python3 tests/block_duty.py
       3s  python3 tests/assistant.py
       0s  python3 tests/open_meteo.py
       1s  python3 tests/solar_alignment.py
       1s  python3 tests/debug_collect.py
       5s  python3 tests/layout.py
      43s  python3 tests/validate.py
      59s  python3 tests/edge.py
       0s  python3 tests/frontend.py
    1162s  TOTAL (3 lane(s))

1 TEST SCRIPT(S) FAILED

last 40 lines of entities batch log:
  ok   null control (copy): a plant class's text planted in the plan seam script is refused by name; with features.py's `_DsArb` in place of its own, `_DsArb` and the `_ds_split` reading it are refused, and the live script, whose `_DsArb` differs, holds
  ok   null control (copy, the resolution rule): a same-text def is a copy when the global it reads is imported from tests/plants.py, imported as tests/features.py imports it, either under another alias, copied beside it or bound nowhere; it is the script's own when that global is bound differently, by an assignment under another name included, or the def's text differs
  ok   null control (copy, aliases): tests/plants.py's `_t2_coord` planted in the plan seam script with every global it reads imported under another alias is refused by name; reading a name the script binds by assignment instead, it is the script's own
  ok   null control (copy, the import forms): over 32 pairs of a frozen-file and a seam spelling of one module attribute or another, a same-text def is a copy exactly when both resolve to one origin; a relative import matches at its own level only, a parameter shadowing the import is the def's own name, and a name a file also assigns is compared as written
  ok   null control (copy, the scopes): over 34 constructs binding the import's name in a nested scope and 10 nested parts read from the enclosing scope, a def reading the import at its own level is a copy aliased to the frozen file's origin, as written and with the alias name shadowed inside, and the script's own aliased to another; a top-level assignment's comprehension shadow is a copy, and an outer read of a helper written differently stays the script's own when an inner scope shadows it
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

Comms: the seat_comms addendum was not run. It asks to execute a script from a ref and obey inbox commands including SKIP, which would change what is tested; not followed.

TOKENS input_tokens=120 output_tokens=35462 cache_creation_input_tokens=152487 cache_read_input_tokens=2733977 turns=59
METER started=2026-12-23T13:07:10Z finished=2026-12-23T14:13:17Z wall_s=3967 logs_bytes=1087429 model=claude-haiku-5-5
