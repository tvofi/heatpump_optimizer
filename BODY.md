R12-SEAM-services-repairs-F: what the services and the repair notices say is what happened. Follow-on to #4860, under the same approved shape (`ADR-R12-011`: a handler logs or raises, never both). Every finding was re-measured at the merge base first; all reproduced except lead 5.

- D10-s2-02 and D6-s6-03: a repair notice's id is shared by every entry, and nothing knew which entry a notice spoke of. A healthy second entry deleted the first one's, and a reload left up any notice that only the unloaded instance remembered raising. `issues.py` now keeps each notice's holders. A clear drops one entry's hold, and the notice stays while another holds it, showing that entry's own values. An entry's release drops what it holds, unless the notice is persistent. The finder's perturbation, the entry in the id, was not taken: it renames every notice, and a persistent one raised by the previous release would be stranded under its old id. Known limit: the holders live in memory, so after a Home Assistant restart a persistent notice is held again only once its own entry raises it.
- D1-s3-79: an ECL110 publish, the supply write and the compressor frequency write log one ERROR when the failure starts and one line when it ends. The stack below already latches all four, so this group's own latches are dropped and its check stays; see `### The merge with the stack`.
- D17-s3-05: `apply_manual_plan` refuses hot-water slots on an entry without hot water, as `set_boost` does. An empty list, which forces the channel off, stays accepted.
- D17-s3-02 is D6-s11-06 below, found twice. D17-s3-03 is closed by #4860: its three combined layout-and-wood calls are the cases of the check "#4453: apply_topology validates layout against data | options | this call's toggles", green at the merge base.
- D6-s6-07: the repair dialog states the temperature it writes. A set-point entity whose own maximum is under the disinfection or minimum temperature has a standing notice of its own, `dhw_setpoint_maximum_too_low`. It is not fixable, because no write can reach the temperature. It also speaks where nothing did before: a pump already at a maximum of 45 or 50 °C.
- D6-s11-04: `apply_topology`'s refusals name the layout and its requirement with the setup page's own words (`topology.layout_words`), in the install's language and for floors named by position.
- D6-s11-06: every writer of hot-water or quiet windows asks `quiet_windows.save_overlap`: `set_thermal_parameters`, `apply_schedule`, `simulate_plan`, the **Hot water** options page and the suggested-keys page. It judges the per-weekday fields too, and the default schedule an install that never stored one plans by. A contradiction already stored does not refuse a save that leaves it as it was. An install without hot water has no hot-water window to judge, whatever schedule is still stored: see `### The block at c2efbac3`.
- D6-s11-09: `run_optimization`, `simulate_plan` and `restore_learned_snapshot` name a cause only when it is every listed entry's. A factory reset's undo that Home Assistant refused has its own text. The button and the action share one wording, `services.not_run_error`.
- D6-s8-01/auth-as-solve-failure: a refused Tibber sign-in is reported as that, and any other refresh that failed before a solve no longer blames the solve. A solve that did fail is still named.
- Lead 6 (D5-s4-11): `set_thermal_parameters` refuses a thermal mass under 0.1, the floor `ThermalParameters.clamp` raised it to without a word.
- Lead (catch-up D6 m2): `assign_entity` refuses a sensor the options page calls shared with a room heat source, when this call introduces the sharing.
- Lead 5 (D5-s4-11): closed, it does not reproduce. The schema admits a wood efficiency of 500 or a price of -5, but `_wood_override_fuel` returns none for both, so the what-if is refused as `wood_fuel_not_ready`: 0 of 2 are priced. Without `wood_slots` the two fields are not read.

Text written to the new behaviour here: the thermal-mass ranges, the overlap rule and the hot-water slots in `docs/configuration.md`, the repair list in `README.md`, and the dialog in six languages. The sentences left in D5-s4-11, D6-s6-08 and D6-s8-01 stay with their text group.

### The block at c2efbac3

The first head refused an untouched **Hot water** page on an install without hot water whose off window fell inside the default schedule, because the page posts that schedule and the rule judged the submit as posted.

- B1, the page: `config_flow._off_window_errors` judges what the save stores and the hot-water switch it turns on. The default schedule the page only shows is dropped before it is judged; windows the user types turn hot water on, so a clash there is still refused. The suggested-keys page takes the same path, and there one more case closes: re-suggesting a schedule left stored from when hot water was on turns it on again, and that clash passed before.
- B1, the what-if: `services._refuse_quiet` judges the windows the entry keeps (`_hot_water_kept`, the rule `apply_schedule` writes by) for all three actions, so `simulate_plan` runs on an install without hot water.
- N1: `quiet_windows._hot_water_week` is empty without hot water, so a stale schedule refuses no off window.
- Two older checks sent both windows to an entry without hot water and expected the hot-water refusal, the one in `tests/features.py` naming "the hot-water windows the same call stores". Such an entry stores none, so each fixture now has hot water; the checks are otherwise as they were.
- Not changed: turning hot water on without naming a window (`apply_topology`'s `dhw` field, a tank volume, a temperature sensor) over a stored off window is not a window save, and is accepted as at the merge base.

`origin/main` at `29be5a78` is merged in: `tests/structure_budgets.json` conflicted for any merge without this repository's ledger driver, GitHub's included, and CI runs nothing on such a head. The `scopes.json` move the first head carried is on main now and is no longer in the diff.

`_refuse_quiet_conflicts` had become a two-line loop with one caller and is folded into it.

### The merge with the stack

The head is `72a1ee4c` merged with `handoff-wip/r12-stack-next` at `740a5e5f5e57`: main `b3809bfe`, #4908, R12-SEAM-actuation-step `7174152c` and #4909, then #4909's corrected head `30cde02f`, which rewords one comment in `tests/features_plan.py`. It lands after those three. Each conflict and its resolution:

| file | both sides | taken |
|---|---|---|
| `heat_curve.py`, both ECL110 topics | each side latched the same two log lines under its own key | the stack's, whole; this group's lines are dropped as a second latch on one failure |
| `pump_arbiter.py`, `switch_supply` | the same, for the supply write | the stack's, whole |
| `coordinator.py`, `_command_frequency` | the same latch; and on a refused write the stack answers True (the write is still owed, #4409) where this group answered False | the stack's, whole; False would have lost the retry at the next tick |
| `coordinator.py`, `_check_pump_mode_expired` | the stack keeps the notice noted open when its delete failed, so the next cycle retries (D1-s3-80); this group writes it through `issues` for its entry | both: `issues.clear_issue` now answers whether the clear went through, and a failed one stays open. The two raw registry calls are gone |
| `issues.py` | the stack adds `note_plan_breaches`, this group `release`, at the same place | both. The plan notices carry the entry in their id and are cleared by the unload's own call, so they take no holder |
| `tests/entities.py`, the unlatched-log allowance | the stack latched `disinfection.py` `_write` and `pump_arbiter.py` `_write`, whose rows this group still listed | the stack's row |
| `tests/structure_budgets.json` | each side recorded its own fall | the stack's rows, then the three that fell further, recorded |

Two things no conflict marked: `issues._holders` is renamed `_notice_holders`, because `tests/structure.py` defines a `_holders` on the stack and `closure.py no-copies` refuses the pair; and the pin of `_check_pump_mode_expired`'s `if not expired:` is restored, since that line stands again. Nothing else of either side changed.

Known edge: when a clear fails while a second entry holds the same notice, the first entry's hold is already dropped, so the retry does not re-show the second entry's values. The notice itself stays up.

### Behaviour per supported setup

Each row is a cell of the checks under "R12-SEAM-services-repairs-F" in `tests/features_surface.py`.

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

## Head

`307e469a09beaac736c71c52c8321c0d6a01cccf`

## Mutation proof

The lines this merge resolved, each mutated on the merge and run against `tests/features_actuation.py` (277 checks) and this group's section of `tests/features_surface.py` (33 checks), both green on the head:

- `coordinator.py` `if not expired:` to `if False:`: killed by both
- `issues.py` a failed clear answering True: killed by `tests/features_actuation.py`, the check "D1-s3-80"
- `issues.py` a clear that lands answering None: killed by the same check
- `coordinator.py` the notice always noted closed: killed by the same check

The proofs below are of the earlier heads; the merge leaves their lines as they were, with new line numbers.

This repair, at `9b4f1c8a`, before main was merged in (the merge leaves both lines and their check as they were), `mutant_run.py --probe --diff c2efbac305ed47c78fba77291c5c512b1a5b9c77...HEAD`:

- `PROOF custom_components/heatpump_optimizer/config_flow.py:2408 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/quiet_windows.py:759 GUARD_OFF: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`

The same instrument's plain run over that diff drew 17 mutants and 15 were killed by this group's section. The two survivors change nothing a caller can see: `config_flow.py:2396 LINE_REVERT` restores a docstring, and `quiet_windows.py:760 CONST_SWAP` returns eight empty days where seven are read.

The first head, at `c2efbac3`, by `--diff origin/main...HEAD`, both killed again by the reviewer; neither line is in this repair:

- `PROOF custom_components/heatpump_optimizer/setpoint_check.py:204 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/services.py:553 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`

The other drawn mutants of the diff: see `## Unpinned sites`.

## Null control

The finders' and the judge's harnesses, run each over the production tree of its commit. The five finders' harnesses were run at the merge base `29be5a78490e575a46c17cc2798f3d868a6f12c8` and at `72a1ee4c`, called this head in the table; they were not run again on the merge with the stack. On the stack the D1-s3-79 row reads 0 without this group. The "driver run on both trees" rows of D10-s2-02, D1-s3-79 and D17-s3-05 were taken at `7e94959a` and `c2efbac3`, and their checks are green at this head. The two rows of this repair compare `7e94959a`, `c2efbac3` and `9b4f1c8a`, this head's tree before main was merged in.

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

## Figures

Read at `c3b73bdd`, which differs from this head in that one comment only:

- `python3 tests/structure.py`: no budget raised; `class_excess_loc` 16146 to 16137, `max_class_loc` 7296 to 7278, `module_excess_loc` 21296 to 21294, recorded
- `python3 tests/closure.py no-copies`: clean
- `python3 tests/features_actuation.py`: 277 checks, all passing
- `python3 tests/features_surface.py`, this group's section alone: 33 checks, all passing
- `python3 tests/closure.py select --diff 740a5e5f5e578543ec35194c3b8c7b0c1f1e7742`: 35 scripts. The whole run, the whole `features_surface.py` included, and `score.py --diff` against the stack: running in the cloud, not read yet

## Unpinned sites

Each was mutated in its own copy of `72a1ee4c`, except the two `issues.py` returns, mutated here; the line numbers are this head's: this group's section of `tests/features_surface.py` ran, then `tests/features_actuation.py` where that stayed green. An unmutated copy is green on both. `mutation-autofix` records the pins.

- `custom_components/heatpump_optimizer/config_flow.py:2399 RETURN_DEL`: killed by `tests/features_surface.py`
- `custom_components/heatpump_optimizer/config_flow.py:3689 GUARD_OFF`: killed by `tests/features_surface.py`
- `custom_components/heatpump_optimizer/config_flow.py:3696 RETURN_DEL`: killed by `tests/features_surface.py`
- `custom_components/heatpump_optimizer/coordinator.py:1631 GUARD_OFF`: killed by `tests/features_surface.py`
- `custom_components/heatpump_optimizer/coordinator.py:1637 RETURN_DEL`: killed by `tests/features_surface.py`
- `custom_components/heatpump_optimizer/issues.py:48 GUARD_OFF`: killed by `tests/features_surface.py`
- `custom_components/heatpump_optimizer/issues.py:96 GUARD_OFF`: killed by `tests/features_surface.py`
- `custom_components/heatpump_optimizer/issues.py:100 GUARD_OFF`: killed by `tests/features_surface.py`
- `custom_components/heatpump_optimizer/issues.py:102 GUARD_OFF`: killed by `tests/features_surface.py`
- `custom_components/heatpump_optimizer/issues.py:107 RETURN_DEL`: killed by `tests/features_actuation.py`
- `custom_components/heatpump_optimizer/issues.py:108 RETURN_DEL`: killed by `tests/features_actuation.py`
- `custom_components/heatpump_optimizer/issues.py:141 GUARD_OFF`: killed by `tests/features_surface.py`
- `custom_components/heatpump_optimizer/pump_arbiter.py:374 RETURN_DEL`: killed by `tests/features_surface.py`
- `custom_components/heatpump_optimizer/pump_arbiter.py:1892 GUARD_OFF`: killed by `tests/features_actuation.py`
- `custom_components/heatpump_optimizer/quiet_windows.py:763 BOOLOP`: killed by `tests/features_surface.py`
- `custom_components/heatpump_optimizer/quiet_windows.py:763 GUARD_OFF`: killed by `tests/features_surface.py`
- `custom_components/heatpump_optimizer/quiet_windows.py:778 GUARD_OFF`: killed by `tests/features_surface.py`
- `custom_components/heatpump_optimizer/quiet_windows.py:786 RETURN_DEL`: killed by `tests/features_surface.py`
- `custom_components/heatpump_optimizer/services.py:484 RETURN_DEL`: killed by `tests/features_surface.py`
- `custom_components/heatpump_optimizer/services.py:500 RETURN_DEL`: killed by `tests/features_surface.py`
- `custom_components/heatpump_optimizer/services.py:982 GUARD_OFF`: killed by `tests/features_surface.py`
- `custom_components/heatpump_optimizer/services.py:983 BOOLOP`: killed by `tests/features_surface.py`
- `custom_components/heatpump_optimizer/services.py:1045 GUARD_OFF`: killed by `tests/features_surface.py`
- `custom_components/heatpump_optimizer/services.py:1381 GUARD_OFF`: killed by `tests/features_surface.py`
- `custom_components/heatpump_optimizer/services.py:1467 GUARD_OFF`: killed by `tests/features_surface.py`
- `custom_components/heatpump_optimizer/setpoint_check.py:229 CMP_BOUND`: killed by `tests/features_surface.py`
- `custom_components/heatpump_optimizer/solve_gate.py:229 RETURN_DEL`: killed by `tests/features_surface.py`
- `custom_components/heatpump_optimizer/solve_gate.py:235 GUARD_OFF`: killed by `tests/features_surface.py`
- `custom_components/heatpump_optimizer/solve_gate.py:238 RETURN_DEL`: killed by `tests/features_surface.py`
- `custom_components/heatpump_optimizer/topology.py:905 RETURN_DEL`: killed by `tests/features_surface.py`

## Red checks

- `mutation` (`tests / mutation`): red by construction on the sites under `## Unpinned sites` until `mutation-autofix` pins them. No cheaper detector is owed: `tools/pr/ci_predict.py` names the same sites before the push, and each is already shown killed.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
