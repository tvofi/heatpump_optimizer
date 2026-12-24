R12-SEAM-services-repairs-F: what the services and the repair notices say is what happened. Follow-on to #4860, under the same approved shape (`ADR-R12-011`: a handler logs or raises, never both). Every finding was re-measured at the merge base first; all reproduced except lead 5.

- D10-s2-02 and D6-s6-03: a repair notice's id is shared by every entry, and nothing knew which entry a notice spoke of. A healthy second entry deleted the first one's, and a reload left up any notice that only the unloaded instance remembered raising. `issues.py` now keeps each notice's holders. A clear drops one entry's hold, and the notice stays while another holds it, showing that entry's own values. An entry's release drops what it holds, unless the notice is persistent. The finder's perturbation, the entry in the id, was not taken: it renames every notice, and a persistent one raised by the previous release would be stranded under its old id. Known limit: the holders live in memory, so after a Home Assistant restart a persistent notice is held again only once its own entry raises it.
- D1-s3-79: an ECL110 publish, the supply write and the compressor frequency write go through the log latch: one ERROR when the failure starts, one line when it ends.
- D17-s3-05: `apply_manual_plan` refuses hot-water slots on an entry without hot water, as `set_boost` does. An empty list, which forces the channel off, stays accepted.
- D17-s3-02 is D6-s11-06 below, found twice. D17-s3-03 is closed by #4860: its three combined layout-and-wood calls are the cases of the check "#4453: apply_topology validates layout against data | options | this call's toggles", green at the merge base.
- D6-s6-07: the repair dialog states the temperature it writes. A set-point entity whose own maximum is under the disinfection or minimum temperature has a standing notice of its own, `dhw_setpoint_maximum_too_low`. It is not fixable, because no write can reach the temperature. It also speaks where nothing did before: a pump already at a maximum of 45 or 50 °C.
- D6-s11-04: `apply_topology`'s refusals name the layout and its requirement with the setup page's own words (`topology.layout_words`), in the install's language and for floors named by position.
- D6-s11-06: every writer of hot-water or quiet windows asks `quiet_windows.save_overlap`: `set_thermal_parameters`, `apply_schedule`, `simulate_plan`, the **Hot water** options page and the suggested-keys page. It judges the per-weekday fields too, and the default schedule an install that never stored one plans by. A contradiction already stored does not refuse a save that leaves it as it was.
- D6-s11-09: `run_optimization`, `simulate_plan` and `restore_learned_snapshot` name a cause only when it is every listed entry's. A factory reset's undo that Home Assistant refused has its own text. The button and the action share one wording, `services.not_run_error`.
- D6-s8-01/auth-as-solve-failure: a refused Tibber sign-in is reported as that, and any other refresh that failed before a solve no longer blames the solve. A solve that did fail is still named.
- Lead 6 (D5-s4-11): `set_thermal_parameters` refuses a thermal mass under 0.1, the floor `ThermalParameters.clamp` raised it to without a word.
- Lead (catch-up D6 m2): `assign_entity` refuses a sensor the options page calls shared with a room heat source, when this call introduces the sharing.
- Lead 5 (D5-s4-11): closed, it does not reproduce. The schema admits a wood efficiency of 500 or a price of -5, but `_wood_override_fuel` returns none for both, so the what-if is refused as `wood_fuel_not_ready`: 0 of 2 are priced. Without `wood_slots` the two fields are not read.

Text written to the new behaviour here: the thermal-mass ranges, the overlap rule and the hot-water slots in `docs/configuration.md`, the repair list in `README.md`, and the dialog in six languages. The sentences left in D5-s4-11, D6-s6-08 and D6-s8-01 stay with their text group.

### Behaviour per supported setup

Each row is a cell of the checks under "R12-SEAM-services-repairs-F" in `tests/features_surface.py`.

| setup | behaviour | null control |
|---|---|---|
| two entries | a healthy one's checks, and its release, leave the other's notices up | the raising entry's own clear and release take them down |
| no hot water | the maximum's notice is silent; no window is judged; `apply_manual_plan` refuses hot-water slots | with a tank each acts; space slots and an empty hot-water list are pinned |
| set-point entity, maximum 45 to 59 °C | the dialog states the value written; the maximum's notice stands | 60 and 70 °C: the dialog says 60, no such notice |
| set-point entity on a 0.5 °C step, or in °F | 57.5 °C written and stated; 131 °F stated as 55 °C | a 140 °F maximum: 60 °C, no such notice |
| no set-point entity | nothing | same as main |
| no valve; two zones with a valve; two zones, floors by position; one zone with a valve | refusals in the setup page's words | an install in English, or in a language with no catalogue, reads the English page |
| quiet off window stored | overlapping hot-water windows refused by all five writers | a clear window, another weekday, or no off window is stored |
| per-weekday hot-water windows | a clash on its own day is refused | the weekday switch off, or a day's own clear window, is stored |
| room heat source configured | a sensor it holds is refused elsewhere | its own sensor, no source, a clear, or an unrelated slot is stored |

## Head

`c2efbac305ed47c78fba77291c5c512b1a5b9c77`

## Mutation proof

`mutant_run.py --probe --diff origin/main...HEAD`:

- `PROOF custom_components/heatpump_optimizer/setpoint_check.py:204 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/services.py:553 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`

The other drawn mutants of the diff: see `## Unpinned sites`.

## Null control

The finders' and the judge's harnesses, run at the merge base `7e94959af0a127d22db05755fe12af788637afbf` and at the head, each over the production tree of that commit:

| finding | harness (sha1) | metric | merge base | head | unmoved control |
|---|---|---|---|---|---|
| D6-s6-03 | `exec_reload_notice.py` (`6d2879e2c1ae`) | `notices_left`, 36 scenarios | 35 | 0 | the live arm clears every one at both |
| D6-s6-07 | `exec_setpoint.py` (`bb9a3f1b4078`) | what the dialog says against what it writes, maximum 55 | says 60, writes 55 | says 55, writes 55 | maximum 70: says 60, writes 60 at both |
| D6-s11-04 | `f_topology_splice.py` (`f15f21c17680`) | `english_placeholders` of 21 | 21 | 0 | see below |
| D6-s11-06 | `f_off_overlap.py` (`02a3c57d45f4`) | `accepted_overlaps` | 2 | 0 | `null_quiet_field_sent` 0 and `control_no_overlap_accepted` 2 at both |
| D10-s2-02 | the check "a healthy second entry deletes none of the first one's notices", its driver run on both trees | of the notices a faulty entry raises, those a healthy second one deletes | 7 of 7 | 0 of 8 (the eighth is the new maximum's notice) | the raising entry's own release clears them |
| D1-s3-79 | the check "D1-s3-79", its driver run on both trees | log lines beyond the first per failure, four writes, five failing cycles | 16 | 0 | each failure still logs its first ERROR |
| D17-s3-05 | the check "D17-s3-05", its driver run on both trees | hot-water slots pinned with no tank | pinned | refused | the same slots with a tank, and space slots without one, are pinned at both |
| D6-s11-09, D6-s8-01 | `f_false_rows.py services` (`f84c2e732d85`) | `false_services` of 5 | 5 | 0 | `errored` 0 at both |

Two of these harnesses read the fix wrongly in one arm. `f_topology_splice.py`'s null compares with the English page while its install stays Norwegian, so it goes from 0 to 21 when the refusal starts to speak Norwegian; the check "D6-s11-04" drives an English install and reads 0 of 15. The judge's `j_setpoint.py` expects an empty notice list at a maximum of 45 or 50 and stops there at the head, where the new notice now stands; the check "D6-s6-07" sweeps the same seven maxima.

The new checks against the merge base's production: every finding's block has a red check or cannot run there, and what is green is a null control or lead 5.

## Figures

- `python3 tools/audit/archscore/score.py --diff origin/main`: Architecture score: dS +0.0000 NULL
- `python3 tests/structure.py`: no budget raised; `class_excess_loc` 16306 to 16296, `max_class_loc` 7381 to 7362, `module_excess_loc` 21452 to 21450, recorded
- `python3 tests/closure.py select --diff <base>`: 35 scripts; each run separately and green at the head or at a commit whose later diff does not reach it, `stress.py` and `harness_headers.py` left to CI (both hold the machine lease)
- `python3 tests/closure.py select --diff <base>`: 35 scripts; each run separately and green at the head or at a commit whose later diff does not reach it, `stress.py` and `harness_headers.py` left to CI (both hold the machine lease)
- `python3 tests/closure.py select --diff <base>`: 35 scripts; each run separately and green at the head or at a commit whose later diff does not reach it, `stress.py` and `harness_headers.py` left to CI (both hold the machine lease)
- `python3 tests/closure.py select --diff <base>`: 35 scripts; each run separately and green at the head or at a commit whose later diff does not reach it, `stress.py` and `harness_headers.py` left to CI (both hold the machine lease)
- `python3 tests/features_surface.py`: 28 checks in this group's section, all passing
- Writers of a window spec, by `tests/entities.py`'s P2 owner entry `window_overlap` (every call of `overlap_problem`): 1 site, the owner `quiet_windows.save_overlap`

## Unpinned sites

Each was mutated in a copy of the head and killed by the named suite, with an unmutated copy green; `mutation-autofix` records the pins.

- `custom_components/heatpump_optimizer/config_flow.py:2397 GUARD_OFF`: killed by `tests/features_surface.py`
- `custom_components/heatpump_optimizer/config_flow.py:2399 RETURN_DEL`: killed by `tests/features_surface.py`
- `custom_components/heatpump_optimizer/config_flow.py:3690 GUARD_OFF`: killed by `tests/features_surface.py`
- `custom_components/heatpump_optimizer/config_flow.py:3697 RETURN_DEL`: killed by `tests/features_surface.py`
- `custom_components/heatpump_optimizer/coordinator.py:1614 GUARD_OFF`: killed by `tests/features_surface.py`
- `custom_components/heatpump_optimizer/coordinator.py:1620 RETURN_DEL`: killed by `tests/features_surface.py`
- `custom_components/heatpump_optimizer/coordinator.py:5936 GUARD_OFF`: killed by `tests/features_surface.py`
- `custom_components/heatpump_optimizer/issues.py:44 GUARD_OFF`: killed by `tests/features_surface.py`
- `custom_components/heatpump_optimizer/issues.py:92 GUARD_OFF`: killed by `tests/features_surface.py`
- `custom_components/heatpump_optimizer/issues.py:96 GUARD_OFF`: killed by `tests/features_surface.py`
- `custom_components/heatpump_optimizer/issues.py:98 GUARD_OFF`: killed by `tests/features_surface.py`
- `custom_components/heatpump_optimizer/issues.py:118 GUARD_OFF`: killed by `tests/features_surface.py`
- `custom_components/heatpump_optimizer/pump_arbiter.py:371 RETURN_DEL`: killed by `tests/features_surface.py`
- `custom_components/heatpump_optimizer/pump_arbiter.py:1906 GUARD_OFF`: killed by `tests/features_actuation.py`
- `custom_components/heatpump_optimizer/quiet_windows.py:744 BOOLOP`: killed by `tests/features_surface.py`
- `custom_components/heatpump_optimizer/quiet_windows.py:744 GUARD_OFF`: killed by `tests/features_surface.py`
- `custom_components/heatpump_optimizer/quiet_windows.py:758 RETURN_DEL`: killed by `tests/features_surface.py`
- `custom_components/heatpump_optimizer/quiet_windows.py:769 RETURN_DEL`: killed by `tests/features_surface.py`
- `custom_components/heatpump_optimizer/services.py:501 RETURN_DEL`: killed by `tests/features_surface.py`
- `custom_components/heatpump_optimizer/services.py:517 RETURN_DEL`: killed by `tests/features_surface.py`
- `custom_components/heatpump_optimizer/services.py:995 GUARD_OFF`: killed by `tests/features_surface.py`
- `custom_components/heatpump_optimizer/services.py:996 BOOLOP`: killed by `tests/features_surface.py`
- `custom_components/heatpump_optimizer/services.py:1058 GUARD_OFF`: killed by `tests/features_surface.py`
- `custom_components/heatpump_optimizer/services.py:1392 GUARD_OFF`: killed by `tests/features_surface.py`
- `custom_components/heatpump_optimizer/services.py:1478 GUARD_OFF`: killed by `tests/features_surface.py`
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
