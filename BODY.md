Closes #4478. Closes #4462.

R12-SEAM-cycle-lifecycle: an unload lets every write in flight land, ends the entry's other work, and only then hands the pump back.

stacked on f452357c7f3f660bd2367f16ba45f03e7cc067bb (`handoff/r12-batch-b`). Read this diff as `git diff f452357c7f...HEAD`. The head reviewed before, 69b0f0a4b9, was on main b3809bfe1a. The merge of batch B and the warning below are new since.

**Merging batch B: each conflict and its resolution.**

| file | both sides | kept |
|---|---|---|
| `__init__.py` | the batch clears the plan-breach notice after the shutdown; this branch moved the restore into it | the notice is cleared; one restore, inside the shutdown |
| `coordinator.py`, backfill | the batch binds the backfill's inputs in the constructor (#4469); this branch starts it as stop work | bound in the constructor, with this entry's `spawn` as one more input |
| `coordinator.py`, worker errors | the batch deleted `_CURRENT_ENTRY_ID`; this branch moved the two error classes to `worker_pipe.py` | both |
| `coordinator.py`, valve write | the batch passes the entity's step (`setpoint_grid`); this branch holds the write in flight | both |
| `pump_arbiter.py`, `_write` | the batch records the value as written; this branch holds arm and send in one block | both |
| `scenario_offer.py` | the batch's `_BACKFILL_TASKS`, keyed by entry; this branch's registry | the registry. A ledger loads once per run, and nothing of the backfill is in `hass.data`, which #4469 asks for |
| `tests/entities.py`, `tests/features_*.py` | new sections and doubles on both sides | every section. Doubles take the merged signatures. Two checks on rows of the dropped table went with it; the unload check reads the registry instead |

No write of actuation-step repeats one of this branch's, so nothing was dropped there. Its added listener on the power switch starts its pass through the registry.

**A reload or removal can now wait on a device.** Where main ended at once and could leave the pump off, an unload, a reload or a removal waits for a call that has not returned, for as long as it takes. After 5 s it logs one warning that names the device in plain words, and goes on waiting. Home Assistant's own stop is not held.

**The fault.** Work belonging to one config entry ran as free-standing tasks. An unload restored the pump while an off write was still on its way, so the off landed last and the pump stayed off with nothing recorded to turn it back on.

**The change**, as the approved design (`design/r12-seam-cycle-lifecycle` 3dfeec0688, verdict `design-verdict/R12-SEAM-cycle-lifecycle-r3` 85f39dbc53) has it:

- `entry_tasks.py` (new) owns one run's background work. At the end, stop work is cancelled, and loads and saves are awaited. A load is never cancelled while a save may be waiting for it.
- `off_restore.py` holds each write in flight from its arm to its landing. An unload's first step refuses new writes, then waits for those in flight, with no time bound (ADR-R12-008). A restore that is not the unload's own then does nothing.
- One rule holds for every actuator write: it opens a block, and asks inside it whether the entry still commands. #4854's writes are under it too.
- The circulation pump's call is now blocking, as every other write was.
- `worker_pipe.py` (new) takes the solver process's pipe code out of `coordinator.py` and gives the send a deadline. This is the payment the design names.

| finding | built as |
|---|---|
| D1-s1-71, #4478 | the in-flight blocks, the registry and the order in `async_shutdown` |
| D14-s1-01, #4462 | `pump_arbiter.release` drops the supply wiring, whose callables reach the coordinator |
| D1-s1-03 | the ledger load is awaited; one that still lands late starts no backfill |
| D1-s1-04 | the backfill task table is gone: a ledger loads once per run |
| D1-s1-05 | both offer searches are stop work |
| D1-s1-06, D1-s1-74 | flushes follow the shutdown, the cancelled refresh is awaited, a released entry's listeners are not called |
| D1-s1-73, D9-s2-03 | `forget_entry` drops the leaving entry's latches only |
| D9-s2-02 | the newest 64 fenced causes are kept |
| D1-s3-04 | no rerun on a thread when Home Assistant's stop killed the worker |
| D1-s3-71 | `worker_pipe.send_job` |
| D1-s3-76 | the reference days run inside the what-if's own error handling |
| D14-s1-02 | a save made during the offer flags' read stays |
| D14-s3-03 | an overlapping room-history read that lands second is dropped |

**Not built:** D14-s1-03. Only its register row is on origin, with no text. It stays an open carry of round 12.

**The verdicts' notes.** drc-6, 7, 11, 12, 13 and 14 each have a test. drc-8, 9 and 10: a latch's subject is compared whole, against every string the entry configures at any depth, topics included. drc-12: the pump-mode return is held under the row's key. drc-2: the tests' doubles build the real registry. drc-3 and 16: closures and suites below. drc-15: both merged diffs were re-read, and `actuator_writes.py` lists the same 12 senders here.

**Stated limits, unchanged from the design.** A switch whose own turn-off action waits for a reload of this same entry waits for itself. The disinfection write stops being awaited after 10 s, so a slower switch can still land after the unload. An `off_loop_timeout` latch names no entry, and stays while another entry is loaded.

**Departures from the design's text.** `spawn` is a required argument of `early_cutoff.arm`: an optional one would have left the untracked start in place. A failed setup's end also marks the work it waits for, not itself alone (drc-11).

## Head

99b7ade1415a3198dc5af7c8bc16a83647316a89

Measured against batch B at f452357c7f, 2026-12-24T14:43Z. `entities.py`, `arch_score.py`, `features_actuation.py`, `features_surface.py`, every harness and every mutant ran at 57f45da1d5. The two commits since put back three triage records and record three closures. The other scripts ran at df3e8949d7; since then only `tests/features_actuation.py`, `tests/features_surface.py` and `tests/mutation_ledger/` changed.

## Mutation proof

`PROOF custom_components/heatpump_optimizer/off_restore.py:381 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit`

`PROOF custom_components/heatpump_optimizer/circulation.py:48 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit`

Twelve hand mutants (`mutant_run.py --spec`, the null mutant survives), each killed by `tests/features_actuation.py`: `may_write` without its closing test, and without its abandoned test; `async_arm` without either; `async_restore` without its closing test, and outside a block; the mode return under another key; the disinfection turn-on unguarded; no wait for writes in flight; the cancel before the landing; loads and saves cancelled as stop work; `settled` waiting for nothing. Two of the twelve survived at first; their checks were tightened and re-run. Three more on the warning, all killed: never armed, not cancelled, the wait bounded.

## Null control

Batch B at f452357c7f against this branch. Every call runs in an executor thread, which a cancel does not stop. The probes are the design's, on `handoff-wip/r12-design-cycle-lifecycle-r2-proto` and `design/r12-seam-cycle-lifecycle`; the finders' files are the ones named there.

| finding | harness | batch B | here |
|---|---|---|---|
| #4478 | `realloop.py`: race_switch_left_off | 1 | 0 |
| #4462, D14-s1-01 | `realloop.py`: coordinators alive, instances 1 to 6 | 5 | 0 |
| D1-s1-71 | `unload_probe.py` save_held, sync_switch, past_bound, stubborn, reload, circ: left off | 1 each | 0 each |
| D1-s1-71 | `unload_probe.py` seams, of 3 | 3 | 0 |
| D1-s1-71 | `write_probe.py` disinfect, mode, restore, handler, supply_on, mqtt | 1 each | 0 each |
| D1-s1-03 | `unload_probe.py` ledger | 1 | 0 |
| D1-s1-05, -06, -74 | `unload_probe.py` offers | 2, 1, 1 | 0, 0, 0 |
| D1-s1-73 | `unit_probe.py`, repeated warnings of 3 | 3 | 0 |
| D9-s2-02, D9-s2-03 | `unit_probe.py` | 1000, 200 | 64, 0 |
| D1-s3-04, D1-s3-71 | `unit_probe.py` | 1, 1 | 0, 0 |
| D1-s3-76 | `unload_probe.py` steady, of 2 | 2 | 0 |
| D14-s1-02 | `detect_restore_race.py`: races_detected | 1 | 0 |
| D14-s3-03 | `r12_state_races_replay.py`: rows overwritten | 1 | 0 |

Controls that read the same at both ends: `write_probe.py` disinfect_null 0, `unload_probe.py` load_save 0 and failed 0, the replay's serial arm 0, and `unload_probe.py null`, whose output over the 12 setups is identical (`diff`, exit 0). D1-s1-04 has no run: its table is gone.

- `unload_probe.py` own_reload reads 0 on batch B and 1 here. That is the stated limit.
- `unit_probe.py` own_latches_not_rewarned reads 1 here, 0 on batch B. The probe's key `input_sensor.room1` has no `:` before its subject, a form no call site uses; every real key does or carries the entry id. The group's latch check drives the real forms.
- `unit_probe.py` sets the send deadline on `worker_pipe` here, where the constant now is. The mqtt arm hands over a parsed config, which `commanded` needs.

## Figures

43 scripts of the scoped gate, `tests/layout.py` included:

- `python3 tests/arch_score.py`: exit 0, `ALL 280 ARCHITECTURE SCORE CHECKS PASSED`
- `python3 tests/arch_score_head.py`: exit 0, `ALL 18 ARCHITECTURE SCORE HEAD CHECKS PASSED`
- `python3 tests/assistant.py`: exit 0, `ALL 184 assistant checks PASSED`
- `python3 tests/backtest.py`: exit 0, `ALL 25 BACKTEST CHECKS PASSED`
- `python3 tests/block_duty.py`: exit 0, `ALL 285 BLOCK DUTY CHECKS PASSED`
- `python3 tests/boost_drift_replay.py`: exit 0, `ALL 46 BOOST DRIFT CHECKS PASSED`
- `python3 tests/boost_duration.py`: exit 0, `ALL 72 BOOST DURATION CHECKS PASSED`
- `node tests/card.mjs`: exit 0, `ALL CARD CHECKS PASSED`
- `node tests/card_drift.mjs f452357c7f`: exit 0
- `python3 tests/class_ratchet.py`: exit 0, `RESULT classes=27 controls_run=24 void=1 failed=0`
- `python3 tests/config_flow_steps.py`: exit 0, `ALL 1173 checks PASSED`
- `python3 tests/cycle_lane.py`: exit 0, `ALL 25 checks PASSED`
- `python3 tests/debug_collect.py`: exit 0, `ALL 234 DEBUG COLLECT CHECKS PASSED`
- `python3 tests/deployment_shape.py`: exit 0, `ALL DEPLOYMENT SHAPE CHECKS PASSED`
- `python3 tests/doc_claims.py`: exit 0, `ALL 486 checks PASSED`
- `python3 tests/edge.py`: exit 0
- `python3 tests/entities.py`: exit 1, `2 of 3331 ENTITY CHECKS FAILED`
- `GOLDEN_MODE=drift python3 tests/env_drift.py --all f452357c7f`: exit 0, `NO STALE FIXTURE: 57 committed fixture(s) still match what this tree computes`
- `python3 tests/features.py`: exit 0, `ALL 6488 FEATURE CHECKS PASSED`
- `python3 tests/features_actuation.py`: exit 0, `ALL 309 FEATURE CHECKS (ACTUATION SEAM) PASSED`
- `python3 tests/features_cycle.py`: exit 0, `ALL 20 FEATURE CHECKS (CYCLE SEAM) PASSED`
- `python3 tests/features_dhw.py`: exit 0, `ALL 34 FEATURE CHECKS (DHW SEAM) PASSED`
- `python3 tests/features_inputs.py`: exit 0, `ALL 245 FEATURE CHECKS (inputs) PASSED`
- `python3 tests/features_model.py`: exit 0, `ALL 514 FEATURE CHECKS (MODEL SEAM) PASSED`
- `python3 tests/features_plan.py`: exit 0, `ALL 396 FEATURE CHECKS (PLAN SEAM) PASSED`
- `python3 tests/features_surface.py`: exit 0, `ALL 967 FEATURE CHECKS (surface) PASSED`
- `python3 tests/finite_boundary.py`: exit 0, `ALL 160 FINITE BOUNDARY CHECKS PASSED`
- `python3 tests/frontend.py`: exit 0, `ALL FRONTEND CHECKS PASSED`
- `python3 tests/golden.py`: exit 0, `NO STALE FIXTURE: 57 committed fixture(s) still match what this tree computes`
- `python3 tests/guard_pins.py`: exit 0, `ALL 647 GUARD PIN CHECKS PASSED`
- `python3 tests/ha_contract.py`: exit 0, `ALL 4 convention checks PASSED`
- `python3 tests/harness_headers.py`: exit 0, `ALL 119 HARNESS HEADER CHECKS PASSED`
- `python3 tests/layout.py`: exit 0
- `python3 tests/manual_plan.py`: exit 0, `ALL 178 manual plan checks PASSED`
- `node tests/md_tables.mjs`: exit 0
- `python3 tests/open_meteo.py`: exit 0, `ALL OPEN-METEO CHECKS PASSED`
- `python3 tests/optimality.py`: exit 0, `ALL 97 OPTIMALITY CHECKS PASSED`
- `python3 tests/plan_view.py`: exit 0
- `python3 tests/solar_alignment.py`: exit 0, `ALL SOLAR ALIGNMENT CHECKS PASSED`
- `python3 tests/structure.py`: exit 0, `STRUCTURE RATCHET PASSED`
- `python3 tests/typing_ruler.py`: exit 0, `ALL 12 typing-ruler source checks PASSED`
- `python3 tests/validate.py`: exit 0
- `python3 tests/wood_advisor.py`: exit 0, `ALL 38 wood-advisor checks PASSED`

- `python3 tests/closure.py select --diff f452357c7f --workdir <dir>`: `MODE: SCOPED -- 40 script(s) run, 4 scoped out.`
- `python3 tools/audit/classes/n_untracked_task.py --pkg custom_components/heatpump_optimizer`: base `RESULT seams=9 owned=11`, here `RESULT seams=2 owned=10`. The base lists the four seams of D1-s1-71 (`_schedule_persist`, `on_room_event`, `_request_save`, `_listen._changed`) and both of D1-s1-05 (`schedule_offer_discovery`); here none is listed. The two left are the registry's own starts.
- `python3 tools/audit/classes/ratchet.py --class P11`: 19 at the base, 19 here.
- `git show origin/design/r12-seam-cycle-lifecycle:proto/actuator_writes.py > <file>; python3 <file> . 2`: 12 senders. Nine are actuator writes, each held in a block or one of the unload's own last writes; the AI task, the weather forecast and the hand-over to the disinfection switch are not writes.
- `python3 tests/mutation_table.py --scope changed --base f452357c7f --pin-killed`: the added sites, pinned under `tests/mutation_ledger/killed_by/`; the rest are under Unpinned sites.

## Architecture score

`Architecture score: dS +0.0012 IMPROVES`. No budget is raised. Recorded down: `class_excess_loc` 16040 to 16020, `max_class_loc` 7212 to 7192, `module_excess_loc` 21169 to 21048.

## Combination matrix

The approved design's (section 6). "Same" is the null control's output, byte for byte.

| setup | behaviour | checked by |
|---|---|---|
| duty off, observe, control; reload and disable; circulation pump absent and present (12 setups), nothing in flight | same | `unload_probe.py null` at both ends |
| power switch, cut-off in flight | off lands, then on | the group's first check; `unload_probe.py` sync_switch, past_bound, stubborn, reload |
| disinfection switch in control mode | on lands, then off | the group's second check; `write_probe.py` disinfect and its null |
| MQTT displace topic | a late publish is not sent | the group's late-handler check |
| mode select with no cooling circuit | the return lands before the row's restore | the group's mode check; `write_probe.py` mode |
| circulation pump | the call is awaited | the group's circulation check; `unload_probe.py` circ |
| room list | an overlapping read replaces no row | the group's room check |
| two entries loaded | only the leaving entry's latches go | the group's latch check |
| any write that does not return | one warning after 5 s, and the wait goes on; none when the answer is prompt | the group's waiting check |

## Unpinned sites

One site is this diff's. The others came with batch B: `ci_predict.py --base f452357c7f` lists none of them. They are listed because the check grades against main.

- `custom_components/heatpump_optimizer/off_restore.py:291 GUARD_OFF`: the mutant hangs the unload; the driver times out, which the tool never counts as a kill
- `custom_components/heatpump_optimizer/assistant.py:357 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/assistant.py:472 BOOLOP`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/assistant.py:472 CMP_BOUND`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/assistant.py:472 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/assistant.py:474 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/assistant.py:597 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/assistant.py:641 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/assistant_flow.py:232 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/config_flow.py:2306 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/config_flow.py:2312 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/config_flow.py:2442 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/config_flow.py:2778 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/config_flow.py:2783 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/config_flow.py:3360 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/config_flow.py:3640 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/config_flow.py:3658 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/config_flow.py:3661 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/config_flow.py:3690 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/config_flow.py:3697 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/config_flow.py:3907 BOOLOP`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/config_flow.py:3907 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/config_flow.py:3909 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/config_flow.py:3962 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/config_flow.py:446 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/config_flow.py:451 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/config_flow.py:454 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/config_flow.py:459 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/config_flow.py:468 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/config_flow.py:470 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/config_flow.py:906 BOOLOP`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/config_flow.py:906 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/config_flow.py:908 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:10197 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:10256 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:1234 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:1640 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:1646 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:2820 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:4960 BOOLOP`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:4960 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:4975 CLAMP_DROP`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:4975 CMP_BOUND`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:4975 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:4978 CLAMP_DROP`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:535 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:6539 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:8746 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:8752 BOOLOP`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:8752 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:8850 CMP_BOUND`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:8980 CMP_BOUND`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:9093 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:9095 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:9262 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:987 CMP_BOUND`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:987 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:992 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/curve_learning.py:103 CMP_BOUND*2`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/curve_learning.py:103 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/curve_learning.py:211 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/curve_learning.py:90 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/curve_learning.py:91 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/curve_learning.py:94 CLAMP_DROP`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/curve_learning.py:95 BOOLOP`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/curve_learning.py:95 CMP_BOUND*2`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/curve_learning.py:96 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/curve_learning.py:98 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/dhw_learning.py:388 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/dhw_learning.py:390 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/dhw_learning.py:502 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/dhw_learning.py:523 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/dhw_learning.py:546 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/dhw_learning.py:585 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/duty_switch.py:669 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/duty_switch.py:685 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/entry_config.py:102 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/entry_config.py:117 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/entry_config.py:123 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/fabric_learning.py:424 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/fabric_learning.py:433 BOOLOP`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/fabric_learning.py:433 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/fabric_learning.py:438 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/fabric_learning.py:453 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/fabric_learning.py:455 BOOLOP`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/fabric_learning.py:455 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/fabric_learning.py:460 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/flow_lift.py:154 CMP_BOUND*2`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/flow_lift.py:156 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/freq_control.py:100 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/freq_control.py:109 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/freq_control.py:111 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/freq_control.py:113 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/freq_control.py:115 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/freq_control.py:123 BOOLOP`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/freq_control.py:123 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/freq_control.py:125 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/freq_control.py:82 BOOLOP`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/freq_control.py:82 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/freq_control.py:95 BOOLOP`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/freq_control.py:95 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/grid_fee.py:110 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/inputs.py:944 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/inputs.py:960 BOOLOP`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/inputs.py:961 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/inputs.py:964 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issues.py:100 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issues.py:102 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issues.py:107 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issues.py:108 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issues.py:141 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issues.py:48 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/issues.py:96 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/number_restore.py:76 BOOLOP`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/number_restore.py:76 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/price_model.py:1000 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/pump_arbiter.py:1893 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/pump_arbiter.py:375 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/pump_signals.py:214 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/pump_signals.py:216 BOOLOP`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/pump_signals.py:216 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/pump_signals.py:218 CLAMP_DROP`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/pump_signals.py:219 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/quick_setup.py:188 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/quick_setup.py:192 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/quick_setup.py:194 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/quick_setup.py:197 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/quiet_windows.py:761 BOOLOP`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/quiet_windows.py:761 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/quiet_windows.py:776 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/quiet_windows.py:784 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/room_record.py:141 BOOLOP`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/room_record.py:141 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/room_record.py:148 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/room_record.py:67 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/room_source.py:718 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/scenario_offer.py:166 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/scenario_offer.py:197 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/scenario_offer.py:267 BOOLOP`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/scenario_offer.py:268 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/scenario_offer.py:365 BOOLOP`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/services.py:1046 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/services.py:1060 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/services.py:1069 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/services.py:1399 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/services.py:1485 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/services.py:485 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/services.py:501 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/services.py:983 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/services.py:984 BOOLOP`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/setpoint_check.py:229 CMP_BOUND`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/settings_index.py:154 BOOLOP`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/settings_index.py:154 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/settings_index.py:156 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/settings_index.py:160 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/settings_index.py:174 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/settings_index.py:181 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/settings_index.py:206 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/settings_index.py:208 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/settings_index.py:210 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/solve_gate.py:122 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/solve_gate.py:242 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/solve_gate.py:248 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/solve_gate.py:251 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/store.py:1254 BOOLOP`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/store.py:1326 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/store.py:1329 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/store.py:1380 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/store.py:217 CMP_BOUND`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/store.py:223 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/store.py:232 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/store.py:974 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/store.py:976 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/store.py:979 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/store.py:982 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/thermal_model.py:646 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/topology.py:905 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:101 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:103 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:107 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:109 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:113 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:118 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:120 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:122 CMP_BOUND*2`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:122 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:124 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:128 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:132 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:135 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:143 BOOLOP`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:143 CMP_BOUND`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:143 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:146 BOOLOP`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:146 CMP_BOUND`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:146 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:148 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:153 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:155 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:158 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:160 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:162 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:163 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:166 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:168 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:170 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:172 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:181 CMP_BOUND`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:181 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:185 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:191 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:193 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:195 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:200 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:208 BOOLOP`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:208 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:210 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:212 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:227 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:230 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:232 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:234 CMP_BOUND`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:234 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:241 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:246 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:249 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:251 CMP_BOUND`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:251 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:260 CMP_BOUND*2`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:260 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:271 CMP_BOUND*2`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:271 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:275 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:284 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:287 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:30 CONST`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:300 BOOLOP`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:300 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:302 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:304 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:306 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:316 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:336 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:44 BOOLOP`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:44 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:89 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:91 RETURN_DEL`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:95 GUARD_OFF`: batch B's, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/zone_groups.py:97 RETURN_DEL`: batch B's, pinned by mutation-autofix

## Approval

Not needed by this diff: `git diff --name-only f452357c7f HEAD` lists no policy file. A comparison with main also shows `dev/governance/dimensions/D15.md`, which batch B carries; its approval belongs to the pull request it came from.

## Red checks

- `tests/stress.py` is not run here: it needs the machine to itself and is left to CI.
- `tests/entities.py`, check `R12 N-log-flood barrier owners`: red on batch B itself, with the same text, at f452357c7f. `price_model.series_error` calls `prices_from_entity_state` and names no log owner; this diff does not touch `price_model.py`. The unpinned total was its other red at 57f45da1d5, 782 against the cap of 779, for three triage records this branch had dropped by mistake. With them back the tool counts 779, and batch B itself counts 780. The whole script was not run again after that commit. Cheaper detector: running `tests/entities.py` on the joined batch before it is handed out as a merge base.
- The next five are red on commits that came in with batch B. No commit of this branch has a check run yet, so none is a verdict on this diff, and their causes were not looked into here: each belongs to the pull request named. No cheaper detector is owed by this diff.
  - `arch-score / arch-score`: on e8f3eaaaa9 (#4910) and dba91e161c. `tests/arch_score.py` passes here, and the score of this diff is above.
  - `governance / policy-docs`: on 84c8c3bf4a (#4858).
  - `governance / wave-script`: on 30cde02f13 (#4909), c70ca3d1a8 (#4880) and ffe2a716c7 (#4809).
  - `tests / closures`: on 3fc2b8a5dd (#4914) and e3bcf5b88e (#4879). `silent_mode.py`, which three scripts read since batch B, is recorded in this head.
  - `tests / typing`: on 24dbb3def6 (#4809). `tests/typing_ruler.py` passes here.
- `tests / mutation`: the sites under Unpinned sites. Cheaper detector: `python3 tools/pr/ci_predict.py --only mutation`, already part of `prepr.sh`.

## Text carries

None of the text findings that share a file with this group describes behaviour this diff changes, except D5-s4-03. Its sentence said that the coordinator and `__init__` call `async_restore`; the `off_restore.py` docstring now names the functions each really calls. #4522's sentences stay with their group.

## Round 12 carries

Kept outside `## Forward-carry` because the body lint reads the round-11 roster, which holds none of this round's groups.

- `tools/audit/classes/n_untracked_task.py`: it does not follow `self.tasks.end(...)` from `async_shutdown`, so the registry's own two starts stay listed. Carry: R12-INSTR-UNTRACKED-TASK
- `tools/audit/classes/p11_write_record.py`: it reads `os.write` on a pipe as a device write, because a field named `write` exists elsewhere. `worker_pipe.py` therefore imports the function under its own name, the way #4907 renamed `build`. Carry: R12-INSTR-CLASS-BARRIERS

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
