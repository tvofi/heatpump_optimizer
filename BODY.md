**The dashboard card states what it knows.** R12-SEAM-card-visual-F, size L, built from the approved design `design/card-visual-f` c6d03ba6a1cd (verdict 93a685be).

What changes for the user:

- The what-if panel gives a monthly range its signs: "between 18 less and 3 more per month". A missing tank or room minimum prints nothing instead of 0.0 °C, and a lowered draft is no longer called saved.
- Health reads a heat meter as well as a power meter, ticks set-point control, and compares the lower floor with the settings including the house scale.
- Yesterday's replay sets the measured cost against the promise for the same intervals, says how many of 24 hours were measured, and draws no line across a gap.
- The pill says "running without a plan" in comfort, boost or a running boost when a supply switch is assigned, which is when the pump's switch is written. Without one it says "Fallback: pump's own curve". The Process view reads the duty entity's words.
- One refused history request is retried after a minute; it used to end history for the session.
- The advisor says when no set-point covers the heaviest draw, and offers only what is not already configured.
- One Escape closes the slot menu or picker, the next closes the view. The phone legend is one scrolling row. The assign hint is for admins.
- The zoom buttons take a row of their own where they would cover "now". The tooltip no longer covers its crosshair. The card editor keeps a refused value in the form, with its error, and does not save it.

Repair of the blocked head b9de86c4b7 (verdict e35a8a7dd4). Its one blocking item, the pill on an install without a supply switch, is closed; its unrun mutants are run; its landing-order and conflict notes are answered by the merges below.

Merged here: batch C's trial head f1745e2e51 (`handoff-wip/r12-batch-c-next`), which carries the approved modes-F round 3, f446439774, in place of the blocked 5f4e25bbdb; and `handoff/r12-owner-process-flow-card` d6aa05d97b, which lands first. Conflicts:

- `tests/features_actuation.py`: the blocked modes-F section is dropped for batch C's; `tests/features_model.py`: batch C's two appended sections kept; `tests/features_surface.py`: this group's appended section kept.
- The card: a named duty and the process card's `hpWatched` both stay in `processRunState`; the editor keeps the refused draft and writes the type of the card it serves.
- `tests/card_browser.mjs`: both sides' lanes run. `tests/golden/card_claimed_drift.txt`: one claim a state, naming both reasons.

One sentence of the merged process flow card is corrected here, as the orchestrator asked: `docs/dashboard-card.md` said a valve without sensors is never filled on a guess. A mixing valve that no sensor places is filled and marked `(assumed)`; `tests/card.mjs` pins it ("without a probe that places the mixing valve its open ways are marked assumed").

**D4-s1-01, D4-s1-02 and D4-s3-03 need no build**: cured by e03490e3c4 (#4828), measured in `## Figures` and pinned in `tests/card.mjs` under those ids. Two rules hold for later work: a new Process or boost colour takes text and background from the same source, and the base rule for `.pv-svg` stays `width: auto`.

Findings: D4-s1-03, D4-s1-04, D4-s2-07, D4-s3-04, D6-s1-94, D6-s1-95, D6-s1-93, D6-s4-81, the behaviour part of D6-s1-96, and ten behaviours of D6-s4-01. Leads of the late judge: 10, 11, 12, 14, 15, 16 built; 13 closed below. Sentences of `docs/dashboard-card.md` these behaviours describe are rewritten here (D6-s4-01, D6-s1-93, D6-s4-81; ADR-R12-049); the rest of each finding stays with its text group.

**Lead 13 (design row 24) does not reproduce and is not built.** The design would give the three chart labels the theme's text colour. They are painted on the plot panel, which stays white when a dark theme reports `darkMode` false: 16.10:1 today, 1.31:1 with that change. The design's 1.06:1 compares with the card behind the panel. This departs from the approved design; the check that pins 4.5:1 on the painted panel is in `tests/card_browser.mjs`.

Other departures: a running boost in auto or economy also counts as "running without a plan" with a supply switch assigned (it writes the pump's switch, measured below); the slot menu also stays inside the window, because the taller chart pushed it below the fold on a phone; a focused legend chip scrolls into view for keyboard focus only; the opt-in row left with one step has its own sentence; `interval_h` has a domain line in `store.py`.

## Head

ef96c477829cbb93eaccacfc363367b79ff21369, merge base with `origin/main` 4230235afb.
The pill, write, drift, score, mutant and suite figures are taken at this head or at the merge before it, dc45c41b85, from which it differs by one sentence of `docs/dashboard-card.md`. The other finding figures are from c7f10abfb2, as in the reviewed body; `node tests/card.mjs` and `node tests/card_browser.mjs`, which pin those behaviours, pass on the merged card.

## Mutation proof

`PYTHONPATH=tests/hastub python3 tools/audit/seat/mutant_run.py --probe --diff f1745e2e...HEAD --mutant 'custom_components/heatpump_optimizer/accuracy.py:251 LINE_REVERT' --cmd 'python3 tests/features_model.py'`:

PROOF custom_components/heatpump_optimizer/accuracy.py:251 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit

The group's 44 generated mutants in `accuracy.py`, `coordinator.py`, `store.py` and `sensor.py` leave two alive, both equivalent: `sensor.py` reads the same mapping through `_data()` as through `coordinator.data`. By hand, `writes` negated, the meter `or`, and the start term of the promise sum each turn their check red.

The mutants the review lists as not run, and two on the new condition, each by `node tests/card.mjs` in its own export; null, a comment edit stays green:

| mutant | result | first red check |
|---|---|---|
| pill without the switch condition | killed | comfort, no plan, no control and no supply switch reads fallback |
| pill asking `control_connected` instead | killed | comfort, no plan, space_setpoint_entity and no supply switch reads fallback |
| Health ignores `observable` | killed | a heat meter alone reads as observable when the backend says so |
| Health ignores `control_connected` | killed | the checklist ticks control from the backend's flag, set-point control included |
| lower floor without the house scale | killed | the lower floor is compared with the settings as ratio x house scale |
| duty words ignored | killed | R12-S4 duty: 'hotwater' (dhw), with a diverter |
| band, both edges joined across holes | killed | a hole in both edges is not filled across |
| band, the upper edge alone joined | **survived**, then killed | a hole in the hi edge alone is not filled across (new) |
| band, the lower edge alone joined | killed | a hole in the lo edge alone is not filled across (new) |
| drawn gap never breaks | killed | a 10 h gap starts a new path, no line across it |
| kept editor draft dropped on the echo | killed | the echo of its own config-changed keeps the draft |
| savings line ignores an unavailable sensor | killed | an unavailable savings sensor is said, not read as no settled months |

Card predicates, mutated by hand, each with its red check: signed sort and each money arm ("every sign pairing"); `Number()` for each nullable ("print nothing"); `covers === false` ("reads as before"); each opt-in arm; comfort, boost, economy and running-boost arms of the pill; every duty branch and a dropped word; the retry wait at 58 and 62 s and its generation test; `preventDefault` in the menu and the picker; the failure branch's focus; `:focus-visible`; band union; the controls predicate's comparison, width guard and target size; port cap; hours and currency bounds; the kept draft; tooltip placed from the pointer, unwrapped, or with a wrapping value.

## Null control

- The new checks on the stacked base go red; the nulls beside them stay green at both ends.
- Unchanged text: a full measured day renders byte-identical, as do same-sign money, a covering set-point, mode auto with no boost, and valid editor values.
- An old backend without the new flags or interval lengths reads as before.
- The pill crossed with the control kinds (`tests/card.mjs`): switch, none, set-point only, by comfort, boost, and each boost switch running in auto, economy and comfort. With the condition taken out the 16 cells without a switch go red and every cell with one stays green.
- D12 matrix, all rows driven: hot water with and without a diverter and without a tank; one and two zones, with the lower row at scale 0.8 and unreadable; wood and extra heat unconfigured, configured, and with the advisor present; power meter, estimate-marked power meter, heat energy, thermal power, flow with both probes or one, nothing assigned, electric counter alone; switch, set-point, both, on/off, frequency control or observed only; every duty word and an unknown one; the three layouts for the ports; phone and wide, touch and mouse, light and dark. A tariff or price source is not reached.
- No solver golden moves. 49 card states move and are claimed; `editor_schema` is byte-identical.

## Figures

Base 5f4e25bbdb, then head.

- D6-s1-94, D6-s1-95, `node findings_card.mjs` (finder's harness, 12b16f0910, sha1 b9444ac7e4d5): `escape_closes_view` 3, 0; null `null_escape_no_menu_closes_view` 1, 1; `legend_rows_375px` 6, 1; null `legend_rows_1100px` 2, 2.
- D6-s1-96, `python3 findings2.py --only nonadmin_assign_hint` (same ref, sha1 82d20d0594e9): 1, 0.
- D6-s1-93, `python3 findings.py --only supply_on_without_plan` (sha1 cf66a3a07f3a): 2, 0. It reads 0 because the document no longer makes the claim; the writes are unchanged. Supply-switch writes with both plans empty, the same harness extended by three cells: auto 0, off 0, comfort 1, boost 1, economy 0, and 1 in auto or economy with the space or the hot-water boost switch on; the counts are the same at the merged head. So the pill covers a running boost too.
- The blocking item, by the reviewer's own probes, `node pill.mjs` and `python3 pill_writes.py` (verdict e35a8a7dd4, sha1 bd2478575e5a, 1512523ad0cf), pill at b9de86c4b7, then here, and the writes here:

  | control | mode | writes | pill before | pill now |
  |---|---|---|---|---|
  | supply switch | auto | 0 | Fallback | Fallback |
  | supply switch | comfort, boost | 1, 1 | running without a plan | running without a plan |
  | none | auto | 0 | Fallback | Fallback |
  | none | comfort, boost | 0, 0 | running without a plan | Fallback |
  | set-point only | comfort, boost | 0, 0 | not rendered | Fallback (`tests/card.mjs`) |

- D4-s1-01, D4-s1-02, D4-s3-03, by a Chromium probe of mine (the finder's harness is not on origin). Text and marks under the limit when theme and dark flag disagree, beyond those with both agreeing: 80 and 125 at e03490e3c4's parent, 0 and 0 here. Smallest Process caption at 375 x 812: 12 px and it scrolls; null, with the width rule put back, 3.57 px and it does not. Learner bar track in dark mode: opacity 0 at the parent, 0.12 here; light 0.12 at both.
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
- Architecture score, `python3 tools/audit/archscore/score.py --diff f1745e2e HEAD`: dS +0.0150 IMPROVES.
- `python3 tests/structure.py`: this group moves no row and no budget is touched; the four rows it refuses read the same at f1745e2e (Red checks). `coordinator.py` is net zero lines, paid by a `cop_residual = None` that repeated the field's default.
- Gate, scripts named by `python3 tests/closure.py select --diff f1745e2e` (over `origin/main` the mode is FULL, since the merged branches change a gate file), plus `node tests/card_browser.mjs`: all pass but the inherited reds under Red checks. Totals: `tests/features_model.py` 618, `tests/features_actuation.py` 308, `tests/features_plan.py` 448, `tests/optimality.py` 97, `tests/doc_claims.py` 487. `tests/features_surface.py` (1120 pass) and `tests/features.py` (1 of 6488 red, inherited) abort in batch C at `_LEARNER_TRUST_REGION`, a name its learner move took out of `coordinator.py`; both totals are from a scratch copy that reads the name from `fabric_learning.py`. That repair is not in this diff: the lines are batch C's.
- `tests/stress.py`: 136 pass. `tests/harness_headers.py`: 4 of 119 red, inherited (Red checks). Each ran alone on the machine, under the gate lease.

## Unpinned sites

None of this group's: `python3 tools/pr/ci_predict.py --base f1745e2e` lists none. The 628 sites `--base origin/main` lists came with the merged branches; each belongs to the pull request that wrote it, and none is claimed killed here:

<details><summary>628 inherited sites</summary>

- custom_components/heatpump_optimizer/accuracy.py:833 CONST: inherited
- custom_components/heatpump_optimizer/accuracy.py:839 CMP_BOUND*2: inherited
- custom_components/heatpump_optimizer/accuracy.py:839 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/assistant.py:357 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/assistant.py:472 BOOLOP: inherited
- custom_components/heatpump_optimizer/assistant.py:472 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/assistant.py:472 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/assistant.py:474 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/assistant.py:597 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/assistant.py:641 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/assistant_flow.py:232 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/away.py:466 CLAMP_DROP: inherited
- custom_components/heatpump_optimizer/boost.py:132 CLAMP_DROP: inherited
- custom_components/heatpump_optimizer/boost.py:132 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/config_flow.py:446 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/config_flow.py:451 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/config_flow.py:454 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/config_flow.py:459 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/config_flow.py:468 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/config_flow.py:470 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/config_flow.py:785 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/config_flow.py:785 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/config_flow.py:906 BOOLOP: inherited
- custom_components/heatpump_optimizer/config_flow.py:906 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/config_flow.py:908 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/config_flow.py:2306 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/config_flow.py:2312 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/config_flow.py:2442 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/config_flow.py:2614 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/config_flow.py:2778 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/config_flow.py:2783 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/config_flow.py:3360 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/config_flow.py:3397 BOOLOP: inherited
- custom_components/heatpump_optimizer/config_flow.py:3640 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/config_flow.py:3658 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/config_flow.py:3661 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/config_flow.py:3690 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/config_flow.py:3697 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/config_flow.py:3885 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/config_flow.py:3912 BOOLOP: inherited
- custom_components/heatpump_optimizer/config_flow.py:3912 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/config_flow.py:3914 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/config_flow.py:3967 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/const.py:1621 BOOLOP: inherited
- custom_components/heatpump_optimizer/const.py:1621 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/coordinator.py:518 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/coordinator.py:896 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/coordinator.py:896 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/coordinator.py:976 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/coordinator.py:976 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/coordinator.py:981 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/coordinator.py:1101 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/coordinator.py:1101 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/coordinator.py:1185 CMP_BOUND*2: inherited
- custom_components/heatpump_optimizer/coordinator.py:1223 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/coordinator.py:1273 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/coordinator.py:1280 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/coordinator.py:1282 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/coordinator.py:1284 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/coordinator.py:1286 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/coordinator.py:1293 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/coordinator.py:1295 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/coordinator.py:1300 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/coordinator.py:1669 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/coordinator.py:1675 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/coordinator.py:2794 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/coordinator.py:2799 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/coordinator.py:2929 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/coordinator.py:2934 BOOLOP: inherited
- custom_components/heatpump_optimizer/coordinator.py:2934 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/coordinator.py:2937 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/coordinator.py:4772 BOOLOP: inherited
- custom_components/heatpump_optimizer/coordinator.py:4772 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/coordinator.py:4787 CLAMP_DROP: inherited
- custom_components/heatpump_optimizer/coordinator.py:4787 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/coordinator.py:4787 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/coordinator.py:4790 CLAMP_DROP: inherited
- custom_components/heatpump_optimizer/coordinator.py:5359 CMP_BOUND*2: inherited
- custom_components/heatpump_optimizer/coordinator.py:5359 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/coordinator.py:5442 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/coordinator.py:6274 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/coordinator.py:7317 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/coordinator.py:7593 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/coordinator.py:8318 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/coordinator.py:8480 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/coordinator.py:8486 BOOLOP: inherited
- custom_components/heatpump_optimizer/coordinator.py:8486 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/coordinator.py:8584 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/coordinator.py:8714 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/coordinator.py:8827 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/coordinator.py:8829 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/coordinator.py:8996 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/coordinator.py:9167 CMP_BOUND*2: inherited
- custom_components/heatpump_optimizer/coordinator.py:9167 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/coordinator.py:9240 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/coordinator.py:9260 BOOLOP: inherited
- custom_components/heatpump_optimizer/coordinator.py:9443 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/coordinator.py:9453 CLAMP_DROP*2: inherited
- custom_components/heatpump_optimizer/coordinator.py:9489 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/coordinator.py:9489 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/coordinator.py:9520 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/coordinator.py:9876 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/coordinator.py:9935 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/currency.py:95 RETURN_DEL: inherited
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
- custom_components/heatpump_optimizer/dhw_charges.py:99 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/dhw_charges.py:101 CLAMP_DROP: inherited
- custom_components/heatpump_optimizer/dhw_charges.py:102 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/dhw_charges.py:107 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/dhw_charges.py:113 CONST: inherited
- custom_components/heatpump_optimizer/dhw_charges.py:128 CLAMP_DROP: inherited
- custom_components/heatpump_optimizer/dhw_charges.py:129 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/dhw_charges.py:130 CLAMP_DROP*2: inherited
- custom_components/heatpump_optimizer/dhw_charges.py:133 CLAMP_DROP: inherited
- custom_components/heatpump_optimizer/dhw_charges.py:134 CLAMP_DROP: inherited
- custom_components/heatpump_optimizer/dhw_charges.py:136 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/dhw_charges.py:140 CLAMP_DROP: inherited
- custom_components/heatpump_optimizer/dhw_charges.py:141 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/dhw_charges.py:141 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/dhw_charges.py:161 CLAMP_DROP: inherited
- custom_components/heatpump_optimizer/dhw_charges.py:161 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/dhw_charges.py:190 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/dhw_charges.py:192 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/dhw_charges.py:256 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/dhw_charges.py:297 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/dhw_learning.py:388 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/dhw_learning.py:390 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/dhw_learning.py:502 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/dhw_learning.py:523 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/dhw_learning.py:546 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/dhw_learning.py:585 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/dhw_planner.py:1023 BOOLOP: inherited
- custom_components/heatpump_optimizer/dhw_planner.py:1023 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/dhw_planner.py:1421 CLAMP_DROP: inherited
- custom_components/heatpump_optimizer/dhw_planner.py:1455 CLAMP_DROP: inherited
- custom_components/heatpump_optimizer/dhw_planner.py:1456 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/dhw_planner.py:1597 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/diagnosis.py:71 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/duty_legs.py:43 CONST: inherited
- custom_components/heatpump_optimizer/duty_legs.py:85 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/duty_legs.py:85 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/duty_legs.py:392 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/duty_legs.py:400 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/duty_legs.py:411 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/duty_legs.py:415 CONST: inherited
- custom_components/heatpump_optimizer/duty_legs.py:429 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/duty_legs.py:433 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/duty_switch.py:669 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/duty_switch.py:685 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/duty_switch.py:734 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/duty_switch.py:760 CMP_BOUND*2: inherited
- custom_components/heatpump_optimizer/duty_switch.py:760 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/duty_switch.py:799 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/duty_switch.py:801 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/duty_switch.py:801 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/duty_switch.py:802 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/duty_switch.py:802 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/duty_switch.py:804 CLAMP_DROP*2: inherited
- custom_components/heatpump_optimizer/duty_switch.py:804 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/early_cutoff.py:210 CLAMP_DROP: inherited
- custom_components/heatpump_optimizer/entry_config.py:102 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/entry_config.py:117 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/entry_config.py:123 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/external_heat.py:295 CMP_BOUND*2: inherited
- custom_components/heatpump_optimizer/external_heat.py:295 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/external_heat.py:299 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/external_heat.py:310 BOOLOP: inherited
- custom_components/heatpump_optimizer/external_heat.py:310 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/external_heat.py:312 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/external_heat.py:602 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/fabric_learning.py:96 CONST: inherited
- custom_components/heatpump_optimizer/fabric_learning.py:99 CONST: inherited
- custom_components/heatpump_optimizer/fabric_learning.py:109 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/fabric_learning.py:109 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/fabric_learning.py:116 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/fabric_learning.py:308 CONST: inherited
- custom_components/heatpump_optimizer/fabric_learning.py:314 CLAMP_DROP: inherited
- custom_components/heatpump_optimizer/fabric_learning.py:314 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/fabric_learning.py:330 CMP_BOUND*2: inherited
- custom_components/heatpump_optimizer/fabric_learning.py:330 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/fabric_learning.py:334 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/fabric_learning.py:344 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/fabric_learning.py:344 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/fabric_learning.py:346 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/fabric_learning.py:348 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/fabric_learning.py:348 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/fabric_learning.py:351 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/fabric_learning.py:396 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/fabric_learning.py:402 CLAMP_DROP: inherited
- custom_components/heatpump_optimizer/fabric_learning.py:404 CLAMP_DROP: inherited
- custom_components/heatpump_optimizer/fabric_learning.py:404 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/fabric_learning.py:405 CLAMP_DROP: inherited
- custom_components/heatpump_optimizer/fabric_learning.py:406 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/fabric_learning.py:411 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/fabric_learning.py:414 CLAMP_DROP: inherited
- custom_components/heatpump_optimizer/fabric_learning.py:481 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/fabric_learning.py:490 BOOLOP: inherited
- custom_components/heatpump_optimizer/fabric_learning.py:490 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/fabric_learning.py:495 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/fabric_learning.py:510 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/fabric_learning.py:512 BOOLOP: inherited
- custom_components/heatpump_optimizer/fabric_learning.py:512 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/fabric_learning.py:517 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/fd_gradient.py:32 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/fd_gradient.py:36 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/fd_gradient.py:40 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/fd_gradient.py:43 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/flow_lift.py:154 CMP_BOUND*2: inherited
- custom_components/heatpump_optimizer/flow_lift.py:156 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/flow_lift.py:193 CMP_BOUND*2: inherited
- custom_components/heatpump_optimizer/flow_lift.py:193 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/flow_lift.py:269 CMP_BOUND*2: inherited
- custom_components/heatpump_optimizer/flow_lift.py:269 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/flow_meter.py:254 RETURN_DEL: inherited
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
- custom_components/heatpump_optimizer/grid_fee.py:424 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/inputs.py:279 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/inputs.py:945 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/inputs.py:961 BOOLOP: inherited
- custom_components/heatpump_optimizer/inputs.py:962 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/inputs.py:965 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/issues.py:48 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/issues.py:96 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/issues.py:100 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/issues.py:102 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/issues.py:107 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/issues.py:108 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/issues.py:141 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/ledger.py:230 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/ledger.py:232 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/ledger.py:234 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/ledger.py:236 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/ledger.py:271 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/ledger.py:301 BOOLOP: inherited
- custom_components/heatpump_optimizer/ledger.py:301 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/ledger.py:303 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/ledger.py:309 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/ledger.py:311 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/ledger.py:319 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/ledger.py:324 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/ledger.py:351 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/ledger.py:357 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/ledger.py:359 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/ledger.py:368 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/ledger.py:371 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/ledger.py:644 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/ledger.py:691 CLAMP_DROP: inherited
- custom_components/heatpump_optimizer/ledger.py:698 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/ledger.py:783 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/ledger.py:783 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/ledger.py:785 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/ledger.py:870 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/ledger.py:905 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/ledger.py:905 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/ledger.py:907 BOOLOP: inherited
- custom_components/heatpump_optimizer/ledger.py:909 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/ledger.py:911 BOOLOP: inherited
- custom_components/heatpump_optimizer/ledger.py:911 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/ledger.py:913 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/ledger.py:1047 BOOLOP: inherited
- custom_components/heatpump_optimizer/ledger.py:1047 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/ledger.py:1049 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/ledger.py:1049 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/ledger.py:1052 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/ledger.py:1052 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/narrative.py:232 BOOLOP: inherited
- custom_components/heatpump_optimizer/narrative.py:232 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/narrative.py:233 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/narrative.py:235 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/narrative.py:235 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/number_restore.py:76 BOOLOP: inherited
- custom_components/heatpump_optimizer/number_restore.py:76 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/open_meteo.py:203 CMP_BOUND*2: inherited
- custom_components/heatpump_optimizer/open_meteo.py:203 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/open_meteo.py:327 CMP_BOUND*2: inherited
- custom_components/heatpump_optimizer/open_meteo.py:327 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/optimizer.py:738 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/optimizer.py:740 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/optimizer.py:742 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/optimizer.py:744 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/optimizer.py:1556 BOOLOP: inherited
- custom_components/heatpump_optimizer/optimizer.py:2480 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/optimizer.py:2487 BOOLOP: inherited
- custom_components/heatpump_optimizer/optimizer.py:2487 CMP_BOUND*2: inherited
- custom_components/heatpump_optimizer/optimizer.py:2487 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/optimizer.py:4333 BOOLOP: inherited
- custom_components/heatpump_optimizer/optimizer.py:4333 CMP_BOUND*2: inherited
- custom_components/heatpump_optimizer/optimizer.py:4334 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/optimizer.py:6532 CLAMP_DROP*2: inherited
- custom_components/heatpump_optimizer/optimizer.py:6533 CLAMP_DROP: inherited
- custom_components/heatpump_optimizer/optimizer.py:6534 CLAMP_DROP*3: inherited
- custom_components/heatpump_optimizer/optimizer.py:6535 CLAMP_DROP*2: inherited
- custom_components/heatpump_optimizer/optimizer.py:6535 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/plan_slots.py:33 CLAMP_DROP: inherited
- custom_components/heatpump_optimizer/plan_slots.py:34 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/plan_slots.py:36 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/plan_slots.py:43 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/plan_slots.py:49 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/plan_slots.py:54 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/plan_slots.py:56 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/plan_slots.py:70 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/plan_slots.py:75 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/plan_slots.py:84 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/plan_slots.py:86 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/price_model.py:1000 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/process_plant.py:139 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/process_plant.py:220 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/process_plant.py:222 BOOLOP: inherited
- custom_components/heatpump_optimizer/process_plant.py:222 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/process_plant.py:222 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/process_plant.py:356 BOOLOP: inherited
- custom_components/heatpump_optimizer/process_plant.py:356 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/process_plant.py:356 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/published_plan.py:27 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/published_plan.py:309 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/pump_arbiter.py:374 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/pump_arbiter.py:1892 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/pump_signals.py:214 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/pump_signals.py:216 BOOLOP: inherited
- custom_components/heatpump_optimizer/pump_signals.py:216 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/pump_signals.py:218 CLAMP_DROP: inherited
- custom_components/heatpump_optimizer/pump_signals.py:219 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/pv.py:126 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/pv.py:130 CMP_BOUND*2: inherited
- custom_components/heatpump_optimizer/pv.py:130 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/pv.py:153 CLAMP_DROP: inherited
- custom_components/heatpump_optimizer/pv.py:156 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/pv.py:175 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/pv.py:179 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/pv.py:180 RETURN_DEL: inherited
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
- custom_components/heatpump_optimizer/scenario_offer.py:174 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/scenario_offer.py:205 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/scenario_offer.py:276 BOOLOP: inherited
- custom_components/heatpump_optimizer/scenario_offer.py:277 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/scenario_offer.py:378 BOOLOP: inherited
- custom_components/heatpump_optimizer/scenario_offer.py:506 BOOLOP: inherited
- custom_components/heatpump_optimizer/scenario_offer.py:508 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/scenario_offer.py:666 BOOLOP: inherited
- custom_components/heatpump_optimizer/scenario_offer.py:666 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/scenario_offer.py:801 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/scenario_savings.py:598 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/scenario_savings.py:599 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/scenario_savings.py:619 BOOLOP: inherited
- custom_components/heatpump_optimizer/scenario_savings.py:619 CMP_BOUND*2: inherited
- custom_components/heatpump_optimizer/scenario_savings.py:619 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/scenario_savings.py:620 CLAMP_DROP*2: inherited
- custom_components/heatpump_optimizer/scenario_savings.py:621 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/scenario_savings.py:621 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/scenario_savings.py:631 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/scenario_savings.py:632 CLAMP_DROP: inherited
- custom_components/heatpump_optimizer/scenario_savings.py:634 RETURN_DEL: inherited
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
- custom_components/heatpump_optimizer/slab_seed.py:128 BOOLOP: inherited
- custom_components/heatpump_optimizer/slab_seed.py:128 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/slab_seed.py:134 BOOLOP: inherited
- custom_components/heatpump_optimizer/slot_drivers.py:45 CONST: inherited
- custom_components/heatpump_optimizer/slot_drivers.py:47 CONST: inherited
- custom_components/heatpump_optimizer/slot_drivers.py:54 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/slot_drivers.py:55 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/slot_drivers.py:61 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/slot_drivers.py:63 CMP_BOUND*2: inherited
- custom_components/heatpump_optimizer/slot_drivers.py:64 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/slot_drivers.py:88 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/slot_drivers.py:91 CLAMP_DROP: inherited
- custom_components/heatpump_optimizer/slot_drivers.py:95 CLAMP_DROP: inherited
- custom_components/heatpump_optimizer/slot_drivers.py:99 CLAMP_DROP: inherited
- custom_components/heatpump_optimizer/slot_drivers.py:100 CLAMP_DROP: inherited
- custom_components/heatpump_optimizer/slot_drivers.py:100 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/slot_drivers.py:101 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/solve_gate.py:122 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/solve_gate.py:242 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/solve_gate.py:248 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/solve_gate.py:251 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/store.py:217 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/store.py:223 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/store.py:232 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/store.py:976 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/store.py:978 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/store.py:981 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/store.py:984 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/store.py:1256 BOOLOP: inherited
- custom_components/heatpump_optimizer/store.py:1328 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/store.py:1331 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/store.py:1382 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/sysid.py:137 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/sysid.py:139 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/sysid.py:139 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/sysid.py:1191 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/sysid.py:1300 CONST: inherited
- custom_components/heatpump_optimizer/sysid.py:1350 CLAMP_DROP: inherited
- custom_components/heatpump_optimizer/sysid.py:1418 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/sysid.py:1486 CMP_BOUND*2: inherited
- custom_components/heatpump_optimizer/sysid.py:1486 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/sysid.py:1641 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/sysid.py:1642 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/sysid.py:1664 BOOLOP: inherited
- custom_components/heatpump_optimizer/sysid.py:1686 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/sysid.py:1686 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/sysid.py:1691 CLAMP_DROP: inherited
- custom_components/heatpump_optimizer/sysid.py:1730 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/sysid.py:1732 CLAMP_DROP: inherited
- custom_components/heatpump_optimizer/sysid.py:1746 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/sysid.py:2716 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/sysid.py:2784 BOOLOP: inherited
- custom_components/heatpump_optimizer/sysid.py:2784 CMP_BOUND*2: inherited
- custom_components/heatpump_optimizer/sysid.py:2785 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/thermal_model.py:270 CLAMP_DROP: inherited
- custom_components/heatpump_optimizer/thermal_model.py:271 CLAMP_DROP: inherited
- custom_components/heatpump_optimizer/thermal_model.py:273 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/thermal_model.py:410 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/thermal_model.py:421 BOOLOP: inherited
- custom_components/heatpump_optimizer/thermal_model.py:421 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/thermal_model.py:634 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/thermal_model.py:639 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/thermal_model.py:639 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/thermal_model.py:658 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/thermal_model.py:675 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/thermal_model.py:870 BOOLOP: inherited
- custom_components/heatpump_optimizer/thermal_model.py:870 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/thermal_model.py:2093 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/thermal_model.py:2113 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/thermal_model.py:2116 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/thermal_model.py:2534 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/thermal_model.py:2542 CLAMP_DROP*2: inherited
- custom_components/heatpump_optimizer/thermal_model.py:2543 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/thermal_model.py:3205 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/thermal_model.py:3619 CLAMP_DROP: inherited
- custom_components/heatpump_optimizer/thermal_model.py:3693 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/thermal_model.py:3917 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/thermal_model.py:3921 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/thermal_model.py:4059 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/thermal_model.py:4064 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/topology.py:906 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/topology.py:926 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/topology.py:939 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/topology.py:942 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/topology.py:944 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/topology.py:1046 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/valve_store.py:98 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/valve_store.py:98 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/valve_store.py:158 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/valve_store.py:167 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/valve_store.py:381 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/valve_store.py:464 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/valve_store.py:630 BOOLOP: inherited
- custom_components/heatpump_optimizer/valve_store.py:635 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/valve_store.py:637 BOOLOP: inherited
- custom_components/heatpump_optimizer/valve_store.py:637 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/valve_store.py:818 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/valve_store.py:988 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/valve_store.py:1023 CMP_BOUND*2: inherited
- custom_components/heatpump_optimizer/valve_store.py:1027 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/valve_store.py:1034 CMP_BOUND*2: inherited
- custom_components/heatpump_optimizer/valve_store.py:1038 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/valve_store.py:1038 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/valve_store.py:1095 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/valve_store.py:1122 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/valve_store.py:1184 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/valve_store.py:1203 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/valve_store.py:1225 CLAMP_DROP: inherited
- custom_components/heatpump_optimizer/valve_store.py:1232 CMP_BOUND*2: inherited
- custom_components/heatpump_optimizer/valve_store.py:1232 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/valve_store.py:1234 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/valve_store.py:1262 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/valve_store.py:1264 CLAMP_DROP: inherited
- custom_components/heatpump_optimizer/valve_store.py:1270 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/valve_store.py:1271 CLAMP_DROP: inherited
- custom_components/heatpump_optimizer/valve_store.py:1272 CLAMP_DROP: inherited
- custom_components/heatpump_optimizer/valve_store.py:1273 CLAMP_DROP: inherited
- custom_components/heatpump_optimizer/valve_store.py:1278 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/zone_groups.py:31 CONST: inherited
- custom_components/heatpump_optimizer/zone_groups.py:45 BOOLOP: inherited
- custom_components/heatpump_optimizer/zone_groups.py:45 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/zone_groups.py:54 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/zone_groups.py:106 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:108 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/zone_groups.py:112 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:114 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/zone_groups.py:118 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:120 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/zone_groups.py:124 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:126 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/zone_groups.py:130 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:135 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:137 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:139 CMP_BOUND*2: inherited
- custom_components/heatpump_optimizer/zone_groups.py:139 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:141 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/zone_groups.py:145 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:149 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:152 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/zone_groups.py:159 BOOLOP: inherited
- custom_components/heatpump_optimizer/zone_groups.py:159 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/zone_groups.py:159 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:162 BOOLOP: inherited
- custom_components/heatpump_optimizer/zone_groups.py:162 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/zone_groups.py:162 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:164 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/zone_groups.py:169 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:171 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:174 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:176 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:178 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:179 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:182 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:184 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:186 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:188 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/zone_groups.py:196 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/zone_groups.py:196 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:200 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:205 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:207 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:209 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/zone_groups.py:214 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/zone_groups.py:222 BOOLOP: inherited
- custom_components/heatpump_optimizer/zone_groups.py:222 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:224 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:226 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/zone_groups.py:241 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:244 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:246 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:248 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/zone_groups.py:248 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:255 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/zone_groups.py:260 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:263 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:265 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/zone_groups.py:265 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:273 CMP_BOUND*2: inherited
- custom_components/heatpump_optimizer/zone_groups.py:273 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:284 CMP_BOUND*2: inherited
- custom_components/heatpump_optimizer/zone_groups.py:284 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:288 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:297 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:300 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/zone_groups.py:313 BOOLOP: inherited
- custom_components/heatpump_optimizer/zone_groups.py:313 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:315 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:317 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:319 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/zone_groups.py:329 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_groups.py:349 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/zone_groups.py:380 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/zone_groups.py:390 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/zone_groups.py:417 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/zone_groups.py:434 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/zone_groups.py:463 CLAMP_DROP: inherited
- custom_components/heatpump_optimizer/zone_groups.py:464 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/zone_learning.py:49 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_learning.py:51 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/zone_learning.py:55 CLAMP_DROP: inherited
- custom_components/heatpump_optimizer/zone_learning.py:60 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_learning.py:62 CMP_BOUND: inherited
- custom_components/heatpump_optimizer/zone_learning.py:62 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/zone_learning.py:72 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_learning.py:79 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_physics.py:112 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/zone_physics.py:123 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_physics.py:127 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_physics.py:129 CLAMP_DROP: inherited
- custom_components/heatpump_optimizer/zone_physics.py:130 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_physics.py:134 CLAMP_DROP: inherited
- custom_components/heatpump_optimizer/zone_physics.py:135 CLAMP_DROP: inherited
- custom_components/heatpump_optimizer/zone_physics.py:135 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/zone_physics.py:177 CLAMP_DROP: inherited
- custom_components/heatpump_optimizer/zone_physics.py:216 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_physics.py:220 CLAMP_DROP*2: inherited
- custom_components/heatpump_optimizer/zone_physics.py:221 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_physics.py:227 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/zone_physics.py:246 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_physics.py:252 CLAMP_DROP*2: inherited
- custom_components/heatpump_optimizer/zone_physics.py:273 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_physics.py:276 GUARD_OFF: inherited
- custom_components/heatpump_optimizer/zone_physics.py:278 RETURN_DEL: inherited
- custom_components/heatpump_optimizer/zone_physics.py:373 RETURN_DEL: inherited

</details>

## Red checks

All of these are batch C's, read at f1745e2e as well as here; none names a line of this group:

- `tests/features_surface.py` and `tests/features.py` abort on `_LEARNER_TRUST_REGION`; past it, `tests/features.py` refuses the stale disposition `_apply_split` (#1523 class check).
- `tests/structure.py`: `class_excess_loc` 15642 over 15640, `functions_cc_over_15` 24 over 23, `max_class_loc` 6880 over 6879, `module_excess_loc` 20372 over 20370.
- `tests / fast` (`tests/entities.py`, 9 of 3352 checks): `zone_learning.py` missing from the module map of `docs/architecture.md`; the unpinned total, 1149 against a cap of 779; the N-log-flood owner of `price_model.py`'s `series_error`; two spans away from their home script, and the two copy controls that read the same refusal; `_load_scalar_learners` unlisted in the N-confounded-learner census, and its two controls. The same nine names are red in a clone at f1745e2e.
- `tests/harness_headers.py`, 4 of 119 checks: the same missing module map entry, counted by `dev/audit/rounds/round4/D6/claims.py`.
- `prepr.sh` step 3f10: D5 s2 holds 4558 units against 4500; 4552 at f1745e2e, so this group adds 6. The remedy named for it, 69b4891c's lines, is already in the tree (`tools/release/**` left s2), and that commit's whole file would undo the scope moves made since, so `dev/audit/config/scopes.json` is not edited here. It needs a scope move by its owner.
- `tests / mutation` at this head: red by construction on the inherited sites under `## Unpinned sites`; `mutation-autofix` drives them after the push.
- Read at b9de86c4b7, not re-read for the two branches merged since: red in CI history on earlier commits of the merged stack, none on a commit of this group (`gh api repos/tvofi/heatpump_optimizer/commits/<sha>/check-runs` over `git rev-list 4230235afb..HEAD`): `gate`, `tests / replay`, `tests / nightly-status`, `tests / mutation`, `tests / mutation-autofix`, `tests / closures`, `tests / typing`, `tests / fast (3.14, 1/4)`, `tests / fast (3.14, 2/4)`, `tests / fast (3.14, 3/4)`, `tests / fast (3.14, 4/4)`, `governance / instrument-self-tests`, `governance / wave-script`, `governance / policy-docs`, `arch-score / arch-score`, `pr-contract / pr-contract`. Each was answered in the pull request that owned the commit; `tools/pr/ci_predict.py` predicts no closures, fast, governance or instrument red here.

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
