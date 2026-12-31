Of 51 tips: 15 shipped, 22 replaced, 3 refused, 11 lost.

Read at main `1a7fac2950` (31 December) and the live roster `9ad6e2e294`. Seven of the lost tips are already held by a live group. Three hold a part that nothing on record holds, and one is not worth a carry. A tip that is on main except for one part counts as lost.

# Lost

**New: needs a home in round 13**
1. **A zone's own night target** (`r12-owner-night-minimum`). The house may aim 0.5 K under its minimum at night; a zone with its own minimum may not. #4964 deferred the zone part until the zone solver landed, and it was not taken up again. Few houses can reach it today; with one zone per room it becomes ordinary. The branch's own check fails on main. Carry: R13-NZONE-FULL-MODEL (texts/1)
2. **The set-point written for a combi store** (from the base of `r12-owner-disinfection-cycle-ready`). Where the tap needs more than the user's limit, the written value should be rounded up. Main rounds it down, up to 1.76 K under the plan's target in the cases run, while its own docstring still says up. The replacement of the combi store dropped it without a word. The cost in hot water is not measured. Carry: R13-HOT-WATER-STEP (texts/2)
3. **Part of the P11 clean-up** (from the base of `r12-carry-text-strings-dev`). 28 of 108 removed product lines are on main; the away fallback among them came back on purpose. No behaviour. Carry: R13-INTAKE-R12-RESIDUE (texts/3)

**Already held**
4. **The P09 clean-up** (`r12-simplify-p09`): 45 removed lines are still on main. Carry: R13-HOT-WATER-STEP (it has it)
5. **The six n-zone prototypes** (`r13-nzone-*`): not merged, and no text says whether to reuse them. If they become tags, the group's pointer to them breaks. Carry: R13-NZONE-FULL-MODEL (texts/6)

**Lost, no carry proposed**
6. **The zone-list warning** (`r12-fix-nzone-schema-r2`): main warns at each reload and does not log the repair. Carry: dismissed: a reload follows a change of settings, so the repeat is no nuisance

# Not lost, but off the record
- Three postponed parts of circulation planning are in no live group. Part 2 was built and taken out for a stated reason; parts 3 and 4 were never built. Carry: R13-INTAKE-R12-RESIDUE (texts/4)
- Two leads from the first power loop, neither shown to be a fault. Carry: R13-INTAKE-R12-RESIDUE (texts/5)

# For the owner
Nothing.

# All 51

| tip | SHA | what it does | verdict | where |
|---|---|---|---|---|
| r12-move-m6-solve-frame | 161aeadf7c | Moves the solver's steps into one frame; no behaviour | shipped | #4964 |
| r12-nzone-card-docs | c530e75d38 | Card draws any number of zones; finer What-if step | shipped | card lines in #4923, #4935, #5017 |
| r12-fix-nzone-schema-r2 | c3e7df89ee | A refused zone list is warned about once across reloads, and its repair is logged | lost | #4918 merged the earlier form 0703076c9f: one plain warning at each set-up (entry_config.py:120). No carry, see below |
| r12-owner-assistant-guide-p0 | c8553d6411 | A house description goes to the AI whole, or is refused as too long, not cut at 200 characters | refused | R13-ASSISTANT-REMOVAL, last carry: the branch "leaves batch H because 1c deletes the files it repairs" |
| r12-owner-card-modules | 390da1ca91 | One owner in the card for each service call and drawing rule | shipped | #4973 (d4cde08a3b) |
| r12-owner-circulation-planning | 430315d208 | Buffer tank: the space pump stands while the rooms are warm | replaced | #4962, the clean re-cut (p1-r4) |
| r12-owner-circulation-planning-p1-r2 | ab85cdd4a8 | Buffer tank: the space pump stands while the rooms are warm, repairs | replaced | #4962 |
| r12-owner-circulation-planning-p1-r3 | b623521ad7 | Buffer tank: the space pump stands while the rooms are warm, less replay time | replaced | #4962 |
| fix-r12-owner-disinfection-cycle-r8 | 28ae9ef836 | Disinfection cycle: attempts spaced, shortfall judged by a margin | replaced | -ready, then #4970 |
| r12-owner-disinfection-cycle | 12d00c5a97 | The same on a newer main | replaced | -ready, then #4970 |
| r12-owner-disinfection-cycle-ready | d95d8286f6 | The same, last round | lost | the cycle is on main by #4970 (32a6b5352b). Lost from its base: the combi set-point rounded up, texts/2 |
| r12-owner-emitter-p3 | 0a1ca9ee17 | A learner per zone for the emitters | replaced | #5016 (d2fe9b08c6) |
| r12-owner-emitter-p3-r1 | 258c5e40f0 | The same, stacked on M8 | replaced | #5016, #4966. It also holds the planned stop, refused in 64c2335a96 (texts/4) |
| r12-owner-night-minimum | e5d9417712 | How far the night may go under the minimum is a setting, for the house and for a zone | lost | house part #4964; the zone part was deferred there and never came, texts/1 |
| r12-owner-power-switch-on-stop | 45a2f8b856 | A stop of Home Assistant turns the pump's switch back on | shipped | #4935 (0d2b9e35d7) |
| r12-owner-slow-device-fallback | 019f403f15 | A computer too slow for a full solve gets a shortened plan | shipped | #5021 (9f8c129bae) |
| r12-seam-actuation-release | 1099650a21 | A heat-curve write that was refused or lost is owed at the boundary | shipped | #4845 |
| r12-seam-kernel-time-r3 | 20cea834fa | Time steps across a clock change, first repairs | replaced | -r5, #4808 |
| r12-seam-kernel-time-r4 | 3a047e1078 | The same, faster look-up | replaced | -r5, #4808 |
| r12-seam-kernel-time-r5 | 866a4838ce | Times are compared and subtracted in UTC | shipped | #4808 (399b9f3600) |
| r12-simplify-p09 | 7ff2a197f9 | Takes seven leftovers out of the solver | lost | the removals are not on main. Already held: R12-SIMPLIFY-P09 carry 0, moved to R13-HOT-WATER-STEP |
| r12-simplify-p09-shortfall | 62ee8b1f96 | One reading of a hot-water shortfall | shipped | #4977 (58502f4377) |
| r12-simplify-p14 | 9ecadb1852 | Set-up and services: a rule held twice is held once | shipped | #5026; one hand-written humidity limit is left (open_meteo.py:543), same result |
| fix-r12-pr4953-r3 | abcbe0a359 | Buffer tank: the space pump stands while the rooms are warm, last round of #4953 | replaced | #4962; its base's refused-heat step is replaced by the layered store, see below |
| r12-batch-s | 02d9578b63 | Joins the layered combi store with zone modes (batch S) | replaced | #5033 |
| r12-batch-t | 432a39ac38 | Joins the slow-device plan with the layered combi store (batch T) | replaced | #5021, #5033 |
| r12-batch-t-r2 | dfbbe66ac7 | The slow-device plan on #4970 and #4962 | replaced | #4970, #4962, #5021 |
| r12-batch-t-r3 | 0914beb31d | Joins the slow-device plan with the layered combi store (batch T) | replaced | #5021, #5033 |
| r12-batch-t-r4 | 875e088d7f | Joins the slow-device plan with the layered combi store (batch T) | replaced | #5021, #5033 |
| r12-batch-t-r5 | 55e3104684 | Joins the slow-device plan with the layered combi store (batch T) | replaced | #5021, #5033 |
| r12-batch-t-r5-fastpins | 2bb596bc22 | r5 with more test pins, no product change | replaced | #5021, #5033 |
| r12-batch-t-r5-pinned | 3b138c94e0 | r5 with more test pins, no product change | replaced | #5021, #5033 |
| r12-batch-v-strings | 426a32b2bf | Order of two texts on a large joined tree | replaced | the next row; its texts by #5019 |
| r12-carry-text-strings-dev | 19231fa2a1 | The same with developer docs | lost | its texts and joined work by #5017, #5019, #5023. Lost from its base: part of the P11 removals, texts/3 |
| r12-ciproxy-i2-r9-v2 | f522e20875 | Diagnostics download from the card on iOS; a test pin | shipped | #5006 |
| r12-fix-4854 | dc5608aab3 | The heat-curve release on the batch tree | replaced | the next row |
| r12-fix-4854-rebuild | 190613f137 | The same, rebuilt | shipped | #4845 |
| r12-fix-actuation-feedback | c2802d6e95 | Books the level a two-leg step runs at, drops a hot-water run the pump cannot start, a first power loop | replaced | parts one and two by #4935; the loop by another law, #4972. Two leads: texts/5 |
| r12-fix-cycle-mean-draw | a038757e1c | The learners read the cycle's mean draw | replaced | -r2 |
| r12-fix-cycle-mean-draw-r2 | ea7c31a7c2 | The same, one owner for the figure | shipped | #4935 (542791393e) |
| r12-l1-joined | 1412aaae3d | Notice and longer retry where a combi store feeds the floor directly; texts | refused | R13-HOT-WATER-STEP carry 2: "was blocked (probe/pre-t-review-l1-4bbe6752)"; the texts by #5033 |
| r12-l1-partb | 6714408ab1 | The texts alone | shipped | #5033 (f00b78feaf); "slab" became "heating circuits" |
| r12-l1-phys-act-ledger | 599a73b01e | The notice alone | refused | as r12-l1-joined |
| r12-l1-text-docs | 2076247867 | Texts and docs | shipped | #5033 (f00b78feaf) |
| r12-move-m8 | 4193d9379b | Learner state moves out of the coordinator | shipped | #4966. It also holds the planned stop, refused in 64c2335a96 (texts/4) |
| r13-nzone-integrated-v1 | bffa124db3 | Joins the five parts below | lost | not merged; held by R13-NZONE-FULL-MODEL, texts/6 |
| r13-nzone-p4-v1 | ca9d9ea6bd | Solver that plans pump and room valves together | lost | held, in integrated-v1 |
| r13-nzone-p5-v1 | 36bf3bc12f | Emitter learner starts from what like zones have learned | lost | held, in integrated-v1 |
| r13-nzone-p6a-v1 | c76fd1e50d | Room valve commands with a safety floor | lost | held, in integrated-v1 |
| r13-nzone-p6b-v1 | 35bc9f82a6 | One-room set-up guide and card section | lost | held, in integrated-v1 |
| r13-nzone-proto-p1-p3 | 40ece60994 | Zone fields, valve physics and the gradient for the joint solver | lost | held, in integrated-v1 |

# Controls
Main's tests pass untouched and fail when the shipped lines are taken out (controls/, with the patches):

| tip | taken out | script | before | after |
|---|---|---|---|---|
| r12-owner-night-minimum, house part | the night allowance, optimizer.py:2841 and comfort_band.py:330 | features_plan.py | 690 pass | 9 fail |
| | | config_flow_steps.py | 1445 pass | 6 fail |
| r12-owner-power-switch-on-stop | `stop=True`, pump_arbiter.py:2326, and off_restore.py:668 | features_actuation.py | 740 pass | 137 fail |
| r12-seam-kernel-time-r5 | UTC in plan_step.py:75 and wood_fuel.py | dst_checks.py | 162 pass | 8 fail |

In the second control part of the 137 are errors of the test's stand-in after the first failure; "a stop turns a held switch on once" fails by its value.

# How it was read
- Added lines: what a tip adds and no commit of main since 15 December has, and what only merged side branches had (method/).
- Removed lines: what a tip takes out and main still has. This found P09 and P11, which a search for added lines cannot see.
- Test names: 329 checks that a tip has and main has not, traced by subject. This found the rounding.
- Combi stores: an older rule took refused heat off the plan (`_unrefused`). Main lowers the ceilings and solves again instead; 14 plans on main refused 0.000 kWh (probes/refused_probe.txt). They seldom reached a ceiling, so this does not cover every house.

# Not run, not settled
- No gate, no full suite, no test suite of a branch. `features.py` and `entities.py` were not run.
- Most `shipped` and `replaced` verdicts rest on reading and on where the lines went. Only the three controls were proven by a failing test.
- Helper agents traced the lines and test names; I checked the lost items' evidence, not each traced row. About 40 rows of tank readings and pump stands were judged as a group.
- Some behaviour is on main without a check of its own, mostly in the shortened plan (`work.py`) and the hold to the hour (`dhw_charges.py`).
- The prototypes were compared by module and line count, not read through.
- The two texts with a missing behaviour (1 and 2) name the test to write first; none was written.
