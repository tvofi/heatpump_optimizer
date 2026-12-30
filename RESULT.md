Fix review: changes needed fe8fa4f60fc878a3f49cb28bae8e34de30d080ef

Part REST, base a5b4956115a9a399e00bf0a157b2f22779569653. One line in the debug store must be repaired (finding 1), and `tests/entities.py` is red (finding 3). Finding 2 is a gap the repair leaves in houses that already run v11.3.4 or v11.3.5. The other repairs in this part do what they claim, apart from the smaller points below.

## Findings, worst first

1. **A shortened plan's debug row is thrown away at the next restart.** New in this commit.
   - Where: `custom_components/heatpump_optimizer/store_schema.py:710`. It declares the values of `work_dropped/*` but not the keys (`work_dropped/~`). An undeclared key refuses the whole row. It is the only map in the store schema without a key line.
   - Houses: those with a slow computer, whose plans are shortened, while debug collection runs. These are the houses the counters were added for.
   - Number: 24 rows written, 0 kept after a restart; on the base 24 of 24. Null, a full plan: 24 of 24 on both.
   - See it: `harness/store_e2e.py <tree>` (product gate, product row writer, product load) and `harness/store.py <tree>` (each field alone).
   - Tests: none notices. With either new schema line removed, `guard_pins.py` and `finite_boundary.py` stay green; `debug_collect.py` was run with the `work_dropped` line removed, and is green too.
   - Repair: add `"work_dropped/~": _TEXT`. I tried it in a scratch tree: 24 of 24 kept. Add a check that a row with `work_dropped` loads again.
   - Carry: R12-OWNER-SLOW-DEVICE-FALLBACK

2. **A house that already learned a false emitter strength keeps it after the upgrade.** #5016 item 3, one step further.
   - Where: `emitter_learning.py` `_load_learner` and `_skip_unmetered_store`. New unconfirmed windows are refused, but the stored result of the old ones is loaded and still used by the plan. `no_pump_heat` is named only at count 0, so nothing is reported.
   - Houses: valve, tank and outlet sensors, no power or heat meter, and a pump that also runs on its own. #5016 is in v11.3.4 and v11.3.5.
   - Number, in the finder's plant: floor heating, true 0.3, stored 0.1. After 60 days without a meter or running signal: still 0.1, no reason, source `learned`. With a running signal: 0.12 after 60 days, 0.172 after 150. A fresh learner with that signal reaches 0.28 in 14 days. Radiators in the same plant were stored nearly right (0.277).
   - The cost of planning with 0.1 for a true 0.3 is the finder's figure (13.1 against 9.3 kWh a day at 5 °C); I did not rerun it.
   - See it: `harness/recover.py`, `harness/probe.py`; output in `out/`.
   - Repair: small. Mark the store with the new rule. On loading a record without the mark in a house with neither meter, drop the learned part, and name `no_pump_heat` also when windows exist.
   - Carry: R12-OWNER-EMITTER-P3

3. **The suite is red on this commit: `tests/entities.py` ends with 1, and four of its own checks fail.** On the base it ends with 0 and all four pass.
   - Two are one fault in the code. `thermal_learning.py:383` and `:385` (`_emitter_pump_state`) decide again whether the pump is running (`> 0.05`), where one owner should decide it (P2, `channel_active_kw`). The exemption still names `ThermalLearning._async_learn_emitters`, where the decision stood before. The control check beside it fails for the same reason.
   - `tests/README.md` says the stress sweep has 54 cases; it has 55 with the new valve-hybrid case.
   - Seven triage marks for `_step_series_lift` and `series_lift` name mutants that no longer exist. That code belongs to the other part of this review.
   - The other FAIL lines in the log come from the suite's planted controls.
   - Repair: small. Call the owner, or move the exemption with its reason; correct the count; refresh the marks.
   - Carry: R12-OWNER-EMITTER-P3

4. **The commit says #4962 items 2 to 4 are repaired; item 2 is not.**
   - Where: `pump_schedule.py`, module text: "It is forced ON whenever the plan wants heat now or next step". Since #4962 the pump can also stand behind a proven tank. The file is not in the diff. Items 3 and 4 are repaired.
   - Repair: small, text only.
   - Carry: R12-OWNER-CIRCULATION-PLANNING

5. Note: **an administrator whose entry has no diagnostics (404) still gets a cancelled download and no page.** `www/heatpump-optimizer-card.js:15334`. #4992/#5006 finding 1 named this case too; only the 401 half is repaired. The comment above the function still says the page opens when both paths fail. Repair: small, correct the comment, or ask for the file before handing over the address.
   - Carry: #5006

6. Note: **the combi, second-source and several-kinds view still shows learned output.** `_diagnostics_view`: the zone rows now read `nameplate`, but `outputs_at_c` in the same view is still computed from the learned factor (0.89 kW at 35 °C with the plan at the nameplate). Repair: small.
   - Carry: R12-OWNER-EMITTER-P3

7. Note: **one documentation picture has an old wood caption.** `docs/img/model/hydronic-single-buffer.svg:270` says "modelled as heat into the heat-pump tank". It was out of date before this commit. The golden states moved; the picture did not. Repair: draw it again.
   - Carry: R12-TEXT-verify-card

8. Note: **two weak tests.**
   - The `states_disagree` repair has two parts: the residual is recorded after the update, and the old ones are cleared. Either alone gives 0 false hours in the finder's grid, and removing either alone fails no guard pin. The fault itself stays pinned.
   - A Swedish card caption put back to the old text fails no card check; the English one fails 1.
   - Carry: dismissed: the behaviour is right today

## Each repair, finder's harness, base to head

| Repair | Base | Head | Mutant |
|---|---|---|---|
| #5021 item 1, killed worker (`oom_message.py`) | claims_deadline=1 | 0 | 2 of 2 caught |
| #5021 item 3, counters in diagnostics and debugger | absent | present | 3 of 3 caught; the 2 schema lines are not (finding 1) |
| #5019 item 1, wood line (`untranslated.py`, `wood.py`) | 5 languages lack it | 0 | caught |
| #5019 item 2, test that could not fail | stays ok with the fault planted | FAIL with it planted, ok without (`vac2.py`, the finder's file with the new wording) | same |
| #5019 item 4, caption without a valve | "slab" | "heating circuits", 6 languages, card and summary | English caught |
| #4992 item 2, BLAS binding (`blas_mutants.py`) | 2 of 2 survive (finder's run) | 2 of 2 caught, null 0 failures | caught |
| #5006 item 1, non-admin (`dl_user.cjs`, the finder's file with the user's role added) | download cancelled, no page | page opens; the admin download is unchanged | caught |
| #5016 item 2, documentation line | says every floor learns | says several kinds stay at the nameplate | text |
| #5016 item 3, unseen pump (`hidden.py`) | learns 0.100 to 0.118 for 0.3 | learns nothing, says `no_pump_heat` | 3 of 3 caught |
| #5016 item 4, reasons (`upgrade_view.py`, `sizes.py`) | `collecting`, `learned` | own reason, `nameplate`, the plan's value | 2 of 2 caught |
| #5016 item 5, flow meter at 0 (`nzone.py`) | counts as moving | does not | caught |
| #5016 item 6, `states_disagree` (`grid.py`) | 166, 61 and 10 h | 0 h | see finding 8 |
| #4962 item 4, circulation harness, two-zone row | AttributeError | plays | none run |

- A real difference between on and off windows is still named: gaps of 0.3, 0.5 and 0.8 in 20 of 20 runs each. With no gap, the false alarms went from 2 of 20 to 0 of 20.
- Old debug rows without the new fields load.
- The download change opens no door: the card asks for less than before, and Home Assistant still decides who may read the file. No private finding.
- `card_drift.mjs` against the base: 2 states moved, both claimed; 48 identical. `VERSION`, the manifest and the release notes are untouched.

## Commands and return codes, on the head unless said

`guard_pins.py` 0 (1042 checks; base 0), `card.mjs` 0, `card_drift.mjs a5b49561` 0, `features_surface.py` 0, `finite_boundary.py` 0, `worker_deadlines.py` 0, `debug_collect.py` 0, `structure.py` 0.
`features_model.py` 1 on both trees: the same six failures, then a NameError (`_oy_ev`) near the end, so the checks after that point run on neither tree.
`features.py` 0, `features_inputs.py` 0, `config_flow_steps.py` 0, `entities.py` 1 (finding 3).
The full list is in `out/return-codes.txt`. Rows with code 1 for hidden, upg, sizes, nzone, grid and blaslive are my first calls without their argument. All but blaslive were run again. The first card runs failed only for a missing test payload.

## Not covered

- `stress.py`, `env_drift.py --all`, the full gate and the mutation table.
- The other part of this review: the valve shift, the probe warming time, the lift substeps and the solver.
- A real Home Assistant, a real non-admin login, a phone, macOS. The new BLAS check wants at least one bound library; I did not test it where numpy uses Apple's own.
- The wording in the five other languages was not read by a native speaker.
- `probe.py`, `sig.py`, `recover.py`, `store.py`, `store_e2e.py`, `circ.py` and `mutate.py` are mine. The finders' harnesses stand in their own refs. Red history was not read here.
