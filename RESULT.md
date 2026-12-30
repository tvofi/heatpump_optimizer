Fix review: changes needed 820242c65bb0f6e8631a0d9b985768e3d2442776
COMPLETE

Batch R + Combi, everything but the physics, `a5b4956115...820242c65b`. Second round for this batch, first for this part. The branch had not moved. Harnesses are mine, in `harness/`, except where a round 1 harness is named; output is in `out/`. "Box" is a `ciproxy-brc-820242c6-*` record of this same head, read and not re-run. Product paths are under `custom_components/heatpump_optimizer/`.

**In short.** The upgrade is sound: no setting that is planned with is lost, nothing is switched on, and saving another field no longer answers the store question. Three things block. The branch's own tests do not run to their end. The options page accepts a combi answer that does nothing, which it used to refuse. And the new maximum check locks the whole building page for some upgraded houses, with a reason that is untrue. Many drift claims also state drifts that do not happen.

## Blocking

**1. The tests stop part-way, and the B1 repair is pinned only by a check that never runs.** `tests/features_plan.py:3311`, `tests/features_dhw.py:3113`, `tests/features_model.py:15852`.
- House: none directly; this is the evidence for all the others.
- `features_plan.py` stops on `_at_exo`, a function this change deleted: 486 of its 620 check calls stand after that line. `features_dhw.py` stops on a misspelt name (`_r12c__r12c_tm`); the base passes this file (253 ok, rc 0). `features_model.py` stops on `coordinator._replay_step`, 9 check calls from the end; the base also stops in that file, on `_oy_ev`.
- B1's repair works, but its check stands after the stop in `features_dhw.py`. With the fault put back and the stop stepped over, it fails (cycle 60.0 at a maximum of 50 and 55). In a normal run nobody sees that. `guard_pins.py` holds B1 too, inside two bundled checks that are already red without any fault, so the fault changes nothing there.
- Behind the stop in `features_plan.py` I found more reds, up to where my run had come (`out/on-head-features_plan.log`): `SwitchContext(combi=...)` no longer exists, and both published-COP checks (#4167, #4201) fail because their probe sees no COP call any more. That is a blind check, not a proven product fault.
- Other reds in the boxes: `features_model` 9 FAIL, `features_surface`, `features`, `guard_pins` 2, `doc_claims` 3, `entities` 3, `typing_ruler` +3 errors (base 0), `arch_score_head` 2, `structure` (`recorded_at` names a commit that is not on main), `stress`. `mutation` refuses its ledger: 21 entries name code that is gone, among them the B1 and N3 lines.
- See it: `harness/run_on.py tests/<file>.py` steps over a stop and names it; `harness/repairs_mutants.py`.
- Smallest repair: correct the name in `features_dhw.py`; replace or remove the uses of deleted functions, giving each check a probe that sees the new engine; re-record the ledger and `recorded_at`; then run every file to its end.
- Carry: R12-OWNER-COMBI-LAYERED

**2. A combi answer that cannot work is saved without a word.** `config_flow.py:3743` (`_plumbing_errors`); the refusal `combi_needs_store` was removed.
- House: one that chooses a combi store without a throttling valve, with a buffer under 100 L, or with hot water off; and a combi house that later removes its valve.

| save on the building page | base | head |
|---|---|---|
| combi on, no valve | refused | saved, not active |
| combi on, 35 L + 50 L | refused | saved, not active |
| combi on, hot water off | refused | saved, not active |
| valve removed from a combi house | refused | saved; planned from then on as two separate 265 L tanks |

- How it fails: the owner reads "layered" in the form while the plan runs separate tanks. In the last row the open store question also disappears, because the notice needs an active store.
- `tests/generality_matrix.py:403` was changed to expect no refusal. I found no reason stated. The text `combi_needs_store` is still there in all six languages, now unused.
- See it: `harness/combi_refusals.py` in both trees.
- Smallest repair: put the refusal back, on the new field: an answer in `COMBI_STORE_VALUES` with `one_store` false. The text needs only its last words changed.
- Carry: R12-OWNER-COMBI-LAYERED

**3. The N3 check locks the building page of an upgraded house, and says something untrue.** `config_flow.py:3761`; text `options.error.combi_store_max_below_dhw`.
- House: a migrated combi store whose maximum is under what the tap minimum needs. At the default 45 C minimum and a 10 C inlet that is a maximum of 55 C with an effectiveness under about 0.78, so a fresh-water station (0.75, needs 56.7) is hit.
- Measured, effectiveness 0.6, maximum 55, set-point 50, changing only the tank room temperature: base saves, head refuses. Every save of that page is refused until the maximum is raised.
- The message says the maximum "cannot be below the hot-water set-point". Here it is 5 K above it. The owner cannot tell what to change.
- The check also misses the same fault from two sides. With a pump outlet limit of 55 C the store is held at 55 and the tap gets 37 C, and the page saves. And the minimum raised to 50 C on the hot-water tank page is saved too.
- See it: `harness/combi_refusals.py`, rows "eff .6" and "eff .8".
- Smallest repair: refuse only when this save changes one of the fields in the comparison; let the text name the temperature the tank needs. The outlet case can be a note to the owner.
- Carry: R12-OWNER-COMBI-LAYERED

**4. 23 of the 56 drift claims state something that does not happen.** `tests/golden/claimed_drift.txt:176-231`.
- Every scenario captured on one machine for main, base and head, compared with each claim's own figures.
- Of the 18 former may-drift entries, 7 are right (`flat_prices`, `capacity_tariff_15min`, `cycling_cost`, `narrow_band`, `shoulder`, `fuse_guard`, `precip_snow`) and **11 are wrong**, most in the wrong direction:

| fixture | claim, baseline cost | measured, main to head |
|---|---|---|
| valve_storage, valve_storage_smart_write, wood_two_tank, wood_two_tank_smart_write | down, 129.251 to 128.251 | **up**, 128.251 to 128.742 |
| wood_coil | down, 144.082 to 143.083 | **up**, 143.083 to 143.574 |
| valve_upper_direct_slab | down, 126.301 to 126.207 | **up**, 126.855 to 127.762 |
| winter_two_zone_dhw, tariff_plus_two_zone | down, 153.879 to 147.516 | **up**, 147.516 to 147.565 |
| winter_two_zone_no_dhw | down, 139.048 to 132.684 | **up**, 132.684 to 132.734 |
| everything_on | down, 137.182 to 131.565 | **up**, 131.565 to 131.620 |
| shoulder_two_zone | down, 23.546 to 22.728 | **up**, 22.728 to 22.786 |

- The large drops named there are already in main, so they belong to an earlier change. What this change does, a small rise, is stated nowhere.
- Also wrong: `capacity_tariff` (claims up, measured 34.246 to 30.745), `away_setback`, `horizon_48h`, `start_above_band`, three more `valve_storage_*`, and five `coord_*` claims of a 5.46 to 14.99 spread: it stays 5.46, and only the wording of `split_method` moves.
- Why it matters: a claimed fixture may differ in every figure, the judged baseline cost included, which a may-drift entry does not allow. `tests/env_drift.py:1500` is new and lets a claim replace a may-drift entry written in the code as well. So the wrong text is all a reader has.
- See it: `harness/claims_vs_drift.py`, `out/claims_vs_main.txt`.
- Smallest repair: write the claims anew from one capture of main and head.
- Carry: R12-ONE-ENGINE

## Not blocking alone, but wrong for a reader

**5. The documents describe things that are gone.**
- `README.md:560`, `:564`, `:590` and `docs/architecture.md:513` explain the `dhw_split` attribute. It is deleted. The check that tied README to it was removed with it (`tests/doc_claims.py`), not the text.
- `docs/configuration.md:621` says that with a combi tank space heating stops at the hot-water limit too. At this head the heating part may be charged to the store maximum: 70 C at a limit of 50 (`harness/limits_text.py`). The field help for `dhw_setpoint` says the limit gives way "where the heating takes a hotter tank"; that part is no longer so.
- `docs/configuration.md:1359` says the maximum cannot be below the set-point; the code asks for more (item 3).
- The new notice has no entry in `README.md`; `doc_claims` is red for it.
- Repair: about eight sentences.
- Carry: R12-OWNER-COMBI-LAYERED

**6. The migration forgets which combi type was chosen.** `thermal_model.py:1231` (`out.pop(CONF_DHW_COMBI_TANK_TYPE)`).
- House: every upgraded combi house that had stored a type: 84 of 112 combi rows in the matrix.
- The form then shows the default type for a house that had answered "internal coil". Effectiveness and litres are kept, so the plan does not change. An owner who corrects the type has both numbers overwritten by the preset.
- Repair: keep the key unless it is `tank_in_tank`.
- Carry: R12-OWNER-COMBI-LAYERED

**7. Test bounds were widened a great deal.** `tests/features_model.py:13031`, `:13037`, `:13076`, `:13105`, `:13648`.
- Same checks, same names: each floor gets its own emitters' heat, 1e-9 to 0.05 kW; the day's energy closes, 1e-9 to 0.01; half of the heat to each floor, 1e-9 to 0.01; heat into the air in its step, 1e-9 to 0.01; the split in one zone, 1e-9 to 1e-4.
- The new stepping may make 1e-9 unreachable, but I found no reason for these sizes. A 0.05 kW heat error in one floor now passes.
- Repair: state the measured error beside each bound and set the bound just above it.
- Carry: R12-ONE-ENGINE

**8. Three tests of this branch contradict its code.**
- `features.py` wants the pipe to the hot-water tank to leave the heat pump on a combi store. Code, card and caption draw it from the buffer.
- `features_surface.py:10318` wants a combi store to draw its exchanger. The code gives none.
- `features.py:41980` passes `one_store=True` as if it were a stored setting, so it tests a separate tank and fails.
- Decide the first two, then correct the test or the code.
- Carry: R12-OWNER-COMBI-LAYERED

**9. Smaller texts.** "(share 0)" and "(share 0.7)" in the store question are internal terms. "On a combi store: together they are the whole tank" does not say which two. The diagram calls one 530 L store "Buffer tank (265 L)".
- Carry: R12-OWNER-COMBI-LAYERED

## Round 1 findings, each with its fault put back

| Finding | Repaired | A test fails without the repair |
|---|---|---|
| B1, cycle above the maximum | yes | only in a check that never runs (item 1) |
| B2, other fields answer the question | yes | yes, `config_flow_steps.py:12729` |
| B3, tests do not run | **no**, they stop at new places | item 1 |
| N3, a store too cool for the tap | partly (item 3) | yes, `config_flow_steps.py:12766` |

Also tried: with the migration switched off, or the notice switched off, `guard_pins` gets one more red each. With the lower probe never read by the coordinator, neither `config_flow_steps` nor `guard_pins` notices; other files were not tried.

## Deleted code

111 definitions left their module (`out/removed_functions.txt`: each with its callers and tests on the base). Where the behaviour lives was read from names and code, not proven equal; that is the physics part.

| Group on the base | Now |
|---|---|
| single and two-zone steps, their batch twins, the legacy and direct steps (`thermal_model`, `valve_store`, `zone_physics`) | one engine: `zone_physics.py:511` `simulate_nzone`, `:961` `step_implicit_nzone`, `valve_store.py:1080` |
| two-zone flow, lift and settled state (`valve_store`) | `nzone_flow_set` `:930`, `series_lift` `:584`, `settled_floors` `:371` |
| combi flux exchange and its walks (`optimizer`, `dhw_planner`) | gone: two tanks need no exchange; the common rounds are `optimizer.py:1816`, `:1846` |
| combi plan limits, cuts and shortfall steps (`dhw_charges`) | gone; the common store program and `commit_charges` `:458` |
| `combi_tank_active` | field `one_store`; same houses, 112 of 112 in the matrix |

**Lost for a user:** the hot-water share counted by use on a combi store and its `dhw_split` attribute (`combi_dhw_fraction`, `recount_dhw`), so lifetime hot-water energy on a combi house is now counted by the pump's duty and steps at the upgrade; and the refusal in item 2. With "no clear difference", 0.7 of a hot-water charge warms the lower part and still counts as hot water. I did not measure how much.
For the physics reviewer, not measured here: the base raised the stop for the pump's heat to the flow the emitters need (`pump_heat_stop_c`), and I found no counterpart.

## What held

- **B2:** all 23 options pages saved with one field changed, through both endings, for an unasked and a tank-in-tank store: the answer never moves. Two of the pages (zone pages) had no plain field to change and were saved as they stood.
- **Upgrade, settings:** 2592 stored configurations planned by v11.2.0 and by v11.3.5, then through the real migration from four entry versions: no refusal, no crash, same result on every path. All 2480 houses without an active combi store are planned with the same volumes, losses, limits and layout. No combi store switched on or off.
- **Upgrade, learned state** written by v11.3.5 itself, five houses: house loss, COP, solar and buffer cooling kept, sample counts included. Only the hot-water tank's cooling rate restarts on a combi store, which the old release did not learn there.
- **Downgrade to v11.3.5 and v11.2.0:** the entry loads, houses without a combi store are planned as before, the stores survive, and the combi answer is still there for the next upgrade. In between, the old release plans a combi house as two separate tanks.
- **Probe levels:** four answers by five probe shapes, 20 of 20 as designed. The tree's own check of this is red because it compares four fields with two.
- **Budgets:** no limit raised; six went down.
- **Six languages:** every new text is present and means the same. Read by a helper, spot-checked by nobody else.
- **Card:** real card in Chromium, one and two zones, light and dark, desktop and phone (`out/shots/`): the pipes are right and no text leaves the drawing. I checked pipes and text positions by program, not the pictures by eye.

## Not covered

- `features_plan.py` past the stop was still running, so there may be more reds than listed. The boxes for closures, coverage, arch-score and drift had not finished. Closures were not judged.
- v11.2.0's own learned stores were not written; the settings were. The reading code did not change for them.
- The #4929 slab-seed check is red in `features_model`. My own probe gives the same slab and notices at base and head, so I take it as inherited, not proven.
- Zone groups on a combi store in the card, and a live installation.
- `seat_comms.sh` worked throughout.
