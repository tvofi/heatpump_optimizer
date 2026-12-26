The learners leave the coordinator with the store they are kept in. `thermal_learning.py` owns the learned state, the order the interval's learners run in, and the one document they are loaded from, saved to and rolled back to. No learned value, parameter, plan or diagnostics byte changes. Move M8, design d412c2206829b7f7e1d334f563e7a4fcb06b8329, approved at 0bd8ef38b2.

It stands on the circulation handoff b9759189e0 with batch G's trial head ce8a690fda merged in (P06 is in it), and cannot merge before them. The orchestrator has since said that b9759189e0 is blocked and that its repair is merged later, without a re-cut.

### What a reader should know

- **Two commits carry the move.** The first touches tests alone: the suites reach the learners through `harness.learners_of`, green on unmoved production code with the same number of checks. The second moves the code and changes what the accessor answers.
- **34 ports, all looked up when a learner asks** (`_learning_ports`). The design bound some of them when the object is built. One of them is not in the design: `mean_power`. Batch G's `cycle_draw` keeps the pump's mean draw per coordinator. The prototype asked it with the learners' object, which has no record, and would have fallen back to the closing reading without a word. `tests/entities.py` now refuses any function that is asked with a learner here and with the coordinator there.
- **One port, `replay`, stands where the design had two** (`off_loop`, `held`). It ships `replay_step` and latches a failure. With two, the class census P11 followed the callables into every `held` of the package and read 75 seams for 20.
- **Beside the move, three repairs of the join**, which neither parent has alone:
  - At a Home Assistant stop, batch G closes arming in a shutdown job. The circulation handoff tells the held pump to run on the later stop event, where arming then refuses it: the house would be left without circulation. The pump is now told in the same shutdown job, and this last command needs no new arming (`circulation.async_stop`, `off_restore.on_stop`; "the power switch's stop closes arming first" in `tests/features_actuation.py`).
  - Three census rows of `tests/entities.py`, six entry parameters typed, one docstring sentence split.
  - One check of the zone groups' actuation slot is narrowed: batch G removed the slot, so its two arms had become the same run.

### Review items

| item | answer |
|---|---|
| M8-DR1 | no old name is read any more; the whole download is in the comparison, and `tests/entities.py` checks the five keys on a real coordinator |
| M8-DR2 | the second writers are named methods of the learners |
| M8-DR3 | the table below |
| M8-DR4 | started on the ruling quoted in the brief; the edge is kept |
| M8-DR5 | the ports are typed; `Any` is left in the room report's own document and in the replay's argument tuple. `external_heat` has one reader and stays a port: as an argument it would put one learner's reading into the caller |
| M8-DR6 | the three comments name the new functions; no old name is left in the package |
| M8-DR7 | P06 read again: `longest_sample_hours` and the experiment's gate are called, not moved |
| M8-DR8 | the one-way-in check refuses any changing call on a chain from `_learned`, an alias, a path in text and `getattr`; 13 planted changes are its own test. Limit: a plain container handed to a function is not followed there |
| M8-DR9 | the installs are in the comparison; the table below |
| M8-DR10 | `harness.record_owner` |
| M8-DR11 | the freeze census (#1523), the humidity census (#1520), the CUSUM census and the R11 census read both modules |

Every item ends here, M8-DR1 to M8-DR11. Carry: dismissed: answered in this diff

### Rules and constants this adds

None in the product: no gate, threshold, constant or branch on the kind of house. In the tests, two rules: one way in, and one kind of owner per record. Without them a second writer of a learner, or a record asked with the wrong owner, would pass unseen; the second happened here.

### Combination matrix

`dev/audit/harnesses/learner_state_bits.py` drives the real coordinator for 384 quarter-hours per install and compares the document, every parameter, the state, the freezes, the learning view, the saves, the service calls, the hybrid replay, the plan and the whole download. **36 installs, the same 783 lines each.** The numbers are the highest sample counts, so that a row that taught nothing shows.

| setup | what folded |
|---|---|
| one zone; every learning option on; no cooling circuit | `plain`: house 94, COP 154; `flags`: house 94, COP 154, sun 68; `nocool`: house 94, COP 154, sun 68 |
| radiators, on/off compressor, old masonry house | `oldhouse`: house 94, COP 154, sun 68 |
| two floors read; lower floor unread; every fifth replay fails | `two`: house 103, COP 151, sun 65, split 126, buffer 28; `twoblind`: house 68, COP 136; `badreplay`: house 85, COP 153, sun 55, split 107, 194 of 972 replays failed |
| zone groups, callings unknown; groups that learn their own split | `groups`: house 97, COP 151; `ownsplit`: house 97, COP 151, sun 65, split 240 |
| valve read, set by hand on two floors, written | `valve`: house 125, COP 173, sun 69, baseline 5, capacity 5; `twovalve`: house 125, COP 167, sun 69, split 148; `write`: house 125, COP 167, sun 69 |
| buffer, supply and heat sensors | `heat`: house 97, COP 173, sun 67, buffer 28, flow 247, baseline 5, capacity 5 |
| tank stop behind a hand valve, one zone and two (the circulation handoff) | `standing`: house 101, COP 108, sun 36; `standingtwo`: house 101, COP 108, sun 36, split 112 |
| hybrid source, always there; with an on/off entity | `hybrid`: house 83, COP 96, sun 53, hybrid intervals 361; `hybridflag`: house 68, COP 91, sun 46, baseline 3, capacity 3, hybrid intervals 87 |
| hot water; wood tank with hot water; combi store with a valve | `dhw`: house 97, COP 174, sun 67, baseline 5, capacity 5; `wood`: house 97, COP 174, sun 67, baseline 5, capacity 5; `combi`: house 125, COP 168, sun 69 |
| counters; COP sensor; no power sensor; no indoor sensor | `counter`: house 10, COP 27, sun 9, baseline 5, capacity 5; `cop`: house 93, COP 173, sun 66, flow 245, baseline 5; `nopower`: house 133, COP 0; `noindoor`: house 0, COP 167 |
| heat curve, frequency, space set-point entity configured | `curve`: house 94, COP 154, sun 68, flow 248; `freq`: house 94, COP 154, sun 68, frequency 4; `setpoint`: house 94, COP 154, sun 68 |
| on/off switch driven each cycle; duty control with a buffer | `switch`: house 94, COP 151, sun 68, 385 service calls; `duty`: house 94, COP 151, sun 68, buffer 28, 386 service calls |
| a house that cools, one zone; two zones, valve, buffer | `cooling`: house 103, COP 139, sun 37, cycles cooling 88; `coolingtwo`: house 103, COP 139, sun 37, split 105, cycles cooling 88 |
| outside heat; a stove with a power reading | `extheat`: house 77, COP 146, sun 68; `roomsource`: house 94, COP 154, sun 68 |
| two zones, valve, buffer, hot water, hybrid, stove, meters, with and without counters | `all`: house 13, COP 17, sun 9, split 13, flow 216, baseline 5, capacity 5, hybrid intervals 361; `allmeters`: house 96, COP 162, sun 69, split 120, flow 249, baseline 5, capacity 5, hybrid intervals 361 |
| the same with a wood tank and outside heat, no hybrid | `allwood`: house 7, COP 16, sun 4, split 7, flow 148, baseline 4, capacity 4 |

Stays as today, and why it has no row of its own: units, language, currency, tariff and climate reach the learners as readings or parameters through lines the move does not change. The hot-water, comfort, price and defrost learners do not move. In `setpoint` no set-point was written in the run; the learners read none.

No row can get worse by the owner's one number: the plan, every parameter, the state and the download are the same bytes on each row. An independent plant would be fed the same plan twice and was not run.

One visible change: the learners' log lines carry the logger name `thermal_learning` instead of `coordinator`.

## Head

`4193d9379b88a19c3da9b872f2291e93c9f27a00`, 2026-12-26. Base of every comparison: `a40114bcd40` (the two parents joined, with the stop repair, before the move).

The full table was read at `6370cd3a99`. After it the product changed in line breaks and one docstring; four rows (`plain`, `badreplay`, `allmeters`, `coolingtwo`) were read again at this head's product: the same. The suites were read at `a71998b334`; the one commit after it changes the card's mutant driver alone (its self-test: green).

## Approval

The diff against main shows policy files. All come from batch G; the move changes no policy file. Their approval is asked in batch G.

## Mutation proof

Each edit on its own copy, run against the suites; the check that went red:

| edit | red |
|---|---|
| a restore merges instead of clearing | features_model, "a snapshot brings back the duty switch…" |
| a restore drops the open day | features_model, "a snapshot restores the bias, never the open day" |
| a restore loads the detectors' memory | features, the snapshot and latch check |
| a restore keeps the joint moments | features_cycle, "a snapshot's loss does not go on from the joint moments…" (new) |
| zones learn after the house | features_cycle, "the zones learn before the house…" (new) |
| the COP is never saved | features_cycle, "the COP is saved when its samples pass a ten…" (new) |
| the released window latch is not saved | features_cycle, "an open-window latch nothing feeds is let go and that is saved…" (new) |
| the splits are never saved | features_model, "the learner folds and saves on the tenth sample" |
| the house is saved at every fold | guard_pins, R11-D3-PINS-fabric 355c3d7d |
| the wood tank's gap at the learners' limit | features_model, "a cycle five seconds over its interval…" |
| the parameters bound when the ports are wired | features_cycle, the slab's opening |
| the mean draw asked with the learners' object | entities, one kind of owner per record |
| a learner changed from the coordinator | entities, one way in |
| the diagnostics read the old name | entities, "the diagnostics download's cop_scale … are the learners' own values" |

The four new checks close gaps these edits showed. The edits were planted at 8eecd15ff8, before the two replay ports became one; the four new checks and the diagnostics row were run on later commits.

## Null control

- The comparison with one planted house sample on the base: seen (`RESULT planted_seen=1`). With the meter moved between two cycles, a build that asks the mean draw with the learners' object differs from the base; this is how the lost record showed.
- The two rules in `tests/entities.py` carry their own planted changes and a run without any.
- The unmodified copy passes the suites the table names.
- The solver fixtures, base against head in one box: 57 scenarios, none moved.

## Figures

Run with BASE and HEAD as two checkouts' absolute paths.

- installs, installs that differ, planted change seen: `python3 dev/audit/harnesses/learner_state_bits.py BASE HEAD`
- fixtures that moved: `GOLDEN_MODE=drift python3 tests/env_drift.py --all a40114bcd40`
- structure rows: `python3 tests/structure.py`
- ports: `python3 tests/features_inputs.py`

## Architecture score

`python3 tools/audit/archscore/score.py --diff a40114bcd40 HEAD`

Architecture score: dS +0.6357 IMPROVES, no metric rises. `coord_footprint` 2490 to 2078, `coordinator_multiassigned_attrs` 89 to 70, `literal_clone_copies` 88 to 86, `computed_attr_access` 27 to 26. The design's prototype measured +0.6132 on an older main.

## Unpinned sites

Sites of this move only. The sites the circulation handoff and batch G add stand in their own bodies.

- `custom_components/heatpump_optimizer/circulation.py:114 GUARD_OFF`: the stop repair changed the line, so its ledger row was dropped; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:827 RETURN_DEL`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:832 RETURN_DEL`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:1946 EXCEPT_OFF`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:1962 EXCEPT_OFF`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:2753 GUARD_OFF`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:2755 CLAMP_DROP`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:2782 GUARD_OFF`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:3473 CMP_BOUND`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:3478 BOOLOP`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:4264 BOOLOP`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:4670 GUARD_OFF`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:5685 CMP_BOUND`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:94 CONST`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:145 EXCEPT_OFF`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:214 EXCEPT_OFF`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:345 CLAMP_DROP`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:358 RETURN_DEL`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:362 RETURN_DEL`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:374 GUARD_OFF`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:380 RETURN_DEL`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:386 EXCEPT_OFF`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:499 GUARD_OFF`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:503 RETURN_DEL`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:541 GUARD_OFF`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:578 BOOLOP`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:578 GUARD_OFF`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:594 EXCEPT_OFF`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:602 BOOLOP`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:602 RETURN_DEL`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:642 BOOLOP`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:642 GUARD_OFF`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:654 CLAMP_DROP`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:661 CLAMP_DROP`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:667 CLAMP_DROP`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:731 CMP_BOUND*2`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:731 GUARD_OFF`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:851 GUARD_OFF`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:878 BOOLOP`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:878 GUARD_OFF`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:896 GUARD_OFF`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:898 GUARD_OFF`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:906 GUARD_OFF`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:914 GUARD_OFF`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:916 GUARD_OFF`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:924 BOOLOP`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:924 GUARD_OFF`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:1011 GUARD_OFF`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:1019 RETURN_DEL`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:1059 GUARD_OFF`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:1067 GUARD_OFF`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:1095 GUARD_OFF`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:1098 CMP_BOUND`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:1127 GUARD_OFF`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:1131 CMP_BOUND`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:1200 BOOLOP`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:1238 CMP_BOUND`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:1238 GUARD_OFF`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:1246 CMP_BOUND`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:1246 GUARD_OFF`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:1256 BOOLOP`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:1256 GUARD_OFF`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:1262 CMP_BOUND`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:1262 GUARD_OFF`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:1288 RETURN_DEL`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:1312 BOOLOP`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:1314 BOOLOP`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:1314 RETURN_DEL`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:1315 GUARD_OFF`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:1317 BOOLOP`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:1319 RETURN_DEL`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:1333 CMP_BOUND*2`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:1333 GUARD_OFF`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:1345 GUARD_OFF`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:1347 BOOLOP`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:1348 BOOLOP`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:1348 GUARD_OFF`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:1350 RETURN_DEL`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:1356 RETURN_DEL`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:1360 RETURN_DEL`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:1383 BOOLOP`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:1383 GUARD_OFF`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:1396 RETURN_DEL`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:1423 GUARD_OFF`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:1522 GUARD_OFF`: the move changed the line's text; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/thermal_learning.py:1524 GUARD_OFF`: the move changed the line's text; pinned by `mutation-autofix`

## Red checks

No CI has run on this branch. Red in the box, each with its cause:

- `tools/audit/check_scopes.py`, D5: s2 holds 4802 units and s10 4507 against 4500; both are over on the base too (4745 and 4501), with the lines of 69b4891c already in. **This move takes two more over: s4 4448 to 4581, because the new module's letter falls there, and s9 4491 to 4519.** s3 falls 4353 to 4240 and has the room. Moving `thermal_learning.py` to s3 repairs s4: the text it holds was counted there before. The order allowed no other scope edit. The cheaper detector is this script, and it ran before the handoff.
- `tests/entities.py`, the cap on unpinned mutation sites: 927 against 779; the joined base already has 848. `mutation-autofix` pins them; the sites are listed above.
- `tools/pr/prepr.sh`: `check scopes` as above, and `unpinned sites`, which asks this body for every site of the two parents.
- `mypy --strict`: 7 errors on the base, the same 7 here, all in numpy's own stubs of this box.

Repaired before the handoff: a helper of `tests/entities.py` had the name of `lockstep._drive` since the join, two ledger rows named lines the join and the stop repair changed, two closures lacked the new harness, and batch G's card had left the anchors of `r10_deeplink_mutants.py` stale: that file is batch F's repair, byte-identical from d678adf527.

Not run in the box: `stress.py`, `golden.py`, the optimality and backtest scripts, `ha_contract`, the browser tests of the cards. The history of red checks was not read here.
- `tests / mutation` at 4193d9379b88: red by construction on the 493 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
