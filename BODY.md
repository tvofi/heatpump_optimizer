**The dashboard card states what it knows.** R12-SEAM-card-visual-F, size L, built from the approved design `design/card-visual-f` c6d03ba6a1cd (verdict 93a685be).

What changes for the user:

- The what-if panel gives a monthly range its signs: "between 18 less and 3 more per month". A missing tank or room minimum prints nothing instead of 0.0 °C, and a lowered draft is no longer called saved.
- Health reads a heat meter as well as a power meter, ticks set-point control, and compares the lower floor with the settings including the house scale.
- Yesterday's replay sets the measured cost against the promise for the same intervals, says how many of 24 hours were measured, and draws no line across a gap.
- The pill says "running without a plan" in comfort, boost or a running boost, where the pump's switch is written. The Process view reads the duty entity's words.
- One refused history request is retried after a minute; it used to end history for the session.
- The advisor says when no set-point covers the heaviest draw, and offers only what is not already configured.
- One Escape closes the slot menu or picker, the next closes the view. The phone legend is one scrolling row. The assign hint is for admins.
- The zoom buttons take a row of their own where they would cover "now". The tooltip no longer covers its crosshair. The card editor keeps a refused value in the form, with its error, and does not save it.

stacked on 5f4e25bbdb8c030cd5a202d8cb5e9246d4e1c3f0 (`handoff/r12-fix-modes-f`, both change the card's string tables) and on 4623d0edbece451292d3d31bd79af3880a78a15b (`handoff/r12-batch-b`, merged before the handoff as the orchestrator asked; its last step from f452357c7f changes no production file or document). Conflicts, both sides kept: appended sections in `tests/features_model.py` and `tests/features_actuation.py`; in `services.py` the no-tank refusal now runs before the shortened-expiry warning, so a refused call logs no pin; one paragraph of `docs/configuration.md` states both.

Findings: D4-s1-03, D4-s1-04, D4-s2-07, D4-s3-04, D6-s1-94, D6-s1-95, D6-s1-93, D6-s4-81, the behaviour part of D6-s1-96, and ten behaviours of D6-s4-01. Leads of the late judge: 10, 11, 12, 14, 15, 16 built; 13 closed below. Sentences of `docs/dashboard-card.md` these behaviours describe are rewritten here (D6-s4-01, D6-s1-93, D6-s4-81; ADR-R12-049); the rest of each finding stays with its text group.

**Lead 13 (design row 24) does not reproduce and is not built.** The design would give the three chart labels the theme's text colour. They are painted on the plot panel, which stays white when a dark theme reports `darkMode` false: 16.10:1 today, 1.31:1 with that change. The design's 1.06:1 compares with the card behind the panel. This departs from the approved design; the check that pins 4.5:1 on the painted panel is in `tests/card_browser.mjs`.

Other departures: a running boost in auto or economy also counts as "running without a plan" (it writes the pump's switch, measured below); the slot menu also stays inside the window, because the taller chart pushed it below the fold on a phone; a focused legend chip scrolls into view for keyboard focus only; the opt-in row left with one step has its own sentence; `interval_h` has a domain line in `store.py`.

## Head

b9de86c4b7adcbace3794efeb82d11026fced1a9, merge base with `origin/main` 4230235afb.
The harness and sweep figures were taken at c7f10abfb2 and the merged tree before it; the write counts, the drift checks and the gate at the merged head. The card differs between them only in how the hours bound is written.

## Mutation proof

`PYTHONPATH=tests/hastub python3 tools/audit/seat/mutant_run.py --probe --diff f452357c7f...HEAD --mutant 'custom_components/heatpump_optimizer/accuracy.py:251 LINE_REVERT' --cmd 'python3 tests/features_model.py'`:

PROOF custom_components/heatpump_optimizer/accuracy.py:251 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit

The group's 44 generated mutants in `accuracy.py`, `coordinator.py`, `store.py` and `sensor.py` leave two alive, both equivalent: `sensor.py` reads the same mapping through `_data()` as through `coordinator.data`. By hand, `writes` negated, the meter `or`, and the start term of the promise sum each turn their check red.

Card predicates, mutated by hand, each with its red check: signed sort and each money arm ("every sign pairing"); `Number()` for each nullable ("print nothing"); `covers === false` ("reads as before"); each opt-in arm; comfort, boost, economy and running-boost arms of the pill; every duty branch and a dropped word; the retry wait at 58 and 62 s and its generation test; `preventDefault` in the menu and the picker; the failure branch's focus; `:focus-visible`; band union; the controls predicate's comparison, width guard and target size; port cap; hours and currency bounds; the kept draft; tooltip placed from the pointer, unwrapped, or with a wrapping value.

## Null control

- The new checks on the stacked base go red; the nulls beside them stay green at both ends.
- Unchanged text: a full measured day renders byte-identical, as do same-sign money, a covering set-point, mode auto with no boost, and valid editor values.
- An old backend without the new flags or interval lengths reads as before.
- D12 matrix, all rows driven: hot water with and without a diverter and without a tank; one and two zones, with the lower row at scale 0.8 and unreadable; wood and extra heat unconfigured, configured, and with the advisor present; power meter, estimate-marked power meter, heat energy, thermal power, flow with both probes or one, nothing assigned, electric counter alone; switch, set-point, both, on/off, frequency control or observed only; every duty word and an unknown one; the three layouts for the ports; phone and wide, touch and mouse, light and dark. A tariff or price source is not reached.
- No solver golden moves. 49 card states move and are claimed; `editor_schema` is byte-identical.

## Figures

Base 5f4e25bbdb, then head.

- D6-s1-94, D6-s1-95, `node findings_card.mjs` (finder's harness, 12b16f0910, sha1 b9444ac7e4d5): `escape_closes_view` 3, 0; null `null_escape_no_menu_closes_view` 1, 1; `legend_rows_375px` 6, 1; null `legend_rows_1100px` 2, 2.
- D6-s1-96, `python3 findings2.py --only nonadmin_assign_hint` (same ref, sha1 82d20d0594e9): 1, 0.
- D6-s1-93, `python3 findings.py --only supply_on_without_plan` (sha1 cf66a3a07f3a): 2, 0. It reads 0 because the document no longer makes the claim; the writes are unchanged. Supply-switch writes with both plans empty, the same harness extended by three cells: auto 0, off 0, comfort 1, boost 1, economy 0, and 1 in auto or economy with the space or the hot-water boost switch on; the counts are the same at the merged head. So the pill covers a running boost too.
- D6-s4-81, `python3 findings2.py --only dhw_setpoint_covers`: 9, 9 of 12 cells. It counts the backend, which this diff leaves alone; the row's text is `h_card.mjs` row 26: "Cheapest setpoint that still covers your heaviest draw." before, "No setpoint in the range covers your heaviest draw; this is the closest." after.
- D6-s4-01, `node whatif_sign.mjs` (judge e141f933, sha1 e06fb372bae1): ends -18 and +3 read "3–18 less" or "3–18 more" by the order of the ends, then "between 18 less and 3 more" in both orders.
- D6-s4-01, `node h_card.mjs`, `node h_card2.mjs`, `python3 h_health.py` (verifier adcd13e8ca, sha1 05fac2bf09d0, f7e36f5168c0, a4c7de692d84): null tank minimum "0.0 °C", then no line; rate-limited with no figure "previous estimate", then "too soon after the last simulation"; fold toggle tests `every`, then the label; history `unavailable` true after one refusal, then false. Their charging, setup-click, pill and handler rows error at one or both ends on stubs without the method the card calls; those behaviours rest on `tests/card.mjs`.
- D4-s1-03, buttons over "now", by the design's own sweep in its gap mode (`design/card-visual-f` c6d03ba6a1, sha1 8dd2d9c1e3d6; not landed, new tooling is frozen), 276 sizes a line (each 40 px from 320 to 1920, each px at 985-1010 and 1270-1296, heights 375, 800, 1200), sizes that collide: touch tile 276, 0; touch dialog 269, 0; mouse tile 144, 0; mouse dialog 172, 0. Least gap after: 17.9, 17.9, 2.5, 3.6 px. At 20 pans in six languages the worst size had 57 of 120 (touch) and 18 of 120 (mouse) collisions, then 0; null, the 1280 x 800 mouse dialog keeps the overlay and counts 0 (`node tests/card_browser.mjs`).
- D4-s1-04, hovered contrast, same command: light 4.22 (page name) and 4.07 (empty slot), dark 4.63 and 4.33; then all at or above 4.5:1.
- D4-s2-07, six refused values typed in the editor (`node tests/card.mjs`): 6 sent on, then 0; null, 48 and "sek" pass.
- D4-s3-04, Setup rules with a pixel `font-size` (same): 5 (two of the finding's seven went with the old process view), then 0.
- Leads: 10, a hole in both band edges drawn as 1 region, then 2. 11, port target at 375 px touch 24.9 px, then 24.9 to 44.5 px, with 5 overlapping pairs at both ends. 12, English in Swedish, then Swedish at both callers. 14, the tooltip covers its crosshair at 8 of 15 positions, then 0; box 151 to 235 px. 15, rewritten text. 16, a rejected assign ends on the picker's list. 13, labels on the painted panel 16.10:1 on a dark theme with `darkMode` false; 1.31:1 with the design's change.
- Sibling found by the design's section 5 and built here: an unavailable monthly savings sensor read "No settled savings months yet", then "The monthly savings sensor is unavailable."; null, a readable sensor with no months keeps the old text. The third sibling, the health pill, cannot occur: `binary_sensor.py` always publishes `problems` with a state.
- Lower floor, house scale 0.8 and ratio 1.2: "20 % faster", then "4 % slower". Replay with 2 of 96 samples: the promise to the last sample's hour, then the promise of those 0.5 h and "Measured over 0.5 of 24 hours".
- Drift: `node tests/card_drift.mjs origin/main`: 49 states moved and claimed, 1 identical. `GOLDEN_MODE=drift python3 tests/env_drift.py --all origin/main`: no unclaimed drift, no stale fixture. Six `coord_*` captures gain exactly two leaves each, `heat_loss.observable` and `control_connected`, claimed; no other leaf of the committed files moves
- Architecture score, `python3 tools/audit/archscore/score.py --diff f452357c7f HEAD`: dS +0.0150 IMPROVES. `python3 tests/structure.py` passes with no budget touched; `coordinator.py` is net zero lines, paid by a `cop_residual = None` that repeated the field's default.
- Gate: run at 50e48edfd1, the 39 scripts the scoped gate names for the diff over f452357c7f (over `origin/main` the mode is FULL, since the merged stack changes a gate file), the three always-run ones and `node tests/card_browser.mjs`: all pass but `tests/entities.py`, 2 of 3347 (Red checks). Among them `tests/features.py` 6488, `tests/features_model.py` 528, `tests/features_surface.py` 963, `tests/card.mjs`, `tests/stress.py`. The commits after it merge that last step, re-record three closures, add one check to `tests/features_surface.py` (964 pass) and pin one site.

## Unpinned sites

None of this group's: `python3 tools/pr/ci_predict.py --base f452357c7f` lists none, the last one is pinned here. The 250 sites `--base origin/main` lists came with the merged stack; each belongs to the pull request that wrote it, and none is claimed killed here:

<details><summary>250 inherited sites</summary>

- custom_components/heatpump_optimizer/assistant.py:357 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/assistant.py:472 BOOLOP: inherited
- custom_components/heatpump_optimizer/assistant.py:472 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/assistant.py:472 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/assistant.py:474 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/assistant.py:597 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/assistant.py:641 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/assistant_flow.py:232 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/config_flow.py:446 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/config_flow.py:451 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/config_flow.py:454 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/config_flow.py:459 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/config_flow.py:468 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/config_flow.py:470 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/config_flow.py:906 BOOLOP: inherited
- custom_components/heatpump_optimizer/config_flow.py:906 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/config_flow.py:908 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/config_flow.py:2306 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/config_flow.py:2312 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/config_flow.py:2442 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/config_flow.py:2778 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/config_flow.py:2783 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/config_flow.py:3360 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/config_flow.py:3640 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/config_flow.py:3658 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/config_flow.py:3661 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/config_flow.py:3690 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/config_flow.py:3697 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/config_flow.py:3907 BOOLOP: inherited
- custom_components/heatpump_optimizer/config_flow.py:3907 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/config_flow.py:3909 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/config_flow.py:3962 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/coordinator.py:533 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/coordinator.py:991 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/coordinator.py:991 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/coordinator.py:996 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/coordinator.py:1238 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/coordinator.py:1644 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/coordinator.py:1650 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/coordinator.py:2922 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/coordinator.py:5067 BOOLOP: inherited
- custom_components/heatpump_optimizer/coordinator.py:5067 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/coordinator.py:5082 CLAMP_DROP: inherited
- custom_components/heatpump_optimizer/coordinator.py:5082 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/coordinator.py:5082 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/coordinator.py:5085 CLAMP_DROP: inherited
- custom_components/heatpump_optimizer/coordinator.py:6661 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/coordinator.py:8865 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/coordinator.py:8871 BOOLOP: inherited
- custom_components/heatpump_optimizer/coordinator.py:8871 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/coordinator.py:8969 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/coordinator.py:9099 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/coordinator.py:9212 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/coordinator.py:9214 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/coordinator.py:9381 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/coordinator.py:10316 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/coordinator.py:10375 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/curve_learning.py:90 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/curve_learning.py:91 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/curve_learning.py:94 CLAMP_DROP: inherited
- custom_components/heatpump_optimizer/curve_learning.py:95 BOOLOP: inherited
- custom_components/heatpump_optimizer/curve_learning.py:95 CMP_BOUND*2: inherited
- custom_components/heatpump_optimizer/curve_learning.py:96 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/curve_learning.py:98 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/curve_learning.py:103 CMP_BOUND*2: inherited
- custom_components/heatpump_optimizer/curve_learning.py:103 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/curve_learning.py:211 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/dhw_learning.py:388 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/dhw_learning.py:390 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/dhw_learning.py:502 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/dhw_learning.py:523 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/dhw_learning.py:546 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/dhw_learning.py:585 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/duty_switch.py:669 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/duty_switch.py:685 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/entry_config.py:102 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/entry_config.py:117 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/entry_config.py:123 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/fabric_learning.py:424 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/fabric_learning.py:433 BOOLOP: inherited
- custom_components/heatpump_optimizer/fabric_learning.py:433 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/fabric_learning.py:438 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/fabric_learning.py:453 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/fabric_learning.py:455 BOOLOP: inherited
- custom_components/heatpump_optimizer/fabric_learning.py:455 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/fabric_learning.py:460 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/flow_lift.py:154 CMP_BOUND*2: inherited
- custom_components/heatpump_optimizer/flow_lift.py:156 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/freq_control.py:82 BOOLOP: inherited
- custom_components/heatpump_optimizer/freq_control.py:82 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/freq_control.py:95 BOOLOP: inherited
- custom_components/heatpump_optimizer/freq_control.py:95 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/freq_control.py:100 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/freq_control.py:109 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/freq_control.py:111 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/freq_control.py:113 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/freq_control.py:115 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/freq_control.py:123 BOOLOP: inherited
- custom_components/heatpump_optimizer/freq_control.py:123 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/freq_control.py:125 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/grid_fee.py:110 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/inputs.py:944 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/inputs.py:960 BOOLOP: inherited
- custom_components/heatpump_optimizer/inputs.py:961 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/inputs.py:964 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/issues.py:48 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/issues.py:96 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/issues.py:100 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/issues.py:102 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/issues.py:107 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/issues.py:108 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/issues.py:141 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/number_restore.py:76 BOOLOP: inherited
- custom_components/heatpump_optimizer/number_restore.py:76 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/price_model.py:1000 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/pump_arbiter.py:374 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/pump_arbiter.py:1892 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/pump_signals.py:214 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/pump_signals.py:216 BOOLOP: inherited
- custom_components/heatpump_optimizer/pump_signals.py:216 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/pump_signals.py:218 CLAMP_DROP: inherited
- custom_components/heatpump_optimizer/pump_signals.py:219 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/quick_setup.py:188 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/quick_setup.py:192 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/quick_setup.py:194 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/quick_setup.py:197 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/quiet_windows.py:761 BOOLOP: inherited
- custom_components/heatpump_optimizer/quiet_windows.py:761 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/quiet_windows.py:776 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/quiet_windows.py:784 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/room_record.py:67 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/room_record.py:139 BOOLOP: inherited
- custom_components/heatpump_optimizer/room_record.py:139 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/room_record.py:146 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/room_source.py:718 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/scenario_offer.py:168 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/scenario_offer.py:199 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/scenario_offer.py:269 BOOLOP: inherited
- custom_components/heatpump_optimizer/scenario_offer.py:270 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/scenario_offer.py:371 BOOLOP: inherited
- custom_components/heatpump_optimizer/scenario_offer.py:643 BOOLOP: inherited
- custom_components/heatpump_optimizer/scenario_offer.py:643 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/services.py:485 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/services.py:501 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/services.py:983 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/services.py:984 BOOLOP: inherited
- custom_components/heatpump_optimizer/services.py:1046 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/services.py:1060 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/services.py:1069 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/services.py:1397 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/services.py:1483 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/setpoint_check.py:229 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/settings_index.py:154 BOOLOP: inherited
- custom_components/heatpump_optimizer/settings_index.py:154 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/settings_index.py:156 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/settings_index.py:160 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/settings_index.py:174 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/settings_index.py:181 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/settings_index.py:206 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/settings_index.py:208 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/settings_index.py:210 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/solve_gate.py:122 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/solve_gate.py:242 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/solve_gate.py:248 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/solve_gate.py:251 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/store.py:217 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/store.py:223 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/store.py:232 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/store.py:975 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/store.py:977 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/store.py:980 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/store.py:983 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/store.py:1255 BOOLOP: inherited
- custom_components/heatpump_optimizer/store.py:1327 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/store.py:1330 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/store.py:1381 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/thermal_model.py:646 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/topology.py:905 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/zone_groups.py:30 CONST: inherited
- custom_components/heatpump_optimizer/zone_groups.py:44 BOOLOP: inherited
- custom_components/heatpump_optimizer/zone_groups.py:44 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/zone_groups.py:89 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:91 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/zone_groups.py:95 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:97 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/zone_groups.py:101 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:103 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/zone_groups.py:107 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:109 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/zone_groups.py:113 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:118 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:120 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:122 CMP_BOUND*2: inherited
- custom_components/heatpump_optimizer/zone_groups.py:122 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:124 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/zone_groups.py:128 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:132 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:135 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/zone_groups.py:143 BOOLOP: inherited
- custom_components/heatpump_optimizer/zone_groups.py:143 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/zone_groups.py:143 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:146 BOOLOP: inherited
- custom_components/heatpump_optimizer/zone_groups.py:146 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/zone_groups.py:146 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:148 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/zone_groups.py:153 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:155 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:158 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:160 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:162 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:163 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:166 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:168 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:170 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:172 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/zone_groups.py:181 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/zone_groups.py:181 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:185 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:191 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:193 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:195 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/zone_groups.py:200 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/zone_groups.py:208 BOOLOP: inherited
- custom_components/heatpump_optimizer/zone_groups.py:208 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:210 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:212 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/zone_groups.py:227 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:230 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:232 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:234 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/zone_groups.py:234 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:241 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/zone_groups.py:246 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:249 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:251 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/zone_groups.py:251 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:260 CMP_BOUND*2: inherited
- custom_components/heatpump_optimizer/zone_groups.py:260 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:271 CMP_BOUND*2: inherited
- custom_components/heatpump_optimizer/zone_groups.py:271 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:275 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:284 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:287 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/zone_groups.py:300 BOOLOP: inherited
- custom_components/heatpump_optimizer/zone_groups.py:300 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:302 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:304 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:306 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/zone_groups.py:316 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:336 RETURN_DEL: inherited

</details>

## Red checks

- `tests / fast` (`tests/entities.py`, 2 of 3347 checks), both from the merged stack at f452357c7f: the unpinned total, 780 there and here against a cap of 779; and "N-log-flood barrier owners", which names `price_model.py`'s `series_error`, a file this group does not change (`11c3a7a8e3`, #4463, calls `prices_from_entity_state` with no owner).

- `tests / mutation` at this head: red by construction on the inherited sites under `## Unpinned sites`; `mutation-autofix` drives them after the push.
- Red in CI history on earlier commits of the merged stack, none on a commit of this group (`gh api repos/tvofi/heatpump_optimizer/commits/<sha>/check-runs` over `git rev-list 4230235afb..HEAD`): `gate`, `tests / replay`, `tests / nightly-status`, `tests / mutation`, `tests / mutation-autofix`, `tests / closures`, `tests / typing`, `tests / fast (3.14, 1/4)`, `tests / fast (3.14, 2/4)`, `tests / fast (3.14, 3/4)`, `tests / fast (3.14, 4/4)`, `governance / instrument-self-tests`, `governance / wave-script`, `governance / policy-docs`, `arch-score / arch-score`, `pr-contract / pr-contract`. Each was answered in the pull request that owned the commit; `tools/pr/ci_predict.py` predicts no closures, fast, governance or instrument red here.

## Approval

This group changes no policy. `dev/governance/dimensions/D15.md` is in the diff only through the merged stack; its approval belongs to the pull request that wrote it.

## Forward-carry

- With all four advisor sensors turned off by hand, the inbox says "Nothing to do". `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` Carry: dismissed: the gap and restart advisors are always created and on by default, and `tests/card.mjs` pins today's text
- The rest of D6-s1-96, beyond the hint. `docs/dashboard-card.md` Carry: dismissed: already routed to R12-TEXT-docs-mechanics by the judge
- The duty words and the history retry predicate each have one owner in the card; keep them single in the split. `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` Carry: dismissed: already in the approved design's note to R12-MOVE-M5-CARD-SPLIT

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
