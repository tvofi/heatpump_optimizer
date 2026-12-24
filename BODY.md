Batch B of round 12: eight reviewed changes, merged one after the other on batch A (`handoff/r12-batch-a`, `a0fcecb386756d1ebf08e13d0d79550722095b0c`), which merges first. Until it does, the diff against main carries batch A too.

Closes #4463
Closes #4465
Closes #4504
Closes #4498
Closes #4506
Closes #4469
Closes #4672
Closes #4673
Closes #4676
Closes #4683
Closes #4684
Closes #4685
Closes #4577
Closes #4653
Closes #4663
Closes #4659
Closes #4692
Closes #4665
Closes #4439
Closes #4725
Closes #4489
Closes #4502
Closes #4533

Refs #4677: `D7-k1-28` and `D7-k1-29` are fixed here; `D7-k1-17` is not.
Refs #4731: the class roll-up; its members stay open.

## What it holds

Each item was reviewed at the sha in the second column. Its own body has the behaviour per finding, the proofs and the figures.

| item | reviewed sha | merged by | its body | its verdict | in one line |
|---|---|---|---|---|---|
| R12-SEAM-services-repairs-F | `307e469a09beaac736c71c52c8321c0d6a01cccf` | `df0b99e500b7` | `handoff-body/r12-fix-services-repairs-f-r3` | `probe/pre-services-repairs-f-307e469a-local` | what the services and the repair notices say is what happened |
| #4910, R12-NZONE-SCHEMA | `875864e07b5c0677edc5093e63c0974261220ee1` | `038f792835a4` | #4910 | `probe/pre-4910-875864e0-local` | the zone-group schema; no form writes it and no model reads it yet |
| #4858, R12-SEAM-structure-counters | `2395affaddb8cf5e0e42aa5e6b2df4327cdc23f1` | `05ca869d8fbb` | #4858 | `probe/pre-4858-2395affa-local` | `tests/structure.py` counts every spelling its docstrings claim |
| #4809, R12-SEAM-money-tariff | `f51da01d7341e4b34f786e310b3f320f4aa41e08` | `508aca708b88` | #4809 | `probe/pre-4809-f51da01d-local` | money, tariff and capacity-limit pricing |
| #4912, R12-TEXT-act-wrong-first | `2e6ed20c19aa975a11d6fae6629a05d16b5db677` | `f563ce82d077` | #4912 | `probe/pre-4912-2e6ed20c-local` | twelve texts that made a user act on a wrong fact |
| R12-SEAM-config-validation | `0c5a4ee27ab647b8ab31831a256f8254026ff918` | `35b38ff0c0ae` | `handoff-body/r12-fix-config-validation-p4` | `probe/pre-config-validation-p4-0c5a4ee2-local` | what a flow takes is judged before it is stored |
| R12-MOVE-M2-SOLVE-PIPELINE part P2 | `274e7467c4f6aadbfc99977efcae0aebb680da4c` | `d35e97733792` | `handoff-body/r12-fix-m2-p2` | `probe/pre-m2-p2-274e7467-local` | the fuse guard in the scheduled solve is pinned; tests only |
| scope-relief | `e7e0fafda0edc98507a7be725b9cda82787774cb` | `e7e0fafda0ed` | `handoff-body/r12-scope-relief` | `probe/pre-scope-relief-e7e0fafd-local` | two D5 audit seats take 13 modules from a full one; configuration only |

#4910, #4858, #4809 and #4912 are open pull requests; their changes land here. The issues above are each closed once: batch A (#4915) closes none.

### Resolved by hand

| merge | file | taken |
|---|---|---|
| services-repairs-F | `coordinator.py`, the efficiency-drop notice | their notice call with the entry, and batch A's separate text for a month without a cost |
| services-repairs-F | `coordinator.py`, `_freq_watchdog` | their notice call with the entry; the learning gate keeps the hot-water split |
| services-repairs-F | `tests/features.py`, the refused undo | their key for the refusal, batch A's wording |
| services-repairs-F, #4910, #4912 | `tests/features_surface.py`, `tests/features_inputs.py` | both sides added a section at the same place; every section stays |
| #4910 | `entry_config.py`, the reset's list | the zone groups are added; the two entity lists stay out, because a reset already keeps them by the type they are read as |
| #4910 | `store.py`, `tests/features.py` | batch A's sensor domains and every `zone_loss_*` domain; both names in the test's list |
| #4809 | `coordinator.py`, the learned capacity limit | see below |
| config-validation | `coordinator.py` | `_entity_price` is gone, since nothing reads it; `_audit_price_units` keeps its entry |
| config-validation | `services.py`, `assign_entity` | both checks: a shared entity is refused first, then every entry is judged before one is written |
| config-validation | `tests/entities.py`, `tests/features.py` | both sides' names |
| #4809, config-validation | `tests/features_frozen_budgets.json` | the merged script's own line count |

**The learned capacity limit.** Two changes met here. Batch A reads a sample at the outlet the pump charged the buffer at (D2-s2-02). #4809 holds a sample at its bucket's floor temperature (#4653). The merged rule does both: a sample is divided by the COP at the outlet it was delivered at and multiplied by the COP at the bucket's floor, and the limit divides by that same floor COP. So today's buffer temperature moves no limit, and a direct plant reads as before.

### Added beside the merges

- `quiet_windows.py` imports `silent_mode` at module level instead of inside two functions. #4858's rule reads a symbol that only a function imports as dead, and `silent_mode.level_floor_kw` was one. `silent_mode` does not import `quiet_windows`, so there is no cycle.
- `tests/seam_map.json` names the seam of `coordinator._store_admitted`, a helper from batch A. `tests/structure.py` refused the batch without it at `f563ce82d077ddf867d221d1406d098d21ba4d0b`, while batch A passes alone.
- `tests/closures.json`: `tests/features_cycle.py` and `tests/features_dhw.py` read `silent_mode.py` now that `quiet_windows.py` imports it at the top. Recorded with `derive_closures.sh --single`.
- `price_model.series_error`, which #4463's repair added, read a price series without naming an owner for its log lines, and the owner check in `tests/entities.py` refused it. Its two callers in the forms now hand it `hass`. A series with implausible rows then logs its warning once while it lasts, not at every check of the form. The running plan's readers hand in the config entry, so a form's check does not touch their warning.
- `tests/closures.json`, batch A's entries: `tests/features_actuation.py` reads `process_worker.py`, `tests/guard_pins.py` reads `silent_mode.py`, `tests/features_model.py` reads `strings.json`.
- `tools/audit/enumerate.py`: `d1-inputs` reads an `endswith` that takes a tuple; its self-test covers it.
- `tests/mutation_ledger`: three rows are re-keyed to the reworded line in `quiet_windows.py`, and the triage of a floor that #4809 removes is deleted.

### Not built here

- D16-s2-01 (high) and D9-s2-01 stay open for parts P4 and P5 of R12-MOVE-M2-SOLVE-PIPELINE, as does issue #3794.
- Ids of these groups without a published section stay open carries on the roster.

## Items without a pull request of their own

Findings and null controls in full, taken from the bodies named above; those bodies also hold the mutation proofs and figures. "Head" in them is the item's own head, not this one.

### R12-SEAM-services-repairs-F

Reviewed at `307e469a09beaac736c71c52c8321c0d6a01cccf`: merge, `probe/pre-services-repairs-f-307e469a-local`. Closes no issue; its findings are named by finding id.

- D10-s2-02 and D6-s6-03: a repair notice's id is shared by every entry, and nothing knew which entry a notice spoke of. A healthy second entry deleted the first one's, and a reload left up any notice that only the unloaded instance remembered raising. `issues.py` now keeps each notice's holders. A clear drops one entry's hold, and the notice stays while another holds it, showing that entry's own values. An entry's release drops what it holds, unless the notice is persistent. The finder's perturbation, the entry in the id, was not taken: it renames every notice, and a persistent one raised by the previous release would be stranded under its old id. Known limit: the holders live in memory, so after a Home Assistant restart a persistent notice is held again only once its own entry raises it.
- D1-s3-79: an ECL110 publish, the supply write and the compressor frequency write log one ERROR when the failure starts and one line when it ends. The stack below already latches all four, so this group's own latches are dropped and its check stays.
- D17-s3-05: `apply_manual_plan` refuses hot-water slots on an entry without hot water, as `set_boost` does. An empty list, which forces the channel off, stays accepted.
- D17-s3-02 is D6-s11-06 below, found twice. D17-s3-03 is closed by #4860: its three combined layout-and-wood calls are the cases of the check "#4453: apply_topology validates layout against data | options | this call's toggles", green at the merge base.
- D6-s6-07: the repair dialog states the temperature it writes. A set-point entity whose own maximum is under the disinfection or minimum temperature has a standing notice of its own, `dhw_setpoint_maximum_too_low`. It is not fixable, because no write can reach the temperature. It also speaks where nothing did before: a pump already at a maximum of 45 or 50 °C.
- D6-s11-04: `apply_topology`'s refusals name the layout and its requirement with the setup page's own words (`topology.layout_words`), in the install's language and for floors named by position.
- D6-s11-06: every writer of hot-water or quiet windows asks `quiet_windows.save_overlap`: `set_thermal_parameters`, `apply_schedule`, `simulate_plan`, the **Hot water** options page and the suggested-keys page. It judges the per-weekday fields too, and the default schedule an install that never stored one plans by. A contradiction already stored does not refuse a save that leaves it as it was. An install without hot water has no hot-water window to judge, whatever schedule is still stored: see B1 below.
- D6-s11-09: `run_optimization`, `simulate_plan` and `restore_learned_snapshot` name a cause only when it is every listed entry's. A factory reset's undo that Home Assistant refused has its own text. The button and the action share one wording, `services.not_run_error`.
- D6-s8-01/auth-as-solve-failure: a refused Tibber sign-in is reported as that, and any other refresh that failed before a solve no longer blames the solve. A solve that did fail is still named.
- Lead 6 (D5-s4-11): `set_thermal_parameters` refuses a thermal mass under 0.1, the floor `ThermalParameters.clamp` raised it to without a word.
- Lead (catch-up D6 m2): `assign_entity` refuses a sensor the options page calls shared with a room heat source, when this call introduces the sharing.
- Lead 5 (D5-s4-11): closed, it does not reproduce. The schema admits a wood efficiency of 500 or a price of -5, but `_wood_override_fuel` returns none for both, so the what-if is refused as `wood_fuel_not_ready`: 0 of 2 are priced. Without `wood_slots` the two fields are not read.

Text written to the new behaviour here: the thermal-mass ranges, the overlap rule and the hot-water slots in `docs/configuration.md`, the repair list in `README.md`, and the dialog in six languages. The sentences left in D5-s4-11, D6-s6-08 and D6-s8-01 stay with their text group.

The review blocked `c2efbac3` once (B1): an untouched **Hot water** page on an install without hot water was refused. The page and the what-if now judge the windows the entry keeps, and a stale schedule without hot water refuses no off window (N1).

Behaviour per supported setup:

| setup | behaviour | null control |
|---|---|---|
| two entries | a healthy one's checks, and its release, leave the other's notices up | the raising entry's own clear and release take them down |
| no hot water | the maximum's notice is silent; `apply_manual_plan` refuses hot-water slots | with a tank each acts; space slots and an empty hot-water list are pinned |
| no hot water: never set up, switched off, or switched off with a schedule still stored | the **Hot water** page saves untouched and with another field edited, and turns nothing on; a what-if, and an off window sent to any of the three actions, is not refused for an overlap | off window 02:00-03:00, or none: saved the same; clashing windows typed on the page turn hot water on and are refused, clear ones are stored |
| hot water on | clashing windows typed on the page are refused | its own clear windows, and the default schedule already in force, save untouched |
| set-point entity, maximum 45 to 59 °C | the dialog states the value written; the maximum's notice stands | 60 and 70 °C: the dialog says 60, no such notice |
| set-point entity on a 0.5 °C step, or in °F | 57.5 °C written and stated; 131 °F stated as 55 °C | a 140 °F maximum: 60 °C, no such notice |
| no set-point entity | nothing | same as main |
| no valve; two zones with a valve; two zones, floors by position; one zone with a valve | refusals in the setup page's words | an install in English, or in a language with no catalogue, reads the English page |
| quiet off window stored | overlapping hot-water windows refused by all five writers | a clear window, another weekday, or no off window is stored |
| per-weekday hot-water windows | a clash on its own day is refused | the weekday switch off, or a day's own clear window, is stored |
| room heat source configured | a sensor it holds is refused elsewhere | its own sensor, no source, a clear, or an unrelated slot is stored |

Null control: The finders' and the judge's harnesses, run each over the production tree of its commit. The five finders' harnesses were run at the merge base `29be5a78490e575a46c17cc2798f3d868a6f12c8` and at `72a1ee4c`, called this head in the table; they were not run again on the merge with the stack. On the stack the D1-s3-79 row reads 0 without this group. The "driver run on both trees" rows of D10-s2-02, D1-s3-79 and D17-s3-05 were taken at `7e94959a` and `c2efbac3`, and their checks are green at this head. The two rows of this repair compare `7e94959a`, `c2efbac3` and `9b4f1c8a`, this head's tree before main was merged in.

| finding | harness (sha1) | metric | merge base | head | unmoved control |
|---|---|---|---|---|---|
| D6-s6-03 | `exec_reload_notice.py` (`6d2879e2c1ae`) | `notices_left`, 36 scenarios | 35 | 0 | the live arm clears every one at both |
| D6-s6-07 | `exec_setpoint.py` (`bb9a3f1b4078`) | what the dialog says against what it writes, maximum 55 | says 60, writes 55 | says 55, writes 55 | maximum 70: says 60, writes 60 at both |
| D6-s11-04 | `f_topology_splice.py` (`f15f21c17680`) | `english_placeholders` of 21 | 21 | 0 | see below |
| D6-s11-06 | `f_off_overlap.py` (`02a3c57d45f4`) | `accepted_overlaps` | 2 | 0 | `null_quiet_field_sent` 0 and `control_no_overlap_accepted` 2 at both |
| B1, the page | the check "without hot water the Hot water page saves as it is shown", which drives `async_step_hot_water` with the form's own values; the reviewer's script is not in its evidence, so its table's rows were rebuilt from the text | saves refused, of 6 (three installs with off window 06:00-07:00, untouched and with one field edited) | 0 | 0 (4 at `c2efbac3`) | off window 02:00-03:00 or none: 0 of 12 at all three |
| B1, the what-if, and N1 | the check "without hot water no action refuses for an overlap", its driver run on all three trees | cells refused as an overlap, of 36 (three installs, three actions, four calls) | 13 | 0 (11 at `c2efbac3`) | the 9 cells `set_thermal_parameters` refuses for want of a tank are 9 at all three |
| D10-s2-02 | the check "a healthy second entry deletes none of the first one's notices", its driver run on both trees | of the notices a faulty entry raises, those a healthy second one deletes | 7 of 7 | 0 of 8 (the eighth is the new maximum's notice) | the raising entry's own release clears them |
| D1-s3-79 | the check "D1-s3-79", its driver run on both trees | log lines beyond the first per failure, four writes, five failing cycles | 16 | 0 | each failure still logs its first ERROR |
| D17-s3-05 | the check "D17-s3-05", its driver run on both trees | hot-water slots pinned with no tank | pinned | refused | the same slots with a tank, and space slots without one, are pinned at both |
| D6-s11-09, D6-s8-01 | `f_false_rows.py services` (`f84c2e732d85`) | `false_services` of 5 | 5 | 0 | `errored` 0 at both |

Two of these harnesses read the fix wrongly in one arm. `f_topology_splice.py`'s null compares with the English page while its install stays Norwegian, so it goes from 0 to 21 when the refusal starts to speak Norwegian; the check "D6-s11-04" drives an English install and reads 0 of 15. The judge's `j_setpoint.py` expects an empty notice list at a maximum of 45 or 50 and stops there at the head, where the new notice now stands; the check "D6-s6-07" sweeps the same seven maxima.

The first head's new checks against the merge base's production: every finding's block has a red check or cannot run there, and what is green is a null control or lead 5.

### R12-MOVE-M2-SOLVE-PIPELINE part P2 (fix-m2-p2)

Reviewed at `274e7467c4f6aadbfc99977efcae0aebb680da4c`: merge, `probe/pre-m2-p2-274e7467-local`. Closes no issue.

Three checks in `tests/features_cycle.py` drive the real `_solve_record` with a 22 A one-phase fuse (5.06 kW) and read the lowest per-step ceiling handed to the solver: 8 kW and 2 kW of house load with the guard on, 8 kW with it off.

The finding is a gap in the tests, so each check is proven against a mutant of `_solve_record`. By hand, one exact replacement per copy of the tree, then `PYTHONPATH=tests/hastub python3 tests/features_cycle.py`:

| mutant | over the fuse, want 0.0 | below it, want 3.06 | guard off, want None | red |
|---|---|---|---|---|
| none | 0.0 | 3.06 | None | 0 of 17 |
| clamp removed | **-2.94** | 3.06 | None | 1 of 17 |
| flag negated | **None** | **None** | **0.0** | 3 of 17 |
| house load dropped | **5.06** | **5.06** | None | 2 of 17 |

Two ledger pins under `tests/mutation_ledger/killed_by/coordinator.py/`, each re-verified by `python3 tests/mutation_table.py --anchor '<anchor>' --scripts tests/features_cycle.py`, which reads `PIN RE-VERIFICATION: 1 reproduced, 0 not reproduced`:

- `HeatPumpOptimizerCoordinator._solve_record CLAMP_DROP 78aeaf6a`: the clamp removed.
- `HeatPumpOptimizerCoordinator._solve_record BOOLOP e811d77f`: `and` becomes `or`, so the flag no longer decides. The inventory has no operator that negates the flag, and the ledger refuses a pin for a site it does not draw, so the flag's pin is this mutant; the negation itself is the by-hand row above.

Null control: The unmutated row: all three checks pass on the base's production code, which this diff leaves byte-identical (`git diff --quiet 740a5e5f5e578543ec35194c3b8c7b0c1f1e7742 HEAD -- custom_components` exits 0). The ledger's own null control, a comment-only edit, survives `tests/features_cycle.py`.

### scope-relief

Reviewed at `e7e0fafda0edc98507a7be725b9cda82787774cb`: merge, `probe/pre-scope-relief-e7e0fafd-local`. Closes no issue.

D5's text seat s4 held 4486 of its 4500 units, and four production changes are still to come. Two groups of whole files move out of it, in `dev/audit/config/scopes.json` only:

- `custom_components/heatpump_optimizer/r*.py`, 228 units, to s5.
- `custom_components/heatpump_optimizer/l*.py`, 217 units, to s9, whose block is the rest: leaving them out of s4's list is enough.

No cap changes, no file is without a seat, and no brief names the files of these seats.

s7 stays at 4472 of 4500. It holds one file, `tests/features.py`, so no move of whole files can relieve it. That file is frozen in lines, so its units can grow only by a rewording inside it.

| D5 seat | before | after | room |
|---|---|---|---|
| s2 | 4353 | 4353 | 147 |
| s3 | 4225 | 4225 | 275 |
| s4 | 4486 | 4041 | 459 |
| s5 | 3925 | 4153 | 347 |
| s6 | 4077 | 4077 | 423 |
| s7 | 4472 | 4472 | 28 |
| s8 | 4079 | 4079 | 421 |
| s9 | 3981 | 4198 | 302 |
| s10 | 4039 | 4039 | 461 |

Null control: Every D5 seat but s4, s5 and s9 reads the same units before and after.

### R12-SEAM-config-validation

Reviewed at `0c5a4ee27ab647b8ab31831a256f8254026ff918`: merge, `probe/pre-config-validation-p4-0c5a4ee2-local`. Its six issues, #4463, #4465, #4469, #4498, #4504 and #4506, are listed at the top. Its harness figures are in its body.

- **#4463** Each price source is read with the reader the cycle uses: `price_model.series_error` for a price series, `InputReader` and `inputs.reading_price` for a live number. An unreadable one is a translated form error. One already in force is not read again, so a feed that is down does not block an unrelated edit; one stored while nothing read it is read by the save that puts it to use.
- **#4465** `identity_update` raises `AbortFlow("already_configured")` when another entry holds the plant, so both options save paths and reauth store nothing. `assign_entity` judges every target before it writes one, and refuses with `assign_entity_duplicate`.
- **#4504** A Tibber token check that could not be made logs one debug line: the exception's type, or the HTTP status. The message and the traceback are left out, because either can quote the token.
- **#4498** The envelope refuses deep nesting and lone surrogates, a number too large for a float is out of range, and AI Task data JSON cannot carry is no answer. A refused container or an integer past 64 bits is shown by its type, so the service can send its reply. `debugger._parsed` and `_read_stores` refuse deep nesting.
- **#4506** A reason is cut to 800 characters before its link patterns run.
- **#4469** The staged proposal is keyed by `entry.runtime_data`, the worker-fallback streak sits on the coordinator's existing solve gate, and the scenario backfill gets its inputs as arguments. Three `hass.data` buckets and their hand cleanups are gone.
- **D17-s2-02** Hot water windows kept in the wizard's device pre-fill switch hot-water planning on, with the rule the options page already uses (`dhw_windows_save_updates`, #4433).
- **D17-s1-04** A tank answer that differs from the entry's own is stored either way (`quick_setup.tank_answers`). "Yes" to a wood tank is kept without a sensor. "No" clears its volume and its probes, and "no" to a buffer records the 35 L default. An answer that does not change writes nothing, so a refined volume is no longer reset to 500 L when another question changes.
- **D4-s2-02** The pre-fill page refuses a source that suggests nothing, on the page. The offer switch sits on that same form, so a submit that changed only the switch is saved.
- **D4-s2-04** `stored_value_out_of_range`, `scenario_invalid_number` and `assistant_brief_failed` name each refused setting, by label and accepted range, in all six languages. The range is the declared one, not the widened one.
- **D12-s3-05** Frequency control is refused for a compressor declared on/off, on both pages that can complete the pair. A stored pair only observes, and the first cycle writes back the frequency an earlier release held, with nobody asked; a latched fault holds that write too.

**Unbuilt:** D10-s1-03. The finding texts (`design-input/r12-finding-texts` at f6b271e88e) hold no section for it, so it stays open in the plan; no later stage's work changes with it, so nothing is forwarded below.

Alternatives that lost: refusing a weather entity with no state would block setup while a weather integration loads, for something the plan already survives and reports; a repair issue per dead price would report after the wrong number was planned with; a form error for #4465 would need every page that can hold an identity slot to judge it; the coordinator in a context variable for #4469 would be kept alive by any task that copied the context; linear link patterns for #4506 change which texts match; a stored flag per tank would be a new option key for what a volume already says; the setting's key alone in the error text does not match what the page shows, and stays only as the fallback before the labels are loaded.

Behaviour changes a reader should know: an options save, a reauth or an `assign_entity` call that would copy another entry's heat pump is now refused where it was stored (#1799 B1 had chosen to store it under the old id, and its check in `tests/entities.py` is changed with it). An install with frequency control on a compressor declared on/off, or with the older `clamp_planned_levels` on, stops writing a frequency. Turning the pre-fill offer on or off is one submit instead of two.

Null control: At the merge base the finders' harnesses read each defect, and each harness's own control is unchanged at both ends. At part 1's head, with part 2's tests, 22 checks of the new flow sections and the on/off frequency check fail; all pass here (`tests/config_flow_steps.py` and `tests/features_actuation.py` were run again at this head). Each section holds its own control: a readable price is saved, one in force that is down does not block its page, a set-point alone leaves hot water off, another changed answer leaves the tanks alone, a source with suggestions opens its preview, a page that refuses nothing carries no placeholder, and undeclared or modulating compressors are still written. The goldens do not move.

D12 matrix, axes the diff reaches: price source (four pickers) x entity (missing, unavailable, unreadable, readable) x (new, in force, stored but unused) and x seam (user, reconfigure, wizard, options); entries (one, two) x identity write (options save to menu, options save and close, reauth, `assign_entity` on one entry, on all) x (held, free); hot water (off, unanswered) x kept field (window, default window, stored window, set-point); tank (buffer, wood) x stored (none, volume, probes, cleared) x answer (yes, no, unchanged) x after-save (menu, close); pre-fill source (prefix, device) x read (nothing, all set, suggestions) x switch (unchanged, changed); modulation (undeclared, modulating, on/off, legacy clamp) x mode (observe, control) x page and x cycle. `tests/config_flow_steps.py` and `tests/features_actuation.py` drive them.

## Head

ae0c5f19093cd65c19e4887262a3099140c87f99

It holds the live head of #4910, `e8f3eaaaa924baabfdfc2c4da9e7946e4a8704b5`, whose pins were already in the tree. The verdict on the combination is `probe/pre-batch-b-4623d0ed-local`: merge, at `4623d0edbece451292d3d31bd79af3880a78a15b`. The verdict on what came after it is `probe/pre-batch-b-ae0c5f19-local`: merge. That is batch A's closure entries `484125722f45ed08b12804a3d770a0054067e331` and `aae53e532b582dd033d663b92481ad5bc50d204c`, its census repair `3d236d7186`, the owner of the price check's log lines `1df3e15daf` and twelve of batch A's pins. The head holds main `4230235afbe0edc4e69dd97d00a50e8d09b10683`, which brings #4899. The product files that differ from `f452357c` are the three of `1df3e15daf`: `price_model.py`, `config_flow.py` and `scenario_offer.py`.

## Mutation proof

Each item's proof is in its own body, taken at the head that body names. New here is the merged capacity rule:

- In `_fold_capacity_envelope`, the sample's COP read at the buffer's own temperature instead of the charging outlet: the D2-s2-02 check in `tests/features_model.py` fails. A healthy pump behind a throttling valve then reads 9.03 % short of its rating. Unmutated, the two sections pass, 35 of 35.

## Null control

In the same run a direct plant, which has no throttling valve, reads 0 % short with and without that mutation, and a pump delivering 60 % is still limited 40 % down. The review's own probe reads no limit for a healthy pump and 0.800 of the maximum for one delivering 80 %, in 16 of 16 cases each.

## Figures

Read at `f452357c7f3f660bd2367f16ba45f03e7cc067bb` unless a line names another, 2026-12-24. Between that commit and this head the product changes by four lines, the owner of the price check's log lines; the feature scripts do not change.

- `tests/structure.py`, on `8cb205e9d2838f1702531592b696d78d9c56f144` merged with main `5d92b1e54c87464e1f6ac99a71db15af14b6568a`: passed. Only `tests/mutation_ledger` changes between that commit and `f452357c`.
- Its rows here, with main `b3809bfe` in brackets: `class_excess_loc` 16040 (16181), `max_class_loc` 7212 (7316), `module_excess_loc` 21169 (21328), `seam_cut_total` 408 (409), `in_function_copies` 4 (6). No row that main has rises, and none is above batch A's.
- #4858's three new rows: `dead_class_constants` 4, `dead_nested_functions` 0, `inherited_excess_loc` 891. #4858 alone reads 882; config-validation adds 3 lines to a base of the config flow and 6 to the bases of the options flow.
- `tests/closure.py no-copies`: passed at `d35e97733792fb94f374fb36f8a829c26afc9ed4`, whose test and production files are `f452357c`'s.
- The rows of `tests/mutation_ledger`, 10166 at `599b556b65b6288f046449e47ba006a950a4f39b`: each names a line its file still holds.
- `tests/features_model.py`, the #4653 section and the learners-admission-F section alone, at `f452357c`: 35 of 35.
- `tests/features_plan.py`, its section with the #4479 census alone, at `f452357c`: 13 of 13. #4809 adds a field that census walks.
- `tests/features_surface.py`, the three sections of services-repairs-F, #4912 and the parsed options alone, at `f452357c`: 54 of 54.
- On batch A with config-validation, `3acc44e40ae87dcbb7b083041f420f9654e61f73`, before the join: `tests/config_flow_steps.py` 1173 of 1173, `tests/features_actuation.py` 281 of 281, `tests/guard_pins.py` 636 of 636, `tests/class_ratchet.py` passed.
- Review probe of the capacity limit at `f452357c`: 192 of 192 cases right (`probe/pre-batch-b-f452357c-local`).
- `tools/audit/check_scopes.py` on scope-relief, `e7e0fafda0edc98507a7be725b9cda82787774cb`: rc 0. D5's s4 holds 4041 of 4500 units, from 4486; s5 4153, s9 4198; s7 stays at 4472.
- At `ae0c5f19093cd65c19e4887262a3099140c87f99`: the owner check of `tests/entities.py` alone passes, and fails at `c0b4ac45ed`, before the repair, naming `price_model.series_error`. 768 sites are unpinned (cap 779), against 780 before. `closure.py no-copies` passes and no ledger row is stale.
- `tools/pr/ci_predict.py` at the same head: `under-scoped`, `self-test-reads` and `class-ratchet` pass. At `86b02645` and `c0b4ac45`, before the four lines: `inert-siblings`, `left-inert`, `no-recording`, `orphans`, `layout`, `wiring`, `privacy`, `mutants`, `agreement`, `selftest-scope` and `step-replay` pass. Its `graders` did not finish and its `mutation` was not run.
- Not run here on the joined head, and left to the cloud's whole test: the other test scripts, `tests/entities.py` and `tests/config_flow_steps.py` among them, and the rest of the three scripts above.

## Unpinned sites

These 238 added sites have no ledger row at `ae0c5f19093cd65c19e4887262a3099140c87f99`, against main `4230235afbe0edc4e69dd97d00a50e8d09b10683`. They are the contained changes' own sites, batch A's among them. The items' bodies name the script that kills each of theirs; none was driven again here. Each is left to `mutation-autofix`; a site that survives blocks the landing. Twelve of batch A's, measured at `a0fcecb3`, have their rows here already: 768 sites are unpinned in all, under the cap of 779.

- `custom_components/heatpump_optimizer/assistant.py:357 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/assistant.py:472 BOOLOP`: `mutation-autofix`
- `custom_components/heatpump_optimizer/assistant.py:472 CMP_BOUND`: `mutation-autofix`
- `custom_components/heatpump_optimizer/assistant.py:472 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/assistant.py:474 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/assistant.py:597 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/assistant.py:641 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/assistant_flow.py:232 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:446 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:451 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:454 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:459 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:468 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:470 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:906 BOOLOP`: `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:906 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:908 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:2306 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:2312 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:2442 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:2778 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:2783 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:3360 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:3640 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:3658 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:3661 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:3690 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:3697 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:3907 BOOLOP`: `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:3907 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:3909 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/config_flow.py:3962 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:533 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:991 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:996 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:1238 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:1644 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:1650 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:2927 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:5072 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:5087 CLAMP_DROP`: `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:5087 CMP_BOUND`: `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:5087 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:5090 CLAMP_DROP`: `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:8872 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:8878 BOOLOP`: `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:8878 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:9106 CMP_BOUND`: `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:9219 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:9221 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:9388 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:10323 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:10382 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/curve_learning.py:94 CLAMP_DROP`: `mutation-autofix`
- `custom_components/heatpump_optimizer/curve_learning.py:95 BOOLOP`: `mutation-autofix`
- `custom_components/heatpump_optimizer/curve_learning.py:95 CMP_BOUND`: `mutation-autofix`
- `custom_components/heatpump_optimizer/curve_learning.py:96 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/curve_learning.py:98 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/curve_learning.py:103 CMP_BOUND`: `mutation-autofix`
- `custom_components/heatpump_optimizer/curve_learning.py:103 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/curve_learning.py:211 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_learning.py:388 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_learning.py:390 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_learning.py:502 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_learning.py:523 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_learning.py:546 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/dhw_learning.py:585 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/duty_switch.py:669 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/duty_switch.py:685 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/entry_config.py:102 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/entry_config.py:117 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/entry_config.py:123 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/fabric_learning.py:433 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/fabric_learning.py:438 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/fabric_learning.py:453 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/fabric_learning.py:455 BOOLOP`: `mutation-autofix`
- `custom_components/heatpump_optimizer/fabric_learning.py:455 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/fabric_learning.py:460 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/flow_lift.py:154 CMP_BOUND`: `mutation-autofix`
- `custom_components/heatpump_optimizer/flow_lift.py:156 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/freq_control.py:82 BOOLOP`: `mutation-autofix`
- `custom_components/heatpump_optimizer/freq_control.py:82 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/freq_control.py:95 BOOLOP`: `mutation-autofix`
- `custom_components/heatpump_optimizer/freq_control.py:95 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/freq_control.py:100 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/freq_control.py:109 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/freq_control.py:111 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/freq_control.py:113 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/freq_control.py:115 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/freq_control.py:123 BOOLOP`: `mutation-autofix`
- `custom_components/heatpump_optimizer/freq_control.py:123 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/freq_control.py:125 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/grid_fee.py:110 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/inputs.py:944 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/inputs.py:960 BOOLOP`: `mutation-autofix`
- `custom_components/heatpump_optimizer/inputs.py:961 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/inputs.py:964 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/issues.py:48 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/issues.py:96 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/issues.py:100 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/issues.py:102 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/issues.py:107 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/issues.py:108 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/issues.py:141 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/number_restore.py:76 BOOLOP`: `mutation-autofix`
- `custom_components/heatpump_optimizer/number_restore.py:76 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/price_model.py:1000 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_arbiter.py:374 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_arbiter.py:1892 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_signals.py:216 BOOLOP`: `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_signals.py:218 CLAMP_DROP`: `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_signals.py:219 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/quick_setup.py:188 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/quick_setup.py:192 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/quick_setup.py:194 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/quick_setup.py:197 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/quiet_windows.py:761 BOOLOP`: `mutation-autofix`
- `custom_components/heatpump_optimizer/quiet_windows.py:761 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/quiet_windows.py:776 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/quiet_windows.py:784 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/room_record.py:67 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/room_record.py:139 BOOLOP`: `mutation-autofix`
- `custom_components/heatpump_optimizer/room_record.py:139 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/room_record.py:146 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/room_source.py:718 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/scenario_offer.py:168 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/scenario_offer.py:199 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/scenario_offer.py:269 BOOLOP`: `mutation-autofix`
- `custom_components/heatpump_optimizer/scenario_offer.py:270 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/scenario_offer.py:371 BOOLOP`: `mutation-autofix`
- `custom_components/heatpump_optimizer/scenario_offer.py:643 BOOLOP`: `mutation-autofix`
- `custom_components/heatpump_optimizer/scenario_offer.py:643 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/services.py:485 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/services.py:501 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/services.py:983 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/services.py:984 BOOLOP`: `mutation-autofix`
- `custom_components/heatpump_optimizer/services.py:1046 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/services.py:1060 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/services.py:1069 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/services.py:1399 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/services.py:1485 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/setpoint_check.py:229 CMP_BOUND`: `mutation-autofix`
- `custom_components/heatpump_optimizer/settings_index.py:154 BOOLOP`: `mutation-autofix`
- `custom_components/heatpump_optimizer/settings_index.py:154 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/settings_index.py:156 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/settings_index.py:160 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/settings_index.py:174 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/settings_index.py:181 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/settings_index.py:206 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/settings_index.py:208 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/settings_index.py:210 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/solve_gate.py:122 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/solve_gate.py:242 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/solve_gate.py:248 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/solve_gate.py:251 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/store.py:232 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/store.py:974 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/store.py:976 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/store.py:979 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/store.py:982 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/store.py:1254 BOOLOP`: `mutation-autofix`
- `custom_components/heatpump_optimizer/store.py:1326 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/store.py:1329 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/store.py:1380 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_model.py:646 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/topology.py:905 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:30 CONST`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:44 BOOLOP`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:44 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:89 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:91 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:95 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:97 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:101 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:103 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:107 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:109 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:113 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:118 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:120 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:122 CMP_BOUND`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:122 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:124 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:128 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:132 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:135 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:143 BOOLOP`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:143 CMP_BOUND`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:143 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:146 BOOLOP`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:146 CMP_BOUND`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:146 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:148 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:153 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:155 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:158 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:160 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:162 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:163 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:166 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:168 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:170 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:172 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:181 CMP_BOUND`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:181 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:185 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:191 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:193 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:195 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:200 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:208 BOOLOP`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:208 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:210 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:212 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:227 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:230 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:232 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:234 CMP_BOUND`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:234 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:241 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:246 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:249 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:251 CMP_BOUND`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:251 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:260 CMP_BOUND`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:260 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:271 CMP_BOUND`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:271 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:275 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:284 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:287 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:300 BOOLOP`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:300 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:302 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:304 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:306 RETURN_DEL`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:316 GUARD_OFF`: `mutation-autofix`
- `custom_components/heatpump_optimizer/zone_groups.py:336 RETURN_DEL`: `mutation-autofix`

## Architecture score

`tools/audit/archscore/gate.py`, base `b3809bfe1ab7`, head `f452357c7f3f`, whose production code is this head's: PASS, dS +3.4882, no gate metric rose.

- coord_footprint: 2516 before, 2499 after.
- duplication_copies 6 to 5, literal_clone_copies 92 to 88, coordinator_private_reach 7 to 2, coordinator_multiassigned_attrs 99 to 98.

## Red checks

Every check that failed on a commit between main and this head, answered by name. All of them ran on commits of the contained pull requests; no run has graded this head. The bodies of #4910, #4858, #4809, #4912, #4914, #4909 and batch A's give the job numbers and the longer readings.

- `arch-score / arch-score`, at `1a9285d3` and `b1ba6677b1`: the bodies then had no line for `coord_footprint`. Answered under `## Architecture score`; no code change. The cheaper detector exists: `tools/audit/archscore/gate.py` with the body, minutes.
- `governance / instrument-self-tests`, at `b779d7ff06`: `tools/audit/product_reads.py --self-test` wanted `price_model`, which got its first `log_held` site in #4809, in `HOLD_MODULES`. It is listed at this head. That self-test is the cheaper detector, it exists, seconds.
- `governance / policy-docs`, at `8dfa1a74cb` and `f69199b5b8`: the job runs the base's copy of `tools/policy/field_coverage.mjs`, which refuses #4858's new budget rows until #4858's copy is on main. Nothing on a branch can turn it green, and it can be red here for that reason. The cheaper detector exists: this head's own copy of that program, which `graders-head-copy` runs.
- `governance / wave-script`, at `c0d43e053a`, `1959104b`, `81a35b0c` and `c70ca3d1`: `UNRECORDED-BARRIER: N-instrument-locator`. It came from main with #4870 and #4904 repaired it; this head holds #4904. At `ffe2a716c7` its agreement step failed on a pin commit that lacked main's newer files; both agreement programs read ok there when run by hand. The cheaper detectors exist: `fold_ledger.py check` and the two agreement programs, seconds.
- `tests / closures`: `UNDER-SCOPED` at `28028f372e` and at `f57c2603`, repaired by `closures-autofix`; `COPY-CLAIMED` at `e3bcf5b88e`, repaired by a rename. `closure.py no-copies` passes here. The cheaper detectors exist: `closure.py no-copies`, seconds, and `./tests/derive_closures.sh --single <script>`.
- `tests / fast (3.14, 1/4)`, at `8b2ac2127f`: `tests/entities.py` on two owner and log-flood rows of #4809, fixed at `eb0e37a0bf`. That script is the cheaper detector; it exists.
- `tests / fast (3.14, 2/4)`: at `c93e0369` the #4479 census in `tests/features_plan.py`, repaired by #4909 and green here, 13 of 13; at `8f4b36f271` a learner missing from a census in `tests/entities.py`, registered since; at `0b5224e682` a line count in `tests/features_frozen_budgets.json`, re-recorded since. The two scripts are the cheaper detectors; they exist.
- `tests / fast (3.14, 3/4)`: the class ratchet, N-stale-step-actuation 31 over 30, whose enumerator #4873 repaired, and N-silent-zero 53 over 52, repaired by a log line; `tests/doc_claims.py` on an untyped parameter, typed since; `tests/features.py` at `8b2ac2127f`, two clock checks fixed at `eb0e37a0bf`. The cheaper detectors exist: `tests/class_ratchet.py`, about a minute, and `tests/doc_claims.py`.
- `tests / fast (3.14, 4/4)`, at `ad1ea5dc9a`: the class ratchet, N-swallowed-failure 56 over 54, inherited from main and repaired there in `0c3dbf01`, which this head holds. `tests/class_ratchet.py` is the cheaper detector; it exists.
- `tests / mutation`: added sites without a ledger row at the heads named in the items' bodies, and expected red here until `mutation-autofix` pins the sites under `## Unpinned sites`. The cheaper detector exists: `tools/pr/ci_predict.py --only mutation`, about a minute.
- `tests / mutation-autofix`, at `9a8f8189` and `ad1ea5dc`: added sites a seat had still to answer; each has a row now. No cheaper detector exists than the measurement itself.
- `tests / nightly-status`, at `0437a8e4`, `8fefed0c`, `f57c2603`, `b1ba6677` and `08e01e51`: it reports a failed nightly lane of main, not these changes, and is not a required check. No cheaper detector exists in a pull request.
- `tests / replay`: at `a12036a4` `install-away.json: cycle_cost`, 0.2724 over 0.2503, where the loop was not slower but the ruler on that runner faster, 0.23 % more Python calls by count; at #4809's round 3 `synthetic-dhw-only.json: cycle_cost`, 2.3292 over 2.2742, on a runner that measures 2.2607 without that change. The cheaper detector exists for the first: the call count in `dev/audit/harnesses/r11_replay_loop_span.py`. None exists for the runner's own spread.
- `tests / typing`: at `24dbb3def6` one `no-any-return`, fixed at `8b2ac2127f`; at `d78ba59519` one mypy error of #4842, gone since. The cheaper detector exists: `tests/typing_ruler.py --mypy`, about 14 s.

## Forward-carry

- The user pages still state some of these facts the old way. The plan gives the pages to a later group, so this diff corrects only the main-fuse sentences there. That group's brief needs this list. Fact 1: the two operating-mode rows of `docs/configuration.md`. Fact 2: its disinfection-switch row. Fact 4: its elastic-cycle row and the price-aware cycle in `docs/how-it-works.md`. Fact 6: the README notice "stays in cooling after the optimizer wrote a heating mode". Fact 7: the supply temperature row of `docs/configuration.md`. Fact 8: its power-feedback row. Carry: dismissed: the carry check reads the round 11 roster until main holds round 12's, so it refuses the destination, R12-TEXT-docs-mechanics; the list is reported to the orchestrator for that group's brief
- This group's own brief words fact 6 as "at the next plan step". The code writes at a step only where the plan changes, so the brief needs the wording of row 6. Carry: dismissed: built here, only the brief's own sentence is left, and it is reported to the orchestrator

## Friction

none

## Approval

Pending the approving review of `@tvofi` (`owner_gate`) for the code-owned files that batch A and #4909 bring into the diff against main. No approval is claimed here.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
