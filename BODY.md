Batch B of round 12: eight reviewed changes, merged one after the other on batch A (#4915, on main as `451b4804`), and two changes of its own: which of the solver's descents may ship, and a size payment. The issues below are closed by it.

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

#4910, #4858, #4809 and #4912 are open pull requests; their changes land here. The issues above are each closed once: batch A (#4915) closed none.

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

ba761dca0eb1a6d86cfaad6dbaa9696eb397ae89

It holds main `6f2a57ea021bb4e11cbdec687351f96efcf7078d`, with batch A (#4915), #4916, #4885 and #4849, and the live head of #4910, `e8f3eaaaa924baabfdfc2c4da9e7946e4a8704b5`. The verdict on the combination is `probe/pre-batch-b-4623d0ed-local`; on what came after it, `probe/pre-batch-b-ae0c5f19-local` `probe/pre-batch-b-2731b30f-local` `probe/pre-batch-b-37ae88a3-local` and `probe/pre-batch-b-663c82dd-local`: merge.

After `ae0c5f19093cd65c19e4887262a3099140c87f99` the product changes three times:

- `8c52bad3eb04c243874f45825c0fbb2d6983294a`, the solver hands every descent's end to the stage that counts the starts (`optimizer.py`, `tariff.py`). Its figures are under Figures, "Which plan ships".
- `37ae88a3abb304c3f3e25c144e370250000911cf`, the size payment (`entity.py`, `climate.py`, `switch.py`, `config_flow.py`). `tests/structure.py` measures a new row on main too, and by that rule `inherited_excess_loc` read 891 here against main's 825. A property on the base of every entity had two users, which now read `coordinator.mode` themselves, and a mixin of the forms builds its arguments in 3 lines instead of 12. The row reads 811. What the entities show is the same.
- `139858e66b6d99e83b0952e17694190f6b140898`, one reader of the operating mode: `entity.live_mode`, a function, in place of five reads of `coordinator.mode` in `climate.py` and `switch.py`. The size payment had spread that read, and `tests/ci_ratchet.py` refused it (`coordinator_private_reach` 6 against 2). A function on the module adds no line to a class.
- `f2d49502b023c69959fd5caaf7d62c11105953c4` and `d7753c6b71e2365f233a0b8056a31c061f4afcef`, tests only: the nightly a4 walk lets the published prices run out in a lasting outage (see `tests / nightly-ha` under `## Red checks`).
- `cf0348b4cb17c785177e47d2661c8ec21efd6e73`, by the closures job: `tests/guard_pins.py` reads `tests/profiles.py`. `459a8346896673f7eb0c73476d1fce1da76ff1b0` merges it, and nothing else.
- `ba761dca0eb1a6d86cfaad6dbaa9696eb397ae89`, one test line: the lease check in `tests/entities.py` names a script that is still short (see `tests / fast (3.14, 1/4)` under `## Red checks`).

Tests and configuration since then: named checks for the assistant's three guards (`c243a2f8096bed6d5d0edb853791cd8f34dd6a7e`), a check in `tests/guard_pins.py` for the second descent's starts (`bb543f4907f4f175539b522f4ecced180d929b35`), and the tests and harnesses that stand in for the solver, which return every end as it now does (`ac9c9d8b2c24a656aaa1971ef24ffe0ef025ef34`, `2731b30fa2cfa257534b17c7ff5612a196b32486`).

One conflict with main, in `tests/structure.py` (`c40a9ce5799baf6e26dbd117a20d75baee85b29c`): both self-checks stay. #4849 measures a row main never had on main itself. #4858's rows read the seam map, and main's map lacks this batch's names, so a unit the older map does not name takes its seam from the branch's map; one that neither names still fails, and where the two disagree the older map holds for its own tree. Three rules in the self-check hold that.

## Mutation proof

Each item's proof is in its own body, taken at the head that body names. New here is the merged capacity rule:

- In `_fold_capacity_envelope`, the sample's COP read at the buffer's own temperature instead of the charging outlet: the D2-s2-02 check in `tests/features_model.py` fails. A healthy pump behind a throttling valve then reads 9.03 % short of its rating. Unmutated, the two sections pass, 35 of 35.

The mutation pins were measured with a runner that starts each site with the scripts that execute its line and stops at the first script that fails. Long scripts are ended at their first failed check, so those reasons read 'to a failed check, at which the run was ended' instead of a count.

Checked on batch A's sites, whose answers the table had recorded: 12 of 12 known kills read killed; two known survivors and a harmless edit survived every script.

## Null control

In the same run a direct plant, which has no throttling valve, reads 0 % short with and without that mutation, and a pump delivering 60 % is still limited 40 % down. The review's own probe reads no limit for a healthy pump and 0.800 of the maximum for one delivering 80 %, in 16 of 16 cases each.

## Figures

Read at `f452357c7f3f660bd2367f16ba45f03e7cc067bb` unless a line names another, 2026-12-24. Between that commit and this head the product changes by four lines, the owner of the price check's log lines; the feature scripts do not change.

- `tests/structure.py`, on `8cb205e9d2838f1702531592b696d78d9c56f144` merged with main `5d92b1e54c87464e1f6ac99a71db15af14b6568a`: passed. Only `tests/mutation_ledger` changes between that commit and `f452357c`.
- Its rows here, with main `b3809bfe` in brackets: `class_excess_loc` 16040 (16181), `max_class_loc` 7212 (7316), `module_excess_loc` 21169 (21328), `seam_cut_total` 408 (409), `in_function_copies` 4 (6). No row that main has rises, and none is above batch A's.
- #4858's three new rows: `dead_class_constants` 4, `dead_nested_functions` 0, `inherited_excess_loc` 811. Main at `6f2a57ea`, measured with the same rules, reads 4, 0 and 825.
- `tests/structure.py`, whole and with history, at `37ae88a3abb304c3f3e25c144e370250000911cf`: passed on Linux (`ciproxy/batchb-pay-37ae88a3`, `d84e8226`) and on macOS. `module_excess_loc` 21160, `class_excess_loc` 16040.
- `tests/features_plan.py` at `ac9c9d8b2c24a656aaa1971ef24ffe0ef025ef34` on Linux: passed (`ciproxy/batchb-ac9c9d8b-b2`). 
- At `2731b30fa2cfa257534b17c7ff5612a196b32486` on Linux: `tests/features.py` whole passed (`ciproxy/features-2731b30f`), and `tests/env_drift.py --all` passed (`ciproxy/batchb-2731b30f-b3`), so this batch claims no drift. `tests/features_plan.py`, `tests/class_ratchet.py`, `tests/physics_metamorphic.py`, `tests/guard_pins.py`, `tests/doc_claims.py`, `tests/optimality.py` and `tests/finite_boundary.py` passed (`ciproxy/batchb-2731b30f-b2`).
- At `37ae88a3abb304c3f3e25c144e370250000911cf` on Linux: `tests/config_flow_steps.py` (1173 checks), `tests/features_surface.py` (963) and the typing ruler with mypy passed (`ciproxy/batchb-37ae88a3-flow`, `-surface`, `-typing`). `tests/entities.py` failed 2 of 3332 (`ciproxy/batchb-37ae88a3-entities`): a stale row of the mutation ledger, which `b216e48cea4a6371237eb8243a5f9df2f101d011` deletes, and `tests/ci_ratchet.py` over its committed table, `coordinator_private_reach` 6 against 2.
- At `139858e66b6d99e83b0952e17694190f6b140898` that table passes: `tests/ci_ratchet.py`'s `main()` over `tests/ci_budgets.json`, 76 script runs as recorded, "every metric at or under its budget". `tests/structure.py` whole and with history, `tests/class_ratchet.py` and `tests/comment_ratchet.py` pass there on macOS; `inherited_excess_loc` reads 810.
- At `139858e66b6d99e83b0952e17694190f6b140898` on Linux: the typing ruler with mypy, `tests/features_surface.py` (963 checks), `tests/features_inputs.py` (244) and `tests/cycle_lane.py` over `tests/cycle_budgets.json` passed (`ciproxy/batchb-139858e6-typing`, `-lanes`).
- `tests/entities.py` whole at `139858e66b6d99e83b0952e17694190f6b140898` on Linux: all 3332 checks passed (`ciproxy/batchb-139858e6-entities`).
- The coverage step at `139858e66b6d99e83b0952e17694190f6b140898`, whose product code this head equals: `tests/coverage_ratchet.py` passed (`ciproxy/batchb-139858e6-coverage`). That lane ignores `tests/golden.py`'s result, which was red there: its stored values do not reproduce across machines.
- `tests/nightly_ha.py` on real Home Assistant. At `f2d49502b023c69959fd5caaf7d62c11105953c4`, 2025.6.0 and 2026.12.3: all seven a4 checks passed in both (`ciproxy/batchb-f2d49502-nightly-ha`). `log:blocking_positive_control` was red in both, by an import that commit had added and the next takes out: Home Assistant leaves out most of its blocking-call checks when `unittest` is loaded, and `tests/entities.py` now refuses that import. At `d7753c6b71e2365f233a0b8056a31c061f4afcef`, 2025.6.0: 65 of 67, with the seven a4 checks and `log:blocking_positive_control` green (`ciproxy/batchb-d7753c6b-nightly-ha`). The two reds are `hb:positive_control`, whose stack sampler needs a ptrace grant that the box does not give, and `run:exit_status`, which repeats it. At the same commit, 2026.12.3: 66 of 67, the a4 checks and `log:blocking_positive_control` green (`ciproxy/batchb-d7753c6b-nightly-ha-stable`). The one red, `log:no_integration_traceback`, is the box's: Home Assistant's camera component misses a library there. In GitHub's image that check is green at `cf0348b4cb17c785177e47d2661c8ec21efd6e73`, whose product files are this head's.
- `tests/entities.py` whole at `f2d49502b023c69959fd5caaf7d62c11105953c4`: 3334 of 3334 (`ciproxy/batchb-f2d49502-entities`). It runs again at this head.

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
- `tests/entities.py` at `34c7dc7bb5f9291bd224e744c585fd4763686c79`, on macOS: 3 of 3330 checks failed, each from that machine. The bytecode check: the shell sets `PYTHONDONTWRITEBYTECODE=1`; its sequence of baseline, mutant and baseline, written bare, reads 0, 1, 0 with the variable and 0, 0, 0 without it, which is what the check's control wants. The two checks of the coverage lanes' wait for a late worker: `wait_descendants` in `tools/coverage/coverage_tree.sh` reads `/proc` and returns at once where there is none. This change touches neither program. A Linux run is pending.
- `tests/features_inputs.py`, the zone groups' id check, at `dbf2bd90`: passes, and fails by name with `zone_groups.py`'s guard on the id off.
- Closures recorded on Linux at `34c7dc7bb5f9291bd224e744c585fd4763686c79`: `tests/doc_claims.py` reads 353 files, `tests/finite_boundary.py` 172 and `tests/class_ratchet.py` 726; each is in `tests/closures.json` already. The refs are `ciproxy/rec-34c7dc7b-docclaims`, `-finite` and `-ratchet`. The merge of main brings five new files under `dev/audit/harnesses/` (#4885), which `tests/class_ratchet.py` and `tests/entities.py` read; #4885 entered them for both. Recorded at `c40a9ce5799baf6e26dbd117a20d75baee85b29c`, `tests/entities.py` reads 724 files and each is in `tests/closures.json` already (`ciproxy/rec-c40a9ce5-entities`); `tests/harness_headers.py` passes there. Its one failed check is a stale ledger row that this head deletes.
- `tests/assistant.py` at `c243a2f8096bed6d5d0edb853791cd8f34dd6a7e`: 187 of 187. Its three new checks each fail by name when the guard they pin is off.
- `tests/stress.py` at `ae0c5f19`, on a cloud box: 135 of 136. `winter/tariff+cycle` is over its row; the reason stands under `## Red checks`.
- The solver's work, counted, not timed, at `ae0c5f19` against main. The two machines take different paths, so both stand here:

| scenario | machine | evaluations before | after | objective before | after |
|---|---|---|---|---|---|
| `winter/tariff+cycle` | cloud box, Linux | 1800 | 2056 | 155.2059 | 155.2198 |
| `winter/tariff+cycle` | macOS | 1828 | 2046 | 156.4275 | 156.1825 |
| `winter/tariff` | cloud box, Linux | 1772 | 2142 | 154.8503 | 154.3549 |
| `shoulder/tariff` | cloud box, Linux | 2212 | 1870 | 15.3362 | 15.3572 |
| `shoulder/tariff+cycle` | cloud box, Linux | 2070 | 2122 | 18.7975 | 18.7807 |
| `shoulder/tariff+pv+cycle` | macOS | 2758 | 3432 | 16.4032 | 16.4032 |

The Linux rows are `tests/stress.py`'s own, which names every scenario whose plan moved.

#4809 also changes the objective itself, in its peak term (#4659, #4663), so the two objective columns above are not one measure, and they were read before the solver's repair below. The same rows from `tests/stress.py` with the repair, at `2731b30fa2cfa257534b17c7ff5612a196b32486` on Linux (`ciproxy/batchb-2731b30f-b3`):

| scenario | evaluations, main | here | objective, main | here |
|---|---|---|---|---|
| `winter/tariff+cycle` | 1800 | 2618 | 155.2059 | 153.1224 |
| `winter/tariff+pv+cycle` | 1800 | 2618 | 155.2059 | 153.1224 |
| `winter/tariff` | 1772 | 2142 | 154.8503 | 154.3549 |
| `shoulder/tariff+cycle` | 2070 | 1714 | 18.7975 | 18.7645 |
| `shoulder/tariff` | 2212 | 1870 | 15.3362 | 15.3572 |
| `shoulder/pv+cycle` | 2754 | 2604 | 12.7673 | 12.4914 |
| `shoulder/cycle` | 1320 | 1452 | 14.6955 | 14.5366 |

The two winter rows with a cost of starts are over their time budgets; the reason and the follow-up stand under `## Red checks`. The 44 scenarios whose plans did not move take 1.015 times main's solver time on the same machine.

**Which plan ships.** The solver descends from seven starting points on a price that leaves out the cost of compressor starts. Main hands only the lowest result to the stage that turns it into runs and counts the starts, and so did this batch at `34c7dc7bb5f9291bd224e744c585fd4763686c79`. The results lie closer together than a start costs, so their order is not the plans' order: in `shoulder/tariff+cycle` on macOS a descent that would have ended at 18.78 was dropped for one that was 0.027 lower before that stage and ended at 19.83. This batch now hands on every descent's end, scores the run plans of all of them in one batch, and solves the levels of the best two again, as before. A descent prices the peak on the smooth sum throughout; the plan is still scored on the other one.

22 cells around that scenario, macOS, kr with the cost of starts, each plan priced with main's peak sum and with this batch's (`probe/r12-batchb-basin` at `70e1727dedaf5a291ec83815eaf8e95d2f78712b`, `REPAIRED.md`; `ANSWER.md` there holds the same cells before the repair). Measured on `87e5981ccfacf78481793bb6dc1516b0290ea432`; the form that lands, `8c52bad3eb04c243874f45825c0fbb2d6983294a`, gives the same plans, prices, evaluations and starts to the last bit in the 10 cells repeated.

| cell | main's plan, main's price | this plan, main's price | main's plan, this price | this plan, this price | evaluations, main | here |
|---|---|---|---|---|---|---|
| price0.9 | 18.833 | 17.760 | 18.833 | 17.761 | 2078 | 1774 |
| price1.1 | 20.976 | 19.857 | 21.021 | 19.858 | 2358 | 1732 |
| peak15 | 19.056 | 18.014 | 19.090 | 18.014 | 2330 | 1588 |
| peak25 | 20.832 | 19.605 | 20.832 | 19.605 | 2584 | 1892 |
| thr2.5 | 30.005 | 29.743 | 30.005 | 29.743 | 2242 | 1142 |
| thr3.5 | 14.760 | 14.696 | 14.760 | 14.696 | 2540 | 2484 |
| tank47 | 19.783 | 17.972 | 19.795 | 17.972 | 2122 | 2426 |
| tank53 | 19.459 | 18.472 | 19.471 | 18.472 | 2302 | 1804 |
| nocycle | 15.488 | 15.401 | 15.550 | 15.401 | 1598 | 1670 |
| nocycle-price0.9 | 14.521 | 14.300 | 14.578 | 14.300 | 1690 | 1622 |
| nocycle-price1.1 | 16.415 | 16.305 | 16.438 | 16.305 | 1790 | 1808 |
| nocycle-peak15 | 14.294 | 14.206 | 14.302 | 14.206 | 1796 | 2070 |
| nocycle-peak25 | 16.584 | 16.383 | 16.640 | 16.383 | 1714 | 1706 |
| nocycle-thr2.5 | 25.361 | 25.341 | 25.550 | 25.341 | 1700 | 1370 |
| nocycle-tank47 | 15.582 | 15.493 | 15.605 | 15.493 | 1970 | 1540 |
| winter | 156.428 | 154.172 | 157.547 | 154.172 | 1828 | 2318 |
| winter-nocycle | 154.600 | 154.442 | 154.923 | 154.443 | 2026 | 2336 |
| cycle0.5 | 16.847 | 16.784 | 16.865 | 16.784 | 2430 | 2042 |
| cycle2 | 22.847 | 22.772 | 22.865 | 22.773 | 2496 | 1994 |
| base | 18.847 | 18.784 | 18.865 | 18.784 | 2430 | 2042 |
| room20.5 | 19.059 | 19.007 | 19.101 | 19.007 | 1918 | 2380 |
| room21.5 | 18.665 | 18.674 | 18.683 | 18.674 | 2126 | 1662 |

- At main's price this batch's plan is cheaper in 21 of 22 cells and 0.009 kr dearer in one, mean 0.50 kr cheaper. At its own price it is cheaper in all 22, mean 0.60 kr.
- Evaluations fall by 10.1 % over all cells. `winter`, which is `winter/tariff+cycle`, takes 26.8 % more, 2318 against 1828.
- The 8 cells with no cost per start keep the plans they had before the repair.
- An install that cannot duty-cycle prices a start even with no cycling cost set, so the repair changes its plans too. Three such cells against main: 18.742 against 19.925, 14.110 against 15.936, 152.792 against 154.427. The second is 0.20 kr dearer than this batch was before the repair, 13.908.
- On Linux before the repair, with `probe/r12-objective-yardstick`: this batch's plan at main's price cost 154.355, 155.220, 15.357 and 18.780 in `winter/tariff`, `winter/tariff+cycle`, `shoulder/tariff` and `shoulder/tariff+cycle`, main's 154.850, 155.206, 15.336 and 18.797. The Linux figures after the repair are the rows marked open above.

## Unpinned sites

194 sites of this batch are pinned here, none is open and none rests on a crash: 191 measured at `c40a9ce5799baf6e26dbd117a20d75baee85b29c` and `bb543f4907f4f175539b522f4ecced180d929b35`, and the returns of `entity.live_mode` and `switch.is_on` at `139858e66b6d99e83b0952e17694190f6b140898`, which wrote them, and `climate.py:175`, the guard on the off mode in `hvac_action`, at `663c82dd84f4ed1196b5969c27a4129339192082`. That one was measured on a Mac: `tests/entities.py`, unedited, passed 1149 checks and then failed "hvac_action reports OFF for the off mode with a zeroed action", where the run was ended. The unchanged run passed all 3332 on Linux at `139858e6`. Ten rows go, because the solver repair and the size payment replaced their lines.

Seven older rows, on main before this batch, stand in functions that commit changed, on lines it left alone: five in `climate.py` (`hvac_action`, `preset_mode`) and two in `switch.py` (`extra_state_attributes`). They are being measured again.

The 191 are carried to `37ae88a3`, although their killing scripts run lines it changes and a pin is otherwise measured again in that case. The reason: a property is replaced by the value it returned, a dictionary is written in fewer lines, and no measured line changes. 34 of them were measured again on `37ae88a3`: the 24 that lie in the changed files and ten drawn at random. All 34 are killed, each by the script on record, and the rows come out byte for byte the same. Production since `37ae88a3abb304c3f3e25c144e370250000911cf` changed in three files, `entity.py`, `climate.py` and `switch.py`, for the reading of the mode; none of the 191 stands in them.

56 of the pins rest on the type check, which reads the source and does not run it. 53 of them are removed returns. The other three are `config_flow.py:906` (and/or), `config_flow.py:3360` (guard switched off) and `settings_index.py:174` (guard switched off): the tests that run these lines stop with an error instead of failing a named check, so each gets a named check. Five rows of the ledger are carried: these three checks and two marks to correct. Carry: R12-LEDGERED-SURVIVORS.

The method was proved first: 12 of 12 known kills came back, two known survivors and a harmless edit survived. A reviewer then repeated 12 pins by hand, 8 drawn from the 58 held at that time and 4 drawn later; none differs from its record. They come from eight of the measuring jobs. No pin was drawn from three others, nor from the last two jobs.

Per killing script: `features_inputs` 60, `typing_ruler` 56, `config_flow_steps` 27, `features_surface` 16, `assistant` 10, `features_actuation` 9, `guard_pins` 9, `plan_view` 3, `debug_collect` 2, `manual_plan` 1, `entities` 1.

Open points of the method: the runner was compared with the mutation table's recorded answers, not run beside it; it may name another killing script than the table would; two boxes of the first runs ended after about 15 minutes for an unknown cause, and their sites were measured again elsewhere.

## Architecture score

`tools/audit/archscore/score.py --diff`, base main `6f2a57ea021bb4e11cbdec687351f96efcf7078d`, head `139858e66b6d99e83b0952e17694190f6b140898`, whose code this head equals: IMPROVES.

Architecture score: dS +4.4086

- duplication_copies 6 to 5, dead_members 1 to 0, coord_footprint 2513 to 2499, coordinator_private_reach 7 to 2.
- At `37ae88a3abb304c3f3e25c144e370250000911cf`, before the mode had one reader again, the batch read dS +3.1862, and the size payment alone dS -1.2224, coordinator_private_reach 2 to 6.

## Red checks

Every check that failed on a commit between main and this head, answered by name. Most ran on commits of the contained pull requests, the last on this one at `663c82dd84f4ed1196b5969c27a4129339192082`. The bodies of #4910, #4858, #4809, #4912, #4914, #4909 and batch A's give the job numbers and the longer readings.

- `arch-score / arch-score`, at `1a9285d3` and `b1ba6677b1`: the bodies then had no line for `coord_footprint`. Answered under `## Architecture score`; no code change. The cheaper detector exists: `tools/audit/archscore/gate.py` with the body, minutes.
- `governance / instrument-self-tests`, at `b779d7ff06`: `tools/audit/product_reads.py --self-test` wanted `price_model`, which got its first `log_held` site in #4809, in `HOLD_MODULES`. It is listed at this head. That self-test is the cheaper detector, it exists, seconds.
- `governance / policy-docs`, at `8dfa1a74cb`, `f69199b5b8` and `663c82dd`: the job runs the base's copy of `tools/policy/field_coverage.mjs`, which refuses #4858's new budget rows until #4858's copy is on main. Nothing on a branch can turn it green, and it can be red here for that reason. The cheaper detector exists: this head's own copy of that program, which `graders-head-copy` runs.
- `governance / wave-script`, at `c0d43e053a`, `1959104b`, `81a35b0c` and `c70ca3d1`: `UNRECORDED-BARRIER: N-instrument-locator`. It came from main with #4870 and #4904 repaired it; this head holds #4904. At `ffe2a716c7` its agreement step failed on a pin commit that lacked main's newer files; both agreement programs read ok there when run by hand. The cheaper detectors exist: `fold_ledger.py check` and the two agreement programs, seconds.
- `tests / closures`: `UNDER-SCOPED` at `28028f372e` and at `f57c2603`, repaired by `closures-autofix`; `COPY-CLAIMED` at `e3bcf5b88e`, repaired by a rename. `closure.py no-copies` passes here. The cheaper detectors exist: `closure.py no-copies`, seconds, and `./tests/derive_closures.sh --single <script>`.
- `tests / fast (3.14, 1/4)`, at `8b2ac2127f`: `tests/entities.py` on two owner and log-flood rows of #4809, fixed at `eb0e37a0bf`. At `459a8346896673f7eb0c73476d1fce1da76ff1b0`, "run.sh leases a FULL or stress run itself". The check's example of a script that needs no slot was `tests/structure.py`. With #4858's counters that script takes 129 s on GitHub's runner, against 34 s on main, and the closures job recorded 145.1 s; the limit is 69 s. So `tests/gate_lock.py` gives it a slot, which is right, and the example is now `tests/open_meteo.py`, 0.3 s. `tests/entities.py` is the cheaper detector in both cases; it exists.
- `tests / fast (3.14, 2/4)`: at `c93e0369` the #4479 census in `tests/features_plan.py`, repaired by #4909 and green here, 13 of 13; at `8f4b36f271` a learner missing from a census in `tests/entities.py`, registered since; at `0b5224e682` a line count in `tests/features_frozen_budgets.json`, re-recorded since. The two scripts are the cheaper detectors; they exist.
- `tests / fast (3.14, 3/4)`: the class ratchet, N-stale-step-actuation 31 over 30, whose enumerator #4873 repaired, and N-silent-zero 53 over 52, repaired by a log line; `tests/doc_claims.py` on an untyped parameter, typed since; `tests/features.py` at `8b2ac2127f`, two clock checks fixed at `eb0e37a0bf`. The cheaper detectors exist: `tests/class_ratchet.py`, about a minute, and `tests/doc_claims.py`.
- `tests / fast (3.14, 4/4)`, at `ad1ea5dc9a`: the class ratchet, N-swallowed-failure 56 over 54, inherited from main and repaired there in `0c3dbf01`, which this head holds. `tests/class_ratchet.py` is the cheaper detector; it exists.
- `tests / mutation`: added sites without a ledger row at the heads named in the items' bodies, and at `663c82dd84f4ed1196b5969c27a4129339192082` one, `climate.py:175`. It has its row at this head. The cheaper detector exists: `tools/pr/ci_predict.py --only mutation`, about a minute.
- `tests / mutation-autofix`, at `9a8f8189` and `ad1ea5dc`: added sites a seat had still to answer; each has a row now. No cheaper detector exists than the measurement itself.
- `tests / nightly-ha`, floor and stable, at `663c82dd84f4ed1196b5969c27a4129339192082`. `a4:failed`, `a4:unavailable`, `a4:buttons` and `a4:no_stale`: after the price source failed, 52 entities stayed available.
  - Cause: the check, not the product. It got past the last good prices by serving a curve that had ended. Since `24dbb3def6` (#4489) such an answer is refused and the good prices stay, so the failure after it was rightly bridged. #4809's own runs did not start this job.
  - Repair, in `tests/nightly_ha.py`: the source stays broken until the published prices have run out on Home Assistant's clock, and the ended curve is a check of its own, `a4:ended_refused`. A cheaper detector did not exist and does now: `tests/entities.py` walks a4 over the real price fetch, with a bridge that never ends as its control. It is red on the old walk.
  - The other two of the six: `run:exit_status` repeats that the container ended with 1 because of a4. `log:no_integration_traceback`, on stable alone, is the test's own stack sampler that crashed (`RuntimeError: Unhandled frame owner -85`, from `RemoteUnwinder`). The scan counts a traceback when the package's name stands in the 40 lines after it. It can come again, and its log decides each time.
- `tests / nightly-status`, at `663c82dd`, `0437a8e4`, `8fefed0c`, `f57c2603`, `b1ba6677` and `08e01e51`: it reports a failed nightly lane of main, not these changes, and is not a required check. No cheaper detector exists in a pull request.
- `tests / replay`: at `a12036a4` `install-away.json: cycle_cost`, 0.2724 over 0.2503, where the loop was not slower but the ruler on that runner faster, 0.23 % more Python calls by count; the same row at `459a8346896673f7eb0c73476d1fce1da76ff1b0`, 0.2539 over 0.2503, 1 of 232 checks; at #4809's round 3 `synthetic-dhw-only.json: cycle_cost`, 2.3292 over 2.2742, on a runner that measures 2.2607 without that change. The cheaper detector exists for the first: the call count in `dev/audit/harnesses/r11_replay_loop_span.py`. None exists for the runner's own spread.
- `tests / typing`: at `24dbb3def6` one `no-any-return`, fixed at `8b2ac2127f`; at `d78ba59519` one mypy error of #4842, gone since. The cheaper detector exists: `tests/typing_ruler.py --mypy`, about 14 s.
- `tests / stress`: red on main's push that lands this batch, and named here before it is. A pull request does not run `tests/stress.py` unless it changes that script or its budgets. At `2731b30fa2cfa257534b17c7ff5612a196b32486` on a cloud box 4 of 136 checks fail:
  - The cost of a scenario against its own recorded budget. `winter/tariff+cycle` reads 296.1 times its reference solve, median 254.9 over three solves again, against 207.3. `winter/tariff+pv+cycle` reads 280.9, median 268.2, against 212.0. Both take 2618 evaluations against main's 1800, for an objective of 153.12 against 155.21: every descent's end is now scored with the starts it costs, and the search goes on from another plan. `light_new/winter` reads 56.9, median 65.1, against 55.0. Its plan did not move, and the 44 scenarios with unmoved plans take 1.015 times main's time on that machine, so the machine or an old record is the likelier cause; main's own row was not read there.
  - Three checks that count comparable families, by name: `the production-call check covers at least 15 of 20 families`, `the warm production-call check covers at least 15 of 20 families` and `the warm solver-work check covers at least 15 of 20 families`. Each compares a family with the baseline only where both plan it alike. 14 are planned alike; six are planned differently here: `shoulder/cycle`, `winter/pv+cycle`, `winter/tariff`, `winter/tariff+cycle`, `winter/tariff+pv` and `winter/tariff+pv+cycle`. The same six came out at `2731b30fa2cfa257534b17c7ff5612a196b32486` (`ciproxy/batchb-2731b30f-b3`) and `663c82dd84f4ed1196b5969c27a4129339192082` (`ciproxy/4918-663c82dd-p-a`), and each has a lower objective here than on main.
    - Two changes of this batch touch `optimizer.py`: #4809's peak term and the repair of which plan ships. At `ae0c5f19`, before the repair, the four winter tariff families were planned differently, the other two were not, and all three checks were green (`ciproxy/batchb-ae0c5f19-r-coverage`, `logs`). With the repair, `shoulder/cycle` and `winter/pv+cycle` are planned differently too, which takes the count from 16 to 14.
    - The baseline is the merge base on a pull request and the commit before on a push to main (`WORK_DRIFT_REF` in `tests/stress.py`). So the three are red at this batch's heads and on the push that lands it, and compare like with like from the next push on.
  - No budget is raised. The two winter rows stay red until the follow-up on the solver's evaluations lands with batch D. The cheaper detector exists: the evaluation counts of one scenario before and after, which `tests/stress.py` prints as its solver work.

## Forward-carry

- The user pages still state some of these facts the old way. The plan gives the pages to a later group, so this diff corrects only the main-fuse sentences there. That group's brief needs this list. Fact 1: the two operating-mode rows of `docs/configuration.md`. Fact 2: its disinfection-switch row. Fact 4: its elastic-cycle row and the price-aware cycle in `docs/how-it-works.md`. Fact 6: the README notice "stays in cooling after the optimizer wrote a heating mode". Fact 7: the supply temperature row of `docs/configuration.md`. Fact 8: its power-feedback row. Carry: dismissed: the carry check reads the round 11 roster until main holds round 12's, so it refuses the destination, R12-TEXT-docs-mechanics; the list is reported to the orchestrator for that group's brief
- This group's own brief words fact 6 as "at the next plan step". The code writes at a step only where the plan changes, so the brief needs the wording of row 6. Carry: dismissed: built here, only the brief's own sentence is left, and it is reported to the orchestrator
- After the merge: the five ledger rows under `## Unpinned sites`, the row of the open site, and 17 stale entries of `dev/audit/harnesses/r11_honest_starts_runs_mutants.json`. Carry: dismissed: routed on the round 12 roster to R12-LEDGERED-SURVIVORS (handoff/audit-r12-roster at 68d3a8d2f6adc93281e51e6b5e5b78ef9f6dbad3), a roster that is not on main yet

## Friction

none

## Approval

Pending the approving review of `@tvofi` (`owner_gate`) for `tests/structure.py`, the one code-owned file in the diff. No approval is claimed here.

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
