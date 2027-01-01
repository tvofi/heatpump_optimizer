# D5-s8, round 13

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. 31 findings, 8 non-findings.

## Method

All 4,199 comment and docstring units of the 33 files were rowed. Delegated readers read each packet of about 190 units beside its code and proposed, per unit, a verdict and up to three anchors: patterns matched on the file with every comment and docstring blanked. The seat ran every anchor, read every proposed contradiction against the quoted words and the code, and kept or rejected it. A rejected one is `unverifiable` in the ledger and listed in `DISPUTED.tsv`. Paths and sentence length were checked by `mech.py`.

The suites ran from a clean export with its own git repository, because the export at hand holds five `._*.py` files that are not in the baseline commit and crash every script that parses the package.

## Findings

### D5-s8-01 (low, bug): delivery_status.py --check --require-rows exits 0 EMPTY when git log cannot read the window

With an unresolvable --head, an unresolvable --since tag or no repository, tests/delivery_status.py --check --require-rows prints EMPTY and exits 0 in 3 of 3 cells, although its own comment says a ledger that could not be built must not read as one with nothing in it.

gather() runs `git log` through subprocess.run without check and reads only stdout, so exit 128 gives no commits, no merges and verdict EMPTY; main() reaches its UNREADABLE branch only on an exception. tools/release/stamp.py runs this script with --require-rows as its disposition gate.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s8/delivery_gate.py`: 3 cells
- Perturbation: `git log` with a non-zero exit raises (check=True semantics), patched in memory (--perturb): 0
- Fix: Check the exit status of the `git log` and `git describe` reads in gather(); the existing UNREADABLE branch then answers exit 2.


### D5-s8-02 (low, bug): cycle_lane.py's real_yields floor counts 0 multi-start starts; the documented floor would be red

tests/cycle_lane.py counts 0 of 34 descent starts on winter/1z/space, so the lane passes with 8 real pauses against floor 6; counted as its docstring says, the floor is 13 and the lane would fail.

instrument() counts a start only when the caller of _lbfgsb_run is named _multi_start_minimize. Starts are run by _Descents.run, so the count is always 0 and the floor is restarts minus multi-starts. Production pauses once per restart and not once per start, so the docstring describes a floor neither side meets.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s8/cycle_starts.py`: 0 starts counted
- Perturbation: _Descents.run carries the co_name the counter asks for, in memory (--perturb); the cycle floor goes 6 to 13: 34
- Fix: Either count starts at _Descents.run and settle the floor against the pauses production makes, or drop the start term from the code and the docstring.


### D5-s8-03 (low, bug): coverage_ratchet's pragma cap misses 3 spellings coverage.py excludes; its comment says the patterns match

3 of 5 pragma spellings that the pinned coverage==7.18.0 takes out of the denominator are not counted by tests/coverage_ratchet.py:PRAGMA, e.g. '# pragma no cover', though its comment calls the pattern coverage.py's own default.

PRAGMA requires the colon and at most one space inside "no cover"; coverage.py makes the colon optional and takes any spacing. A statement marked with such a spelling leaves the coverage denominator while the cap on pragmas, which exists to close that escape, does not move.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s8/pragma_pattern.py`: 3 spellings
- Perturbation: PRAGMA takes coverage.py's own default pattern, in memory (--perturb): 0
- Fix: Use coverage.py's pragma pattern of the pinned version in PRAGMA.


### D5-s8-04 (low, hygiene): tests/card.mjs: 53 of 1104 comment units contradict the code (C1/C2)

53 of 1104 comment units of tests/card.mjs state something the baseline's code contradicts, e.g. line 53: "the link census at the end of this file records through it".

The code under or behind the comment changed (or the comment was written for a plan or a pre-fix state) and the sentence stayed. Each unit, its quoted words and the contradicting line are in false.json. Resembles D5-s8-05, which names other units or paths.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s8/ledger_m4.py --file tests/card.mjs`: 53 units
- Perturbation: the contradicted words of tests/card.mjs's units are cut in memory (--perturb tests/card.mjs): 0
- Fix: Correct or delete the quoted words in the listed units; comments and docstrings only.

- tests/card.mjs:53 "the link census at the end of this file records through it": 'the link census at the end of this file records through it': the census block closes at tests/card.mjs:15759 and some 5000 lines of other checks follow it.
- tests/card.mjs:460 "the link census at the end of the file wraps each member of the graph with a recorder": 'the link census at the end of the file wraps each member of the graph with a recorder': the census ends at tests/card.mjs:15759 of 21057 and wraps nothing there; it sets navHook.record for members instrumented at lines 93-139.
- tests/card.mjs:1333 "a click anywhere in the panel reaches the card handler and collapses the dialog": 'a click anywhere in the panel reaches the card handler and collapses the dialog': the card handler only calls dialog.open(), which returns when already expanded (card.js:23451, 16626); only a backdrop or close-button click closes it.
- tests/card.mjs:1770 "The gap between the price axis and the left-hand value axes (price excluded from solar, all drawn on `side: "left"`) share a fixed gap": 'The gap between the price axis and the left-hand value axes (price excluded from solar, all drawn on `side: "left"`) share a fixed gap': there is one value axis per panel, stacked, and solar has no axis or title (card.js:6616-6631).
- tests/card.mjs:1790 "with solar hidden this stops testing the two-axis case": '`_hidden` is persisted ... with solar hidden this stops testing the two-axis case': the field is Legend.hidden (card.js:13832) and solar has no axis since the three-panel split.
- tests/card.mjs:1868 "its ceiling is one the dialog's 1700 px width cap can actually reach": 'its ceiling is one the dialog's 1700 px width cap can actually reach': 1700 x 0.0105 = 17.85 px, below DIALOG_FONT_PX_MAX 18 (card.js:7043-7045); the check allows 0.2 short.
- tests/card.mjs:2062 "the authored 92-unit left margin": 'the authored 92-unit left margin': MARGIN.left is 52 (card.js:6618).
- tests/card.mjs:2203 "Every setting the panel shows is changed, so every one it may send is sent": 'Every setting the panel shows is changed, so every one it may send is sent': only day start, first window start, comfort and DHW minimum change; the day end and quiet settings are untouched and not sent (lines 2204-2208).
- tests/card.mjs:2649 "never taps past x=651 on a 900-wide stub chart": 'never taps past x=651 on a 900-wide stub chart': with MARGIN.left 52 the frozen fixture's hi-60000 maps to about x=672 (plotR 880); 651 matches the former 92-unit margin.
- tests/card.mjs:2797 "The forecast's `t` is local wall time with no offset, as the sensor publishes it": 'The forecast's `t` is local wall time with no offset, as the sensor publishes it': the sensor publishes ts.isoformat() of a timezone-aware anchor, so real timestamps carry an offset (published_plan.py:115, plan_step.py:50-54).
- tests/card.mjs:2958 "sending [] would switch hot water off until midnight": 'sending [] would switch hot water off until midnight': an override lasts MANUAL_PLAN_WINDOW_HOURS = 20 from when it is applied (const.py:1836, manual_plan.py), not until midnight.
- tests/card.mjs:3524 "there is no recorded history to scroll back into": 'there is no recorded history to scroll back into': the card extends leftBound with a history source's historyLeft (card.js ViewWindow.apply), so the view can pan before the plan start.
- tests/card.mjs:3646 "or _scaleDialogFont skips the write": 'or _scaleDialogFont skips the write': no such function exists; the method is ExpandedDialog.scaleFont, with resetFontMemo.
- tests/card.mjs:4116 "with a valve BOTH floor boxes hang off the mixing valve": 'with a valve BOTH floor boxes hang off the mixing valve' and the slab-from-tank drawing is 'unmodelled': layout valve_upper_direct_slab feeds the lower zone from buffer_tank (topology.py:952-959).
- tests/card.mjs:4788 "the two slots the advisor rows below act on": 'the two slots the advisor rows below act on': advTopo declares four slots (indoor, lower floor, buffer tank, outdoor).
- tests/card.mjs:5016 "An advisor that is off by default is offered, never read: tests/entities.py refuses a card read of one": 'An advisor that is off by default is offered, never read: tests/entities.py refuses a card read of one': the card reads the off-by-default wood-burn and frequency advisor entities (card.js ADVISOR_OPT_IN.on), and entities.py scans only full ids and HEADLINE_SUFFIXES (entities.py:15346-15361), so it does not refuse a suffix read
- tests/card.mjs:5480 "only a key -- never a free-form graph -- is ever saved": 'only a key -- never a free-form graph -- is ever saved': the editor saves the layout key and the box positions (card.js LayoutEditor.save).
- tests/card.mjs:5578 "from `_layoutBoxes`": 'from `_layoutBoxes`': no such member exists; boxes come from layoutEditor.boxes.
- tests/card.mjs:5691 "Only the key travels": 'Only the key travels': the save call also sends positions, which the check below requires.
- tests/card.mjs:5942 "the layout editor has no keyboard route -- removing a pipe, drawing a pipe and moving a box are all pointer-only": 'the layout editor has no keyboard route -- removing a pipe, drawing a pipe and moving a box are all pointer-only': onKeyDown does all three (card.js LayoutEditor).
- tests/card.mjs:7872 "no stroke lands anywhere on a card but its outline and its header rule": 'no stroke lands anywhere on a card but its outline and its header rule': cards also draw the corner type badge disc and glyph (card.js:9107)
- tests/card.mjs:8056 "level only when its two boxes have equal heights AND equal tops": 'The five orientations' and 'level only when its two boxes have equal heights AND equal tops': six cases are listed (card.mjs:8102-8111) and flatCard levels by equal centres, yB = 100 + a.h/2 - b.h/2 (8085)
- tests/card.mjs:8236 "the margin is 14 units on both sides": 'against contour walls at x and x+w' and 'the margin is 14 units on both sides': the card border is the rect at x..x+colW and text is inset SETUP_PAD=16, so the margin is 16 (card.js:7071,9121,9125)
- tests/card.mjs:8461 "only the LABEL is ever ellipsized": 'only the LABEL is ever ellipsized': the label wraps and the VALUE is ellipsized when no spelling fits (card.js:7338-7340)
- tests/card.mjs:8483 "Every spelling of the fallback the card can actually produce": 'in both languages' / 'Every spelling of the fallback the card can actually produce': STRINGS has en, sv, de, fi, nb and da, each with its own setup.source_weather
- tests/card.mjs:8536 "the longest fallback the card can write": 'the longest fallback the card can write': the German 'Wettervorhersage' spelling measures wider (177 vs 170 units by setupTextW) than 'weather forecast'
- tests/card.mjs:8856 "past the cap alphabetically": 'past the cap alphabetically': the searched 'sensor.example' sorts before the 400 'sensor.zz_probe_*' ids, so it is inside the first 200
- tests/card.mjs:8979 "Focus goes back to the row only when the keyboard sent it there": 'Focus goes back to the row only when the keyboard sent it there': the Escape handler calls restoreFocus(key) unconditionally, also for a mouse-opened picker (card.js onEscape); only Cancel checks viaKeyboard
- tests/card.mjs:9738 "The id is scoped to the legend COPY (card-/dlg-)": 'The id is scoped to the legend COPY (card-/dlg-)': the only legend rendered passes "dlg-" (card.js:23054); there is no card- copy
- tests/card.mjs:9764 "The legend chip carries the explanation": 'The legend chip carries the explanation': the band's explanation is a separate p.legend-note under the chips, not in the chip or its title (card.js:13957-13978)
- tests/card.mjs:9788 "the explanatory sentence that follows legitimately contains them again": 'the explanatory sentence that follows legitimately contains them again': a title with extras is legend.multi_trace_title, ending 'Hover the chart to read each trace.', with no band note
- tests/card.mjs:9884 "This branch draws one chip per named trace": 'This branch draws one chip per named trace': the card draws one chip per series and names the extras in its title (card.js:13955-13970)
- tests/card.mjs:9935 "both dictionaries carry the new keys, or the band is explained to half the users only": 'both dictionaries carry the new keys, or the band is explained to half the users only': STRINGS has six languages (en, sv, de, fi, nb, da)
- tests/card.mjs:10277 "`_onWhatIfInput` writes one number into the memoised draft and schedules `_runWhatIf`": "`_onWhatIfInput` writes one number into the memoised draft and schedules `_runWhatIf`" validating the "20:00-24:00" seed: neither method exists (they are onInput and run(), card.js:18476-18501), and rows are now seeded through endOfDayAsMidnight (card.js:7706-7707), so the draft no longer holds 24:00.
- tests/card.mjs:11764 "that is the live bug: set_away is called and the signature ignores the switch": The comment says "that is the live bug: set_away is called and the signature ignores the switch": the card's _signature includes plan.awaySignature() (card.js:22895), which hashes the away switch state (card.js:11146-11154).
- tests/card.mjs:13394 "env_drift.py runs `inherited_claims_error` against the CARD claim file gated on this same predicate": "env_drift.py runs `inherited_claims_error` against the CARD claim file gated on this same predicate" (the union): env_drift gates the card file on moves_card_claimable only (env_drift.py:2464, 2525-2527).
- tests/card.mjs:13989 "slot/action bands at 35%": "slot/action bands at 35%": the step-bar slot series are 0.35 (card.js:13329) but the actioned band is drawn at fill-opacity="0.3" (card.js:12933).
- tests/card.mjs:14158 "in every shipped language": "in every shipped language": the test maps only ["en", "sv", "de"] (tests/card.mjs:14165) while STRINGS also ships fi, nb and da.
- tests/card.mjs:14269 "the lower floor only once learned": "the lower floor only once learned": the row is also drawn when unlearned if learner_progress has a lower phase (`lf.learned || lower`, card.js:15725).
- tests/card.mjs:14411 "has words in both languages": "has words in both languages": the card ships six STRINGS tables and the loop below checks each (tests/card.mjs:14429).
- tests/card.mjs:14425 "read from both tables directly": "read from both tables directly": the loop is over Object.keys(strings), six tables (tests/card.mjs:14429).
- tests/card.mjs:14551 "in both languages": "in both languages": the hover loop runs NO_DATA for en, sv, de, fi, nb and da (tests/card.mjs:14572-14578).
- tests/card.mjs:14677 "has words in both languages": "has words in both languages": the loop covers every STRINGS language, six of them (tests/card.mjs:14681).
- tests/card.mjs:14687 "heat metered, estimated inputs, the COP sensor, and a watched COP": "heat metered, estimated inputs, the COP sensor, and a watched COP": the row set has no watched-COP row; its last row is `unwatched: { watched_buckets: 0, cop_refusal: "duty_floor" }` (tests/card.mjs:14702).
- tests/card.mjs:14788 "never fetchWithAuth/blob:": "never fetchWithAuth/blob:": downloadDiagnostics calls hass.fetchWithAuth(endpoint) before signing (card.js downloadDiagnostics) and the check asserts fetched[0] is that endpoint (tests/card.mjs:14804).
- tests/card.mjs:15077 "whose two branches no other scenario renders": "whose two branches no other scenario renders": the R9-UX-9 scenarios render the feedback row through fbStates and press dismiss_feedback (tests/card.mjs:5398-5416).
- tests/card.mjs:16014 "Every new string in every card language": "Every new string in every card language": only en, sv and de are compared (tests/card.mjs:16017); fi, nb and da are not.
- tests/card.mjs:18100 "the geometry reads the plant and the template only": 'the geometry reads the plant and the template only': processGeometry and processLabelBoxes also read the current language's strings (processModeWidth(), L("process.to_taps"), L(k)), card.js:19793,20015,20124,20148.
- tests/card.mjs:18113 "3-way mixing_valve and slab_shunt match processPlace port triangles and labels": '3-way mixing_valve and slab_shunt match processPlace port triangles and labels': only mixing_valve on a single_tank_valve cell is checked here (card.mjs:18138-18145); slab_shunt is not.
- tests/card.mjs:18211 "11 ramp samples per theme against --hpo-surface": '11 ramp samples per theme against --hpo-surface': surf is computed from toks["--hpo-plot"] (card.mjs:18220).
- tests/card.mjs:18780 "over the cells, each run state and the alerts": 'over the cells, each run state and the alerts': the loop draws only PV_RUN.none, stopped and metered (not power, vvcOff, vvcOn) and sets no alert entity, though the view has alerts (card.js:20269-20275).
- tests/card.mjs:19311 "keeps both 11px lines": 'keeps both 11px lines': .setup-chip-label and .setup-chip-page are var(--hpo-text-xs, 12px) and --hpo-text-xs is 12px (card.js:10134-10141, 9213).
- tests/card.mjs:20931 "Every button of the panel stops its press and reads the open fields before it acts": 'Every button of the panel stops its press and reads the open fields before it acts': onReset only stops and discards the draft without reading fields (card.js:18603), and only four buttons are tested.

### D5-s8-05 (low, hygiene): tests/config_flow_steps.py: 48 of 571 comment units contradict the code (C1/C2)

48 of 571 comment units of tests/config_flow_steps.py state something the baseline's code contradicts, e.g. line 12638: "the one WARNING the dhw branch provokes".

The code under or behind the comment changed (or the comment was written for a plan or a pre-fix state) and the sentence stayed. Each unit, its quoted words and the contradicting line are in false.json. Resembles the D5-k1/k2/k3 entries on test-suite comments, which name a class and no site here.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s8/ledger_m4.py --file tests/config_flow_steps.py`: 48 units
- Perturbation: the contradicted words of tests/config_flow_steps.py's units are cut in memory (--perturb tests/config_flow_steps.py): 0
- Fix: Correct or delete the quoted words in the listed units; comments and docstrings only.

- tests/config_flow_steps.py:12638 "the one WARNING the dhw branch provokes": "the one WARNING the dhw branch provokes": a run with a counting handler on the root logger recorded 1666 WARNING records from five modules; the sink hangs on the root logger and swallows all of them.
- tests/config_flow_steps.py:1 "It breaks the duplicate guard, the token probe": "It breaks the duplicate guard, the token probe, ... grammar" lists five mutations but self_check runs six (the nest no-op too, config_flow_steps.py:6641, "all six mutations"); "29-page OPTIONS flow" is 31 pages and the walk "user -> user_sensors" skips the price_tibber page config_flow.py async_step_user opens.
- tests/config_flow_steps.py:164 "at the defaults the forms themselves pre-fill": "at the defaults the forms themselves pre-fill" is contradicted: DHW_SCREEN_ANSWERS gives set-point 52.0 (config_flow_steps.py:212) where DEFAULT_DHW_SETPOINT is 55.0, and ZONES_ANSWERS 4.0/3.0/0.1 differ from defaults 3.0/8.0/0.5.
- tests/config_flow_steps.py:253 "Valid answers for the 29 options pages": "Valid answers for the 29 options pages" and "One dict per page": the registry holds 31 pages (_OPTION_PAGES) and several, such as rooms, have no dict here.
- tests/config_flow_steps.py:274 "three lines above": "the module import of grid_fee sitting three lines above the .dhw_schedule one": grid_fee is imported at config_flow.py:358, some forty lines above from .dhw_schedule at config_flow.py:400.
- tests/config_flow_steps.py:636 "the 25 options-flow steps. Each row is one of HeatPumpOptimizerOptionsFlow's step methods": "the 25 options-flow steps. Each row is one of HeatPumpOptimizerOptionsFlow's step methods": the class has no async_step_advanced for the opt_advanced row, and it has far more than 25 step methods (rooms, factory_reset, the menu_* steps).
- tests/config_flow_steps.py:706 "Second-screen submit opened the continue-or-finish menu": "Second-screen submit opened the continue-or-finish menu": since the price page split, the menu opens on the third screen's submit (user, then price_tibber/price_sensor, then user_sensors).
- tests/config_flow_steps.py:732 "user: the credential screen. Token verdicts through the real validate": "user: the credential screen. Token verdicts through the real validate": the user page takes no token (name, price source, weather only); the verdicts are shown by price_tibber.
- tests/config_flow_steps.py:1260 "finish-setup-now after the second screen": "finish-setup-now after the second screen": the menu now follows the third screen (user, price page, user_sensors).
- tests/config_flow_steps.py:1723 "Every page is submitted through the handler that really runs": "Every page is submitted through the handler that really runs": the registry page setup_check has no async_step_setup_check call anywhere in this driver, so it is never submitted.
- tests/config_flow_steps.py:1806 "Both seams -- the user step and the options entities page -- now read the entity": "Both seams -- the user step and the options entities page -- now read the entity": async_step_user only dispatches; the read is in async_step_price_sensor (config_flow.py price_entity_error).
- tests/config_flow_steps.py:2283 "six top pages": "six top pages": options_walk shows and submits ten pages (setup_overview, comfort, hot_water, hot_water_tank, hot_water_pumps, building, tuning, grid, grid_fees, away).
- tests/config_flow_steps.py:2429 "grid: the fee and tariff page": "grid: the fee and tariff page": the fees are a separate page, grid_fees (config_flow.py _F("grid_fees", CONF_GRID_FEE_MODE ...)), submitted separately below.
- tests/config_flow_steps.py:2439 "(_omit_unstored_defaults)": "(_omit_unstored_defaults)": the window row is _Computed, so it is not in _ABSENT_FALLBACKS and _omit_unstored_defaults keeps it; _omit_unstored_computed is what drops it.
- tests/config_flow_steps.py:2473 "Six pages in": "Six pages in": by this point ten pages were submitted and the check requires nine saves (updated == 9).
- tests/config_flow_steps.py:2663 "The seven advanced pages": "The seven advanced pages": the function drives eight pages (entities, building, thermal_model, thermal_model_zones, building_preset, solar_pv, learning, heat_curve), and no "advanced" menu exists.
- tests/config_flow_steps.py:3691 "is dead code (#542)": "the arm on learning is dead code (#542)": there is no per-page arm on learning any more; one _field_marker serves every page and learning has no _STORED row.
- tests/config_flow_steps.py:3736 "every other check in this file drives the empty one": "every other check in this file drives the empty one": entity_clear_survives_the_flow_manager seeds stored values and renders the stored arm (config_flow_steps.py:3873).
- tests/config_flow_steps.py:3804 "the one post a browser never sends is the only one ever tested": "every other check in this file skips" the submit path and "the one post a browser never sends is the only one ever tested": other checks now pass posts through data_schema (config_flow_steps.py:5302, 7657, 7763).
- tests/config_flow_steps.py:3943 "the path every other check takes: no schema call at all": "the path every other check takes: no schema call at all": other checks do call data_schema on the post before the step (config_flow_steps.py:5302, 7657, 7763).
- tests/config_flow_steps.py:4236 "Every per-page validation error": "Every per-page validation error": the function probes only comfort, hot_water, thermal_model and the grid pages; flow_target_needs_two_zone and other building errors are not in it.
- tests/config_flow_steps.py:4239 "the comfort band, one rule at a time": "the comfort band, one rule at a time": only one rule, min_above_target, is probed here.
- tests/config_flow_steps.py:4432 "it is not written at all (_omit_unstored_defaults)": "it is not written at all (_omit_unstored_defaults)": the window row is _Computed, excluded from _ABSENT_FALLBACKS, so _omit_unstored_defaults keeps it; _omit_unstored_computed drops it.
- tests/config_flow_steps.py:4465 "empty-group guard": "One branch here is NOT covered: _page_schema's empty-group guard": _page_schema has no empty-group guard in this tree; it was removed.
- tests/config_flow_steps.py:4477 "reads as undefaulted there": "schema_default reads marker.default; a suggested value ... reads as undefaulted there": schema_default falls back to description["suggested_value"] (config_flow_steps.py:5450 onwards).
- tests/config_flow_steps.py:5407 "two arms differ only in whether a default is attached": "two arms differ only in whether a default is attached" and "Every walk above starts from an entry with no options": the stored arm attaches a suggested_value, never a default (config_flow.py:968), and walks above seed options (tests/config_flow_steps.py:5395).
- tests/config_flow_steps.py:5476 "Every page re-rendered over stored values": "Every page re-rendered over stored values": the loop iterates only the six pages of SEEDED_ENTITIES (tests/config_flow_steps.py:5482).
- tests/config_flow_steps.py:5641 "Every list below is DERIVED": "Every list below is DERIVED": WIDE_PAGES below is a hand-written page list (tests/config_flow_steps.py:6050).
- tests/config_flow_steps.py:5658 "without it eight of the building page's fields never render": "without it eight of the building page's fields never render": the wood toggle alone reveals 14 fields and the hybrid toggle 7, more with the room-source kinds.
- tests/config_flow_steps.py:5774 "the two checks after the loop hold it to being transient": "the two checks after the loop hold it to being transient": the transient checks run before the page loop (tests/config_flow_steps.py:5813-5831; loop at 5836).
- tests/config_flow_steps.py:6966 "three surfaces, one secret": "three surfaces, one secret": only two surfaces render the token; the check asserts the options page omits it (tests/config_flow_steps.py:6996).
- tests/config_flow_steps.py:7127 "diagnostics.py echoes the stored entry verbatim": "diagnostics.py echoes the stored entry verbatim": it redacts the token, name, location and away entities (diagnostics.py:116, 180).
- tests/config_flow_steps.py:7620 "Submit every options page untouched": "Submit every options page untouched": setup_overview is skipped (tests/config_flow_steps.py:7631).
- tests/config_flow_steps.py:8546 "With the switch off the wizard is the merge base's, page for page: nothing new renders": "With the switch off the wizard is the merge base's, page for page: nothing new renders": the quick-setup path opens device_prefill whatever the switch says (config_flow.py:3083-3085).
- tests/config_flow_steps.py:8559 "A hass holding the G7b fixture device, its states, and one entry": "A hass holding the G7b fixture device, its states, and one entry": an entry is added only when options is given, and the default call holds none (tests/config_flow_steps.py:8574, 9008).
- tests/config_flow_steps.py:8714 "The fix is a page on the options top menu": "The fix is a page on the options top menu": quick_setup is listed under System overview & setup (config_flow.py:1508) and the test asserts it is not on the top menu.
- tests/config_flow_steps.py:8817 "an untouched submit re-derives the entry": "an untouched submit re-derives the entry": reanswer returns None before derive is ever called (quick_setup.py:270-272), so nothing is re-derived.
- tests/config_flow_steps.py:8963 "its own page on the first menu": "its own page on the first menu": modbus_prefill is registered under menu_overview_setup, a submenu, not the first (init) menu (config_flow.py:1509).
- tests/config_flow_steps.py:9067 "its navigation being always finish_setup": "its navigation being always finish_setup": after the device page the wizard goes to quick_setup when _quick_path is set, else finish_setup (config_flow.py _after_device_page).
- tests/config_flow_steps.py:9113 "an unchanged submit stores nothing of the pre-fill": "an unchanged submit stores nothing of the pre-fill": only values equal to a default are dropped, so the suggested entity ids and the 50.0 set-point (default 55.0) would be stored; the check below submits an empty post, not an unchanged one.
- tests/config_flow_steps.py:9571 "The preview renders six suggested fields plus the after-save choice": "The preview renders six suggested fields plus the after-save choice": the wizard preview is _prefill_fields without _options_schema and this file checks it has no after-save choice (config_flow_steps.py:9080).
- tests/config_flow_steps.py:9804 "the options twin, which ships the nine texts": "the options twin, which ships the nine texts": the walk covers the universe of hot_water, plant and _NAMED fields, which is 16 fields.
- tests/config_flow_steps.py:9901 "finishing quick setup lands on the menu that offers it again": "finishing quick setup lands on the menu that offers it again": finish_setup drops the quick_setup entry once the building structure is answered (config_flow.py async_step_finish_setup).
- tests/config_flow_steps.py:10096 "every validating options page runs ``_page``'s one sequence": "every validating options page runs _page's one sequence": async_step_modbus_prefill is an options page with its own validation (_prefill_errors) and never calls _page.
- tests/config_flow_steps.py:10269 "The page writes that default before ``_page`` lifts any section": "The page writes that default before _page lifts any section": _page flattens first, calling _store_emptied(_flatten_section_input(user_input), ...), which writes the emptied default into the already lifted dict.
- tests/config_flow_steps.py:10355 "The data-only set is derived from the forms, never carried: a new options row": "The data-only set is derived from the forms, never carried: a new options row ... moves that key to options": DATA_ONLY is a literal frozenset in entry_config.py:629; only the test derives a set to compare with it.
- tests/config_flow_steps.py:10623 "presets.grade passes the stored configuration as the answers": "presets.grade passes the stored configuration as the answers": presets.py has no grade function; the callers are house_grade and setup_floors.
- tests/config_flow_steps.py:11667 "persists decline & clears offer placeholder": "persists decline & clears offer placeholder": the options step only saves the declined flags; it clears no placeholder or offer issue (that is done in repairs.py).

### D5-s8-06 (low, hygiene): tests/closure.py: 26 of 380 comment units contradict the code (C1/C2)

26 of 380 comment units of tests/closure.py state something the baseline's code contradicts, e.g. line 2: "[--out-dir DIR]".

The code under or behind the comment changed (or the comment was written for a plan or a pre-fix state) and the sentence stayed. Each unit, its quoted words and the contradicting line are in false.json. Resembles D5-s8-03, which names other units or paths.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s8/ledger_m4.py --file tests/closure.py`: 27 units (1 of them already known: D5-s8-03)
- Perturbation: the contradicted words of tests/closure.py's units are cut in memory (--perturb tests/closure.py): 0
- Fix: Correct or delete the quoted words in the listed units; comments and docstrings only.

- tests/closure.py:2 "[--out-dir DIR]": "records ... every compile/exec of a file" is contradicted: the hook does `pass` for compile/exec (tests/closure.py:1466-1467); also "lane-plan ... [--out-dir DIR]" shows it optional but it is required=True (tests/closure.py:5694).
- tests/closure.py:112 "which strace on main will grow with dom_stub.mjs next run": "which strace on main will grow with dom_stub.mjs next run" is stale: the committed card.mjs closure already lists tests/dom_stub.mjs (tests/closures.json).
- tests/closure.py:184 "Each has its own CI job, which is never scoped and runs on every pull request": "Each has its own CI job, which is never scoped and runs on every pull request" is contradicted: coverage measures the closure.py select plan and is skipped on coverage_skip (.github/workflows/tests.yml:869-880), and coverage-ratchet skips when coverage is skipped.
- tests/closure.py:228 "which is never scoped": "--check and --self-test run in governance's instrument-self-tests, which is never scoped" is contradicted: that step runs only if steps.scope.outputs.throwaway-git-helper is true and the job is conditional (.github/workflows/governance.yml).
- tests/closure.py:302 "the nightly's `case_select.py underscoped` read": "Only `case_select.plan` reads it" and "the nightly's `case_select.py underscoped` read" are contradicted: tools/ci/nightly_gate.py:347 also reads tests/case_closures.json, and no workflow runs `underscoped`.
- tests/closure.py:312 "No gate script reads it": "No gate script reads it" is contradicted: tests/entities.py reads the committed record (tests/closures.json lists it for entities.py; INERT_EXCEPT names it, tests/closure.py:1159).
- tests/closure.py:437 "nothing in this gate opens it": "nothing in this gate opens it" is contradicted: tests/closures.json records .github/CODEOWNERS under inert_reads for tests/entities.py.
- tests/closure.py:454 "`recorded_table` is the one reader": "`recorded_table` is the one reader" is contradicted: recorded_table_at reads the same files through git ls-tree/show (tests/closure.py:2080-2096) and tools/ci/shards.py uses it.
- tests/closure.py:495 "File `tests.yml` ALONE, not the whole directory": "File `tests.yml` ALONE, not the whole directory" is contradicted: GATE_FILES also lists ci.yml, gate-sweep.yml and nightly.yml (tests/closure.py:509,512,521).
- tests/closure.py:505 "PR 0 lands it as an inert `workflow_dispatch` stub": "PR 0 lands it as an inert `workflow_dispatch` stub" is stale: ci.yml is the live umbrella triggered on pull_request (.github/workflows/ci.yml:31).
- tests/closure.py:572 "preflight.sh is the exception": "preflight.sh is the exception" to the tools/audit/ prefix and "policy_lint.mjs" under `.claude/workflows/` are stale: the excepted file is tools/pr/preflight.sh (tests/closure.py:600) and policy_lint.mjs is in tools/policy/ (:925).
- tests/closure.py:793 "a reader doc like the four above": "a reader doc like the four above" is a wrong count: the block above lists five reader docs, dashboard-card, ecl110, heat-curve, how-it-works and setup (tests/closure.py:788-792).
- tests/closure.py:802 "the page's images are only stat()ed by that arm": "the page's images are only stat()ed by that arm ... so they stay under the docs/ prefix" is contradicted: the page's PNGs are excepted from docs/ right below (tests/closure.py:814-823).
- tests/closure.py:978 "The `.json` artifact is under the `.claude/` prefix": "The `.json` artifact is under the `.claude/` prefix" is contradicted: cfr_exclusions.json is dev/governance/config/cfr_exclusions.json (tests/closure.py:989).
- tests/closure.py:1011 "carry-201 commands this one": "carry-201 commands this one" is stale: dev/programme/carries/ holds no carry-201.json (only carry-3529 and carry-3885).
- tests/closure.py:1098 "tests/harness_headers.py imports repo_root.py": "tests/harness_headers.py imports repo_root.py" and "_is_header_corpus (five)" are contradicted: harness_headers reads it with read_text (tests/harness_headers.py:426-427) and the predicate requires six or four parts (tests/closure.py:1196,1201).
- tests/closure.py:2199 "The merge fast path (`tools/audit/merge_fastpath.py`) must know which INERT files such a script actually opened": "The merge fast path (`tools/audit/merge_fastpath.py`) must know which INERT files such a script actually opened": merge_fastpath.py never reads inert_reads (its ask-step is retired; it only classifies files for merge_train.py).
- tests/closure.py:2421 "``_apply_house_heat_loss_scale``": "a test file defining its own `_apply_house_heat_loss_scale` is exactly as bad": no production symbol has that name (the method is _apply_house_scale, thermal_learning.py:822, and methods are not top-level), so production_names never lists it.
- tests/closure.py:2563 "The merge fast path then believes a script reads a file that cannot change": "The merge fast path then believes a script reads a file that cannot change": merge_fastpath.py does not read inert_reads at all.
- tests/closure.py:2619 "The INERT reads the merge fast path trusts": "The INERT reads the merge fast path trusts": merge_fastpath.py does not read inert_reads.
- tests/closure.py:2951 "Quiet is true only where that check PASSED": "Quiet is true only where that check PASSED" and "any other failure (INERT READS, PHANTOM...) is not the bot's to repair": a missing check.txt is also quiet (lines is None, closure.py:2959) and INERT READS is a failure this function repairs (2950).
- tests/closure.py:2963 "Past this line UNDER-SCOPED was printed": "Past this line UNDER-SCOPED was printed": the guard above also lets an INERT READS UNDER-APPROXIMATED output with no UNDER-SCOPED through (tests/closure.py:2950).
- tests/closure.py:4658 "the arm that prevents the merge fast path from treating a read INERT file as unread": "the arm that prevents the merge fast path from treating a read INERT file as unread": merge_fastpath.py does not read inert_reads.
- tests/closure.py:5070 "a stub planner that derives its roster the way the real one does: from the tree": "a stub planner that derives its roster the way the real one does: from the tree": the stub prints a hard-coded tests/q1.py, q2.py, q3.py into scripts.txt (tests/closure.py:5141-5142).
- tests/closure.py:5363 "Two branches re-record the same script, both inside the band": "Two branches re-record the same script, both inside the band": branch b records 450.0 against 200.0, outside the 2x band, and is pinned as outside-band (tests/closure.py:5368-5371).
- tests/closure.py:5590 "so the table is in its layout and check() reaches the phantom test rather than refusing the order": "so the table is in its layout and check() reaches the phantom test rather than refusing the order": check() runs the phantom test (line 2584) before layout_errors (2704), so order could never stop it reaching it.

### D5-s8-07 (low, hygiene): tests/mutation_table.py: 21 of 246 comment units contradict the code (C1/C2)

21 of 246 comment units of tests/mutation_table.py state something the baseline's code contradicts, e.g. line 3948: "a green one kills under any baseline".

The code under or behind the comment changed (or the comment was written for a plan or a pre-fix state) and the sentence stayed. Each unit, its quoted words and the contradicting line are in false.json. Resembles the D5-k1/k2/k3 entries on test-suite comments, which name a class and no site here.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s8/ledger_m4.py --file tests/mutation_table.py`: 21 units
- Perturbation: the contradicted words of tests/mutation_table.py's units are cut in memory (--perturb tests/mutation_table.py): 0
- Fix: Correct or delete the quoted words in the listed units; comments and docstrings only.

- tests/mutation_table.py:3948 "a green one kills under any baseline": "a green one kills under any baseline" is contradicted: killed() returns run.rc != 0 and ..., and LazyBaselines.killed returns False for rc == 0 (tests/mutation_table.py:4150), so a green run never kills.
- tests/mutation_table.py:3971 "need the pair there": "--pin-killed and --drain both need the pair there [pull-request scope]" is contradicted: main() refuses --drain unless --scope full (tests/mutation_table.py:4466), the scope that drops the pair.
- tests/mutation_table.py:4035 "it holds one script's wall-clock seconds in the 3-worker pool": "it holds one script's wall-clock seconds in the 3-worker pool" is contradicted: write_pool_seconds stores every script's seconds, and the saved measurement comes from the --make-plan job run with --jobs 4 (.github/workflows/nightly.yml:305).
- tests/mutation_table.py:4044 "The pool cost is what the 3-worker lane actually pays": "The pool cost is what the 3-worker lane actually pays" is contradicted: the measurement the cache saves is the --make-plan job's, run with --jobs 4 (.github/workflows/nightly.yml:305).
- tests/mutation_table.py:4072 "One script's seconds": "in the canonical layout closure.write_closures uses for the solo table" and "One script's seconds" are stale: solo recordings are per-script files written by closure.write_recorded, and this payload holds all scripts.
- tests/mutation_table.py:4252 "a solo recording": "this lane bounds it by TIMEOUT_SCALE x a solo recording" is contradicted: the bound is driver_timeout(args.timeout, seed_pool_seconds(recorded, prior pool)), the larger of solo and pool cost with a --timeout floor (tests/mutation_table.py:4823,4834).
- tests/mutation_table.py:2 "Every run also drives one comment-only edit through every driver in play": "The budget carries two caps" and "committed nowhere": a third committed cap max_unpinned_sites exists (tests/mutation_table.py:927, tests/mutation_budgets.json:42); also "Every run also drives one comment-only edit through every driver in play" is untrue for lazy drivers under --scope changed, whose null control runs only after
- tests/mutation_table.py:112 "the three drivers that keep their own counter": "the three drivers that keep their own counter": more than three recorded drivers count and print FAIL themselves (frontend.py:30, deployment_shape.py:107, edge.py:58, open_meteo.py:106, solar_alignment.py:48, typing_ruler.py:185, structure.py:5015).
- tests/mutation_table.py:205 "assistant.py:228,234,240": "ast.Assert (22 total, 19 dark ... assistant.py:228,234,240 ... replay_doc.py:442)": the package now has 28 asserts, assistant.py asserts sit at lines 237,240,243,246,252 and replay_doc.py at 445.
- tests/mutation_table.py:822 "the completeness check refuses when the ledger disagrees with the inventory in either direction": "the completeness check refuses when the ledger disagrees with the inventory in either direction": completeness_problems only refuses dispositions naming no site.
- tests/mutation_table.py:839 "`rglob` sorts the files": "rglob sorts the files": rglob does not sort; the order comes from the sorted() wrapped around it (tests/mutation_table.py:847).
- tests/mutation_table.py:1500 "Three shapes": "Three shapes": ledger_form_problems checks four, also refusing keys that are neither line keys nor FILE:SCOPE KIND DIGEST (tests/mutation_table.py:1515).
- tests/mutation_table.py:1595 "{anchor: {"old", "run", "head"}}": "{anchor: {\"old\", \"run\", \"head\"}}": record_survivors also writes a "since" key (tests/mutation_table.py:1635) and rows may carry an owner.
- tests/mutation_table.py:2308 "Only files whose bytes change are written": "Only files whose bytes change are written": the caps file is rewritten unconditionally (tests/mutation_table.py:2328), and any file under the row directory not wanted is unlinked, not only departed rows.
- tests/mutation_table.py:2347 "The fix for every one is `--normalize`": "The fix for every one is `--normalize`": an anchor recorded in both maps survives --normalize, which rewrites each map separately and dedupes nothing across them.
- tests/mutation_table.py:2464 "Every way the ledger and the deterministic inventory disagree. Two directions": "Every way the ledger and the deterministic inventory disagree. Two directions": only stale dispositions (and an empty inventory) are refused; a site with no disposition is not checked here.
- tests/mutation_table.py:2485 "This grader is a single standard-library file on purpose": "This grader is a single standard-library file on purpose": it imports tests/closure.py, loads tools/audit/check_scopes.py and imports roster_lib.
- tests/mutation_table.py:2632 "(exit status, failed-check count, seconds, stdout, stderr)": "(exit status, failed-check count, seconds, stdout, stderr)": the returned ScriptRun has a sixth field, timed_out.
- tests/mutation_table.py:3042 "or a count that does not add up either way": "or a count that does not add up either way": reach_problems refuses only recorded < started; extra records are accepted.
- tests/mutation_table.py:3079 "`H` an executed line, `R` a source read, `F`": "`H` an executed line, `R` a source read, `F` ..., `U` ..., `C` a counted one" as the records: the hook also writes an `S` record per process start, which collect() counts.
- tests/mutation_table.py:3704 "900 s sits between the two drivers over it (features.py, entities.py) and the next shared one by `recorded_seconds` (boost_drift_replay.py)": "900 s sits between the two drivers over it (features.py, entities.py) and the next shared one by `recorded_seconds` (boost_drift_replay.py)": recordings now put features_plan.py (1891 s) and features_model.py (1331 s) over 900 s, and boost_drift_replay.py at 341 s.

### D5-s8-08 (low, hygiene): tests/doc_claims.py: 14 of 277 comment units contradict the code (C1/C2)

14 of 277 comment units of tests/doc_claims.py state something the baseline's code contradicts, e.g. line 104: "CONF_ECL110_*_TOPIC, "", str)".

The code under or behind the comment changed (or the comment was written for a plan or a pre-fix state) and the sentence stayed. Each unit, its quoted words and the contradicting line are in false.json. Resembles D5-s8-04, which names other units or paths.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s8/ledger_m4.py --file tests/doc_claims.py`: 17 units (3 of them already known: D5-s8-04)
- Perturbation: the contradicted words of tests/doc_claims.py's units are cut in memory (--perturb tests/doc_claims.py): 0
- Fix: Correct or delete the quoted words in the listed units; comments and docstrings only.

- tests/doc_claims.py:104 "CONF_ECL110_*_TOPIC, "", str)": "_F(\"heat_curve\", CONF_ECL110_*_TOPIC, \"\", str)": the rows pass _Suggested("", "") as default (config_flow.py:1880-1882), not "".
- tests/doc_claims.py:135 "{self._attr_translation_key}": "object_id = f\"<prefix>_{self._attr_translation_key}\"": the base rule is f"heat_pump_optimizer_{lead}{translation_key}" with a local (entity.py:431).
- tests/doc_claims.py:1079 "The six DHW entities gated on has_hot_water() alone (no separate probe)": "The six DHW entities gated on has_hot_water() alone (no separate probe)": the DHW Boost and Block DHW switches use the same mixin with no probe slot, so at least eight are (switch.py:225,247).
- tests/doc_claims.py:1210 "What the arms above cannot see. Each of them": "What the arms above cannot see. Each of them ... check_service_fields reads": check_service_fields is defined and run below this comment (tests/doc_claims.py:2345).
- tests/doc_claims.py:1319 "This predicate is the one entities.py's #939 derived figures use": "This predicate is the one entities.py's #939 derived figures use": entities.py's _arch_toplevel skips `if TYPE_CHECKING:` blocks (tests/entities.py:1242-1243); this one descends into every if.
- tests/doc_claims.py:1355 "the helper the F8.3 arm above uses": "the helper the F8.3 arm above uses": registered_service_fields and the F8.3 arms are below (tests/doc_claims.py:2302).
- tests/doc_claims.py:1552 "planted in both documents that state it": "planted in both documents that state it": four documents state an options-page count (README.md:885, architecture.md:124 too); only configuration.md and setup.md use the replaced phrase.
- tests/doc_claims.py:1571 "README.md is the one document stating the editable-page and named-field shapes": "README.md is the one document stating the editable-page and named-field shapes": no shape reads an editable-page count; _PROSE_COUNT_SHAPES has none (tests/doc_claims.py:1249-1289).
- tests/doc_claims.py:1605 "through the next rule's key": "through the next rule's key": the lookahead stops before the next key and does not include it (tests/doc_claims.py:1606).
- tests/doc_claims.py:1914 "Hold all three censuses": "Hold all three censuses": it holds four (bare_entry_annotations, untyped_entry_params, untyped_coordinators, exception_raise_census).
- tests/doc_claims.py:2186 "the per-fold step a settled fold takes at a +10 K residual": "the per-fold step a settled fold takes at a +10 K residual": the measured fold is observe(40.0, 40.0), a 0 K residual after settling at +10 K (tests/doc_claims.py:2202).
- tests/doc_claims.py:3504 "The scanned corpus above (README.md and DOCS) plus every top-level docs/*.html, which GitHub Pages serves": "The scanned corpus above (README.md and DOCS) plus every top-level docs/*.html, which GitHub Pages serves": CORPUS also holds the blueprints (line 96), and pages.yml stages only docs/index.html of the top-level html.
- tests/doc_claims.py:5264 "needs the buffer probe (or a combi tank's hot-water probe)": "needs the buffer probe (or a combi tank's hot-water probe)": with only a hot-water probe a combi store reads no lower probe (tank_memory.py:127-128,137), so hp_tank_temp is None; the buffer probe is needed.
- tests/doc_claims.py:5871 "`hours:<field>`": "`hours:<field>`": hours recurses on the rest as a full reference (hours:age:<slot>); a bare field has no kind and would fail (tests/doc_claims.py:5953).

### D5-s8-09 (low, hygiene): tests/replay.py: 13 of 251 comment units contradict the code (C1/C2)

13 of 251 comment units of tests/replay.py state something the baseline's code contradicts, e.g. line 4034: "the thread-local flags below".

The code under or behind the comment changed (or the comment was written for a plan or a pre-fix state) and the sentence stayed. Each unit, its quoted words and the contradicting line are in false.json. Resembles the D5-k1/k2/k3 entries on test-suite comments, which name a class and no site here.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s8/ledger_m4.py --file tests/replay.py`: 13 units
- Perturbation: the contradicted words of tests/replay.py's units are cut in memory (--perturb tests/replay.py): 0
- Fix: Correct or delete the quoted words in the listed units; comments and docstrings only.

- tests/replay.py:4034 "the thread-local flags below": 'the thread-local flags below': the flags are a contextvars.ContextVar, not thread-local (tests/replay.py:4080 flags: ContextVar[dict]).
- tests/replay.py:4108 "(``_replay_step``)": 'a job shipped by name (_replay_step)': no _replay_step exists; the job shipped is thermal_learning.replay_step (coordinator.py:2626, thermal_learning.py:320).
- tests/replay.py:4332 "True when every present doubled arm fired over budget": 'True when every present doubled arm fired over budget': an absent arm makes it False -- if kind not in hots: return False (tests/replay.py:4335-4336), so all three arms must be present.
- tests/replay.py:2 "WHAT IS SUBSTITUTED, and nothing else": 'WHAT IS SUBSTITUTED, and nothing else' lists worker, forecasts and Tibber price, but run_fixture also replaces coord._fetch_solar_forecast (tests/replay.py:3679-3684); also 'three more times' is skipped for install-away (:4464) and replay_reach also fires on tools/replay/install_replay.py (tests/closure.py:3931).
- tests/replay.py:151 "Used only when the real table is not importable": 'Used only when the real table is not importable' is wrong: controls() assigns table = UNITS_FALLBACK unconditionally (tests/replay.py:1520).
- tests/replay.py:484 "Synthetic ``cpu_ratio`` is keyed by runner class, ``COST_CLASS_BUDGETS``": 'Synthetic ``cpu_ratio`` is keyed by runner class, ``COST_CLASS_BUDGETS``' is wrong: every synthetic class entry there is empty and cpu_ratio 2.7082 is flat in COST_BUDGETS (tests/replay.py:605, 646).
- tests/replay.py:609 "median ``ref_ms`` over the fixture's runs in one job": 'median ``ref_ms`` over the fixture's runs in one job' is wrong: draw_rulers and grade_ran pool every run of every fixture in the job (tests/replay.py:1388-1391, 4361).
- tests/replay.py:681 "``from`` is the commit's own time, not its merge's": '``from`` is the commit's own time, not its merge's' is wrong: cuts such as 2c84a85c8c and the LOOP_CREEP_STEPS rows use the merge's time as from (tests/replay.py:707-708, 813-821).
- tests/replay.py:767 "the table's one draw before it on the new rows is main's nightly (job 150873224933)": 'the table's one draw before it on the new rows is main's nightly (job 150873224933)': tests/replay_cost_draws.tsv has no job 150873224933.
- tests/replay.py:2395 "(``export.py``'s TIBBER_* cite the source)": '(``export.py``'s TIBBER_* cite the source)' is wrong: TIBBER_PLATFORM and TIBBER_PRICE_KEY are defined in replay_doc.py:227-228; export.py has no TIBBER_ name.
- tests/replay.py:2672 "``MySQLdb`` (and ``pymysql``) replaced by ``fake``": '``MySQLdb`` (and ``pymysql``) replaced by ``fake``' is wrong: pymysql is always set to None, only MySQLdb gets fake (tests/replay.py:2679-2680).
- tests/replay.py:2710 "on each of its three branches": 'on each of its three branches' is wrong: open_recorder prints on four branches (MySQL, sqlite URL, --db, default; tools/replay/export.py:366-380) and this function drives four cases.
- tests/replay.py:3111 "none is in the installed allowlist": 'none is in the installed allowlist' (no ``_entities`` key) is wrong: const.py defines room_temperature_entities, heat_pump_fault_text_entities and pv_forecast_entities CONF_ values, which conf_keys includes.

### D5-s8-10 (low, hygiene): tests/run.sh: 12 of 101 comment units contradict the code (C1/C2)

12 of 101 comment units of tests/run.sh state something the baseline's code contradicts, e.g. line 2: "the only files any of them write are the plan payload above and per-run temporary directories. Two scripts touch git".

The code under or behind the comment changed (or the comment was written for a plan or a pre-fix state) and the sentence stayed. Each unit, its quoted words and the contradicting line are in false.json. Resembles D5-s9-02, which names other units or paths.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s8/ledger_m4.py --file tests/run.sh`: 12 units
- Perturbation: the contradicted words of tests/run.sh's units are cut in memory (--perturb tests/run.sh): 0
- Fix: Correct or delete the quoted words in the listed units; comments and docstrings only.

- tests/run.sh:2 "the only files any of them write are the plan payload above and per-run temporary directories. Two scripts touch git": "the only files any of them write are the plan payload above and per-run temporary directories. Two scripts touch git": setup_qa_render.mjs:58-89 writes SVGs to ../setup-qa/, and card_drift.mjs:724, arch_score.py:79, entities.py:21212, doc_claims.py:4123 and others also run git; "the smaller of `nproc` and 3 lanes" while run.sh:
- tests/run.sh:137 "this prints first, on every run of this script": "this prints first, on every run of this script": when GATE_JOBS is unset run.sh:127 echoes the "lane count:" line before the environment block at run.sh:202-208.
- tests/run.sh:378 "(>= SLOT_MIN_SECONDS in closures.json's recordings)": "(>= SLOT_MIN_SECONDS in closures.json's recordings)": the recordings live in the per-script tests/closures_recorded/ directory (closure.py:2041-2043 recorded_dir); closures.json holds only closures and inert_reads.
- tests/run.sh:479 "tests/<name>` grep above cannot see that": "the `run ... tests/<name>` grep above cannot see that": that grep is below skip(), at run.sh:586.
- tests/run.sh:519 "Wiring it into the suite would make the suite run itself": "Wiring it into the suite would make the suite run itself": closure.py is wired into the suite, as `run_always ... tests/closure.py selftest` at run.sh:602.
- tests/run.sh:524 "instrument-self-tests runs it on every pull request": "instrument-self-tests runs it on every pull request": that job runs on a pull request only when inputs.selftests != 'none', and the step only when steps.scope.outputs.lane-skip-decision is true (governance.yml:287-295,492).
- tests/run.sh:574 "Each has its own CI job, which is never scoped and runs on every pull request": "Each has its own CI job, which is never scoped and runs on every pull request": coverage-ratchet is skipped when coverage is skipped and stands down when the prelude lists coverage in stand_down (tests.yml coverage-ratchet if/env).
- tests/run.sh:594 "Unit-style checks: fast": "Unit-style checks: fast": lane_units runs features.py and entities.py, recorded at about 3183 s and 4065 s in tests/closures_recorded/, and run.sh:756 says lane_units ends last in CI's fast job.
- tests/run.sh:621 "a span naming no production module but const, coordinator and the package": "a span naming no production module but const, coordinator and the package": the excluded set also holds solve_pipeline, solve_record and fuse_advisor (features_freeze.py:143), so such spans go to cycle too.
- tests/run.sh:670 "The `# type: ignore` count is a source scan and runs here on every pull request": "The `# type: ignore` count is a source scan and runs here on every pull request": it is wired with scopable `run`, and CI pull requests run GATE_SCOPE=auto, which skips it when no file in its closure changed.
- tests/run.sh:720 "it is the longest single step in the suite": "it is the longest single step in the suite": the recordings the tree holds put features.py above env_drift.py (563 s against 484 s in tests/mutation_table.py SELFTEST_COST), and entities.py at 4065 s and features.py at 3183 s lead tests/closures_recorded/.
- tests/run.sh:750 "it measures a pinned tree, so the integration does not select it": "it measures a pinned tree, so the integration does not select it": tests/arch_score.py's closure in closures.json lists custom_components files such as const.py, so closure.py select runs it when they change.

### D5-s8-11 (low, hygiene): tests/dst_checks.py: 9 of 141 comment units contradict the code (C1/C2)

9 of 141 comment units of tests/dst_checks.py state something the baseline's code contradicts, e.g. line 191: "every divisor-of-60 config".

The code under or behind the comment changed (or the comment was written for a plan or a pre-fix state) and the sentence stayed. Each unit, its quoted words and the contradicting line are in false.json. Resembles the D5-k1/k2/k3 entries on test-suite comments, which name a class and no site here.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s8/ledger_m4.py --file tests/dst_checks.py`: 9 units
- Perturbation: the contradicted words of tests/dst_checks.py's units are cut in memory (--perturb tests/dst_checks.py): 0
- Fix: Correct or delete the quoted words in the listed units; comments and docstrings only.

- tests/dst_checks.py:191 "every divisor-of-60 config": "a full day ... minute by minute" (and "every divisor-of-60 config") is contradicted: the loop at tests/dst_checks.py:216 steps range(0, 26*60, 7), every seventh minute, and only windows (15, 30, 60) at line 205.
- tests/dst_checks.py:677 "a backward clock step publishes negative weather staleness": "Every seam below subtracts two datetimes ... so an age spanning a transition is off" and "a backward clock step publishes negative weather staleness" are contradicted: coordinator.py:4656-4657 and 5255 age through _utc_age_seconds (true UTC) and clamp with max(0.0, ...).
- tests/dst_checks.py:793 "across a fold the handover reads half its true age, and a 2 h-old plan is reborn as fresh": "across a fold the handover reads half its true age, and a 2 h-old plan is reborn as fresh" is contradicted: __init__.py:163 subtracts dt_util.as_utc(now) - dt_util.as_utc(stamped_at), the true age.
- tests/dst_checks.py:845 "the same shared-ZoneInfo shape": "The plan-step walk in _async_drive_pumps derives the step index from now - timestamps[0] -- the same shared-ZoneInfo shape" is contradicted: the walk is pump_schedule.space_pump_follows (pump_schedule.py:269), reached via circulation.async_drive_space, and uses utc_elapsed_seconds.
- tests/dst_checks.py:886 "The fold reads a true-200-minute-old mode as 140 minutes": "The fold reads a true-200-minute-old mode as 140 minutes ... keeps suppressing" is contradicted: coordinator.py:4362 ages _pump_mode_last_good_at with _utc_age_seconds (also 200 min is 3 h 20 min, not "three and a half hours").
- tests/dst_checks.py:954 "across the fold a true-2 h defrost settles as one hour of duty": "across the fold a true-2 h defrost settles as one hour of duty" (the shared-ZoneInfo subtraction) is contradicted: defrost.py:721-722 _elapsed subtracts dt_util.as_utc(now) - dt_util.as_utc(then).
- tests/dst_checks.py:1809 "2.5 true days after the last heavy fall": "2.5 true days after the last heavy fall" is contradicted: the fall is 2026-10-23 02:55 CEST and _hold_now 10-25 02:25 CET (dst_checks.py:1811-1813), 2 days 30 minutes true, as the check text at line 1815 says.
- tests/dst_checks.py:2360 "tests/open_meteo.py execs open_meteo.py and const.py": "tests/open_meteo.py execs open_meteo.py and const.py" is stale: tests/open_meteo.py:87 loads const, drift, replay_doc and open_meteo.
- tests/dst_checks.py:2465 "a 30-minute run": "a 30-minute run" is contradicted: the switch is on since 02:30Z and the reading that the guard judges is at 03:10Z (dst_checks.py:2467-2468), a 40-minute run.

### D5-s8-12 (low, hygiene): tests/card_browser.mjs: 8 of 157 comment units contradict the code (C1/C2)

8 of 157 comment units of tests/card_browser.mjs state something the baseline's code contradicts, e.g. line 1: "its dependency closure is the card source, the payload and itself".

The code under or behind the comment changed (or the comment was written for a plan or a pre-fix state) and the sentence stayed. Each unit, its quoted words and the contradicting line are in false.json. Resembles D5-s8-08, which names other units or paths.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s8/ledger_m4.py --file tests/card_browser.mjs`: 8 units
- Perturbation: the contradicted words of tests/card_browser.mjs's units are cut in memory (--perturb tests/card_browser.mjs): 0
- Fix: Correct or delete the quoted words in the listed units; comments and docstrings only.

- tests/card_browser.mjs:1 "its dependency closure is the card source, the payload and itself": "its dependency closure is the card source, the payload and itself": the lane also imports tests/card_rig.mjs (card_browser.mjs:51), reads translations/*.json (:2466) and docs/img/card/pages.json (:1775), and runs the integration's Python topology modules (:118-121, :1105-1121).
- tests/card_browser.mjs:60 "Same plan-payload resolution as tests/card.mjs": "Same plan-payload resolution as tests/card.mjs": card.mjs:25-32 falls back to the legacy /tmp/plandata.json when the default is missing; this lane exits 1 (card_browser.mjs:69-71).
- tests/card_browser.mjs:314 "owner's reference cell and the no-buffer cell": "owner's reference cell and the no-buffer cell": the list holds three process cells; process_dhw_charge (card_browser.mjs:341) is not mentioned.
- tests/card_browser.mjs:407 "the three default-on advisors": "the three default-on advisors": the card's advisor inbox reads four default-on suffixes (gap, dhw, valve, restart; card.js:14956-14961); the fixture supplies only three.
- tests/card_browser.mjs:432 "These are narrative.render's English lines": "These are narrative.render's English lines": "hot water needed now" and "charging the tank while electricity is cheap" are in no template; dhw_window renders "hot water inside a hot water window" and dhw_preheat "charging the tank ahead of the hot water windows" (narrative.py).
- tests/card_browser.mjs:3402 "Playwright 1.49's emulateMedia": "Playwright 1.49's emulateMedia": the lane's pinned playwright is 1.66.1 (tests/pwlane/package.json).
- tests/card_browser.mjs:4249 "through every view (the tile and each dialog page)": "through every view (the tile and each dialog page)": ORDER_VIEWS has no health page (card_browser.mjs:4348-4355) although the dialog has one.
- tests/card_browser.mjs:4344 "Every view the card draws": "Every view the card draws ... and each dialog page": ORDER_VIEWS omits the health dialog page.

### D5-s8-13 (low, hygiene): tests/card_rig.mjs: 6 of 47 comment units contradict the code (C1/C2)

6 of 47 comment units of tests/card_rig.mjs state something the baseline's code contradicts, e.g. line 1: "for the Node card harnesses: tests/card.mjs, tests/setup_qa_render.mjs and tests/card_drift.mjs".

The code under or behind the comment changed (or the comment was written for a plan or a pre-fix state) and the sentence stayed. Each unit, its quoted words and the contradicting line are in false.json. Resembles the D5-k1/k2/k3 entries on test-suite comments, which name a class and no site here.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s8/ledger_m4.py --file tests/card_rig.mjs`: 6 units
- Perturbation: the contradicted words of tests/card_rig.mjs's units are cut in memory (--perturb tests/card_rig.mjs): 0
- Fix: Correct or delete the quoted words in the listed units; comments and docstrings only.

- tests/card_rig.mjs:1 "for the Node card harnesses: tests/card.mjs, tests/setup_qa_render.mjs and tests/card_drift.mjs": 'for the Node card harnesses: tests/card.mjs, tests/setup_qa_render.mjs and tests/card_drift.mjs' / 'three importers', but tests/card_browser.mjs:54 also imports ./card_rig.mjs.
- tests/card_rig.mjs:182 "minimal_response/no_attributes honored": 'minimal_response/no_attributes honored', but the stub reads only no_attributes (card_rig.mjs:237) and drives both the later-row truncation and empty attributes from it; minimal_response is never read.
- tests/card_rig.mjs:363 "a multi-hour stable stretch overnight": 'The price only when it steps, roughly hourly' - the price is pushed every second phase with steps of 4..11 min (about 15 min); and 'a multi-hour stable stretch overnight' - temperatures pause five hours in every six, round the clock (card_rig.mjs:409,419,444).
- tests/card_rig.mjs:404 "the temperatures record only during the first hour of every six": 'the temperatures record only during the first hour of every six', but the tank temperature is pushed every third phase regardless of `recording` (card_rig.mjs:415-417).
- tests/card_rig.mjs:469 "The attributes below are the ones a real install publishes": 'The attributes below are the ones a real install publishes', but the fixture's options list includes "unknown", which HEAT_PUMP_ACTION_STATES (const.py:1888) does not.
- tests/card_rig.mjs:776 "gated on this same union": 'env_drift.py runs inherited_claims_error against the CARD claim file too, gated on this same union' - claims_hygiene_verdict gates per file on claim_kinds (card only when the card JS moved), and card_drift.mjs:808 itself passes justifiesCardClaim, not the union.

### D5-s8-14 (low, hygiene): tests/manual_plan.py: 6 of 101 comment units contradict the code (C1/C2)

6 of 101 comment units of tests/manual_plan.py state something the baseline's code contradicts, e.g. line 356: "a coordinator restore".

The code under or behind the comment changed (or the comment was written for a plan or a pre-fix state) and the sentence stayed. Each unit, its quoted words and the contradicting line are in false.json. Resembles the D5-k1/k2/k3 entries on test-suite comments, which name a class and no site here.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s8/ledger_m4.py --file tests/manual_plan.py`: 6 units
- Perturbation: the contradicted words of tests/manual_plan.py's units are cut in memory (--perturb tests/manual_plan.py): 0
- Fix: Correct or delete the quoted words in the listed units; comments and docstrings only.

- tests/manual_plan.py:356 "a coordinator restore": 'a coordinator restore' passes datetime objects: the restore goes through ManualOverride.from_dict, which hands parse_channel the stored ISO strings written by to_dict (manual_plan.py:_slots_to_payload isoformat; from_dict parse_channel(data.get("space_slots"), ...)).
- tests/manual_plan.py:531 "The one place the Off mask is fitted to the horizon": 'The one place the Off mask is fitted to the horizon': optimizer._padded_mask also cuts and pads off_steps to n_steps (optimizer.py:791-805) and _build_space_power_caps uses it.
- tests/manual_plan.py:1212 "the test stub's clock is naive": 'the test stub's clock is naive': the stub's dt_util.now() returns an aware datetime (tests/hastub/homeassistant/util/dt.py:60 datetime.now(DEFAULT_TIME_ZONE); a frozen naive value gets tzinfo at :59).
- tests/manual_plan.py:1577 "Letting it raise would abort the whole integration's setup": 'Letting it raise would abort the whole integration's setup': _async_load_manual_plan is not awaited by setup; the coordinator spawns it as a tracked task (coordinator.py:2789-2800 for load in (...): self._spawn(load())), so a raise fails that task only.
- tests/manual_plan.py:1620 "nothing was written here, so no consumer reads it": 'nothing was written here, so no consumer reads it': unload passes coordinator.effective_config to boost.persist_room_source, which reads it via room_source.configured(config) (__init__.py:445-446, boost.py:946); the stub's async_shutdown only skips the off restore.
- tests/manual_plan.py:2045 "the docs example is the blueprint's own trigger and condition": 'the docs example is the blueprint's own trigger and condition': the check compares only condition (doc_conditions == bp["condition"]); the trigger is never compared.

### D5-s8-15 (low, hygiene): tests/boost_drift_replay.py: 5 of 49 comment units contradict the code (C1/C2)

5 of 49 comment units of tests/boost_drift_replay.py state something the baseline's code contradicts, e.g. line 2: "The true house and the configured model share a parameter set".

The code under or behind the comment changed (or the comment was written for a plan or a pre-fix state) and the sentence stayed. Each unit, its quoted words and the contradicting line are in false.json. Resembles the D5-k1/k2/k3 entries on test-suite comments, which name a class and no site here.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s8/ledger_m4.py --file tests/boost_drift_replay.py`: 5 units
- Perturbation: the contradicted words of tests/boost_drift_replay.py's units are cut in memory (--perturb tests/boost_drift_replay.py): 0
- Fix: Correct or delete the quoted words in the listed units; comments and docstrings only.

- tests/boost_drift_replay.py:2 "The true house and the configured model share a parameter set": 'The true house and the configured model share a parameter set' -> build_house sets heat_pump_max_power 6.0 while build_coord sets none, so the model's max_electrical_power is the 5.0 default (checked by building both).
- tests/boost_drift_replay.py:91 "driven only by dev/audit/harnesses/boost_press_tail_walk.py": 'driven only by dev/audit/harnesses/boost_press_tail_walk.py' -> dev/audit/harnesses/boost_freeze_fold_walk.py also drives these surfaces (defaults freeze:120:1 and freeze:10:1, line 83).
- tests/boost_drift_replay.py:118 "so the learner never sees an identical day twice": 'so the learner never sees an identical day twice' -> base = -6 + 3*sin(day_index*pi/8) repeats: days 3 and 5, 2 and 6, 1 and 7, 0 and 8 are identical.
- tests/boost_drift_replay.py:179 "the mode select is driven only when its wanted mode differs from auto": 'the mode select is driven only when its wanted mode differs from auto' -> it is driven when the wanted mode differs from the current one (want != mode_is_boost state), so it is also driven to 'auto' after a window (boost_drift_replay.py:343).
- tests/boost_drift_replay.py:538 "the 03:00 row before the first window": 'the 03:00 row before the first window' -> pre is daily[BOOST_DAYS[0]-1] (day 4's row); the last 03:00 row before the first window (day 5 07:00) is daily[5].

### D5-s8-16 (low, hygiene): tests/card_drift.mjs: 5 of 32 comment units contradict the code (C1/C2)

5 of 32 comment units of tests/card_drift.mjs state something the baseline's code contradicts, e.g. line 137: "the tree's card has no `_` seams".

The code under or behind the comment changed (or the comment was written for a plan or a pre-fix state) and the sentence stayed. Each unit, its quoted words and the contradicting line are in false.json. Resembles the D5-k1/k2/k3 entries on test-suite comments, which name a class and no site here.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s8/ledger_m4.py --file tests/card_drift.mjs`: 5 units
- Perturbation: the contradicted words of tests/card_drift.mjs's units are cut in memory (--perturb tests/card_drift.mjs): 0
- Fix: Correct or delete the quoted words in the listed units; comments and docstrings only.

- tests/card_drift.mjs:137 "the tree's card has no `_` seams": 'the tree's card has no `_` seams ... Every driver goes through these': drivers call c._onCardClick, c._render, c._geom, c._plot and c._onPointerMove directly, and the tree card defines _onCardClick (card.js:23438).
- tests/card_drift.mjs:427 "through the same tab switch a reader uses": 'through the same tab switch a reader uses': api.setPage assigns dialog.page and the state calls _render, while a reader's tab press runs goTo, which also resets scroll (card.js:16484, 16576).
- tests/card_drift.mjs:607 "The comparison ref has no history at all, so its window stays clamped at now": 'The comparison ref has no history at all, so its window stays clamped at now': the default ref is origin/main, and the card this tree ships already has the history pan (HistorySource), so current refs render history too.
- tests/card_drift.mjs:796 "The stamp check above is NOT gated on it": 'The stamp check above is NOT gated on it': the claimVersionError stamp check comes below this comment and the claimsAreOurs line (card_drift.mjs:811).
- tests/card_drift.mjs:854 "The shared-step pattern ids count up per render, process-wide": 'The shared-step pattern ids count up per render, process-wide': the page-global counter is gone (card.mjs:11225 asserts no _sharedPatternSeq on Card); ids are handed out by the card's nextPatternId.

### D5-s8-17 (low, hygiene): tests/coverage_ratchet.py: 5 of 20 comment units contradict the code (C1/C2)

5 of 20 comment units of tests/coverage_ratchet.py state something the baseline's code contradicts, e.g. line 2: "Three numbers, all recorded in".

The code under or behind the comment changed (or the comment was written for a plan or a pre-fix state) and the sentence stayed. Each unit, its quoted words and the contradicting line are in false.json. Resembles the D5-k1/k2/k3 entries on test-suite comments, which name a class and no site here.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s8/ledger_m4.py --file tests/coverage_ratchet.py`: 5 units
- Perturbation: the contradicted words of tests/coverage_ratchet.py's units are cut in memory (--perturb tests/coverage_ratchet.py): 0
- Fix: Correct or delete the quoted words in the listed units; comments and docstrings only.

- tests/coverage_ratchet.py:2 "Three numbers, all recorded in": 'Three numbers, all recorded in coverage_budgets.json' - five recorded numbers are required: package floor, ceiling, config-flow floor, module floor and pragmas (coverage_ratchet.py:253-256).
- tests/coverage_ratchet.py:79 "The pattern is coverage.py's own default": "The pattern is coverage.py's own default": coverage==7.18.0's default takes an optional colon and any spacing; PRAGMA (tests/coverage_ratchet.py:83) needs the colon and at most one space, so three spellings coverage.py excludes are not counted (pragma_pattern.py).
- tests/coverage_ratchet.py:181 "the recorded-number barrier every ratchet shares": 'the recorded-number barrier every ratchet shares' - tests/ci_ratchet.py and tests/class_ratchet.py do not call cap_problem (ci_ratchet has its own _finite_number).
- tests/coverage_ratchet.py:189 "So every ratchet calls this on load": 'So every ratchet calls this on load' - tests/ci_ratchet.py and tests/class_ratchet.py never call it.
- tests/coverage_ratchet.py:243 "the barrier every ratchet shares": 'cap_problem ... the barrier every ratchet shares' - tests/ci_ratchet.py and tests/class_ratchet.py do not use it.

### D5-s8-18 (low, hygiene): tests/ci_ratchet.py: 4 of 91 comment units contradict the code (C1/C2)

4 of 91 comment units of tests/ci_ratchet.py state something the baseline's code contradicts, e.g. line 2: "stdlib only besides the archscore import".

The code under or behind the comment changed (or the comment was written for a plan or a pre-fix state) and the sentence stayed. Each unit, its quoted words and the contradicting line are in false.json. Resembles the D5-k1/k2/k3 entries on test-suite comments, which name a class and no site here.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s8/ledger_m4.py --file tests/ci_ratchet.py`: 4 units
- Perturbation: the contradicted words of tests/ci_ratchet.py's units are cut in memory (--perturb tests/ci_ratchet.py): 0
- Fix: Correct or delete the quoted words in the listed units; comments and docstrings only.

- tests/ci_ratchet.py:2 "stdlib only besides the archscore import": "stdlib only besides the archscore import" is contradicted: ci_ratchet.py also imports the repo modules gh_read (line 699) and unread (line 846) from tools/audit/seat.
- tests/ci_ratchet.py:125 "This lane's input is two API calls: the artifacts list": "This lane's input is two API calls: the artifacts list ... and up to 45 artifact zips" - fetch_window loops over three WINDOW_LANES and makes one list call per lane (lines 289-295).
- tests/ci_ratchet.py:956 "Every arm goes through this, so a mutant that crashes REDDENS its own named check": "Every arm goes through this, so a mutant that crashes REDDENS its own named check" - safe catches only SystemExit (line 961), and arms such as run_minutes(tests_run) and compare call directly, so a crash aborts the self-test.
- tests/ci_ratchet.py:1579 "300 more seconds of work on the same hosts, in the newest 9 of 16 runs": "300 more seconds of work on the same hosts, in the newest 9 of 16 runs" - the grown runs are i in range(1, 10), and probed(i) is created at t0 + i*7200, so they are the oldest 9.

### D5-s8-19 (low, hygiene): tests/delivery_status.py: 4 of 40 comment units contradict the code (C1/C2)

4 of 40 comment units of tests/delivery_status.py state something the baseline's code contradicts, e.g. line 120: "Both are read whole: a row in either satisfies `record`, and this must agree with it".

The code under or behind the comment changed (or the comment was written for a plan or a pre-fix state) and the sentence stayed. Each unit, its quoted words and the contradicting line are in false.json. Resembles the D5-k1/k2/k3 entries on test-suite comments, which name a class and no site here.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s8/ledger_m4.py --file tests/delivery_status.py`: 4 units
- Perturbation: the contradicted words of tests/delivery_status.py's units are cut in memory (--perturb tests/delivery_status.py): 0
- Fix: Correct or delete the quoted words in the listed units; comments and docstrings only.

- tests/delivery_status.py:120 "Both are read whole: a row in either satisfies `record`, and this must agree with it": "Both are read whole: a row in either satisfies `record`, and this must agree with it" - record reads only the plan's "Delivery status" section (policy_lint.mjs recordRegion), while read_texts reads the whole plan.
- tests/delivery_status.py:366 "`merges` carries, per entry": "`merges` carries, per entry, ... `merged_at`" - collect builds number, title, merge_sha, commits_after and record_class only; no merged_at exists.
- tests/delivery_status.py:678 "a ledger that could not be built must not read as a ledger with nothing in it": "a ledger that could not be built must not read as a ledger with nothing in it" - git log runs without check, so a failing git yields EMPTY and exit 0 (run in the non-git baseline tree: "DELIVERY STATUS EMPTY", rc 0).
- tests/delivery_status.py:729 "The `delivery-status-publish` lane passes `--emit`": "The `delivery-status-publish` lane passes `--emit`" and "`delivery-status` is not a required context" lane - no workflow runs delivery_status.py; only stamp.py invokes it.

### D5-s8-20 (low, hygiene): tests/debug_collect.py: 4 of 115 comment units contradict the code (C1/C2)

4 of 115 comment units of tests/debug_collect.py state something the baseline's code contradicts, e.g. line 459: "the domain declares predicted_cost not nullable".

The code under or behind the comment changed (or the comment was written for a plan or a pre-fix state) and the sentence stayed. Each unit, its quoted words and the contradicting line are in false.json. Resembles the D5-k1/k2/k3 entries on test-suite comments, which name a class and no site here.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s8/ledger_m4.py --file tests/debug_collect.py`: 4 units
- Perturbation: the contradicted words of tests/debug_collect.py's units are cut in memory (--perturb tests/debug_collect.py): 0
- Fix: Correct or delete the quoted words in the listed units; comments and docstrings only.

- tests/debug_collect.py:459 "the domain declares predicted_cost not nullable": 'the domain declares predicted_cost not nullable': predicted_cost takes _N, which is Domain("real", null=True) (store_schema.py:143, 207).
- tests/debug_collect.py:1890 "refuses to write": 'seal refuses to write a dropped value in it': seal searches only Credential values (credential-named keys), not a dropped name or coordinate (replay_doc.py:849-865).
- tests/debug_collect.py:3369 "3-tuple monkeypatch compatibility": '3-tuple monkeypatch compatibility': the monkeypatched _price_series returns four arrays and _forecast_arrays unpacks four (coordinator.py:4956).
- tests/debug_collect.py:3454 "returns (status, rows, meta, horizon, raised)": 'returns (status, rows, meta, horizon, raised)': the fifth value is c._solve_failures, a failure count, not anything raised.

### D5-s8-21 (low, hygiene): tests/cycle_lane.py: 3 of 15 comment units contradict the code (C1/C2)

3 of 15 comment units of tests/cycle_lane.py state something the baseline's code contradicts, e.g. line 2: "one pause per L-BFGS-B restart and one per start after the first of each multi-start".

The code under or behind the comment changed (or the comment was written for a plan or a pre-fix state) and the sentence stayed. Each unit, its quoted words and the contradicting line are in false.json. Resembles the D5-k1/k2/k3 entries on test-suite comments, which name a class and no site here.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s8/ledger_m4.py --file tests/cycle_lane.py`: 3 units
- Perturbation: the contradicted words of tests/cycle_lane.py's units are cut in memory (--perturb tests/cycle_lane.py): 0
- Fix: Correct or delete the quoted words in the listed units; comments and docstrings only.

- tests/cycle_lane.py:2 "one pause per L-BFGS-B restart and one per start after the first of each multi-start": real_yields floor is not "one pause per L-BFGS-B restart and one per start after the first of each multi-start": starts counts only callers named _multi_start_minimize and none calls _lbfgsb_run (it is called from _Descents.run, optimizer.py:1559), so starts stays 0 and the floor is restarts minus multi-starts (a run read starts
- tests/cycle_lane.py:108 "and the function-local `import time` site": "and the function-local `import time` site" - optimizer.py has no function-local import of time; all three sleeps use the module-level _time_mod.
- tests/cycle_lane.py:195 "A multi-start's own starts": "A multi-start's own starts" - the counter requires the caller to be named _multi_start_minimize, which never calls _lbfgsb_run (starts run from _Descents.run, optimizer.py:1559), so no start is ever counted.

### D5-s8-22 (low, hygiene): tests/rolling.py: 3 of 30 comment units contradict the code (C1/C2)

3 of 30 comment units of tests/rolling.py state something the baseline's code contradicts, e.g. line 1: "Every other test solves once".

The code under or behind the comment changed (or the comment was written for a plan or a pre-fix state) and the sentence stayed. Each unit, its quoted words and the contradicting line are in false.json. Resembles the D5-k1/k2/k3 entries on test-suite comments, which name a class and no site here.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s8/ledger_m4.py --file tests/rolling.py`: 3 units
- Perturbation: the contradicted words of tests/rolling.py's units are cut in memory (--perturb tests/rolling.py): 0
- Fix: Correct or delete the quoted words in the listed units; comments and docstrings only.

- tests/rolling.py:1 "Every other test solves once": 'Every other test solves once': tests/replay.py drives the real coordinator through many cycles of recorded days, and tests/manual_plan.py runs repeated coordinator cycles.
- tests/rolling.py:455 "Nothing else tests the heat-loss learner against a house that really is different from its model": 'Nothing else tests the heat-loss learner against a house that really is different from its model ... every other suite hands the optimizer a model that is true by construction': tests/features_model.py:4192-4216 drives the coordinator's learner against a truth model with a different house_heat_loss_scale.
- tests/rolling.py:566 "the cap itself, read from the module's documented limit": 'the cap itself, read from the module's documented limit': the test writes the literal 512 and reads nothing from accuracy.py (tests/rolling.py:566), which holds its own literal at :265.

### D5-s8-23 (low, hygiene): tests/dom_stub.mjs: 2 of 10 comment units contradict the code (C1/C2)

2 of 10 comment units of tests/dom_stub.mjs state something the baseline's code contradicts, e.g. line 1: "both harnesses build it against their own `document`".

The code under or behind the comment changed (or the comment was written for a plan or a pre-fix state) and the sentence stayed. Each unit, its quoted words and the contradicting line are in false.json. Resembles the D5-k1/k2/k3 entries on test-suite comments, which name a class and no site here.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s8/ledger_m4.py --file tests/dom_stub.mjs`: 2 units
- Perturbation: the contradicted words of tests/dom_stub.mjs's units are cut in memory (--perturb tests/dom_stub.mjs): 0
- Fix: Correct or delete the quoted words in the listed units; comments and docstrings only.

- tests/dom_stub.mjs:1 "both harnesses build it against their own `document`": 'both harnesses build it against their own `document`': makeDomStub is called only by tests/card_rig.mjs, which the harnesses import.
- tests/dom_stub.mjs:112 "the card and its editor only ever listen on the element the event is dispatched on": 'the card and its editor only ever listen on the element the event is dispatched on': the editor listens on .setup-canvas and reads ev.target (delegation from boxes and pipes).

### D5-s8-24 (low, hygiene): tests/case_select.py: 2 of 86 comment units contradict the code (C1/C2)

2 of 86 comment units of tests/case_select.py state something the baseline's code contradicts, e.g. line 808: "until the nightly re-records it".

The code under or behind the comment changed (or the comment was written for a plan or a pre-fix state) and the sentence stayed. Each unit, its quoted words and the contradicting line are in false.json. Resembles the D5-k1/k2/k3 entries on test-suite comments, which name a class and no site here.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s8/ledger_m4.py --file tests/case_select.py`: 2 units
- Perturbation: the contradicted words of tests/case_select.py's units are cut in memory (--perturb tests/case_select.py): 0
- Fix: Correct or delete the quoted words in the listed units; comments and docstrings only.

- tests/case_select.py:808 "until the nightly re-records it": 'plan runs the script whole until the nightly re-records it' - no workflow runs case_select record or derive_closures --cases (derive_closures.sh says 'No workflow runs --cases').
- tests/case_select.py:924 "a stale entry is the nightly's work": 'a stale entry is the nightly's work' - no workflow runs case_select stale or record.

### D5-s8-25 (low, hygiene): tests/deployment_shape.py: 2 of 20 comment units contradict the code (C1/C2)

2 of 20 comment units of tests/deployment_shape.py state something the baseline's code contradicts, e.g. line 1: "reach every production file".

The code under or behind the comment changed (or the comment was written for a plan or a pre-fix state) and the sentence stayed. Each unit, its quoted words and the contradicting line are in false.json. Resembles the D5-k1/k2/k3 entries on test-suite comments, which name a class and no site here.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s8/ledger_m4.py --file tests/deployment_shape.py`: 2 units
- Perturbation: the contradicted words of tests/deployment_shape.py's units are cut in memory (--perturb tests/deployment_shape.py): 0
- Fix: Correct or delete the quoted words in the listed units; comments and docstrings only.

- tests/deployment_shape.py:1 "reach every production file": Contradicted: "Every other script ... imports the integration as heatpump_optimizer.*" (features.py imports custom_components.heatpump_optimizer.coordinator); "_worker_env branches on that sibling directory" (it adds both parents unconditionally, coordinator.py:1300); "Only three closures ... reach every production file" (class_
- tests/deployment_shape.py:278 "the only package file it covers": "INERT means no test reads it, and `quality_scale.yaml` -- the only package file it covers" - closure.is_inert returns False for quality_scale.yaml (it left INERT when entities.py began reading it; closure.py:1870 NEVER_WIDENED), so INERT covers no package file.

### D5-s8-26 (low, hygiene): tests/features_cycle.py: 2 of 85 comment units contradict the code (C1/C2)

2 of 85 comment units of tests/features_cycle.py state something the baseline's code contradicts, e.g. line 1: "The first span is D1-s1-02".

The code under or behind the comment changed (or the comment was written for a plan or a pre-fix state) and the sentence stayed. Each unit, its quoted words and the contradicting line are in false.json. Resembles the D5-k1/k2/k3 entries on test-suite comments, which name a class and no site here.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s8/ledger_m4.py --file tests/features_cycle.py`: 2 units
- Perturbation: the contradicted words of tests/features_cycle.py's units are cut in memory (--perturb tests/features_cycle.py): 0
- Fix: Correct or delete the quoted words in the listed units; comments and docstrings only.

- tests/features_cycle.py:1 "The first span is D1-s1-02": "The first span is D1-s1-02 ... The second is R9-P3": the first span is Batch D (line 57) and D1-s1-02 is at line 384; also the exclusion list "const, coordinator and __init__" omits solve_pipeline, solve_record, fuse_advisor (features_freeze.py:143).
- tests/features_cycle.py:668 "The update-failure hold (``_fail_update_held``) and the price latch both raise inside ``_async_read_inputs``": "The update-failure hold (``_fail_update_held``) and the price latch both raise inside ``_async_read_inputs``": _fail_update_held is called from the except clause of _async_update_data (coordinator.py:3881), not inside _async_read_inputs.

### D5-s8-27 (low, hygiene): tests/backtest.py: 1 of 19 comment units contradict the code (C1/C2)

1 of 19 comment units of tests/backtest.py state something the baseline's code contradicts, e.g. line 1: "publishes a prediction with no realised counterpart".

The code under or behind the comment changed (or the comment was written for a plan or a pre-fix state) and the sentence stayed. Each unit, its quoted words and the contradicting line are in false.json. Resembles the D5-k1/k2/k3 entries on test-suite comments, which name a class and no site here.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s8/ledger_m4.py --file tests/backtest.py`: 1 units
- Perturbation: the contradicted words of tests/backtest.py's units are cut in memory (--perturb tests/backtest.py): 0
- Fix: Correct or delete the quoted words in the listed units; comments and docstrings only.

- tests/backtest.py:1 "publishes a prediction with no realised counterpart": 'PredictedSavingsSensor publishes a prediction with no realised counterpart, so the savings figure has always been a simulation result' -> MonthlySavingsSensor (sensor.py:516-572) publishes the open month's saving computed against the metered actual.

### D5-s8-28 (low, hygiene): tests/block_duty.py: 1 of 99 comment units contradict the code (C1/C2)

1 of 99 comment units of tests/block_duty.py state something the baseline's code contradicts, e.g. line 2: "without that script's solves".

The code under or behind the comment changed (or the comment was written for a plan or a pre-fix state) and the sentence stayed. Each unit, its quoted words and the contradicting line are in false.json. Resembles the D5-k1/k2/k3 entries on test-suite comments, which name a class and no site here.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s8/ledger_m4.py --file tests/block_duty.py`: 1 units
- Perturbation: the contradicted words of tests/block_duty.py's units are cut in memory (--perturb tests/block_duty.py): 0
- Fix: Correct or delete the quoted words in the listed units; comments and docstrings only.

- tests/block_duty.py:2 "without that script's solves": 'driven without a solve' / 'without that script's solves' -> the script runs the real optimizer: _solve_winter_mild calls opt.optimize (block_duty.py:1981), used by hysteresis_checks' end-to-end section.

### D5-s8-29 (low, hygiene): tests/md_tables.mjs: 1 of 2 comment units contradict the code (C1/C2)

1 of 2 comment units of tests/md_tables.mjs state something the baseline's code contradicts, e.g. line 1: "The finder's copy is under dev/audit/rounds/round9/ (evidence-only, not in main's tree".

The code under or behind the comment changed (or the comment was written for a plan or a pre-fix state) and the sentence stayed. Each unit, its quoted words and the contradicting line are in false.json. Resembles the D5-k1/k2/k3 entries on test-suite comments, which name a class and no site here.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s8/ledger_m4.py --file tests/md_tables.mjs`: 1 units
- Perturbation: the contradicted words of tests/md_tables.mjs's units are cut in memory (--perturb tests/md_tables.mjs): 0
- Fix: Correct or delete the quoted words in the listed units; comments and docstrings only.

- tests/md_tables.mjs:1 "The finder's copy is under dev/audit/rounds/round9/ (evidence-only, not in main's tree": 'The finder's copy is under dev/audit/rounds/round9/ (evidence-only, not in main's tree': dev/audit/rounds/round9/D5/s1/md_tables.mjs is present in this tree.

### D5-s8-30 (low, hygiene): tests/comment_ratchet.py: 1 of 19 comment units contradict the code (C1/C2)

1 of 19 comment units of tests/comment_ratchet.py state something the baseline's code contradicts, e.g. line 218: "(base sha or None, refusal lines, summary line)".

The code under or behind the comment changed (or the comment was written for a plan or a pre-fix state) and the sentence stayed. Each unit, its quoted words and the contradicting line are in false.json. Resembles the D5-k1/k2/k3 entries on test-suite comments, which name a class and no site here.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s8/ledger_m4.py --file tests/comment_ratchet.py`: 1 units
- Perturbation: the contradicted words of tests/comment_ratchet.py's units are cut in memory (--perturb tests/comment_ratchet.py): 0
- Fix: Correct or delete the quoted words in the listed units; comments and docstrings only.

- tests/comment_ratchet.py:218 "(base sha or None, refusal lines, summary line)": '(base sha or None, refusal lines, summary line)' - measure returns four values, adding the head unit map (comment_ratchet.py:222,227).

### D5-s8-31 (low, hygiene): 146 comment units in 18 of the seat's 33 files hold a sentence over 40 words (C5)

146 of 4199 comment units in 18 files carry a sentence over 40 words: tests/mutation_table.py 60, tests/replay.py 21, tests/card.mjs 21, tests/run.sh 14, tests/config_flow_steps.py 6, tests/manual_plan.py 5, tests/dst_checks.py 3, tools/audit/round4/D11/governance_cost.py 2, tests/doc_claims.py 2, tests/closure.py 2, tests/ci_ratchet.py 2, tests/card_browser.mjs 2, tests/rolling.py 1, tests/debug_collect.py 1, tests/cycle_lane.py 1, tests/case_select.py 1, tests/boost_drift_replay.py 1, tests/block_duty.py 1.

Resembles D5-s8-06 and D5-s10-08, whose cells were other files, and the D5-k3 class entries; the per-file sites here are new to those records as given.

- Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s8/mech.py`: 146 units
- Perturbation: sentences cut at 40 words in memory (--perturb-split): 0
- Fix: Split the sentences; comments only.


## Non-findings

- Every JS comment unit of the cells carries the line its text stands on (D5-s8-07 and D5-s4-03 do not reproduce in these cells): 0 wrong lines (`lib.units against the file text, all 4199 units`)
- text_ledger.py check --plant accepts the ledger and refuses a planted unit: exit 0; units=4199; rows=4199; claims=3897; false=265; stale=0; true=3400; unverifiable=232; unrowed=0; orphan=0; malformed=0; plant_refused=1 planted_units=1 in tests/backtest.py (`python3 tools/audit/text_ledger.py check --dim D5 dev/audit/rounds/round13/D5/s8/LEDGER.tsv --plant --seat D5-s8 --repo $REPO --ref 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`)
- known open D5-s8-03 still reproduces: 1 unit (1bde777cda) names the absent dev/audit/rounds/round4/D11/governance_cost.py (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s8/ledger_m4.py --file tests/closure.py`)
- known open D5-s8-04 still reproduces: 3 units (34068053f7, b32560c883, 930c97aaab) (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s8/ledger_m4.py --file tests/doc_claims.py`)
- known open D5-s8-05 still reproduces in part: tests/card.mjs cites DESIGN.md, no such file at the ref (`grep -n 'DESIGN.md' tests/card.mjs; git ls-tree -r --name-only <ref> | grep DESIGN.md`)
- Repository paths named in the other comment units resolve at the ref: 8 units flagged and read: 3 dead paths are D5-s8-03/-04; the rest name a pinned commit, another repository, a removed file as history, or a record the export leaves out (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s8/mech.py`)
- Every anchor of a true row holds in the comment-free code: 3400 true rows, 0 failed anchors (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s8/ledger_m4.py`)
- Check labels state behaviour that held when run: 5104 labels held (`bash dev/audit/rounds/round13/D5/s8/run_suites.sh $TMPDIR/out; PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s8/m3_labels.py $TMPDIR/out`)

## Coverage

- D5.M1: 0 of 0. The seat holds no document, so outline prints no row and no reader path starts in its cells. The handed-over items name docs/ or other seats and belong to those seats.
- D5.M2: 0 of 0. No heading or link row in these cells.
- D5.M3: 8579 of 8579. These cells hold no document; the rows are string literals of test code. m3_labels.py: 5104 are check labels a suite run printed ok, so the stated behaviour held when executed; 3117 are data (fixtures, patterns, snippets, failure details) and explain no mechanism; 353 are section titles or readings a run printed; 5 are guards whose condition is the literal False, which print only when a step breaks and did not; 24 name absent paths, every one a planted fixture read by hand. Every check label was driven.
- D5.M4: 4199 of 4199. LEDGER.tsv rows all 4199 units: 3400 true, 265 false, 302 no-claim, 232 unverifiable. The unverifiable rows are disputed readings: the proposed contradiction was read and rejected, and its anchors ran (DISPUTED.tsv). Facts of Home Assistant 2025.2.0, its frontend, js-xss and coverage.py were checked in those packages. D5-s8-03, -04, -05 still reproduce.

## Unfinished

- D5.M4: Issue and pull-request numbers in comments were not resolved: a D5 seat reads no GitHub.
- D5.M4: A true row proves one to three anchors a unit, proposed by a reader and executed by ledger_m4.py, not every sentence of a long unit. Each unit was read once.
- D5.M4: C3 (restatement) and C4 (history share) were judged by one reading with no executed criterion; the flags are in STYLE.tsv and give no finding.

## Harnesses

- `dev/audit/rounds/round13/D5/s8/ledger_m4.py`
- `dev/audit/rounds/round13/D5/s8/mech.py`
- `dev/audit/rounds/round13/D5/s8/m3_labels.py`
- `dev/audit/rounds/round13/D5/s8/delivery_gate.py`
- `dev/audit/rounds/round13/D5/s8/cycle_starts.py`
- `dev/audit/rounds/round13/D5/s8/pragma_pattern.py`
- `dev/audit/rounds/round13/D5/s8/run_suites.sh`
- `lib.py`, `cells.txt`, `claims.jsonl`, `false.json`: their inputs

## Exposure

Comments in the cells cite earlier finding ids, and the task listed the known open findings. tests/README.md, docs/ pages and dev/governance files were opened where a unit names them. Two scripts under dev/audit/harnesses and the path list of the repository were read; no earlier report was opened. Five lines of the round 9 harness setup_section.py, which a comment names, were read at the ref.

