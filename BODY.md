Closes #4478. Closes #4462.

R12-SEAM-cycle-lifecycle: an unload lets every write in flight land, ends the entry's other work, and only then hands the pump back.

stacked on b1ba6677b1800414aff5631b3a290cc61d698e2b (`handoff/r12-fix-4855-m1`, which carries #4907's and #4855's content). Read this diff as `git diff b1ba6677b1...HEAD`; it merges after both.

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

**The verdicts' notes.** drc-6, 7, 11, 12, 13 and 14 each have a test. drc-8, 9 and 10: a latch's subject is compared whole, against every string the entry configures at any depth, topics included. drc-12: the pump-mode return is held under the row's key. drc-2: the tests' doubles build the real registry. drc-3 and 16: closures and suites below. drc-15: both merged diffs were re-read, and `actuator_writes.py` lists the same 12 senders on this base.

**Stated limits, unchanged from the design.** A switch whose own turn-off action waits for a reload of this same entry waits for itself. The disinfection write stops being awaited after 10 s, so a slower switch can still land after the unload. An `off_loop_timeout` latch names no entry, and stays while another entry is loaded.

**Departures from the design's text.** `spawn` is a required argument of `early_cutoff.arm`: an optional one would have left the untracked start in place. A failed setup's end also marks the work it waits for, not itself alone (drc-11).

## Head

37131c91aaf17dc14c3b6dbc877d47b063f38429

The scripts under Figures ran on this head's tree but for one added recording in `tests/closures.json`. `tests/features.py` alone ran one step earlier: after it, the import of `ProcessWorkerUnavailable` in `button.py` and `services.py` went back to the base's line, and only `tests/features_actuation.py` and `tests/mutation_ledger/` changed besides.

## Mutation proof

`PROOF custom_components/heatpump_optimizer/off_restore.py:350 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit`

`PROOF custom_components/heatpump_optimizer/circulation.py:48 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit`

Twelve hand mutants (`mutant_run.py --spec`, the null mutant survives), each killed by `tests/features_actuation.py`: `may_write` without its closing test, and without its abandoned test; `async_arm` without either; `async_restore` without its closing test, and outside a block; the mode return under another key; the disinfection turn-on unguarded; no wait for writes in flight; the cancel before the landing; loads and saves cancelled as stop work; `settled` waiting for nothing. Two of the twelve survived at first; their checks were tightened and re-run.

## Null control

Base `b1ba6677b1` against this branch. Every call runs in an executor thread, which a cancel does not stop. The probes are the design's, on `handoff-wip/r12-design-cycle-lifecycle-r2-proto` and `design/r12-seam-cycle-lifecycle`; the finders' files are the ones named there.

| finding | harness | base | here |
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

- `unload_probe.py` own_reload reads 0 at the base and 1 here. That is the stated limit.
- `unit_probe.py` own_latches_not_rewarned reads 1 here, 0 at the base. The probe's key `input_sensor.room1` has no `:` before its subject, a form no call site uses; every real key does or carries the entry id. The group's latch check drives the real forms.
- `unit_probe.py` sets the send deadline on `worker_pipe` here, where the constant now is. The mqtt arm hands over a parsed config, which #4854's `commanded` needs.

## Figures

39 scripts of the scoped gate, `tests/layout.py` included:

- `python3 tests/arch_score.py`: exit 0, `ALL 280 ARCHITECTURE SCORE CHECKS PASSED`
- `python3 tests/arch_score_head.py`: exit 0, `ALL 18 ARCHITECTURE SCORE HEAD CHECKS PASSED`
- `python3 tests/assistant.py`: exit 0, `ALL 174 assistant checks PASSED`
- `python3 tests/backtest.py`: exit 0, `ALL 25 BACKTEST CHECKS PASSED`
- `python3 tests/block_duty.py`: exit 0, `ALL 285 BLOCK DUTY CHECKS PASSED`
- `python3 tests/boost_drift_replay.py`: exit 0, `ALL 46 BOOST DRIFT CHECKS PASSED`
- `python3 tests/boost_duration.py`: exit 0, `ALL 72 BOOST DURATION CHECKS PASSED`
- `node tests/card.mjs`: exit 0, `ALL CARD CHECKS PASSED`
- `node tests/card_drift.mjs b1ba6677b1`: exit 0
- `python3 tests/class_ratchet.py`: exit 0, `RESULT classes=24 controls_run=21 void=2 failed=0`
- `python3 tests/config_flow_steps.py`: exit 0, `ALL 1041 checks PASSED`
- `python3 tests/cycle_lane.py`: exit 0, `ALL 25 checks PASSED`
- `python3 tests/debug_collect.py`: exit 0, `ALL 201 DEBUG COLLECT CHECKS PASSED`
- `python3 tests/deployment_shape.py`: exit 0, `ALL DEPLOYMENT SHAPE CHECKS PASSED`
- `python3 tests/doc_claims.py`: exit 0, `ALL 478 checks PASSED`
- `python3 tests/edge.py`: exit 0
- `python3 tests/entities.py`: exit 0, `ALL 3292 ENTITY CHECKS PASSED`
- `GOLDEN_MODE=drift python3 tests/env_drift.py --all b1ba6677b1`: exit 0, `NO STALE FIXTURE: 57 committed fixture(s) still match what this tree computes`
- `python3 tests/features_actuation.py`: exit 0, `ALL 249 FEATURE CHECKS (ACTUATION SEAM) PASSED`
- `python3 tests/features_cycle.py`: exit 0, `ALL 14 FEATURE CHECKS (CYCLE SEAM) PASSED`
- `python3 tests/features_dhw.py`: exit 0, `ALL 29 FEATURE CHECKS (DHW SEAM) PASSED`
- `python3 tests/features_inputs.py`: exit 0, `ALL 207 FEATURE CHECKS (inputs) PASSED`
- `python3 tests/features_model.py`: exit 0, `ALL 369 FEATURE CHECKS (MODEL SEAM) PASSED`
- `python3 tests/features_surface.py`: exit 0, `ALL 875 FEATURE CHECKS (surface) PASSED`
- `python3 tests/finite_boundary.py`: exit 0, `ALL 153 FINITE BOUNDARY CHECKS PASSED`
- `python3 tests/golden.py`: exit 0, `NO STALE FIXTURE: 57 committed fixture(s) still match what this tree computes`
- `python3 tests/guard_pins.py`: exit 0, `ALL 636 GUARD PIN CHECKS PASSED`
- `python3 tests/layout.py`: exit 0
- `python3 tests/manual_plan.py`: exit 0, `ALL 174 manual plan checks PASSED`
- `node tests/md_tables.mjs`: exit 0
- `python3 tests/optimality.py`: exit 0, `ALL 97 OPTIMALITY CHECKS PASSED`
- `python3 tests/plan_view.py`: exit 0
- `python3 tests/solar_alignment.py`: exit 0, `ALL SOLAR ALIGNMENT CHECKS PASSED`
- `python3 tests/structure.py`: exit 0, `STRUCTURE RATCHET PASSED`
- `python3 tests/typing_ruler.py`: exit 0, `ALL 12 typing-ruler source checks PASSED`
- `python3 tests/validate.py`: exit 0
- `python3 tests/wood_advisor.py`: exit 0, `ALL 37 wood-advisor checks PASSED`
- `python3 tests/features.py`: exit 0, `ALL 6487 FEATURE CHECKS PASSED`
- `python3 tests/features_plan.py`: exit 0, `ALL 378 FEATURE CHECKS (PLAN SEAM) PASSED`

- `python3 tests/closure.py select --diff b1ba6677b1 --workdir <dir>`: `MODE: SCOPED -- 40 script(s) run, 4 scoped out.`
- `python3 tools/audit/classes/n_untracked_task.py --pkg custom_components/heatpump_optimizer`: base `RESULT seams=9 owned=11`, here `RESULT seams=3 owned=9`. The base lists the four seams of D1-s1-71 (`_schedule_persist`, `on_room_event`, `_request_save`, `_listen._changed`) and both of D1-s1-05 (`schedule_offer_discovery`); here none is listed. The three left are the registry's own starts.
- `python3 tools/audit/classes/ratchet.py --class P11`: 19 at the base, 19 here.
- `git show origin/design/r12-seam-cycle-lifecycle:proto/actuator_writes.py > <file>; python3 <file> . 2`: 12 senders. Nine are actuator writes, each held in a block or one of the unload's own last writes; the AI task, the weather forecast and the hand-over to the disinfection switch are not writes.
- `python3 tests/mutation_table.py --scope changed --base b1ba6677b1 --pin-killed`: the added sites, pinned under `tests/mutation_ledger/killed_by/`; the rest are under Unpinned sites.

## Architecture score

`Architecture score: dS +0.0023 IMPROVES`. No budget is raised. `class_excess_loc` 16283 to 16266, `max_class_loc` 7353 to 7336 and `module_excess_loc` 21419 to 21298 are recorded down.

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

## Unpinned sites

- `custom_components/heatpump_optimizer/coordinator.py:3632 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/coordinator.py:6307 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/disinfection.py:187 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/disinfection.py:192 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/entry_tasks.py:88 BOOLOP`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/heat_curve.py:446 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/heat_curve.py:639 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/heat_curve.py:648 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/off_restore.py:291 GUARD_OFF`: the mutant hangs the unload; the driver times out, which the tool never counts as a kill
- `custom_components/heatpump_optimizer/pump_arbiter.py:1649 RETURN_DEL`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/pump_arbiter.py:2009 GUARD_OFF`: pinned by mutation-autofix
- `custom_components/heatpump_optimizer/worker_pipe.py:79 GUARD_OFF`: the mutant sends for ever to a worker that does not read; the driver times out, which the tool never counts as a kill
- `custom_components/heatpump_optimizer/coordinator.py:3644 RETURN_DEL`: `coordinator.py:3632` above, at its line once merged with main
- `custom_components/heatpump_optimizer/coordinator.py:6315 GUARD_OFF`: `coordinator.py:6307` above, at its line once merged with main
- `custom_components/heatpump_optimizer/disinfection.py:190 RETURN_DEL`: pinned by mutation-autofix once main's stale pin on the moved line is dropped

## Red checks

- `tests/stress.py` is not run here: it needs the machine to itself and is left to CI.
- `tests / mutation`: the sites under Unpinned sites. Merged with main, one pin main added since the base goes stale too: `DisinfectionSwitch.turn_on RETURN_DEL 7d8da489#4`, whose `return False` moved to `_claim_on`. The merge drops that file. Cheaper detector: `python3 tools/pr/ci_predict.py --only mutation`, a minute, already part of `prepr.sh`.

## Text carries

None of the text findings that share a file with this group describes behaviour this diff changes, except D5-s4-03. Its sentence said that the coordinator and `__init__` call `async_restore`; the `off_restore.py` docstring now names the functions each really calls. #4522's sentences stay with their group.

## Round 12 carries

Kept outside `## Forward-carry` because the body lint reads the round-11 roster, which holds none of this round's groups.

- `tools/audit/classes/n_untracked_task.py`: it does not follow `self.tasks.end(...)` from `async_shutdown`, so the registry's own three starts stay listed. Carry: R12-INSTR-UNTRACKED-TASK
- `tools/audit/classes/p11_write_record.py`: it reads `os.write` on a pipe as a device write, because a field named `write` exists elsewhere. `worker_pipe.py` therefore imports the function under its own name, the way #4907 renamed `build`. Carry: R12-INSTR-CLASS-BARRIERS

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
