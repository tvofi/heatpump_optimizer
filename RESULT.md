DONE

# audit-lost-work-b: older handoff branches against what shipped

Compared: main `5f85c2f174` and the running heads `handoff/r12-brc-engine-fixes`, `handoff(-wip)/r12-late-repairs`, `handoff(-wip)/r12-safety-s0`, `handoff/r12-m4-records`. No ref named `r12-cloud-m2-joined*` exists on origin any more, so that tree was not compared.

## Answer

**For merge 2 (before v12.0.0)**

1. `handoff/r12-l1-partb`: ten commits over today's main, and none of the running heads carries its own part (the round-close checks, 83 lines of actuation tests, two ledger pins, seven-language texts). The plan v48 ruling of 30 December keeps L1 in round 12. It applies to main cleanly on the paths tried.
2. `handoff/r12-nightly-survivors-20261227`: two mutation tests, each proven here: the mutant lives on main and dies with the test. Test code only. The other six sites need new tests. Take the test hunks, not its ledger and survivors files, which no longer apply.
3. Optional and small: the night limit for a zone group (L-3). Its own handoff said to re-apply it once the zone solver was on main; that was not done. Two lines of effect, no failing house shown.

**For round 13 as a carry:** L-4 to L-9. **Everything else shipped or was replaced.**

## The eight nightly survivors

Tool: `tests/mutation_table.py --anchor`, null control survived in each finished run. "Main" is `5f85c2f174`; "with the branch's tests" is main plus the branch's hunks in `features_surface.py`, `guard_pins.py` and `open_meteo.py`, which apply cleanly. No site has a ledger row on main or on any running head.

| site | main today | with the branch's test |
|---|---|---|
| repairs `_apply_connect` CMP_BOUND ece1b506 | both sites LIVE under `features_surface.py` | **KILLED**, both sites, by `features_surface.py` |
| sysid `_declared_night_halfwidth` CLAMP_DROP 1152705b | LIVES under `guard_pins.py` | **KILLED** by `guard_pins.py` |
| dhw_planner `_repair_dhw_floor` CMP_BOUND ac2aab74 | LIVES under `guard_pins.py` and `features_dhw.py` | branch has no test for it |
| fabric_learning `fold_joint_heat_loss_and_gains` CLAMP_DROP 45ad55d7 | LIVES under `guard_pins.py`, `features_inputs.py` and `features_cycle.py` | none |
| sysid `_slab_drift_bias_halfwidth` CLAMP_DROP c3677ae5 | LIVES under `guard_pins.py` | none |
| sysid `_slab_drift_bias_halfwidth` CMP_BOUND c3677ae5 (2 sites) | both LIVE under `guard_pins.py` | none |
| sysid `_slab_drift_bias_halfwidth` GUARD_OFF a6c27bbb | LIVES under `guard_pins.py` | none |
| sysid `_slab_drift_bias_halfwidth` GUARD_OFF de90014a | LIVES under `guard_pins.py` | none |

Limit: a full drive of every driver takes over half an hour a site here (three were started and stopped unfinished after 25 to 45 minutes, with no verdict), so the main runs were cut to the scripts named. "LIVES" therefore means "not killed by those scripts"; that no other script kills them rests on the nightly's own report (runs 51873101764 and 52033890447). The branch's third site, 07b78c43 in open_meteo, already has its ledger row on main.

## Branches

"Own" pieces are lines on none of the compared trees and never on main since 10 December. Stacked branches repeat each other's commits; each piece is listed once.

| branch | piece | verdict | evidence |
|---|---|---|---|
| handoff-body/r11-hotfix-nightly-2survivors-r2 | body text only | SHIPPED | both pins it describes, `_pin_nightly_0ce0b9e4` and `_pin_nightly_ea16c6a8`, are in `tests/guard_pins.py` |
| handoff-body/r12-record-rulings | body text only | SHIPPED | the mandate and 23 December entries are in `RULINGS.md` (#4903) |
| handoff-body/r12-batch-tools3 | body text only | SHIPPED | all six heads it lists are ancestors of main |
| handoff-body/r12-finder-cut-r2 | body text only | SHIPPED | the 14 finder-cut files are on main (#4802) |
| handoff/fix-r12-owner-setup-tests-p2 | curated setup tests and PR selector | REPLACED | #4967 is the later cut (r3) of the same group: 30 houses and 6 refusals, against 30 and 5 |
| same | six scenarios with no like in the later set | LOST | L-5 |
| handoff/r12-batch-w-prep-r2 | state documents, bug-cause record, roster | REPLACED | regenerated later on `handoff/r12-m4-records` |
| handoff/r12-batch-w-records | the same, and three rulings of 30 December | REPLACED | the state documents are regenerated on `handoff/r12-m4-records`; its `RULINGS.md` holds all three |
| handoff/r12-fix-4880-stack | climate state, displacement view, hot-water learners | SHIPPED | #4880, #4845; `entity.py` `published_displace`, checks in `features_actuation.py` |
| handoff/r12-fix-cycle-mean-draw, -r2 | one owner of the cycle's mean draw | SHIPPED | #4935 (542791393e, d99419eca2) |
| handoff/r12-fix-m5-card-split-p2, -p3, -p4 | card: one owner per rule, gesture and draft | SHIPPED | dbdbbb3241 on main; what is left is reworded comments and older budget figures |
| handoff/r12-merge-4809 | money and tariff seam | SHIPPED | #4809; the rest is comments and budget rows since lowered |
| handoff/r12-move-m8 | learner state out of the coordinator | SHIPPED | #4966; `thermal_learning.py` |
| handoff/r12-move-m8, handoff/r12-owner-emitter-p3 | the plan is told that the space pump stands | LOST | L-4 |
| handoff/r12-one-engine-p2 | engine work | SHIPPED | `r12_exact_zone_step.py` is on main without its last mode |
| same | harness mode `live` | LOST | L-6 |
| handoff/r12-one-engine-p3 | one ledger row re-keyed | REPLACED | 8493923983 took it; the code is now `_held_flow`, whose rows are on main |
| handoff/r12-owner-card-modules | card modules | SHIPPED | #4973, #5019; the slider step (#3783) is on main too |
| handoff/r12-nzone-card-docs | card and texts for zone groups | SHIPPED | 9ca7102bf4 (r3) in #5017, #4973 |
| handoff/r12-owner-disinfection-cycle, handoff/fix-r12-owner-disinfection-cycle-r8 | held disinfection cycle, tank memory, combi limits | SHIPPED | #4952, #4970; `dhw_charges.PlanLimits`, `optimizer._within_limits`, `tank_memory.tank_levels` |
| same | latest-charge plan (`LatestCharges`), served solve reused | REPLACED | removed on main on purpose: b1b5665b39 "no latest-charge plan", 7a2f25e064 prices the shortfall in the descent |
| handoff/r12-owner-power-switch-on-stop | power switch handed back at a stop | SHIPPED | #4935; `off_restore.py` |
| handoff/r12-scopes-resplit-r2 | D11 split over three seats | REPLACED | #4803; one glob differs by a letter |
| handoff/r12-text-tests-readme | README of the tests, share check | REPLACED | #4954 with shorter browser paragraphs; the share check now drives `emitters._radiators_part` and `derive()` |
| handoff/design-r12-owner-assistant-guide-figures | design note for suggested figures | LOST | L-7 |
| handoff/fix/r12-policy-ui-screenshot-review | review of UI changes by screenshot | SHIPPED | 33 of 36 lines verbatim; the absorb-PR paragraph was retired on purpose by 0b8315cee2 (P850) |
| handoff/r12-fix-actuation-feedback | booked level delivered, power loop | REPLACED | #4972: `pump_arbiter._feedback`, `_learn_offset` in place of gain and trim |
| same | "why the loop is off" in diagnostics; two harnesses | LOST | L-8 |
| handoff/r12-fix-nzone-schema-r2 | refused zone list reported once | SHIPPED | #4910; `entry_config.warn_refused_zone_groups`, called from `__init__.py:337` |
| same | test that cycles do not repeat the warning | LOST | L-9 |
| handoff/r12-merge4-4908 | plant shape F2, issued forecasts | SHIPPED | #4908, #4909 |
| handoff/r12-owner-circulation-planning-p1-r2, -r3 | space pump stands behind a proven tank | SHIPPED | #4962; `pump_schedule.tank_stop`, `circulation.py` |
| -r3 | row cap and shared memos | REPLACED | `lockstep.MAX_BATCH_ROWS`, `optimizer._Descents`; the cached zone table is not on main, gain not measured |
| handoff/r12-owner-emitter-p3 | emitter learner per zone, curve shift | SHIPPED | #5016 (975917cacc, 2d79a4f64e, d18153d741, d2fe9b08c6) |
| handoff/r12-owner-slow-device-fallback | shortened plan on slow computers | SHIPPED | #5021; `work.py`, `solve_gate.py`, `dhw_charges.hold_to_the_hour` |
| handoff/r12-simplify-p09 | solver leftovers removed | SHIPPED | 3af8c70018, 5419a3f212, #4970, #4977 |
| handoff/r12-batch-q-ag-r5-pins | 61 ledger rows | SHIPPED | 59 are on main; the line of the other two (5ba3355f) was rewritten |
| handoff/r12-fix-4854-rebuild | writes counted when landed | SHIPPED | #4907 (third rebuild) |
| handoff/r12-l1-partb | see L-1 | LOST unless merged | on no running head |
| handoff/r12-move-m6-solve-frame | one frame around a solve | SHIPPED | 9ef9a47957, 4e3a1ba0b0 in #4964 |
| handoff/r12-owner-assistant-guide-p0 | long house description | LOST | L-2 |
| handoff/r12-owner-night-minimum | night limit setting | SHIPPED | #4964 (`night_min_offset`) |
| same | night limit inside a zone group | LOST | L-3 |
| handoff/r12-rulings-2 | rulings of 23 to 25 December | SHIPPED | `RULINGS.md` section of those dates; the Cursor ruling was superseded |
| handoff/r12-simplify-p14 | rules held once | SHIPPED | 4e4ed9286a in #5026 |

## LOST pieces

**L-1. L1's own part** (`handoff/r12-l1-partb`; also `handoff/r12-l1-joined`)
- What: `closeout.py` refuses to close a round while round documents remain, warns on unclassified files, and fails closed when the tree cannot be listed; a test that a 4 kW hot-water draw without a mode select gives exactly one start (`features_actuation.py`, 83 lines); pins in `guard_pins.py`; the heading "Combi store (hot water exchanger)" and reworded topology texts in six languages; the evening coasting sentence for night comfort, the hot-water minimum clause and the wood price unit in texts.
- Its optimizer change, features tests and git-init helper are already on `handoff/r12-brc-engine-fixes` and `r12-late-repairs`.
- Kind: tool, tests, texts, and strings in product files. No behaviour of the plan was found among the parts no running head has.
- Applies to main: yes, tried separately for `closeout.py`, `features_actuation.py`, `guard_pins.py`, `docs/configuration.md` and the whole product folder. Not tried on top of the running merges.
- Destination: merge 2.

**L-2. The house description is cut without a word** (R12-OWNER-ASSISTANT-GUIDE part 0, commits 2b269831b4 to c8553d6411)
- What: on main the free text a user writes for the setup assistant passes `_sanitize_reason`, which keeps 200 characters and drops the rest silently (`assistant.py:391-401`, `:882`). The branch sends it whole or says it is too long, in seven languages.
- Files: `assistant.py`, `assistant_flow.py`, strings and translations, `tests/assistant.py`. Product code.
- Applies to main: no (`assistant.py`, `tests/assistant.py`).
- Destination: normally none. The 30 December ruling removes `assistant.py` and `assistant_flow.py` whole in round 13. Until then v12.0.0 ships with the cut.

**L-3. The night limit inside a zone group** (R12-OWNER-NIGHT-MINIMUM, e5d9417712)
- What: `zone_solver.own_figures` lets a group's night figures go under the group's own minimum by `night_min_offset`. The ready body of the merged version asks for exactly this once the zone solver is on main, with a killing check at a non-default offset.
- Measured by calling `own_figures` with house minimum 19, group minimum 19, group night 18: main gives 19.0 at every offset; with the piece, 18.5 at offset 0.5 and 18.0 at 1.5. A group with no minimum of its own is unchanged at 19.0.
- Reach is narrow: `zone_groups._check_group` refuses a stored night figure under the stored minimum, and the editor stores no minimum. From reading, what remains is a weekend night figure moved below the group's minimum. The setting otherwise works for the house.
- Files: `zone_solver.py` (product), a test to write. Applies to main: yes for `zone_solver.py`; the whole branch does not.
- Destination: merge 2 only if there is room, else round 13.

**L-4. The plan knows that the space pump stands** (R12-OWNER-CIRCULATION-PLANNING part 2)
- What: `PlannedStop`, `pump_stands`, `free_pins`: the solve is told of the stand and ranks a plan with it against one without. The pump's own stop rule shipped; the plan does not know of it.
- Removed on the group's own branch by 64c2335a96. The body states the removal and gives no reason, and the roster row names no later part. So this is a withdrawal nobody recorded as a decision.
- Files: `pump_schedule.py`, `optimizer.py`, `circulation.py`, `coordinator.py`, `features_actuation.py`, `features_model.py`, harness `r12_circulation_tank_stop.py`. Product code. Applying it to main was not tried; it sits in a stack older than #4962 and #4966.
- Destination: round 13, as a question to the group: wanted or refused.

**L-5. Six setup scenarios** (R12-OWNER-SETUP-TESTS part 2, first cut)
- On/off pump with a jacketed tank in a mild climate; midday negative prices with solar surplus in summer; direct-slab combi in winter scarcity; two tanks with a four-way valve, power tariff and narrow spread; a 750 litre combi with an external station and a quiet window; and the refusal `ref-03` (slab shunt).
- Judged from the scenarios' descriptions, not by comparing their settings. File `dev/audit/config/setup_curated.json`, test data, another format than main's: to be rewritten, not applied.
- Destination: round 13.

**L-6. Harness mode `live`** (R12-ONE-ENGINE part 2, `dev/audit/harnesses/r12_exact_zone_step.py`, 89 lines)
- Replays days with the real coordinator and its own loss learner. Main has the file without this mode. The commits do not say where its result was recorded. Harness only; does not apply, the file already exists on main.
- Destination: round 13.

**L-7. Design note for suggested figures** (R12-OWNER-ASSISTANT-GUIDE part 2, `design.md` and `spike/`, 806 lines)
- Offers a measured figure for four settings, taken over by a click, and refuses the rest with measured errors. The roster says part 2 is not closed. No review verdict found on the branch. Text and a script; applies cleanly, but as files at the root, so it belongs under the round's design folder.
- Destination: round 13, with the setup checks.

**L-8. Power loop: the reason it is off, and two harnesses** (R12-SEAM-actuation-feedback, c2802d6e95)
- A diagnostics field saying why the feedback loop is off, and `m4_arms.py` and `m2_priced_bothstep.py`, which are not on main. Product (diagnostics) and harness. The field belongs to the replaced design and has to be written anew; the harness folder does not apply as a whole because sibling files are on main.
- Destination: round 13.

**L-9. Test that a refused zone list is not reported each cycle** (R12-NZONE-SCHEMA, `features_cycle.py` `_zl_drive`)
- Main tests one silent parse and one report at setup, not repeated cycles. Test only; the branch does not apply cleanly.
- Destination: round 13.

## Limits

- Lines were compared as text with spaces evened out, so a line changed by one word counts as own and was then read. The reading of counterparts was done by helpers searching names and phrases; the assistant cut, the zone-group night limit, the slider step, the ledger rows and the body-only branches were checked again directly.
- SHIPPED means the function or test is on main, not that its behaviour was run again.
