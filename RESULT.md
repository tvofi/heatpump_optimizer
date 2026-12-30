Fix review: changes needed 3321d46ddbdfb4b95b8ee18c4b5d18e83ac9785d

Review of e6494df9..3321d46d, part REST. Round 1 for the joined tree.
Answer to the decision: not yet, for one small repair in one text file (finding 1). It changes no code. The repairs of the faults that reached users hold.
CC/ stands for custom_components/heatpump_optimizer/.

## New findings, worst first

1. **BLOCK. Six recorded states moved and nobody claimed them.** `tests/golden/claimed_drift.txt` (no line for them); cause `CC/topology.py`, the setup catalogue.
   - Houses: none behave differently. It is the merge that is stopped: `tests/env_drift.py` is red.
   - See it: `python3 tests/env_drift.py --all e6494df9` ends with rc 1, `6 UNCLAIMED DRIFT(S)`: coord_all_features, coord_dhw, coord_grid_fee, coord_minimal, coord_pv_forecast_sensor, coord_two_zone. Four leaves each, only two texts: "with a standing loss modelled for two zones only" and "a wood-tank probe (top or bottom)". Both come from L1 part B, whose review had not run this script.
   - Smallest repair: six claim lines. Tried in a tree of its own: rc 0, no unclaimed drift, no stale fixture, 57 scenarios.
   - Carry: R12-OWNER-STATELESS-DOCS

2. **IMPORTANT, not a block. closeout.py still lets differently placed round files through.** `tools/audit/seat/closeout.py:159` (`living_round_docs`). Finding 3 of the part B review; this file is unchanged since that head.
   - Houses: none; it matters at the end of a round.
   - See it: `closeout_plants.py <checkout>`: seven of seven differently spelled files pass, the same at 6714408a and here.
   - Smallest repair: the one that review tried (search the round tag in the whole path, allow `-` or `_` before the number).
   - Carry: R12-CLOSEOUT-CLEANUP

3. **NOTE. Two pin functions of `tests/guard_pins.py` are never called, and this range breaks one of them unseen.** Lines 15944 (`_r12_batch_e_kill36_pins`, 15 checks) and 16646 (`_r12_batch_e_v13_pins`, 10 checks).
   - They are uncalled on main too (since 385c07a030), so the join did not cause that. Called by hand, both pass at e6494df9. Here the first stops with `AttributeError: 'ThermalLearning' object has no attribute '_pump_running'`.
   - See it: `harness/dead_pins.py <checkout>`. Whether a mutant in the ledger rests on them alone was not checked.
   - Smallest repair: call both, and give the stand-in of the first the new attribute.
   - Carry: R12-LEDGERED-SURVIVORS

4. **NOTE. Two mutants are still gone.** `dev/audit/harnesses/r11_honest_starts_runs_mutants.json` holds 51 entries, without COORD_ARGUMENT and WHATIF_ARGUMENT. The argument they removed is now at `CC/duty_switch.py:928` and `:957`. Repair: aim them there.
   - Carry: R12-LEDGERED-SURVIVORS

5. **NOTE. The move of the disinfection work to round 13 is not recorded in the tree.** A search of dev/programme found no line saying so; the group still reads "in-progress" in the roster. Repair: one line there.
   - Carry: R12-OWNER-DISINFECTION-CYCLE

6. **NOTE. A comment contradicts the new limit.** `.github/workflows/governance.yml:292` says "45 minutes on a pull request"; the limit at line 345 is 75. Repair: the number and its reason.
   - Carry: R12-LEDGERED-SURVIVORS

7. **NOTE. The download button now has the diagnostics built twice for an administrator.** `CC/www/heatpump-optimizer-card.js`, `downloadDiagnostics`: it fetches the whole file to learn whether it may, drops it, then opens the signed address. That is the price of the 404 repair. By reading; the cost on a small computer was not measured.
   - Carry: dismissed: a rare press of a button, and the result is right

8. **NOTE. One commit in the middle does not parse.** 382a0517a3 carries conflict markers in `tests/features_model.py`; 2e7b837081 removes them. At the head there is none in any file. It only disturbs a bisect.
   - Carry: dismissed: gone at the head

## 1. Every earlier finding

"Old" is the head that review read, "here" is 3321d46d. Harnesses are the finders' own.

### probe/pre-t-review-m2-rest-fe8fa4f6

| finding | repaired by, where | result | verdict |
|---|---|---|---|
| 1 a shortened plan's debug row is lost at a restart | 895c12a9a2, `CC/store_schema.py:710` | store_e2e.py: old 0 of 24 rows kept, here 24 of 24; null (full plan) 24 of 24 on both. Line removed: debug_collect.py red | REPAIRED |
| 2 a false learned emitter strength survives the upgrade | 895c12a9a2, `CC/emitter_learning.py:598` and `:486`, `CC/thermal_learning.py:802` | recover.py and probe.py with a store written at a5b49561 (stored 0.1, true 0.3). No meter: old 0.1 after 60 days without a reason, here dropped, reason `no_pump_heat`. With a running signal: old 0.12 after 60 days, here 0.282. Two mutants, both red in guard_pins.py | REPAIRED |
| 3 entities.py red (owner of "pump runs", 54 or 55 cases, seven stale marks) | 895c12a9a2, `CC/thermal_learning.py:378`, `tests/README.md:331`, `tests/mutation_ledger/` | old: 4 of 3497 failed, run again here. Here: rc 0, all 3501 checks | REPAIRED |
| 4 the text on the circulation pump | 895c12a9a2, `CC/pump_schedule.py:11` | the text now names the proven tank. Text only | REPAIRED |
| 5 administrator, entry without diagnostics (404) | 895c12a9a2, `CC/www/heatpump-optimizer-card.js` `downloadDiagnostics` | dl_user.cjs in Chromium: old a cancelled download, here the entry page. Null: administrator with a file, saved on both. Mutants for 404 and for no admin rights both red in card.mjs | REPAIRED |
| 6 learned output shown where the plan uses the nameplate | 895c12a9a2, `CC/emitter_learning.py:684` | combi house at 35 C: old 0.89 kW, here 11.2 kW, the nameplate. Mutant red in guard_pins.py | REPAIRED |
| 7 old caption in a picture | 895c12a9a2, `docs/img/model/hydronic-single-buffer.svg:84` | reads "heating circuits (without one)" | REPAIRED |
| 8 two weak tests | 895c12a9a2, `tests/guard_pins.py`, `tests/card.mjs` | Swedish caption put back: card.mjs red. Each half of the residual repair taken out alone: guard_pins.py red, though the check that fails bears another repair's name (5016-4b) | REPAIRED |

### probe/pre-t-review-l1-partb-6714408a

| finding | repaired by, where | result | verdict |
|---|---|---|---|
| 1 wood heat "or slab" untrue without a valve | f00b78feaf, `CC/topology.py` (the late repairs' side kept) | text_store.py: old "slab" in all six languages, here "heating circuits". wood_heat.py: still what the model does | REPAIRED |
| 2 structure budgets added up wrongly | 24870d7d0a, `tests/structure_budgets.json` | 14719 and 17902, the measured values; structure.py rc 0. Both below the base's 14725 and 17903, no raise | REPAIRED |
| 3 closeout.py | none | closeout_plants.py alike on both | NOT REPAIRED, new finding 2 |
| 4 guard_pins.py conflicts | f00b78feaf | no doubled function, guard_pins.py rc 0, 1055 checks | REPAIRED |
| 5 the move to round 13 has no record | none | none found | NOT REPAIRED, new finding 5 |
| 6 two mutants without a successor | none | 51 entries, neither there | NOT REPAIRED, new finding 4 |
| 7 runs of spaces in one line | none | `tests/guard_pins.py:18199` | DISMISSED: layout only, dismissed by that review too |
| 8 five red checks of the other branches | 895c12a9a2, a0ecb90f99 (`CC/wood_fuel.py:404`) | entities.py as above | REPAIRED |

### probe/pre-t-review-l1-4bbe6752

`legionella.py`, `running_cycle.py`, `boost.py`, `tests/features_dhw.py` and `tests/structure.py` equal a5b49561 here: that part was taken out, not cured.

| finding | result | verdict |
|---|---|---|
| 1 every failed attempt waits a whole interval | endings.py: old 168 h for four passing faults, here 24 h; programme off 166.8 to 22.8 h; the three endings that were right are unchanged | REPAIRED (taken out) |
| 2 the notice at the wrong house | here every ending has its older notice again | REPAIRED (taken out). That 60 C is out of reach in this piping is still not said: finding 5 |
| 3 two notices untrue | true again, the retry is a day | REPAIRED (taken out) |
| 4 three red `unsettled_caps` checks | swaps_at_head.py: old 101 rules with 3 broken, here 97 with 0. The checks are gone, so the uncaught swaps stay uncaught | REPAIRED (taken out) |
| 5 tests that hid 1 and 2 | gone with the part | REPAIRED (taken out) |
| 6 three architecture checks | entities.py as above | REPAIRED |
| note: a signature joined to fit the cap | gone | REPAIRED |
| note: C35 and C36 recorded false | claims.py run again: rc 0, the committed files come out unchanged | REPAIRED |
| note: no mutant on the feedback pin | none run here either | DISMISSED: no production line changed for it |

Null controls for the mutants: the untouched tree gives rc 0 in guard_pins.py, features_model.py, features_actuation.py, debug_collect.py and card.mjs. All eleven mutants are red (out/mutants.txt). A first form of the second residual mutant, resid-order, recorded twice and proved nothing; resid-half replaces it. The three rows named card404, cardadmin and cardsv there are void, a missing payload; c-404, c-admin and c-sv replace them.

## 2. The join

| commit here | original | difference |
|---|---|---|
| 054b8b7a3c | fe8fa4f60f | structure_budgets.json only |
| 895c12a9a2 | bbd66bd967 | none |
| 3b83a55e44 | f7d6eeece8 | structure_budgets.json only |
| 272e3db69a, a0ecb90f99 | 65093fe1b9, d7fe903fc0 | none |
| 382a0517a3, 2e7b837081 | 67cbe0089b, 81813615de | tests/features_model.py: the same places were edited by two branches |
| 6e823b02f3, a68e5c3f6e | c9b7b894c8, 2591293451 | none |
| f00b78feaf | a5b4956115..6714408ab1, eight commits in one | structure_budgets.json, and the wood line in topology.py: five translations and the English key of part B dropped for the late repairs' true ones |
| 24870d7d0a, 651922375b, b6c476d2ee, 3321d46ddb | new here | below |

- Lines lost in features_model.py: read at the head against c9b7b894c8. The frost-hold and unavailable-tank checks are there. What is gone is the reporting of two retired notices, on purpose; the check now asks that none is raised.
- The new commits: a lost import restored and budgets set to the measured values; a stand-in in a pin that must no longer freeze the store; a probe value of 15 instead of 1500 kW, since rows over 100 kW are now dropped on purpose; a config key read through its owner.
- Doubled or resurrected blocks: no function is defined twice in one scope in any changed production file or in guard_pins.py. `time.sleep(0)` in dhw_charges.py, resurrected before, is gone.

## 3. Read whole

- **Coverage, base 60 to 80 minutes.** The inner deadline ends first. Its ceiling stays 130 minutes plus 30 s; in the last cut job the steps before it took 1 min 43 s and those after it 2 s, so about 132.5 of the job's 135. It prints "hit its ... deadline" and ends with the timeout's code. That job was cut at exactly 60 minutes. A run without a probe gets 90 as before. The ceiling is now reached from a probe of 36 s instead of 48 s.
- **Closures, 150 to 210.** No inner deadline, before or now: a cut job is only marked by GitHub. The run the comment names took 144 minutes as a whole job and passed. The floor of 112 in entities.py still holds.
- **instrument-self-tests, 45 to 75 on a pull request.** No inner deadline either; a push keeps 150. Stale comment: finding 6.
- No check is dropped, skipped or made optional by these lines.
- **card_claimed_drift.txt**: card_drift.mjs against the base: 2 states moved, both claimed, 48 identical. Both claims are true.
- **winter/1z/space/valve-hybrid** is a new scenario, no raised limit; no other row changed. Recorded 124.99; measured here 119, 117 and 137 (`harness/one_stress.py`). The sweep has 55 combinations and the table the same 55.
- **Texts**: the changed settings texts and the new notice for a killed worker stand in all six languages. The wood line agrees in all six.
- **Settings store**: an old debug row loads. An emitter store of v11.3.5 loads in a house with a meter and is dropped without one, as intended. A store without the new tank-volume mark keeps its learned loss rate; another volume drops it; the mutant is red.

## 4. Whole runs at this head

| command | rc | last line |
|---|---|---|
| python3 tests/entities.py | 0 | ALL 3501 ENTITY CHECKS PASSED |
| python3 tests/config_flow_steps.py | 0 | ALL 1389 checks PASSED |
| python3 tests/debug_collect.py | 0 | ALL 238 DEBUG COLLECT CHECKS PASSED |
| python3 tests/doc_claims.py | 0 | ALL 494 checks PASSED |
| python3 tests/structure.py | 0 | STRUCTURE RATCHET PASSED |
| python3 tests/env_drift.py --all e6494df9 | **1** | 6 UNCLAIMED DRIFT(S) vs e6494df9 (its headline; finding 1) |
| node tests/card.mjs (after plan_view.py, rc 0) | 0 | ALL CARD CHECKS PASSED |
| node tests/card_drift.mjs e6494df9 | 0 | card_drift: 2 state(s) moved and claimed, 48 identical |
| python3 tools/audit/seat/closeout.py --self-test | 0 | closeout self-test: 69 checks, 0 failed |

Also at this head: guard_pins.py 0 (1055 checks), features_model.py 0, features_actuation.py 0, all whole.
A first run of entities.py ended with 38 of 3501 failed. It shared its tree with other running scripts, and three temporary files `tests/structure_<number>.py` lay in it, which makes the selection of tests a full one. The green run above is from a clean tree with nothing else in it. The first start of three scripts failed only for a missing stub path.

## Not covered

- The valve shift, the probe warming time and the lift substeps: the other part of the earlier review. The safety commits were read and compared with their originals; their own findings were not measured again.
- stress.py as a whole, the scoped gate, the mutation table and CI's runs on this head. env_drift.py was run against e6494df9, not against main.
- Red history was not read here. A real Home Assistant, a phone, macOS. The five translations were not read by a native speaker.
- An older version reading the new store.
- Cheap read-only helpers located code and compared patches; every figure above was run by this seat.
