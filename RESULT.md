head=95b3f25cce2d03d8950d61829a4cbf16334974bd
target=95b3f25cce2d03d8950d61829a4cbf16334974bd
main=733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0
merged-tree=80fd7135a93bfc69892021e17af83e75d7cddfe3
run.sh rc=1 MODE: SCOPED -- 34 script(s) run, 10 scoped out.
selftests rc=0 83 steps selected by selftest_scope.py, all run after launch and before unread: launch policy-lint-mutants fragment-check lane-skip-decision probe-bridge plan-public toolchain round-metrics session-yield plant-recall owner-only-launcher corpus-mirror owner-only-channel loop-ledger field-coverage comment-poster push-script-decisions app-push app-approval merge-main-bot figure-block dependency-graph-census app-verdict-poster verdict-bus budget-raise-gate machinery-ratchet codeql-leg-scope merge-fast-path p3-move-ledger-and temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick review-strength-enumerator critical-path-and-flow body-patch regret-oracle self-tests-outside-seat cloud-dispatcher cloud-relay obligations-ledger post-merge-record-line post-merge-bookkeeping roster-queue-runner topic-grammar mutant-driver handover-prompt pr-merger moved-path-reader plan-page open-driver ref-pruner round-closeout record-row-generator review-packet review-carry roster-editor roster-library roster-sync-reconciler seat-venv-recipe gh-call-log-shim state-doc-writer outside-contract tick-loop selftest-absorb hooks-setup agy-local-ports throwaway-git-helper merge-train carry-check-and-the pin-rule ci-prelude ci-shards gantt-and-verdict-audit survivor-list ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants unread 
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
entities rc=1
VERDICT: FAIL

## The two failures (both from this diff)

1. tests/features.py crashes at line 106299, in the new span 'R12-SEAM-cycle': NameError: name '_FakeState' is not defined. The diff adds nine uses of _FakeState, and features.py neither defines nor imports it. Every check after that line is unrun.
2. tests/entities.py: 7 of 3258 checks failed, all in the features.py freeze group. The span 'R12-SEAM-cycle: cycle timing, snapshot isolation, and off-loop copies' is not in tests/features_frozen_budgets.json, and features.py has 106557 lines against a recorded 106226. The check's own text says the section goes to a seam script.

## Notes

- origin/main was already an ancestor of the head, so the merge was a no-op and the merged tree is the head's tree.
- Self-tests ran from a second worktree of the same merged commit, beside the gate, because some steps write into the checkout.
- tests/stress.py was scoped out by the gate, so no alone-run was owed.
- entities.py ran once, inside run.sh (INBOX note 1); its rc is run.sh's FAILED line.

## owed-reds (print only) rc=0

```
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
```

## tests/features.py, last 60 lines
```

-- R11-SEAM-learners: the unplanned-charge evidence
  ok   an unobserved, plan-space-only cycle whose tank rose past the band folds no flow-curve bias (its supply is the tank's charge temperature); null controls: no rise folds, a planned hot-water share under the curve share folds (the plan put hot water in it), an observed space cycle folds
  ok   the measured-COP fold refuses an unplanned charge as frozen; no rise, or a planned hot-water share, is not frozen (null controls)
  ok   the energy totals book an unplanned charge as hot water, read on the settled interval's own split (the next interval's hot-water ask does not decide it); null controls: no rise books space, a planned share books by the plan (review item c4e1a3b2)
  ok   an unplanned charge is a rise past the band, not at it: a rise equal to UNPLANNED_CHARGE_RISE_K is no charge, a 1.5 K rise is one; a plan with no space in it (idle) is never one, whatever the tank did; no tank reading is never one (design 3.2)
  ok   an unplanned charge during an experiment reaches its hold as the freeze and stands it down through stand_down; no rise reaches it as no freeze (null control)
  ok   a counter span whose tank rise is spread under the band on every cycle but past it over the span is an unplanned charge at its close; a span with no rise is not (null control)
  ok   a span closed on an unplanned charge reaches neither the house learner nor the COP fold, refuses the COP as frozen and notes the freeze once; the same span with no charge reaches both (null control)
  ok   the draw-range window refuses an unplanned charge on the pending interval's own split (frozen=True, so no window sample and no map run commits); null controls: no rise, or a planned hot-water share, hands frozen=False
  ok   a ceiling sample at the floor in force (learned 1.5 kW, or the configured 1.0 kW unlearned) is ceiling-frozen and reaches neither the ceiling store nor the window; a 4.0 kW ceiling sample is kept in the store (null control) (D2-s3-09, note 9b3d1e15); a floor in force of 0 kW is no running floor, so a 0 kW draw under it is not ceiling-frozen (zero-floor null arm); a draw exactly AGREE_TOLERANCE above the learned floor is still at it (the band is closed)
  ok   the coordinator's ceiling ask freezes a draw at the floor in force and keeps a 4.0 kW draw and an unread one (null controls)
  ok   the interval's space power is None on an unplanned charge; no rise, or a planned hot-water share, gives the commanded space draw (null controls)
  ok   the coordinator's own cycle read hands the tank sensor to the meter: a rise past the band over an unobserved, plan-space-only cycle leaves the interval no space power; the same cycles with the tank flat give the commanded space draw (null control)
  ok   a stale first tank read is no evidence: the meter's tank span opens on None and the interval keeps its commanded space draw; the fresh rise and fresh flat arms above are its controls (review of 3d8679b765)
  ok   a cycle heated the house alone only by its attribution: an unplanned charge did not, nor a planned hot-water share, an idle plan, no split, or an observed hot-water dwell the plan called space; null controls: no rise, and an observed space dwell whatever the tank did
  ok   the room history counts a cycle as space heating on the settled interval's own split through the meter: an unplanned charge is not, a settled hot-water interval is not though the next plan asks space; null controls: no rise counts, and a settled space interval counts though the next plan asks hot water (review of fab2d371ed, class E3)
  ok   an unplanned charge pauses the house and lower-floor learners as frozen on it, the reason each records; the same cycle with no rise records nothing (null control), and neither arm closes an interval
  ok   a 60-minute charge whose start dip reaches a heated sample books no draw (the interval ending on it is charge-open: no unheated rise ever takes the dip back) (D2-s3-08); null control, the same 4 K fall with no charge flag books it
  ok   an unheated fall over an interval outside the sample window (30 s, or past DHW_COOLING_MAX_SAMPLE_HOURS) teaches neither a draw nor the usage hours; null control, the same 4 K fall over 10 minutes teaches both
  ok   the defrost inference folds no ratio once the probe reads the ask ignored; pending folds it (null control), and so does a defrosting interval, the derate's own evidence (#944, note 9b3d1e16)

-- #3616 R11-OUTSIDE-ROOMS-3B: the room lift on the solve's record, the why-now row and the narrative
  ok   R11-OUTSIDE-ROOMS-3B: a heating step within 0.15 K of the lifted floor but above the floor less the lift is room_floor (19.95 and 20.0 against 20.15 and 19.65); one within 0.15 K of both stays comfort_floor (19.6), one above both keeps today's label; null control, no lift labels steps 0-2 comfort_floor
  ok   R11-OUTSIDE-ROOMS-3B: the last step is judged on the trajectory's last temperature and a step exactly at the floor less the lift plus 0.15 K is not the lift's; null control, step 1 (19.95) is room_floor
  ok   R11-OUTSIDE-ROOMS-3B: with a trajectory as long as the steps the last step reads its last temperature (20.1: room_floor); null control, step 1 reads 19.6 and stays comfort_floor
  ok   R11-OUTSIDE-ROOMS-3B: the narrative groups room_floor apart and its kWh plus comfort_floor's equals the unsplit run's comfort_floor (1.5 kWh = 0.5 + 1.0), one sentence per language naming the room lift; null control, the unsplit run has no room_floor group
  ok   R11-OUTSIDE-ROOMS-3B: with a lift the drivers carry a room_lift row after comfort_floor, its push the lift over the half band (0.5 / 1.5 on steps 1-3), and comfort plus room_lift equals today's comfort push where nothing clips; null control, step 0 (no lift) has a zero room_lift push and today's comfort push
  ok   R11-OUTSIDE-ROOMS-3B: a 3 K lift under a 0.5 K half band reads a room_lift push of 1 (clipped), the comfort push against the unlifted floor 1 (clipped); null control, the lift is 6 half bands unclipped
  ok   R11-OUTSIDE-ROOMS-3B null control: room_lifts None gives the five pre-3B codes and the room_lift row is absent; a zero lift array gives the same five weights byte-equal and a 0.0 room_lift; floor_limits with a zero or absent held lift, or a 0.5 K lift the band clips to zero at every step, hands back the base and no room lifts
  ok   R11-OUTSIDE-ROOMS-3B: floor_limits' margins are the P2 solve's array and its room lifts the margins less the base, and a what-if's room lifts equal the baseline's after the readings change; null control, the lift is 0.2 K (the 0.5 K day band less the 0.3 K base) once the ramp from 0 has caught up
  ok   R11-OUTSIDE-ROOMS-3B: the solve's room lifts are the held floor less the floor without the lift (0.5 on the open band), 0 where the mold floor (22.0) or the ceiling clip (19 + 4.1 and 19 + 3.6 both past 22.5) covers the lift, and None without the input; the held floor is clipped to the ceiling less 0.5 (22.5) and raised to the mold floor, and with no adjustment at all is the configured band unclipped (22.8 under 23.0); null control, the held floor is the same array with and without room_lifts, and a zero margin clips the 22.8 floor to 22.5
  ok   R11-OUTSIDE-ROOMS-3B: the room lifts never exceed the margins that carry them (0.2 and 0 of a 0.5 K lift over margins 0.2 and 0; 0 with no margins), and a lift longer than the horizon is cut to it; null control, margins carrying the whole lift attribute 0.5
  ok   R11-OUTSIDE-ROOMS-3B: a margin series shorter than the horizon raises only its own steps, and a negative margin raises nothing (0.3 then 0; 0 then 0.3); null control, the same margins at full length raise both

-- R11-OWNER-CARD-EXTERNAL-HEAT: the binary sensors the card reads by id suffix
  ok   each binary sensor suffix the card derives an id from is the slug of its sensor class's en.json name (_external_heat_source, _input_problem); null control, the suffix with its last letter dropped does not match
  ok   a stored true where a number is declared loads as absent at each of the six loaders the P1 sweep named and at the accuracy tracker's pending leads; the numbers beside it load as stored (null control)
  ok   every declaration in store.DOMAINS that declares a number (a real, an int, a choice of numbers) loads a stored true as absent and in_domain refuses it; every other declaration keeps it; a numeric choice's member loads as stored; the census placed every declaration and drove each numeric kind
  ok   a stored energy-totals start that is empty or not text is no start; an ISO day is (D3-g03)
  ok   a stored sample count of 0 or exactly 2**31 is kept; -1 and 2**31 + 1 are refused (D3-g12)

-- R12-SEAM-cycle: cycle timing, snapshot isolation, and off-loop copies
  ok   fewer than four published price steps refuse with no_prices even when padded (#4454)
Traceback (most recent call last):
  File "/root/wt/tests/features.py", line 106361, in <module>
    _r12sc_wi_race = _r12sc_aio.run(_r12sc_steady_case("race"))
  File "/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/asyncio/runners.py", line 205, in run
    return runner.run(main)
           ~~~~~~~~~~^^^^^^
  File "/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/asyncio/runners.py", line 128, in run
    return self._loop.run_until_complete(task)
           ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~^^^^^^
  File "/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/asyncio/base_events.py", line 720, in run_until_complete
    return future.result()
           ~~~~~~~~~~~~~^^
  File "/root/wt/tests/features.py", line 106299, in _r12sc_steady_case
    hass.states.set("sensor.indoor", _FakeState("21.0"))
                                     ^^^^^^^^^^
NameError: name '_FakeState' is not defined
```

## tests/entities.py, the 7 FAIL lines (cut at 700 characters)
```
  FAIL tests/features.py keeps the freeze: every span id is in tests/features_frozen_budgets.json, its line count is at or below the manifest's, and every seam script's spans are at home  [span: tests/features.py has span 'R12-SEAM-cycle: cycle timing, snapshot isolation, and off-loop copies', which tests/features_frozen_budgets.json does not list; tests/features.py is frozen, so the section goes to a seam script (`--seam` names its home); lines: tests/features.py has 106557 lines, above the 106226 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budget-raise-gate]
  FAIL the freeze manifest is its recorder's shape: an integer `lines`, a `seam_pins` map of span-id lists, and unique span ids covering every span case_select.split yields from tests/features.py  [keys ['lines', 'seam_pins', 'spans'], 254 listed, 254 live]
  FAIL null control (span ids): a section appended, inserted mid-file, or repeating an existing title is refused by name; the live text under the same manifest is not  [["span: tests/features.py has span 'R12-SEAM-cycle: cycle timing, snapshot isolation, and off-loop copies', which tests/features_frozen_budgets.json does not list; tests/features.py is frozen, so the section goes to a seam script (`--seam` names its home)", "span: tests/features.py has span 'planted freeze probe', which tests/features_frozen_budgets.json does not list; tests/features.py is frozen, so the section goes to a seam script (`--seam` names its home)", 'lines: tests/features.py has 106559 lines, above the 106276 test
  FAIL null control (lines): one line added inside an existing span is refused on `lines` alone; one line removed passes, so the freeze never refuses a move down  [["span: tests/features.py has span 'R12-SEAM-cycle: cycle timing, snapshot isolation, and off-loop copies', which tests/features_frozen_budgets.json does not list; tests/features.py is frozen, so the section goes to a seam script (`--seam` names its home)", 'lines: tests/features.py has 106558 lines, above the 106557 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budget-raise-gate'] ["span: tests/features.py has span 'R12-SEAM-cycle: cycle timing, snapshot i
  FAIL null control (seam home): a dhw span in features_model.py is refused naming features_dhw.py; in features_dhw.py, or pinned in seam_pins, it passes; a seam header importing features.py and a script named for no seam are refused  [["span: tests/features.py has span 'R12-SEAM-cycle: cycle timing, snapshot isolation, and off-loop copies', which tests/features_frozen_budgets.json does not list; tests/features.py is frozen, so the section goes to a seam script (`--seam` names its home)", 'lines: tests/features.py has 106557 lines, above the 106226 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budget-raise-gate', "sea
  FAIL null control (copy): a plant class's text planted in the plan seam script is refused by name; with features.py's `_DsArb` in place of its own, `_DsArb` and the `_ds_split` reading it are refused, and the live script, whose `_DsArb` differs, holds  [["span: tests/features.py has span 'R12-SEAM-cycle: cycle timing, snapshot isolation, and off-loop copies', which tests/features_frozen_budgets.json does not list; tests/features.py is frozen, so the section goes to a seam script (`--seam` names its home)", 'lines: tests/features.py has 106557 lines, above the 106226 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budg
  FAIL null control (copy, aliases): tests/plants.py's `_t2_coord` planted in the plan seam script with every global it reads imported under another alias is refused by name; reading a name the script binds by assignment instead, it is the script's own  [["span: tests/features.py has span 'R12-SEAM-cycle: cycle timing, snapshot isolation, and off-loop copies', which tests/features_frozen_budgets.json does not list; tests/features.py is frozen, so the section goes to a seam script (`--seam` names its home)", 'lines: tests/features.py has 106557 lines, above the 106226 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budge
```

## tests/entities.py, last 60 lines
```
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
  FAIL tests/features.py keeps the freeze: every span id is in tests/features_frozen_budgets.json, its line count is at or below the manifest's, and every seam script's spans are at home  [span: tests/features.py has span 'R12-SEAM-cycle: cycle timing, snapshot isolation, and off-loop copies', which tests/features_frozen_budgets.json does not list; tests/features.py is frozen, so the section goes to a seam script (`--seam` names its home); lines: tests/features.py has 106557 lines, above the 106226 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budget-raise-gate]
  FAIL the freeze manifest is its recorder's shape: an integer `lines`, a `seam_pins` map of span-id lists, and unique span ids covering every span case_select.split yields from tests/features.py  [keys ['lines', 'seam_pins', 'spans'], 254 listed, 254 live]
  FAIL null control (span ids): a section appended, inserted mid-file, or repeating an existing title is refused by name; the live text under the same manifest is not  [["span: tests/features.py has span 'R12-SEAM-cycle: cycle timing, snapshot isolation, and off-loop copies', which tests/features_frozen_budgets.json does not list; tests/features.py is frozen, so the section goes to a seam script (`--seam` names its home)", "span: tests/features.py has span 'planted freeze probe', which tests/features_frozen_budgets.json does not list; tests/features.py is frozen, so the section goes to a seam script (`--seam` names its home)", 'lines: tests/features.py has 106559 lines, above the 106276 test
  FAIL null control (lines): one line added inside an existing span is refused on `lines` alone; one line removed passes, so the freeze never refuses a move down  [["span: tests/features.py has span 'R12-SEAM-cycle: cycle timing, snapshot isolation, and off-loop copies', which tests/features_frozen_budgets.json does not list; tests/features.py is frozen, so the section goes to a seam script (`--seam` names its home)", 'lines: tests/features.py has 106558 lines, above the 106557 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budget-raise-gate'] ["span: tests/features.py has span 'R12-SEAM-cycle: cycle timing, snapshot i
  FAIL null control (seam home): a dhw span in features_model.py is refused naming features_dhw.py; in features_dhw.py, or pinned in seam_pins, it passes; a seam header importing features.py and a script named for no seam are refused  [["span: tests/features.py has span 'R12-SEAM-cycle: cycle timing, snapshot isolation, and off-loop copies', which tests/features_frozen_budgets.json does not list; tests/features.py is frozen, so the section goes to a seam script (`--seam` names its home)", 'lines: tests/features.py has 106557 lines, above the 106226 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budget-raise-gate', "sea
  FAIL null control (copy): a plant class's text planted in the plan seam script is refused by name; with features.py's `_DsArb` in place of its own, `_DsArb` and the `_ds_split` reading it are refused, and the live script, whose `_DsArb` differs, holds  [["span: tests/features.py has span 'R12-SEAM-cycle: cycle timing, snapshot isolation, and off-loop copies', which tests/features_frozen_budgets.json does not list; tests/features.py is frozen, so the section goes to a seam script (`--seam` names its home)", 'lines: tests/features.py has 106557 lines, above the 106226 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budg
  ok   null control (copy, the resolution rule): a same-text def is a copy when the global it reads is imported from tests/plants.py, imported as tests/features.py imports it, either under another alias, copied beside it or bound nowhere; it is the script's own when that global is bound differently, by an assignment under another name included, or the def's text differs
  FAIL null control (copy, aliases): tests/plants.py's `_t2_coord` planted in the plan seam script with every global it reads imported under another alias is refused by name; reading a name the script binds by assignment instead, it is the script's own  [["span: tests/features.py has span 'R12-SEAM-cycle: cycle timing, snapshot isolation, and off-loop copies', which tests/features_frozen_budgets.json does not list; tests/features.py is frozen, so the section goes to a seam script (`--seam` names its home)", 'lines: tests/features.py has 106557 lines, above the 106226 tests/features_frozen_budgets.json records; net the growth out, move the test to a seam script, or raise `lines` through budge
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

7 of 3258 ENTITY CHECKS FAILED
```

## run.sh, last 60 lines
```

########## wall clock ##########
       1s  /opt/hpo/venv-ci/bin/python3 tests/env_drift.py --claims-only 733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0
       5s  /opt/hpo/venv-ci/bin/python3 tests/closure.py selftest
    1625s  /opt/hpo/venv-ci/bin/python3 tests/features.py
    1141s  /opt/hpo/venv-ci/bin/python3 tests/features_plan.py
      92s  /opt/hpo/venv-ci/bin/python3 tests/features_surface.py
      56s  /opt/hpo/venv-ci/bin/python3 tests/features_inputs.py
      36s  /opt/hpo/venv-ci/bin/python3 tests/features_model.py
       5s  /opt/hpo/venv-ci/bin/python3 tests/features_actuation.py
       1s  /opt/hpo/venv-ci/bin/python3 tests/features_cycle.py
       1s  /opt/hpo/venv-ci/bin/python3 tests/features_dhw.py
    1424s  /opt/hpo/venv-ci/bin/python3 tests/entities.py
      19s  /opt/hpo/venv-ci/bin/python3 tests/block_duty.py
       1s  /opt/hpo/venv-ci/bin/python3 tests/boost_duration.py
     287s  /opt/hpo/venv-ci/bin/python3 tests/doc_claims.py
       1s  /opt/hpo/venv-ci/bin/python3 tests/wood_advisor.py
      41s  /opt/hpo/venv-ci/bin/python3 tests/config_flow_steps.py
       4s  /opt/hpo/venv-ci/bin/python3 tests/assistant.py
     193s  /opt/hpo/venv-ci/bin/python3 tests/cycle_lane.py
      34s  /opt/hpo/venv-ci/bin/python3 tests/structure.py
      25s  /opt/hpo/venv-ci/bin/python3 tests/typing_ruler.py
       9s  /opt/hpo/venv-ci/bin/python3 tests/manual_plan.py
       1s  /opt/hpo/venv-ci/bin/python3 tests/solar_alignment.py
      12s  /opt/hpo/venv-ci/bin/python3 tests/guard_pins.py
       1s  /opt/hpo/venv-ci/bin/python3 tests/debug_collect.py
     146s  /opt/hpo/venv-ci/bin/python3 tests/finite_boundary.py
      72s  /opt/hpo/venv-ci/bin/python3 tests/class_ratchet.py
       8s  /opt/hpo/venv-ci/bin/python3 tests/layout.py
       4s  /opt/hpo/venv-ci/bin/python3 tests/deployment_shape.py
     437s  /opt/hpo/venv-ci/bin/python3 tests/env_drift.py --all 733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0
    2490s  /opt/hpo/venv-ci/bin/python3 tests/arch_score.py
      83s  /opt/hpo/venv-ci/bin/python3 tests/arch_score_head.py
     329s  /opt/hpo/venv-ci/bin/python3 tests/boost_drift_replay.py
       2s  /opt/hpo/venv-ci/bin/python3 tests/plan_view.py
     248s  node tests/card.mjs
      12s  node tests/card_drift.mjs 733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0
     235s  /opt/hpo/venv-ci/bin/python3 tests/harness_headers.py
    5481s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/backtest.py        did NOT run -- no changed file is in its measured closure (closure: 52 files)
  tests/edge.py            did NOT run -- no changed file is in its measured closure (closure: 50 files)
  tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 40 files)
  tests/md_tables.mjs      did NOT run -- no changed file is in its measured closure (closure: 10 files)
  tests/open_meteo.py      did NOT run -- no changed file is in its measured closure (closure: 5 files)
  tests/optimality.py      did NOT run -- no changed file is in its measured closure (closure: 54 files)
  tests/stress.py          did NOT run -- no changed file is in its measured closure (closure: 62 files)
  tests/validate.py        did NOT run -- no changed file is in its measured closure (closure: 50 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

2 TEST SCRIPT(S) FAILED
```

TOKENS input_tokens=64 output_tokens=14780 cache_creation_input_tokens=105121 cache_read_input_tokens=3335747 turns=33
METER started=2026-12-23T08:54:58Z finished=2026-12-23T10:29:13Z wall_s=5655 logs_bytes=3011773 model=withheld
