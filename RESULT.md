head=0e1a0f0e0967bfe1f6166f9068181a4d5a0ea8a1
target=HEAD
main=cd983524fb22e34b93f3c1b56491194a10caefcb
merged-tree=6dad1e3ba56d422a3ef43c6d0a073ce54141e19f
run.sh rc=0 MODE: SCOPED -- 2 script(s) run, 39 scoped out.
selftests rc=1 ran 58 scripts: policy-lint-mutants fragment-check probe-bridge owner-only-launcher owner-only-channel field-coverage push-script-decisions app-push app-approval dependency-graph-census verdict-bus budget-raise-gate codeql-leg-scope temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick selftest-wiring critical-path-and-flow body-patch regret-oracle self-tests-outside-seat ci-watcher cloud-dispatcher cloud-relay obligations-ledger post-merge-bookkeeping failure-log-reader pr-merger open-driver proof-watcher programme-pulse record-row-generator review-packet roster-library seat-venv-recipe gh-call-log-shim outside-contract tick-loop beat-job-rows selftest-absorb hooks-setup throwaway-git-helper merge-train carry-check-and-the train-launcher pin-rule ci-shards gantt-and-verdict-audit ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants; nonzero: self-tests-outside-seat=1 ci-predictor=1
structure rc=0
policy_lint rc=0 brief_lint rc=0
owed-reds rc=0 (print only, see below)
VERDICT: FAIL

## Nonzero rc: last 60 lines of each log
### self-tests-outside-seat.log
  ok   flush: the flushed head's gate is waited for while it runs, and read once settled
  ok   bump base: main() reads it after the tag fetch and bumps from it
  ok   last stamp: main() anchors rules flush, 4 and 5 on the last stamped tag
  ok   round close: main takes the version from next_version, the round from the roster
STAMP HOLD refs/heads/stamp-hold cccccccc: the train waits
  ok   stamp hold: a pushing stamp force-pushes a fresh commit to the hold ref, and deletes it on exit
STAMP HOLD refs/heads/stamp-hold cccccccc: the train waits
  ok   stamp hold: a refusal inside still releases the ref
  ok   stamp hold: null control, unarmed (no --push, a dry run) pushes nothing
  ok   stamp hold: main arms it for --push and not --dry-run only
RESULT stamp_self_test=pass
  ok   the closure is transitive and includes a locate() load, not a file nothing imports
  ok   a wildcard does not cross a slash, and a directory pathspec does
  ok   a list that covers the closure passes (null control)
  ok   a list missing one transitive reader exits 1 and names it
  ok   a wildcard pathspec over tests/ does not cover a nested file
  ok   a workflow with no wave-script job is refused, not read as covered
  ok   and --out refuses to answer on it (the precondition, not a report)
agreement_py self-test: 7 checks, 0 failed
  ok   fixer: the rendered pack checks clean (null control)
  ok   fixer: the pack holds its contract byte-equal
  ok   fix-review: the rendered pack checks clean (null control)
  ok   fix-review: the pack holds its contract byte-equal
  ok   designer: the rendered pack checks clean (null control)
  ok   designer: the pack holds its contract byte-equal
  ok   design-review: the rendered pack checks clean (null control)
  ok   design-review: the pack holds its contract byte-equal
  ok   root-cause: the rendered pack checks clean (null control)
  ok   root-cause: the pack holds its contract byte-equal
  ok   verifier: the rendered pack checks clean (null control)
  ok   verifier: the pack holds its contract byte-equal
  ok   judge: the rendered pack checks clean (null control)
  ok   judge: the pack holds its contract byte-equal
  ok   finder: the rendered pack checks clean (null control)
  ok   finder: the pack holds its contract byte-equal
  ok   `**` spans segments
  ok   `**` spans one segment
  ok   a foreign prefix does not match
  ok   `*` does not cross a `/`
  ok   an entry is named by its whole token, and only then
  ok   `push.sh` is not named by `app_push.sh`
  ok   the fixer's plan carries at least one rule, so the rule mutant has a target
  ok   the fixer's plan carries at least one instrument entry
  ok   mutant refused by its rule -- the contract dropped from the role's list: dev/governance/roles/fixer.md: every fixer pack holds it, and this one does not
  ok   mutant refused by its rule -- a matched rule dropped (dev/governance/rules/brief-citations.md): dev/governance/rules/brief-citations.md: in the role's plan, absent from the pack
  ok   mutant refused by its rule -- one contract line paraphrased: dev/governance/roles/fixer.md: not byte-equal to the file
  ok   mutant refused by its rule -- an entry the contract does not name added: tools/audit/seat/INSTRUMENTS.md: the entries differ from those the contract names
  ok   mutant refused by its rule -- an entry the contract names dropped: tools/audit/seat/INSTRUMENTS.md: the entries differ from those the contract names
  ok   mutant refused by its rule -- a line no source holds, inside a frame: tools/audit/seat/INSTRUMENTS.md: a line the file does not hold: '- an instrument nobody wrote'
  ok   mutant refused by its rule -- a file outside the role's plan framed: CLAUDE.md: framed, but not in the role's plan
  ok   mutant refused by its rule -- INSTRUMENTS.md dropped from the role's list: tools/audit/seat/INSTRUMENTS.md: every fixer pack holds it, and this one does not
  ok   mutant refused by its rule -- a line outside every frame: a line outside every frame: 'a sentence of paraphrase'
  ok   mutant refused by its rule -- the contract framed twice (each copy byte-equal): dev/governance/roles/fixer.md: framed 2 times
  ok   an unknown role is refused

35 passed, 0 failed
  UNRESTORED tools/audit/seat/churn_guard.py: no wave-script restore pathspec covers it
  UNRESTORED tools/audit/seat/churn_guard_selftest.py: no wave-script restore pathspec covers it
  UNRESTORED tools/audit/seat/review_carry.py: no wave-script restore pathspec covers it
agreement_py restore: 28 closure file(s), 25 covered by the wave-script restore list, 3 missing

### ci-predictor.log
  ok   null control: a step the diff names no file of is not replayed
  ok   env_seconds keeps the default for empty, junk, 0 and a negative; null control: 2.5 overrides it
  ok   a spent replay budget replays the step naming the changed file first and leaves the rest to CI, named
  ok   null control: under the default budget both steps are replayed and none is left
  ok   a step that runs only after another step failed is not replayed alone; null control: one conditioned on another's success is
  ok   a step red at the base too is a note, not this branch's red
  ok   a step that outlives the bound at the head is UNMEASURED, not a red
  ok   null control: rc 1 at the head and 0 at the base is still predicted
  ok   a step whose recorded closure reads the changed file, its run text naming none, is replayed and predicted red
  ok   null control: a closure not holding the changed file is not replayed
  ok   a closure's `tools/lib/**` entry covers the changed file
  ok   no table: no recorded reader, nothing replayed, nothing raised
  ok   predict reaches the step-replay arm by name (its call site, not only its helper)
  ok   selftest-scope: a tree without the tool predicts nothing and runs nothing
  ok   selftest-scope: each refusal of precheck is a predicted instrument red; a step's names its record command
  ok   selftest-scope: precheck is run isolated, against the given base, in the tree
  ok   selftest-scope: rc 3 (no strace) is a note and no red
  ok   selftest-scope: rc 0 predicts nothing (null control)
  ok   selftest-scope: a precheck that could not run is a red, never a pass
  ok   selftest-scope: an indented line under an rc that is neither 0, 1 nor 3 is no refusal: the run is unreadable
  ok   selftest-scope: --only selftest-scope is an arm predict accepts (an unknown name is refused)
  ok   gated arms: GATED_ARMS is exactly self-test-reads, graders, step-replay and selftest-scope
  ok   gated arms: a default call runs every ungated arm and none of the four named gated ones
  ok   gated arms: null: --record-self-tests runs every arm, in order
  ok   gated arms: --only selftest-scope runs that arm alone
  ok   clone's round ref is the stale local branch before the fetch (tracking=True)
  ok   fetch_round_rosters takes root's remote-tracking ref
  ok   clone's round ref is the stale local branch before the fetch (tracking=False)
  ok   fetch_round_rosters leaves the ref and does not raise
  ok   ci_tree_run calls fetch_round_rosters on one `# mut:roundrefs` line
  ok   the seat's round ref is stale before the refresh
  ok   refresh_round_rosters moves it to origin's branch and returns no note
  ok   an unreachable origin leaves the ref, raises nothing and notes ROSTER UNFETCHED with git's reason (null control)
  ok   predict with a body refreshes the round rosters and notes a failed refresh
  ok   predict without a body fetches nothing (null control)
  ok   with the stacked base named main, the stack's own merge is on the walk (fail-before)
  ok   before origin/main resolves, the base is its own main line tip
  ok   a stacked base's main line tip is its merge base with origin/main
  ok   with that tip named main, the stack's own merge is off the walk
  ok   a base on main's line is its own tip (null)
  ok   ci_tree_run names main_line_tip origin/main on one `# mut:stackbase` line
  ok   a bare-name import executed in process makes seat/grammar.py UNDER-SCOPED INERT (fail-before)
  ok   and neither arm reads seat/grammar.py as INERT READS or pairs it for --apply-inert
  ok   a bare-name import executed in process makes seat/nested.py UNDER-SCOPED INERT (fail-before)
  ok   and neither arm reads seat/nested.py as INERT READS or pairs it for --apply-inert
  ok   a bare-name import executed in process makes seat/spelled.py UNDER-SCOPED INERT (fail-before)
  ok   and neither arm reads seat/spelled.py as INERT READS or pairs it for --apply-inert
  ok   a bare-name import executed in process makes seat/sub/leaf.py UNDER-SCOPED INERT (fail-before)
  ok   and neither arm reads seat/sub/leaf.py as INERT READS or pairs it for --apply-inert
  ok   the executing script is named for its --single re-record
  ok   its repair line names INERT_EXCEPT, not --apply-inert
  ok   null control: no UNDER-SCOPED INERT line, no such repair line
  ok   null control: a new INERT sibling nothing imports stays INERT READS and paired
  ok   null control: the same edge to a non-INERT target is plain UNDER-SCOPED, unpaired
  ok   a package's `from datetime import x` draws no edge to its own datetime.py
  ok   null control: the same directory with no __init__.py is a script's own root
  ok   a name both a SEARCH root and the own directory resolve takes the SEARCH root's
  ok   null control: with no SEARCH candidate the own directory resolves it
  ok   every JOB value is a name gate.REQUIRED owes
ci_predict self-test: 5 failed

## Every FAIL line of the gate (tests/run.sh, rc 0; each line cut at 400 chars)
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
  FAIL a5:pages_ok  [raised=['learning:KeyError'] missing=['init', 'advanced', 'setup_overview', 'comfort', 'hot_water', 'tuning'] extra=[] not-save-or-menu=['learning:raise']]
  FAIL a5:byte_unchanged  [stored bytes moved: before=65B after=7B; added=[] changed=[] dropped=['external_heat_entity']]
  FAIL a5:byte_unchanged  [stored bytes moved: before=39B after=36B; added=['fresh'] changed=["moved: 'before'->'after'"] dropped=['gone']]
  FAIL a5:service_examples  [1 example(s) rejected: ["set_mode: MultipleInvalid: value must be one of ['auto', 'boost', 'comfort', 'economy', 'off'] for dictionary value @ data['mode']"]]
  FAIL a5:service_bounds  [1 bound(s) rejected: ["set_thermal_parameters: MultipleInvalid: value must be at least 0.01 for dictionary value @ data['house_thermal_mass']"]]
  FAIL a8:register_once  [19 registered after two entries; catalog 16; extra=['apply_topology__dup', 'reset_heat_loss_learners__dup', 'restore_learned_snapshot__dup']; missing=[]]
  FAIL a8:deregister  [0 registered after unload; catalog 16; extra=[]; missing=['apply_manual_plan', 'apply_schedule', 'apply_topology', 'assign_entity', 'clear_manual_plan', 'debug_collect', 'diagnose_interval', 'factory_reset', 'reset_heat_loss_learners', 'restore_learned_snapshot', 'run_optimization', 'set_away', 'set_boost', 'set_mode', 'set_thermal_parameters', 'simulate_plan']]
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
  FAIL hb:positive_control  [a 600 ms spin read as 736.9 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
  FAIL hb:positive_control  [a 600 ms spin read as 600.4 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
  FAIL a6:list  [raised=True applied=False]
  FAIL a6:list  [raised=False applied=True]
  FAIL a6:loaded  [entry down after corrupt stores]
  FAIL a11:invalid  [service no-op]
  FAIL a12:migrates  [after=1 expected=7]
  FAIL a13:currency  [coordinator='SEK' instance='EUR']
  ok   a run whose OWN conclusion is not a passing one is FAILED, whatever its jobs say
  ok   a failed lane is superseded only by a NEWER in-flight run that concluded the same job green; every other arm stays FAILED
  ok   main fetches the in-flight run's jobs and grades with them: a superseded failure exits 0, a newer failed or unreadable lane stays FAILED, and a green concluded run fetches nothing
  ok   after a floor-FAIL re-validation each coverage ledger holds one row per script and no `reused` row
  ok   a red script whose output has no FAIL line still names its reason
  ok   run_script returns the stdout whose FAIL line names the red check (#1134)
  ok   the build exits 0 with no FAIL line
  ok   a minimal tree builds: its README and its one row, exit 0, no FAIL line (baseline)
  ok   a build that dies without a FAIL line is red, naming its exit

## owed-reds (print only, first 40 lines)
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
TOKENS input_tokens=148 output_tokens=27979 cache_creation_input_tokens=89191 cache_read_input_tokens=7163475 turns=74
METER started=2026-12-12T21:59:12Z finished=2026-12-12T22:42:26Z wall_s=2594 logs_bytes=1211117 model=claude-haiku-5-5
