DONE

# audit-lost-work: what the thirteen leftover branches hold that never shipped

Compared with main 5f85c2f174, handoff/r12-brc-engine-fixes 22fe976d3a ("engine-fixes" below), handoff-wip/r12-late-repairs bbd66bd967, handoff-wip/r12-safety-s0 d7fe903fc0 and handoff/r12-m4-records 62b51c5ee7. No branch named handoff-wip/r12-cloud-m2-joined* exists on origin, so that merge was not compared.

## Answer

Six pieces are LOST. One of them is a product fix that the engine-fixes merge needs.

| # | Lost piece | Kind | Recommendation |
|---|---|---|---|
| L1 | A combi store told not to read its lower probe still records it and uses it | product + test | merge 2, together with engine-fixes |
| L2 | Pins for all 13 mutation sites that main still has unpinned | test | merge 2 if cheap, else round 13 |
| L3 | FakeServices skips unavailable entities, as Home Assistant does (#3800) | test double | round 13 (its effect on the full suite is not measured) |
| L4 | Batch B's named checks, two ledger corrections and four structure.py scenarios | test | merge 2 if cheap, else round 13 |
| L5 | 13 of 53 entries in the r11 mutant spec no longer match main's code | test harness | round 13 |
| L6 | Long-sentence split in two docs pages (#4379, closed) | text | round 13 |

One further piece was taken out on purpose (D1), and two small speed-ups were not carried over (D2). Both are at the end.

## Method

A line counts as missing if none of the trees above has it. Each missing line was then looked up in every version of main since 1 December and in the history of every merged pull request. "Never" means it was found in neither. Totals differ a little from the brief's because the reference trees have moved.

| branch | missing | once on main | only in merged history | never |
|---|---|---|---|---|
| r12-carry-learned-survivors | 97 | 0 | 0 | 97 |
| r12-pr4958-p3-complete | 278 | 16 | 0 | 262 |
| r12-pr4958-r4 | 650 | 292 | 50 | 308 |
| r12-owner-disinfection-cycle-ready | 1129 | 248 | 565 | 316 |
| r12-owner-emitter-p3-r1 | 2846 | 361 | 1004 | 1481 |
| r12-batch-t-r5-pinned | 755 | 34 | 379 | 342 |
| r12-batch-v-strings | 717 | 295 | 338 | 84 |
| r12-batch-v-docs-r3 | 565 | 102 | 250 | 213 |
| r12-batch-s | 160 | 2 | 1 | 157 |
| fix-r12-pr4953-r3 | 1991 | 221 | 687 | 1083 |
| r12-pr4965-r4 | 45 | 45 | 0 | 0 |
| r12-batch-4782 | 189 | 189 | 0 | 0 |
| r12-simplify-p09-shortfall | 22 | 0 | 0 | 22 |

## Pieces

| branch | piece | verdict | evidence |
|---|---|---|---|
| carry-learned-survivors | named config-flow checks, boost boundary check, two ledger corrections, four structure.py scenarios | LOST (L4) | run against their mutants, below |
| pr4958-p3-complete | the 210 survivors (B1 to B4) | SHIPPED | #4958, 8ce61c0af3 |
| pr4958-p3-complete | pins for the last survivors | LOST (L2) | main's inventory has 13 unpinned sites; all 13 are these |
| pr4958-p3-complete | FakeServices skips unavailable entities | LOST (L3) | main's `FakeServices.async_call` records and dispatches them |
| pr4958-p3-complete | r11 mutant spec refreshed | LOST (L5) | 40 of 53 entries match on main, 53 of 53 with the branch's file |
| pr4958-p3-complete | batch B carry | LOST (L4) | same content as carry-learned-survivors |
| pr4958-r4 | everything above, merged with main | as above | no further lost piece found; its product lines were once on main or in merged history |
| owner-disinfection-cycle-ready | disinfection cycle held to its end, tank memory | SHIPPED | #4970; `legionella.py`, `running_cycle.py`, `tank_memory.py` |
| owner-disinfection-cycle-ready | 20-odd tank-memory checks in features_inputs.py | REPLACED | the `_r12_levels` / `TankMemory` tables in main's features_dhw.py cover reading order, stand-in, saving and restore |
| owner-disinfection-cycle-ready | `LatestCharges`, the latest-charge plan | REPLACED | removed by b1b5665b39 ("no latest-charge plan"), which is in main's history; main solves the combi store through #4952 |
| owner-disinfection-cycle-ready | README notice "out of reach with this piping" | REPLACED | no code on the branch raises it; main's README lists the notices that exist |
| owner-emitter-p3-r1 | per-zone emitter learner, valve sample owner | SHIPPED | #5016; `EmitterLearner`, `valve_sample_owner` |
| owner-emitter-p3-r1 | pump stop behind a hot tank | SHIPPED | #4962; `pump_schedule.tank_stop` |
| owner-emitter-p3-r1 | telling the plan about that stop (`PlannedStop`) | removed on purpose (D1) | 64c2335a96 |
| batch-t-r5-pinned | slow-device fallback | SHIPPED | #5021; `work_budget`, `work.py` |
| batch-t-r5-pinned, batch-s | layered combi store | SHIPPED, in engine-fixes | `one_store`, `dhw_charge_below`, `combi_read_lower_probe`, `store_below_kw`; not on main yet |
| batch-t-r5-pinned | lower-probe guard | LOST (L1) | measured, below |
| batch-t-r5-pinned | batch T's guard pins | REPLACED | none of main's 13 unpinned sites is in the modules they pin. The combi ones can only be judged on engine-fixes |
| batch-t-r5-pinned | #4931 cancel and hybrid-replay check | REPLACED | main's #4931 checks in features_surface.py, including the audit of every worker caller |
| batch-s, batch-t | combi store drawn as an ordinary separate tank | REPLACED | engine-fixes draws the combi store by its own type (`process_plant._combi_type`) |
| batch-v-strings | card modules, strings, translations | SHIPPED | #5019 |
| batch-v-strings, disinfection-cycle | carry files for #4451, #4590, #4658 | REPLACED | the three carries are in main's roster wave-r12-groups.json; #4590 is closed |
| batch-v-docs-r3 | long-sentence split: configuration.md, how-it-works.md | LOST (L6) | measured, below |
| batch-v-docs-r3 | long-sentence split: the other pages | SHIPPED | #5019; README has 5 left, setup.md 1, architecture.md 1 |
| batch-v-docs-r3 | one-engine zone code and its checks | REPLACED | engine-fixes carries the later form: `_run_span`, `zone_circuits`, `_flow_balance` |
| fix-r12-pr4953-r3 | circulation planning, part 1 | SHIPPED | #4962, the re-cut of #4953 |
| fix-r12-pr4953-r3 | about 100 batch D checks (features_plan, _cycle, _surface) | REPLACED | 105 of the 116 production functions they touch are on main, with 0 unpinned mutation sites; the other 11 no longer exist |
| fix-r12-pr4953-r3 | batch row cap, zone-table memo, plain-type fast path | SHIPPED | `lockstep.MAX_BATCH_ROWS`, `zone_solver._ZONE_TABLE_MEMO`, `published_plan.plain_types` |
| fix-r12-pr4953-r3 | price-row parse cache, skipped third payload build | not carried over (D2) | no equivalent found on main |
| pr4965-r4 | docs and strings batch 8 | SHIPPED | #4965; every line was once on main |
| batch-4782 | typing requirements bump | SHIPPED | #4782; every line was once on main |
| simplify-p09-shortfall | one dead band for hot-water shortfall, published walk booked | SHIPPED | #4970; `dhw_planner.hot_water_gaps(dead_band=...)`, `_ranked_dhw_breach_cost`; checks in features_plan.py from line 7311 |

## The lost pieces

### L1. Lower probe of a combi store (product, R12-OWNER-COMBI-LAYERED, batch T)

A combi store can be set so that the lower probe must not be read (`combi_read_lower_probe=False`: mixed store, or tank in tank). Engine-fixes honours that in `tank_levels`, but `TankMemory` still records the lower probe and hands it back as a stand-in. Main has no such setting, so main is not affected.

Measured with the top probe at 50 C or lost, the lower probe at 31 C and no plan. One-zone and two-zone houses give the same result:

| tree | top probe | hot-water level | buffer level |
|---|---|---|---|
| engine-fixes | reads 50 | 50 (read) | 31 (kept) |
| engine-fixes | lost | **31 (kept)** | 31 (kept) |
| batch T | reads 50 | 50 (read) | 20 (assumed) |
| batch T | lost | 45 (assumed) | 20 (assumed) |

With `combi_read_lower_probe=True` the two trees agree.

- Files: `tank_memory.py`; test `_r12_no_lower_leak` in tests/features_dhw.py on r12-batch-t-r5-pinned.
- Applies: not to main. Batch T's `tank_memory.py` patch applies cleanly to engine-fixes. With only the three edits below, engine-fixes gives batch T's values and all 206 checks of features_dhw.py pass. They also pass without the edits, so nothing there catches this today.

```diff
 # TankMemory.stand_in
-                if params.one_store:
+                if params.one_store and params.combi_read_lower_probe:
                     names = _TANKS
 ...
                 room = assumed = params.buffer_room_temp
+                if params.one_store and not params.combi_read_lower_probe:
+                    return assumed, "assumed"
 # TankMemory.async_fallback
-        await self.async_note(now, ((dhw, config.dhw_temp_entity), (buffer, config.buffer_tank_temp_entity)))
+        buf_id = None if (params.one_store and not params.combi_read_lower_probe) else config.buffer_tank_temp_entity
+        await self.async_note(now, ((dhw, config.dhw_temp_entity), (buffer, buf_id)))
```

The same guard is missing at a second place. In `pump_arbiter.py`, batch T passes `one_store and combi_read_lower_probe` to `duty_switch.note_charge`; engine-fixes passes `one_store` alone, so a lost top probe falls back to the lower one there too. This was read in the code, not run.

### L2. Pins for main's last 13 unpinned mutation sites (test, R12-LEDGERED-SURVIVORS, #4958)

- Pins: `_repair_dhw_floor` ac2aab74, `fold_joint_heat_loss_and_gains` 45ad55d7, `FrequencyMap.observe` 9ffc3787 (2), `_apply_connect` ece1b506 (2), `_slab_drift_bias_halfwidth` c3677ae5 (3) and de90014a (2), `_declared_night_halfwidth` 1152705b. a6c27bbb and part of de90014a and c3677ae5 are argued equivalent.
- Files: `_r12_p3_survivor_pins` in tests/guard_pins.py, the ledger rows, tests/mutation_survivors.json. Commits 81fb073146 and ea8d5d2ec5.
- Applies: 81fb073146 conflicts only in guard_pins.py, ea8d5d2ec5 only in mutation_survivors.json. All eight mutation pins pass when run against main's code. The kills were not re-run here; the branch's ledger rows record them.
- None of the running merges holds these pins; the three code merges still list the same 8 open survivors.

### L3. FakeServices skips unavailable entities (test double, #3800, #4958)

Home Assistant silently skips a service call to an unavailable entity. The test double records and dispatches it, so a test can agree with a write that would be lost. #3800 was closed on 29 December as resolved by 8ce61c0af3, but that change is not in main. Main has one check for the class, on the mixing valve only.

- Files: tests/harness.py (23 lines), one check in tests/guard_pins.py. Commit 81fb073146.
- Applies: the harness.py patch applies cleanly. Its check fails on main and passes with the patch. The rest of the suite was not run with it, and other tests may change.

### L4. Batch B and structure.py carry (test, commit 80036b54b1)

- Three named checks in tests/config_flow_steps.py (0591842e, 559948e7, a19377ba). Each of the three mutants makes its named check fail. On main, 0591842e, 559948e7 and the BOOLOP of a19377ba are pinned by the typing check alone.
- One check in tests/block_duty.py for boost.py 78bb1ce3. Main records that mutant as equivalent, which is wrong: with the check it fails (1 of 287), while main's 286 checks all pass on it.
- The reason text for repairs.py 18acf7e6 should name the unused import.
- Four scenarios (A, D1, D2, E) in `unsettled_row_self_check`, tests/structure.py. With each of the four faults planted, main's 97 checks all pass; with the scenarios, exactly the matching one fails.
- Applies: one conflict, in config_flow_steps.py, where both sides add a function at the same place; keep both. Resolved that way, config_flow_steps.py passes 1392 of 1392, block_duty.py passes, and the structure self-check passes 101 of 101.
- The work is still listed as carries in main's roster (around lines 9176 to 9180).

### L5. r11 mutant spec (test harness, #4958)

dev/audit/harnesses/r11_honest_starts_runs_mutants.json has 13 of 53 entries whose original text is no longer in main's code, so they cannot be planted. The branch's file matches all 53. It comes with 81fb073146 without a conflict.

### L6. Long-sentence split (text, R12-TEXT docs, #4379)

| page | sentences over 40 words on main | on the branch |
|---|---|---|
| docs/configuration.md | 66 | 0 |
| docs/how-it-works.md | 57 | 2 |

The split was in batch V. The merge dd577aa6cb (Batch P r8 into Unified Batch V r3) kept Batch P's side for these two pages, and #5019 then landed without it. #4379 was closed on 29 December. Counts are from a simple sentence counter that skips tables, headings and code blocks.

- Applies: f56d21dc92 itself conflicts in seven files. The better source is 4a4feaf326, the batch V parent of that merge: a three-way merge onto main leaves 7 conflicts in configuration.md and 1 in how-it-works.md.

## Not lost by accident

**D1. The plan is told where the circulation pump stands** (product, R12-OWNER-CIRCULATION-PLANNING part 2; `PlannedStop` in pump_schedule.py, with optimizer.py and circulation.py). 64c2335a96 took it out on purpose and #4953's body says so. It is still on r12-owner-emitter-p3-r1, and the design is at 07e77e493a. I found no carry for it in the roster entry. The group's brief asks for the pump to be planned, so round 13 needs a decision: carry it or drop it. It was not tried on main; engine-fixes removes the unused `space_flow` field it would build on.

**D2. Two speed-ups from e546590fa6** (product, #4953): a cache for parsed price times in price_model.py, and skipping the third payload build when the what-if steps change nothing. They were part of a repair for a replay cost limit; the row cap from the same commit is on main in another form. Their gain was not measured here. No action unless replay cost is a problem.

## Limits of this audit

- Verdicts on the two largest branches (emitter-p3, #4953) rest on function names, check names, mutation pins and history. Not every one of their lines was read.
- Only the scripts named above were run. No full gate was run.
