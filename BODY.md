R12-SEAM-config-validation, both parts in one head: the plant identity, the prices and the assistant's answers a config or options flow takes are judged before they are stored, five answers the flows lost are kept or refused, and per-entry state leaves `hass.data`. The shape is ADR-R12-010's; the start was `prework/r12/4463`.

Closes #4463
Closes #4465
Closes #4504
Closes #4498
Closes #4506
Closes #4469

This head answers the review of part 1 at 9c9b00685e9b1f83ad085cdbfec05ef31bd56132, its published head (`probe/pre-config-validation-p2-9c9b0068`, class-open), holds part 2 on top of it, and merges the stack that lands first. It replaces 9c9b0068, 81c6c8d967de83b43a0621abf3d408024d26b23d and c7e4273578eea6838948ff14775f713ed9ceda6a; there is one head to land.

**The second merge.** c7e4273578eea6838948ff14775f713ed9ceda6a, reviewed as merge, takes in two heads that land before it: #4914 at 3fc2b8a5ddc7066781cf9c03592201ec33379dec (actuation-step, which holds #4908) and #4909 at 30cde02f13c369a2010beb66088bdfcd19b420cf (one reworded comment). One place conflicted, the import list in `coordinator.py`: `reading_price` (this group) and `setpoint_grid` (actuation-step) are both used and stay, and `price_per_kwh` goes, because its one use there was the reader this group joined. No line of behaviour was resolved by hand. The last commit re-records the budgets, and no row moves in it. It lands after #4914 and #4909.

**The first merge.** c93e03691396e0f000bc952dcc8e27bdf169931a (`handoff/r12-merge2-regret-installs`: #4845, #4907, #4855, #4880, #4879) is merged into 81c6c8d9, and so is the repair of its one red check, `handoff/r12-fix-4909-whatif` (ab8f1d389fc66671e114f8e900fef658d35c85c5), which touches tests and ledger pins only. Three files conflicted, each resolved by union and read back line by line against both sides:

- `custom_components/heatpump_optimizer/coordinator.py`: the stack reads the grid fee and the PV export price through `InputReader`, and that stays. Its `_entity_price` moves to `inputs.reading_price`, so the form's check judges a chosen price with the cycle's own reader, not with a second one. The on/off hand-back joins the stack's `_async_hand_back`, so it also runs on a cycle that raised.
- `custom_components/heatpump_optimizer/freq_control.py`: imports only; both sides' names are kept.
- `tests/features_actuation.py`: both sides' sections are kept.

`tests/structure_budgets.json` was resolved by the repository's merge driver and then measured.

**The block, answered.** The claim of #4463 is now the price sources, and a named rule lists them. `every_price_source_is_read_before_it_is_saved` in `tests/config_flow_steps.py` enumerates every entity picker of the option registry and the setup fields, 68 of them, and fails unless each is in one of three sets:

- *Monitored each cycle*: the slot has an age in `INPUT_MAX_AGE_MINUTES`, so `InputReader` reads it and `input_problem` names one that fails. The hybrid source's cost entity is here.
- *Read before it is stored*: the four prices, where the cycle falls back when one cannot be read. They are the price entity, the PV export price (`solar_pv`), the scenario entity, and the live grid fee sensor, which the review did not name. The merged stack also monitors the export price and the grid fee once they are in force. Each is driven missing, unavailable and unreadable, and then readable.
- *No price*: the written entities, the observed slots, and the weather entity. A weather entity that is down is not refused: the plan holds its last forecast, and `weather_forecast_available`, the stale hours and a warning say so.

**Part 1**

- **#4463** Each price source is read with the reader the cycle uses: `price_model.series_error` for a price series, `InputReader` and `inputs.reading_price` for a live number. An unreadable one is a translated form error. One already in force is not read again, so a feed that is down does not block an unrelated edit; one stored while nothing read it is read by the save that puts it to use.
- **#4465** `identity_update` raises `AbortFlow("already_configured")` when another entry holds the plant, so both options save paths and reauth store nothing. `assign_entity` judges every target before it writes one, and refuses with `assign_entity_duplicate`.
- **#4504** A Tibber token check that could not be made logs one debug line: the exception's type, or the HTTP status. The message and the traceback are left out, because either can quote the token.
- **#4498** The envelope refuses deep nesting and lone surrogates, a number too large for a float is out of range, and AI Task data JSON cannot carry is no answer. A refused container or an integer past 64 bits is shown by its type, so the service can send its reply. `debugger._parsed` and `_read_stores` refuse deep nesting.
- **#4506** A reason is cut to 800 characters before its link patterns run.
- **#4469** The staged proposal is keyed by `entry.runtime_data`, the worker-fallback streak sits on the coordinator's existing solve gate, and the scenario backfill gets its inputs as arguments. Three `hass.data` buckets and their hand cleanups are gone.

**Part 2**

- **D17-s2-02** Hot water windows kept in the wizard's device pre-fill switch hot-water planning on, with the rule the options page already uses (`dhw_windows_save_updates`, #4433).
- **D17-s1-04** A tank answer that differs from the entry's own is stored either way (`quick_setup.tank_answers`). "Yes" to a wood tank is kept without a sensor. "No" clears its volume and its probes, and "no" to a buffer records the 35 L default. An answer that does not change writes nothing, so a refined volume is no longer reset to 500 L when another question changes.
- **D4-s2-02** The pre-fill page refuses a source that suggests nothing, on the page. The offer switch sits on that same form, so a submit that changed only the switch is saved.
- **D4-s2-04** `stored_value_out_of_range`, `scenario_invalid_number` and `assistant_brief_failed` name each refused setting, by label and accepted range, in all six languages. The range is the declared one, not the widened one.
- **D12-s3-05** Frequency control is refused for a compressor declared on/off, on both pages that can complete the pair. A stored pair only observes, and the first cycle writes back the frequency an earlier release held, with nobody asked; a latched fault holds that write too.

**Unbuilt:** D10-s1-03. The finding texts (`design-input/r12-finding-texts` at f6b271e88e) hold no section for it, so it stays open in the plan; no later stage's work changes with it, so nothing is forwarded below.

Alternatives that lost: refusing a weather entity with no state would block setup while a weather integration loads, for something the plan already survives and reports; a repair issue per dead price would report after the wrong number was planned with; a form error for #4465 would need every page that can hold an identity slot to judge it; the coordinator in a context variable for #4469 would be kept alive by any task that copied the context; linear link patterns for #4506 change which texts match; a stored flag per tank would be a new option key for what a volume already says; the setting's key alone in the error text does not match what the page shows, and stays only as the fallback before the labels are loaded.

Behaviour changes a reader should know: an options save, a reauth or an `assign_entity` call that would copy another entry's heat pump is now refused where it was stored (#1799 B1 had chosen to store it under the old id, and its check in `tests/entities.py` is changed with it). An install with frequency control on a compressor declared on/off, or with the older `clamp_planned_levels` on, stops writing a frequency. Turning the pre-fill offer on or off is one submit instead of two.

## Head

0c5a4ee27ab647b8ab31831a256f8254026ff918

Merge base with main 0437a8e4b41f43930f3579ec0a1f9dbbdd0ef058. What was read at this head is the list at the top of `## Figures`; every other figure was read at c7e4273578eea6838948ff14775f713ed9ceda6a or at the commit its line names, before the second merge. "Part 1" below is its code, bd7517c84be16568fb63a1e9afcdf949fe93f579, "the stack" is c93e03691396 in the figures read before the second merge. Figures of the finders' harnesses are the ones taken before this merge, at the heads each line or paragraph names.

## Mutation proof

PROOF custom_components/heatpump_optimizer/config_flow.py:3640 LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit

That line was drawn at 9e3988e0d469; the edit it reverts is unchanged here.

Part 1's 118 drawn mutants were run at b7adcdb326fccc7d1a31d553380830dc8ce465c2, and part 2's with `mutant_run.py --diff bd7517c8...HEAD`, each against the checks that cover its file. Survivors, by disposition:

- checks were added and each re-run and killed: four in `assistant.py` (the shown value of a duplicate, unsuggestible and inactive key; the 800 cap), five on the streak, `config_flow.py` `explicit=True` in the pre-fill save, the hand-back call in `coordinator.py`, three returns in `freq_control.py`, and `assistant.py` `super().__init__(detail)`.
- killed by a script other than the one first run: three on the ledger load's hand-over (the R11-HOTFIX-10416 cycle in `tests/entities.py`), the `services.py` `stage_proposal` call (`tests/assistant.py`), and `settings_index.py` `out.extend(...)` and its index loop (the whole of `tests/config_flow_steps.py`).
- no behaviour to kill: reverted docstrings, annotations and imports used only in annotations, a revert that only defines the unused `_RUNTIME_KEY`, and `assistant_flow.py`'s explicit error, which the export page sets itself.

The mutants of the price-source commit were run at e435c0ab2619: all but five were killed by the flow sections, one of the five changes nothing, and the other four, on lines the merge has since joined to the stack's reader, fall to `tests/features_surface.py` and `tests/features.py`, which drive the cycle's readers.

## Null control

At the merge base the finders' harnesses read each defect, and each harness's own control is unchanged at both ends. At part 1's head, with part 2's tests, 22 checks of the new flow sections and the on/off frequency check fail; all pass here (`tests/config_flow_steps.py` and `tests/features_actuation.py` were run again at this head). Each section holds its own control: a readable price is saved, one in force that is down does not block its page, a set-point alone leaves hot water off, another changed answer leaves the tanks alone, a source with suggestions opens its preview, a page that refuses nothing carries no placeholder, and undeclared or modulating compressors are still written. The goldens do not move.

D12 matrix, axes the diff reaches: price source (four pickers) x entity (missing, unavailable, unreadable, readable) x (new, in force, stored but unused) and x seam (user, reconfigure, wizard, options); entries (one, two) x identity write (options save to menu, options save and close, reauth, `assign_entity` on one entry, on all) x (held, free); hot water (off, unanswered) x kept field (window, default window, stored window, set-point); tank (buffer, wood) x stored (none, volume, probes, cleared) x answer (yes, no, unchanged) x after-save (menu, close); pre-fill source (prefix, device) x read (nothing, all set, suggestions) x switch (unchanged, changed); modulation (undeclared, modulating, on/off, legacy clamp) x mode (observe, control) x page and x cycle. `tests/config_flow_steps.py` and `tests/features_actuation.py` drive them.

## Figures

At this head. "The trial stack" is 740a5e5f5e578543ec35194c3b8c7b0c1f1e7742, which holds the groups merged here and not this one:

- `python3 tests/config_flow_steps.py`: 1169 checks, all passing
- `python3 tests/features_actuation.py`: 281 checks, all passing
- `python3 tests/closure.py no-copies`: clean
- `python3 tests/structure.py`: no budget raised; beside the trial stack class_excess_loc 16146 -> 16085, max_class_loc 7296 -> 7279, module_excess_loc 21296 -> 21238, seam_cut_total 409 -> 408
- Architecture score, beside the trial stack: dS +0.0017 IMPROVES, coord_footprint 2515 -> 2512: `python3 tools/audit/archscore/score.py --diff 740a5e5f5e57`
- Scope beside the trial stack: MODE: SCOPED, 43 scripts run, 1 out: `python3 tests/closure.py select --diff 740a5e5f5e57`. The 41 not named above were not run at this head; the whole test is asked for in the cloud and not read yet.

Before the second merge:

Harnesses come from the finders' refs `r12pre/find/D10-k1`, `D1-k3`, `D17-k1`, `D17-k2` and `D4-k2`, not this tree; each line gives the file's sha1. Part 1's were read at bd7517c84be1 and by its reviewer at 9c9b00685e9b.

- #4463 untested_accepted 3 -> 0, options_untested_saved 1 -> 0, readable_accepted 1 -> 1, setup_not_ready 1 -> 1: `B_price_entity_untested.py`, sha1 57ae49005adb
- #4463 class: price pickers the cycle reads unmonitored and stored unread, 4 at the merge base, 3 at part 1, 0 here, of 68 pickers: `python3 tests/config_flow_steps.py`, its section on every price source.
- #4465 dup_saved 2 -> 0, setup_dup_aborted 1 -> 1: `B_options_identity.py`, sha1 42c165e54ce3
- #4504 silent 5 -> 0, null_control_records 0 -> 0: `tibber_token_silent.py`, sha1 bb1862e2a900
- #4498 escaped 4 -> 0: `assistant_escape.py`, sha1 9460f9981c53; escaped 6 -> 0: `assistant_nesting.py`, sha1 da858e140070; envelope 2 -> 0, number 2 -> 0, debugger 1 -> 0, null 0 -> 0: `json_guard_escapes.py`, sha1 6f50911a9e13
- #4506 growth_ratio 16.07 -> 1.08, null_growth_ratio 3.73 -> 2.20 (the reviewer's host read 9.97 -> 1.09): `reason_quadratic.py`, sha1 5067e4c66289
- #4469 entry-keyed buckets 3 -> 0 with 3 of 3 writers run at both ends. `A_runtime_data.py` (sha1 fe099cb96eff) drives functions this removes, so it reads 3 at the base and cannot run at the head; the figure is a port of its metric over either tree's writers, sha1 65668a6e55a5, kept out of the tree under the instrument freeze.
- D17-s2-02 dhw_on_quick_no 0 -> 1, controls dhw_on_quick_yes 1 -> 1 and dhw_on_auto_offer 1 -> 1: `b_dhw_windows.py`, sha1 975c705d76b0, with one line added at both ends so that its made-up price entity passes part 1's check.
- D17-s1-04 ignored 4 -> 1 of 19 cases: `quick_setup_e2e.py`, sha1 85e74ce5cee7. Its own perturbation also reads 1.
- D4-s2-04 number_field_codes_without_range 6 -> 6: `error_keys.py`, sha1 600592e6e6c4. It looks for a digit in the catalogue text, and the range now arrives in a placeholder, so it cannot see the fix. The companion is `refused_fields_are_named` in `tests/config_flow_steps.py`: entries of the three errors that read no placeholder, per catalogue, 5 -> 0.
- D4-s2-02 and D12-s3-05: no finder harness was found on those refs. Read by this diff's tests: sources without a suggestion that open an empty preview 3 -> 0 of 5 (the other two, unreadable devices, were refused before), frequency writes on a declared on/off pump 1 -> 0.
- #4465 class: 13 functions write a config entry; 4 judge the identity through `identity_update`, reconfigure judges it a step earlier, 8 cannot change it and say why. Held by the entry-writer census in `tests/config_flow_steps.py`, registered as `plant_identity_held` in `tests/entities.py`.
- #4498 class: `python3 tools/audit/enumerate.py d1-parsers` lists 8 JSON sites. Closed here: `_parse_json_envelope`, `_read_stores`, `_parsed`. Already guarded: `_parse_ecl110_state`, whose caller handles what it documents raising. Not hostile input: the packaged strings in `services.py`, and three in-memory copies in `SnapshotRing.take`.
- #4504 class: `config_flow.py` has 3 broad excepts; the other 2 already log.
- #4469 class: the plan handover and its stamp stay in `hass.data` under the entry id, because they must outlive `runtime_data` across a reload.
- #4498 domain: every setup key and one unknown key against 19 hostile values, in `test_hostile_answers` of `tests/assistant.py`.
- D17-s1-04 class: `git grep -n "quick_setup.derive(" -- custom_components` gives 2 callers, both passing what is stored.
- D4-s2-02 class: `git grep -n "_prefill_schema(suggested\|_prefill_fields(suggested" -- custom_components` gives 2 preview pages, both refusing an empty one.
- D12-s3-05 class: `git grep -n "_freq_mode() \|mode_in_force(" -- custom_components` gives the one rule and its readers; `_command_frequency` is the only writer.
- Architecture score, beside the stack: dS +0.0017 IMPROVES, coord_footprint 2515 -> 2512: `python3 tools/audit/archscore/score.py --diff c93e03691396`
- Structure, beside the stack: class_excess_loc 16159 -> 16098, max_class_loc 7297 -> 7280, module_excess_loc 21310 -> 21252, seam_cut_total 409 -> 408, recorded; none raised: `python3 tests/structure.py`
- Class ratchet: no class above its record; N-restore-race, N-silent-zero and N-solve-recompute each read one below: `python3 tests/class_ratchet.py`
- Scope beside the stack: MODE: SCOPED, 40 scripts run, 4 out: `python3 tests/closure.py select --diff c93e03691396`. 38 are green, each run by its own command, four at a time, `harness_headers.py` alone. They were run at 76770a5ebd9a, and what the later merge of ab8f1d389fc6 can reach was run again at ce469962643a: `entities.py`, `features_plan.py`, `guard_pins.py`, `structure.py` and `class_ratchet.py`, all green. The last commit splits one comment sentence that merge brought over the 40-word limit, and `doc_claims.py` is green at the head. `golden.py` is `env_drift.py --all` in drift mode.
- `stress.py` was not run on the merged head. At 328eb0f7d3fd, before the merge, 1 of its 136 checks was red: `light_new/winter` cost 57.7x this host's reference solve, against 55.0x, three times the cost recorded on another machine. The same run judged all 54 scenarios beside main on this host: none re-planned, no solver work grown, whole-solve CPU 0.973x at the median. This diff holds no solver module, and CI skips the script on it.
- Goldens beside the stack: no drift, no claim: `python3 tests/env_drift.py --all c93e03691396` and `node tests/card_drift.mjs c93e03691396`.
- `tests/ha_floor_names.json` gains `AbortFlow` and `async_get_cached_translations` at 2025.6.0, from `python3 tests/ha_floor.py record` with its cache filled from the released source.
- Audit scopes: D5 s2 held 4513 units against 4500, so `dev/audit/config/scopes.json` moves `tools/release/**` to the scope beside it, the two lines of `handoff/r12-fix-4843-scope` (69b4891c) byte for byte: `python3 tools/audit/check_scopes.py --repo .`
- 51 ledger pins of rewritten lines are deleted, as `python3 tools/pr/ci_predict.py` asks.

## Unpinned sites

- custom_components/heatpump_optimizer/assistant.py:357 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant.py:472 BOOLOP: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant.py:472 CMP_BOUND: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant.py:472 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant.py:474 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant.py:597 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant.py:641 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/assistant_flow.py:232 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/config_flow.py:446 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/config_flow.py:451 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/config_flow.py:454 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/config_flow.py:459 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/config_flow.py:468 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/config_flow.py:470 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/config_flow.py:906 BOOLOP: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/config_flow.py:906 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/config_flow.py:908 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/config_flow.py:2311 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/config_flow.py:2317 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/config_flow.py:2776 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/config_flow.py:2781 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/config_flow.py:3358 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/config_flow.py:3638 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/config_flow.py:3656 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/config_flow.py:3659 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/config_flow.py:3909 BOOLOP: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/config_flow.py:3909 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/config_flow.py:3911 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/config_flow.py:3964 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/coordinator.py:2905 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/coordinator.py:9426 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/coordinator.py:10359 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/freq_control.py:82 BOOLOP: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/freq_control.py:82 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/freq_control.py:95 BOOLOP: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/freq_control.py:95 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/freq_control.py:100 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/freq_control.py:109 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/freq_control.py:111 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/freq_control.py:113 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/freq_control.py:115 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/freq_control.py:123 BOOLOP: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/freq_control.py:123 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/freq_control.py:125 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/grid_fee.py:108 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/inputs.py:944 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/inputs.py:960 BOOLOP: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/inputs.py:961 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/inputs.py:964 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/number_restore.py:76 BOOLOP: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/number_restore.py:76 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/price_model.py:901 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/quick_setup.py:188 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/quick_setup.py:192 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/quick_setup.py:194 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/quick_setup.py:197 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/scenario_offer.py:168 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/scenario_offer.py:199 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/scenario_offer.py:269 BOOLOP: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/scenario_offer.py:270 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/scenario_offer.py:370 BOOLOP: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/scenario_offer.py:638 BOOLOP: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/scenario_offer.py:638 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/services.py:1108 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/services.py:1117 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/settings_index.py:154 BOOLOP: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/settings_index.py:154 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/settings_index.py:156 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/settings_index.py:160 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/settings_index.py:174 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/settings_index.py:181 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/settings_index.py:206 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/settings_index.py:208 GUARD_OFF: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/settings_index.py:210 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix
- custom_components/heatpump_optimizer/solve_gate.py:122 RETURN_DEL: killed by this diff's tests, pinned by mutation-autofix

## Red checks

- `tests / mutation`: red by construction on the sites under `## Unpinned sites`. The cheaper detector is `tools/pr/ci_predict.py`, which named them before the push at no standing cost; mutation-autofix pins a killed site after it.
- `arch-score / arch-score`: red at b1ba6677b180, a commit of the merged stack (coord_footprint 2512 -> 2522 with no section to explain it), and green at the stack's tip c93e03691396. The cheaper detector is `python3 tools/audit/archscore/score.py --diff`, run here before the push at no standing cost.
- `tests / fast`: red at c93e03691396, the stack's earlier tip, and at 76770a5ebd9a, this branch's merge of it: the #4479 census in `tests/features_plan.py` did not know three new forecast fields. `handoff/r12-fix-4909-whatif` (ab8f1d389fc6) repairs the census and is merged here, where the script is green. No cheaper detector than that script exists.
- `governance / wave-script`: red at c70ca3d1 and 81a35b0c, commits of the stack: `fold_ledger.py check` found N-instrument-locator with an analysis and no recorded barrier. It reads clean here. The cheaper detector is `python3 -I tools/audit/fold_ledger.py check`, a second or two before a push.
- `tests / closures`: red at three commits of the stack: `tests/validate.py` defined a name production holds (03d67b19), found at no cost by `python3 tests/closure.py no-copies`, which is clean here; and a closure read `UNDER-SCOPED` (f57c2603), which `closures-autofix` repairs after the push and no cheaper detector finds.
- `tests / fast`, at four earlier commits of the stack: the class ratchet at 81019ef9, ad1ea5dc and 24a62a5f, and an untyped entry parameter at 211b9612. `tests/class_ratchet.py` and `tests/doc_claims.py` are the cheaper detectors, about two and eight minutes, and both are green here.
- `tests / mutation-autofix`: red at 9a8f8189 and ad1ea5dc, commits of the stack, for added sites a seat had still to answer. No cheaper detector exists than the measurement itself.
- `pr-contract / pr-contract`: red at 03d67b19 and e3bcf5b8, commits of the stack whose body did not name the red `tests / closures`. The cheaper detector is `tools/pr/prepr.sh`, run here on this body.
## Approval

Pending the approving review of `@tvofi` (`owner_gate`), and asked by the merged stack, not by this group: #4909 updates step 9 of `dev/governance/dimensions/D15.md`, and its own body records the open decision. This group's diff touches no policy file. No approval is claimed here.

## Architecture score

- coord_footprint: 2516 -> 2512 beside main 0437a8e4b41f, and literal_clone_copies 92 -> 88: dS +0.0657 IMPROVES. Beside the trial stack this diff takes coord_footprint from 2515 to 2512. Nothing rises.

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
