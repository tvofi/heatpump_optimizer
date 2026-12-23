A write counts as landed only once its entity can take it, and every cycle that stops writing hands back what it took over. Implements the nine member issues of `R12-SEAM-actuation-release` on the approved design `design/r12-seam-actuation-release-r2` (`b756ba1997`), merged with `origin/main` `7aaeca63f4`. None of the nine was fixed on main another way: no commit in `89df4c1b29..7aaeca63f4` names one.

Closes #4398
Closes #4399
Closes #4400
Closes #4406
Closes #4407
Closes #4409
Closes #4412
Closes #4499
Closes #4589
Closes #4744

Refs #4765, #3749: not closed here, because three verified findings of their class (`D16-s3-05`, `D16-s3-03`, `D16-s3-04`) are routed to this group and unbuilt (`### Routed here or on, not built`).

### What changes

- `#4400`: `off_restore._land` sends nothing to an entity Home Assistant would skip (`inputs.delivers_to`) and leaves the restore armed; `pump_arbiter._write(release=True)` answers False there. `Restorer.is_entity` is False for the MQTT topics, which have no state.
- `#4406`: `heat_curve.publish` answers False when an arm's send raised, so the displace is owed at the next boundary.
- `#4407`: the W3 latch resends a refused target every `NOT_HELD_RETRY_S`; a raised call counts no miss.
- `#4399`, and `D6-s6-02`, the same defect: both displace consumers register `stale=True`, so a stale plan hands them back, the offset entity and the topic to 0 and the stored entity to its baseline.
- `#4398`: `_async_hand_back` also runs from `_async_update_data`'s `finally` when the cycle raised before its actuation finished.
- `#4409`: a failed frequency or valve write sets `step_pending`, so the minute tick retries it.
- `#4412`: a landed `turn_off` is dropped from `owned` at once.
- Three checks of `tests/features.py` pinned the old behaviour and are updated in place, at the same line count: a switch still owned after its landed `turn_off` (`#4412`), the warning on the disinfection module's own logger (`#4499`), and a displace read kept by an install with no heat-curve output, which now configures one (`#4589`).
- `#4499`: the six actuator write failures go through `log_latch.log_held`.
- `#4589`: with no heat-curve output configured, `publish` sends nothing, the `ecl110_*` attributes read `None` with their keys kept, and `ECL110DisplaceSensor` is unavailable.
- `#4744`, beyond the design: an entity that goes unavailable while its restore is being saved. Home Assistant drops that call without raising, and the arm booked it as written. `_send` and `_write_persistent_target` read the entity again after the save. `_decide` now answers a bool: its None meant "write", and no caller read its reasons.
- `#4744`, second round: `publish` also answers False when the restore's arm refuses a due write, and when a stored entity stops reading while the arm saves. Before, it answered True, so `already_sent` kept the next step boundary quiet with the entity back.

### The architect's round on the restacked head

- `N-swallowed-failure`: `pump_arbiter._write` and `switch_supply` call the imported `log_held` by name; the `log_latch` import is gone.
- `P11`: `_actuate_plan` no longer assigns `step_pending`. `ArbiterState.run_tail` (`arbiter_record.py`), beside the field, is its one writer, for the cycle and for `_step_writes`, which each wrote it before. `step_pending` is the tail's answer to "is a write still owed", never a write booked as landed: a check of `tests/features_actuation.py` drives a cycle at an unavailable valve, which books nothing, and the next tail sends the target once. That check passes on the old code too: the seam was the enumerator's reading of an unrelated earlier write, `_apply_action`, before the assignment, and the class ratchet is the check that failed first.
- `_step_writes` now stamps `step_cut` before its tail runs, not after. Both sit under `tail_lock`, and the tail reads no `step_cut`.
- `tools/audit/product_reads.py`: `HOLD_MODULES` names `disinfection` and `pump_mode`.
- `tests/mutation_ledger/`: every site this diff adds is pinned, see `## Unpinned sites`. Two dead rows are deleted: `_step_writes BOOLOP`, whose line `run_tail` replaced, and `scenario_savings.py:_thermostat_weight CLAMP_DROP 35192fd4`, which the merge of the batch below left on a line #4859 removed and on which `mutation_table.py` refuses to run.

### The review's points, one line each

- Block 1 (`_write_persistent_target`'s drop-out exit read as landed): fixed. The exit sets `send_failed`; three checks in `tests/features_model.py` read `publish`'s answer and the boundary resend for both kinds, with the no-drop-out null and the raising call, whose dwell still holds the stored kind.
- The same shape once more: one further instance found and fixed, for both kinds. A write the arm refuses (a restore of that entity in flight, or a failed re-arm) was answered True. Every other early return is listed under `### Every early return on a write path`.
- Block 2 (class rule missing): the four enumerating commands and a disposition for each seam they return are under `## Figures`.
- `#4765` and `#3749` stay open; this body closes neither.
- Null-control count of `tests/features_model.py`: the reviewer's 10 is right and the earlier 11 was wrong. Re-taken below.
- Stress: answered under `## Red checks`.
- `review_packet.py`'s unstripped path: not this diff's code, left to the orchestrator as the verdict routes it.

### Every early return on a write path

| Exit | What the caller reads | Can it read as landed |
|---|---|---|
| `publish`: no output configured, off with no topic, fault hold | False | no |
| `publish_ecl110_topics`: a topic raises | False | no |
| either kind: the arm refuses the write | False | no, fixed in this round |
| stored kind: gone while the arm saved | False | no, fixed in this round |
| `_send`, both kinds: the call raises, or the entity stopped reading | False | no |
| either kind: the reading already holds the target (W1) | True | it is in force |
| either kind: grace, dwell, the W3 wait, the write cap, the day's budget | True | yes, by the approved design: the rule holds the write back, and a boundary resend would meet the same rule |
| either kind: the entity unavailable, or of a wrong unit, domain or range, before the write is due | True | yes, by the approved design (section 2, item 2: an unreadable entity leaves the flag clear, so healthy topics are not re-published). See the open point below |
| `off_restore._land`: the target takes no call, or the write raises or is refused | False, still armed | no |
| `off_restore._restore_baseline`: no writer left | False, dropped with a warning | no |
| `pump_arbiter._write`: nothing to write, or unchanged | True | nothing is owed |
| `pump_arbiter._write`: unavailable | True for a step, False for a release | no: a step records no write, so the next tick tries again |
| `pump_arbiter._write`: held back | False while `held.retry` names the slot | no |
| `pump_arbiter._write`: the call raises | False | no |
| `switch_supply`: the arm refuses, or the call raises | nothing: it answers None | no: no write is noted, and the next cycle writes again |
| `DisinfectionSwitch._write`: unreadable, raised, or not read back | False | no |
| `pump_mode.write_mode`: option not offered, or the call raises | False | no |
| `_command_frequency`: raised, or rate-limited off target | True, still owed | no |
| `_command_frequency`, `_command_valve_target`: unavailable, or the arm refuses | False, nothing owed this minute | no: `commanded` is recorded only after a send, so the next step's tail sends it (approved design, item 6) |
| `_command_valve_target`: `valve.problem` set | True, still owed | no |

Open point for the orchestrator, not changed because the approved design decides it: an entity already unavailable when `publish` starts, and back before the next step boundary, is not written there. Measured for both kinds: `publish` answers True, the boundary sends 0, the next cycle sends 1.

### Each supported setup

The changed code reads the configured outputs, never the tank layout, so a cell differs only where an output does.

| Setup | Behaviour | Pinned by |
|---|---|---|
| no DHW | no disinfection switch and no hot-water row to release; the other writers as below | `features_actuation.py`, the unowned-switch null control of `#4412` |
| one zone | the valve kind `flow` is refused before any write and owes no retry; supply, frequency and displace hand back | `features_actuation.py` `#4409` refusals; `features_cycle.py` `#4398` |
| several zones | as one zone, and a valve write that fails is retried on the minute tick | `features_actuation.py` `#4409` valve checks |
| combi tank, separate tanks | same writers and same releases: no changed line reads the layout | not a differing cell |
| hybrid | the pump's outputs hand back as above; the second source is not commanded by this code | not a differing cell |
| no heat-curve output, or a state topic alone | nothing published, attributes `None`, displace sensor unavailable, read-back sensor kept | `features_actuation.py` `#4589` checks |
| offset entity, stored entity, MQTT topics | each handed back on a stale plan, each retried after a failed send | `features_actuation.py` `#4399`; `features_plan.py` `#4406`; `features_model.py` `#4407`, `#4744` |

### Routed here or on, not built

- `circulation.command` still logs each failed write and answers nothing, so `_async_step_tail` cannot retry it: that file belongs to `R12-SEAM-actuation-lifecycle` (approved design, item dr-9). Carry: dismissed: already routed to that group by the approved design; the round-12 roster it stands on is not on a branch this audit reads
- `D1-s3-73`, `D16-s3-05`, `D1-s2-08`, `D1-s3-78`, `D16-s3-03`, `D16-s3-04`: routed to this group by plan revision 11 and not built. Origin holds their id, class and severity (the round-12 plan's register at `56aaa3b951`) and no claim, evidence or harness, on any `r12`, `r12pre`, `design` or `dispatch` ref; round 11 reuses two of the ids for other findings. Whether each is live at main is therefore unmeasured: they need the finders' reports first. #4765 and #3749 stay open for the three of their class. Carry: dismissed: not dropped, the round-12 plan already lists all six as carries of `R12-SEAM-actuation-release`, and that roster is not on a branch this audit reads

### Alternatives refused

- `#4744`, setting the flag ahead of the arm and clearing it on a landed send: every exit would be covered by construction, but a second publish overlapping the first reads and clears the flag while the first is still armed, and the first then answers True for a failed send.
- `#4400`, closing an eagerly built coroutine: it guesses entity against topic from a dot in the name.
- `#4406`, a three-valued return from the arms: it breaks their bool callers. Reading the failure latch instead republishes healthy topics after W1 clears it.
- `#4409`, re-running the publish from `step_pending`: it spins every minute under a fault hold.
- `#4589`, deleting the attribute keys: they are public and templates read them.
- Recording the two new `P11` seams and the new `N-silent-zero` seam in `class_ratchet.json`: the first two were a real gap, closed above, and the third a None that meant "go".

## Head

dc5608aab3a633bf344a6173f788a27f3424ea1b

The authored head on top of `a1f7a189d92bab067bd0b42a51561971c582be04`, the batch below merged into this pull request's `dd75ca236c`. `git merge-tree --write-tree origin/main HEAD` against `origin/main` `0c3dbf01df4c96445c0673eb0ad8d3046bab4b8d` exits 0, 2026-12-23T14:17:10Z.

## Mutation proof

`tools/audit/seat/mutant_run.py --probe --diff a1f7a189...HEAD --mutant <key> --cmd <check>`, this round, the self-test for `product_reads.py` and `tests/features_actuation.py` for the rest:

```text
PROOF custom_components/heatpump_optimizer/pump_arbiter.py:1652 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/pump_arbiter.py:2016 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/arbiter_record.py:143 STMT_DEL: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF tools/audit/product_reads.py:59 LINE_REVERT: killed by tools/audit/product_reads.py, which the diff changed; green on the head and on an inert edit
```

By hand over a copy of the head, #4874's enumerator: `_actuate_plan` assigning `step_pending` again reads `P11` 20 against 19, and both failure handlers calling `log_latch.log_held` again read `N-swallowed-failure` 56 against 54.

By hand, `heat_curve.py`'s day-budget `return False` deleted: 1 of 411 of `tests/features_model.py` fails, the new budget check.

The earlier rounds, keyed to the lines of the head each names:

`tools/audit/seat/mutant_run.py --probe --diff origin/main...HEAD --mutant <key> --cmd 'python3 tests/features_model.py'`, the lines this round edits:

```text
PROOF custom_components/heatpump_optimizer/heat_curve.py:439 GUARD_OFF: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/heat_curve.py:440 CONST_SWAP: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/heat_curve.py:632 CONST_SWAP: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/heat_curve.py:633 RETURN_DEL: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
```

By hand, `stale=True` deleted from the entity's registration: 2 of `tests/features_actuation.py`'s checks fail, the offset kind's and the stored kind's.

By hand, each over a copy of the head, `tests/features_model.py`'s failing checks: the offset kind's flag line deleted, 1; the stored kind's, 1; the stored kind's second reading dropped, 2; a comment edit (null), 0.

The rest of the diff, at `eb351f6d71` and keyed to its lines; those lines and the checks that kill them are unchanged since:

```text
PROOF custom_components/heatpump_optimizer/pump_arbiter.py:1648 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/pump_arbiter.py:2012 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/pump_arbiter.py:1633 GUARD_OFF: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/pump_mode.py:381 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/disinfection.py:204 GUARD_OFF: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/disinfection.py:218 CALL_DEL: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/off_restore.py:356 GUARD_OFF: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/heat_curve.py:385 CONST_SWAP: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/heat_curve.py:388 CONST_SWAP: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/heat_curve.py:391 GUARD_OFF: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/heat_curve.py:392 CMP_BOUND: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/heat_curve.py:394 CMP_BOUND: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/heat_curve.py:430 GUARD_OFF: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/heat_curve.py:454 GUARD_OFF: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/heat_curve.py:635 GUARD_OFF: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:6059 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:6732 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:7546 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:7548 RETURN_DEL: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:7555 RETURN_DEL: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:7568 RETURN_DEL: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:7580 RETURN_DEL: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:10578 RETURN_DEL: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/heat_curve.py:170 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/heat_curve.py:197 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/heat_curve.py:194 RETURN_DEL: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/heat_curve.py:326 RETURN_DEL: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/off_restore.py:341 RETURN_DEL: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/pump_arbiter.py:1631 GUARD_OFF: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/sensor.py:962 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:5986 CONST_SWAP: killed by tests/features_cycle.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:6004 CONST_SWAP: killed by tests/features_cycle.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:6046 GUARD_OFF: killed by tests/features_cycle.py, which the diff changed; green on the head and on an inert edit
```

Applied by hand to the same checks, each reds one or more: either displace consumer without `stale=True`; `sent = True` for `sent and not failed`; dropping `not commanded(config)`, or the off-with-no-topic half; the tail's answer discarded in `_actuate_plan`; `valve_pending` dropped; `climate.py` with `has_curve = True`; the action sensor without its gate; the displace sensor on `ECL110_TOPIC_SLOTS`; and, for the boolean operators under `## Unpinned sites`, the operator swapped.

## Null control

This round, over a scratch copy of the head, `tests/features_actuation.py`:

- the valve's `delivers_to` guard removed: 1 of 225 fails, the unavailable-valve check; `run_tail` not keeping the answer: 2 of 225; an inert edit: 0.
- the head's tests over `a1f7a189d9`'s production code: 0 of 225 fail, as stated under the architect's round.
- the class counts at both ends are under `## Figures`; `origin/main` is their control.

The earlier rounds:

The head's tests over main's production code (`7aaeca63f4`):

- `tests/features_cycle.py`: the read-failure, price-latch and once-per-cycle checks fail, the supply switch, frequency and valve left at off, 45 and 18; it then stops at `_async_hand_back`, which main does not have. The fresh-plan and released-entry controls pass.
- `tests/features_actuation.py`: 15 of 223 fail. The available-entity, unowned-switch and accepting-write controls pass. One of the 15, the valve write's refusals, fails there only on the answer: main writes the same values and answers None.
- `tests/features_model.py` over the merge base's production code (`c2f41ca8ac`), with `NOT_HELD_RETRY_S` supplied, which it does not have, and nothing else changed: 13 of 347 fail, the 10 of the first round and this round's 3.
- `tests/features_model.py` over the reviewed head's production code (`28028f372e`): 2 of 347 fail, the two kinds' `publish` checks; the raising-call control passes.
- `tests/features_plan.py`, the `#4406` boundary check: fails, the failed arm's value never resent.

## Figures

This round, `python3 tools/audit/classes/ratchet.py --class <id>`, the last two rows with #4874's `n_swallowed_failure.py` (`0279b5fcaf`) laid over each tree:

| class | recorded | `origin/main` `3938f8d7d1` | base `a1f7a189d9` | head |
|---|---|---|---|---|
| `P11` | 19 | 19 | 20 | 19 |
| `N-swallowed-failure`, the tree's own enumerator | 54 | 56 | 58 | 56 |
| `N-swallowed-failure`, #4874's | 54 | 54 | 56 | 54 |

- Sites this diff adds with no ledger row, against `8eddad6c23`: 36 at the base, 37 once `run_tail` is added, 0 at the head. 19 rows are the kills CI measured (`894f82355f`), 18 were measured here with `mutation_table.py --pin-killed --base 8eddad6c2393cb122a28d68a87776ccbd1f54b7b`; the eighteenth is `run_tail`'s own line.
- `heat_curve.py:630 RETURN_DEL`, killed until now by `tests/features.py` alone, has a check of its own in `tests/features_model.py`: a day's budget of one refuses the write, a budget of two sends it.
- `tests/dst_checks.py`, which `tests/features.py` drives, raises `AttributeError` at `a1f7a189d9` and not at `origin/main`: `_leased` reads `inp.mode` since `b752b2b4e0` (#4452), and the lease check's stub came from another branch of the batch. Not this diff's defect; the stub now carries `mode` and `action`. The batch below still holds it.
- `tests/features_actuation.py`: 225 of 225 pass. `tests/features_model.py`: 411 of 411. `tests/features_cycle.py`: 9 of 9. `tests/dst_checks.py`: 161 of 161. `tools/audit/product_reads.py --self-test`: 87 arms.
- `tests/features.py`: 6487 of 6487 pass. `tests/card.mjs` and `tests/card_drift.mjs`: pass.
- `tests/entities.py` (3272 checks), `tests/structure.py` and `dev/audit/harnesses/features_freeze.py --check`: pass.
- Both claim files, `VERSION`, the manifest and the release notes are byte-identical to `a1f7a189d9`'s. `tests/golden/claimed_drift.txt` differs from `origin/main` by the claims of the batch below; this pull request claims nothing.
- `GOLDEN_MODE=drift` `tests/golden.py` (57 scenarios) and `tests/env_drift.py` against the merge base `11aa1bc382`: no unclaimed drift, no stale fixture. `tests/features_surface.py`: 863 of 863. `tests/doc_claims.py`: 478 of 478.

The earlier rounds, each at the head it names:

The reviewer's `$EXPORT/ev/probe_publish_dropout.py` (ref `probe/rev-4854-10589410`, sha1 `1b2ea2d651549ae59e7937527b215ab9169c7795`), unmodified, `publish`'s answers and the sends at the next boundary, `28028f372e` then this head:

| arm | before | now |
|---|---|---|
| offset, drop-out | [False, True], 1 | [False, True], 1 |
| stored, drop-out | [True], 0 | [False, True], 1 |
| both kinds, no drop-out (null) | [True], 0 | [True], 0 |
| offset, the call raises | [False, True], 1 | [False, True], 1 |
| stored, the call raises | [False, True], 0 | [False, True], 0 |
| both kinds, the arm refuses (`tests/features_model.py`) | [True], 0 | [False, True], 1 |

The class rule of `#4499`, `#4400`, `#4409` and `#4589`, each command run at this head:

`python3 tools/audit/enumerate.py d1-excepts`: 270 rows. Of them 251 (180 narrow, 71 broad) hold no service, set-point, restore or publish call in their `try` body, read by an AST walk for the writers' names, and are no seam of this class. The other 19:

| Row | Disposition |
|---|---|
| `publish_ecl110_topics` (2), `pump_arbiter._write`, `switch_supply`, `DisinfectionSwitch._write`, `_command_frequency`, `write_mode` | closed in this diff (`#4499`): each logs through `log_latch.log_held` |
| `heat_curve._send`, `off_restore._land`, `off_restore._restore_key` | already guarded: each logged through `log_held` at the merge base |
| `_valve_write_problem` | already guarded: it returns the reason and `_command_valve_target` latches it |
| `circulation.command` | distinct finding, routed to `R12-SEAM-actuation-lifecycle` (dr-9) |
| `climate._async_publish_displace_from_current_action` | not a per-cycle seam: it runs once per mode change a person makes |
| `_fetch_weather_forecast`, `async_answer_from_ai_task` (2) | not an actuator: a forecast read and an assistant query |
| `_run_in_process` (3) | not an actuator: a write to the solver's pipe |

`git grep -n 'services\.async_call' -- 'custom_components/heatpump_optimizer/*.py'`: 13 lines.

| Line's function | Disposition |
|---|---|
| `publish_ecl110_topics` (2), `pump_arbiter._write`, `pump_arbiter._send_supply`, `write_mode`, `_command_frequency` | closed in this diff (`#4400`, `#4409`, `#4499`) |
| `inputs.write_setpoint` | the shared sender: its callers `heat_curve._send`, `pump_arbiter._write`, `_valve_write_problem` and `off_restore` settle the answer as listed above; the repair flow's call raises to the person who pressed it |
| `circulation._send` | distinct finding, dr-9 as above |
| `_fetch_weather_forecast`, `async_answer_from_ai_task` | not an actuator |
| `coordinator.py` (2) and `disinfection.py` (1) hand the bound method to `DisinfectionSwitch._write` or describe it | closed in this diff (`#4412`, `#4499`) |

`git grep -n 'register_consumer\|register_release' -- 'custom_components/heatpump_optimizer/*.py'`: 11 lines, of which 4 in `off_restore.py` are the two definitions and their docstring.

| Registration | Disposition |
|---|---|
| `heat_curve.CONSUMER`, `heat_curve.MQTT_CONSUMER` | closed in this diff: `stale=True` (`#4399`) |
| `pump_arbiter.SUPPLY`, `number_restore` (frequency, valve), `circulation` `SPACE` | already guarded: `stale=True` at the merge base |
| `circulation` `DHW` | no seam: it follows the hot-water windows, not the plan |
| `pump_arbiter.CONSUMER`, `pump_arbiter.ROW` | no seam on a stale plan: the space set-point and the row follow the mode; both releases stay armed on an unavailable entity (`#4400`) |

`python3 tools/audit/enumerate.py d12-cells`: 242 cells.

| Key | Cells | Disposition |
|---|---|---|
| `CONF_HEAT_CURVE_DISPLACE_ENTITY`, `heat_curve_target_kind` | 4 | closed in this diff: `features_model.py` `#4407`, `#4744` drive both kinds, `features_actuation.py` `#4589` drives absent |
| `CONF_COMPRESSOR_FREQ_ENTITY` | 2 | closed in this diff: `features_actuation.py` `#4409`; absent returns before any write |
| `CONF_MIXING_VALVE_WRITE_ENTITY`, `mixing_valve_mode`, `two_zone_mode`, `valve_write_target` | 11 | closed in this diff: `features_actuation.py` `#4409` valve checks; only `smart_write` with an entity writes, and `flow` without two zones is refused |
| `CONF_DHW_DISINFECTION_SWITCH_ENTITY` | 2 | closed in this diff: `features_actuation.py` `#4412`, `#4499`; absent owns no switch |
| `CONF_HEAT_PUMP_SWITCH_ENTITY` | 2 | closed in this diff: `features_cycle.py` `#4398` hands the supply switch back; absent registers no restore |
| `operation_mode` | 5 | closed in this diff for `off` (`publish` with no topic, `#4589`); the other modes take one write path |
| `CONF_DHW_SETPOINT_ENTITY`, `CONF_HEAT_PUMP_MODE_ENTITY`, `CONF_SPACE_SETPOINT_ENTITY` | 6 | closed in this diff: `pump_arbiter._write` and `pump_mode.write_mode`, `features_actuation.py` `#4400`, `#4499` |
| every other cell | 210 | no actuator writer this diff changes reads its key: the tank layout, the models, the prices and the display units decide what the plan asks for, not how a write lands |


- `PYTHONPATH=tests/hastub python3 tests/features_cycle.py`: 9 of 9 pass.
- `PYTHONPATH=tests/hastub python3 tests/features_actuation.py`: 223 of 223 pass.
- `PYTHONPATH=tests/hastub python3 tests/features_model.py`: 347 of 347 pass.
- `PYTHONPATH=tests/hastub python3 tests/features_plan.py`: 365 of 365 pass.
- `python3 tools/audit/classes/ratchet.py`: every class at its recorded count; `P11` and `N-silent-zero` equal main's.
- `python3 tests/structure.py`: the ratchet passes, no metric above its record.
- `python3 dev/audit/harnesses/features_freeze.py --check`: no refusal, with this round's checks in `features_model.py`.
- `GOLDEN_MODE=drift python3 tests/env_drift.py` and `GOLDEN_MODE=drift python3 tests/golden.py`: no stale fixture, so nothing is claimed.
- `python3 tests/arch_score.py`, the calibration of the score, was stopped here unfinished and is left to CI.
- `PYTHONPATH=tests/hastub python3 tests/features.py`: 6488 of 6488 pass.
- `PYTHONPATH=tests/hastub python3 tests/entities.py`: 3254 of 3254 pass.
- `entities.py`, `features_actuation.py`, `class_ratchet.py`, `structure.py` and the freeze check ran at the head. `features.py`, `features_cycle.py`, `features_plan.py` and `features_model.py` ran at `f8cf548c10`, the last commit to change production code; those after it change `tests/mutation_ledger/` and one check of `features_actuation.py`.
- Also passing at `f8cf548c10`: `features_surface.py`, `features_inputs.py`, `features_dhw.py`, `typing_ruler.py`, `finite_boundary.py`, `config_flow_steps.py`, `deployment_shape.py`, `guard_pins.py`, `block_duty.py`, `edge.py`, `validate.py`.
- Receipt of `tools/pr/prepr.sh`, scoped (`PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`, the code steps read as skipped): `PRE-PR: 1099650a21352daee9302ad1cdb0f597da7fa611 0000000000000000000 rc=0 elapsed=186s`.

The finders' harnesses, main against `7c803c888e`, whose later production commit changes `heat_curve.py`'s drop-out guard and `_decide` alone; the five harnesses that drive that file (`b_stale_displace`, `restore_matrix`, `m3_retry`, `m3_resolve`, `w3_latch`) read the same again at this head. Each is unmodified and run from an export; `$EXPORT` is the ref named, under `r12pre/find/`.

- `#4398` `$EXPORT/harnesses/c_values.py` (`D16-k1`, sha1 `77b6e4ecca3b73d151f8a389c7cac6e57c1a89f6`): `update_fail_stale_baseline_miss` 2 -> 0, `price_raise_stale_baseline_miss` 2 -> 0. `solve_fail_runout_baseline_miss` stays 2: its header calls that synthetic plan unreachable in production.
- `#4398` `$EXPORT/harnesses/m5a/failed_cycle_no_handback.py` (`D16-k3`, sha1 `46d499d67cf9de80da29a82b90544f22ea179731`): `price_failed_cycle_handbacks` 0 -> 1, `update_failed_cycle_handbacks` 0 -> 1, null 0 at both.
- `#4399` `$EXPORT/harnesses/b_stale_displace.py` (`D16-k1`, sha1 `23ac8378ff66d4540f0cb4e3488452dd5114e108`): `displaced_after_letgo` 12 -> 0, nulls 0.
- `D6-s6-02` (`#4399`) `$EXPORT/harnesses/s6lead/v_stale.py` (`fe0be59819` on `handoff/audit-r12-verify-d6-late`, sha1 `6abd672f02a160a821f98d713ac95a88b2fc9581`), whole cycles, `origin/main` `d61fb33c08` against this head: `displaced_at_end_stale` 3 of 3 -> 0 of 3; `displaced_at_end_off` 0 at both; a plan never stale keeps its displace, 3 at both.
- `#4399`, `#4400`, `#4412` `$EXPORT/harnesses/m6/restore_matrix.py` (`D16-k3`, sha1 `1cda1aa17637acc944e63ec52a28b132363fdcf1`): `heatcurve_unrestored` 3 -> 0, `unavailable_letgo_lost` 3 -> 0, `unavailable_unload_freq_after_off` 45 -> 70 Hz against a baseline of 70, `disinfection_off_writes` 2 -> 1.
- `#4406`, `#4409` `$EXPORT/dev/audit/rounds/round12pre/D16/k2/m3_retry.py` (`D16-k2`, sha1 `2fab0776426c0a276b710125f590e7374a8cad24`): stale minutes for the displace entity and topic 45 -> 15, for valve and frequency 15 -> 1.
- `#4409` `$EXPORT/dev/audit/rounds/round12pre/D16/k2/m3_resolve.py` (`D16-k2`, sha1 `211a6351b46316fbcaed326674cd5e65c16539ba`): `freq_stale_minutes` 11 -> 2.
- `#4407` `$EXPORT/harnesses/m5b/w3_latch.py` (`D16-k3`, sha1 `3e0b51e9968956160b9d99b40a75a58f028dd4aa`): `offset_writes_after_latch` 0 -> 1 and `persistent_writes_after_latch` 0 -> 1, each reading then at its target.
- `#4499` `$EXPORT/dev/audit/rounds/round12pre/D1/k3/ex3/actuator_write_log_flood.py` (`D1-k3`, sha1 `90e1b494c627aa77263f8f99cda273f12b578cee`): loud records 12 -> 2 (one per topic), 6 -> 1, 6 -> 1, control 0.
- `#4499` `$EXPORT/dev/audit/rounds/round12pre/D1/k3/ex2/disinfection_warn_flood.py` (`D1-k3`, sha1 `c0679938315a6297bbb86df048dab6ef1a8a500e`): warnings 96 -> 1 raised, 96 -> 1 not read back, null 0.
- `#4589` `$EXPORT/dev/audit/rounds/round12/D12/k3_B_ecl_attrs.py` (`D12-k3`, sha1 `c8e4896037f46149ad357038970a66b6b87c5649`): `fabricated_fields` 6 -> 0.
- `#4589` `$EXPORT/m2_setup.py` (`D12-k2`, sha1 `d2375b0d30f939c59486ba73aab0c47849fdca3d`) runs at neither end: it reads a `PLATFORMS` constant main no longer has. The check above replaces it.

## Architecture score

`Architecture score: dS -0.0057 WORSENS (inadmissible: coord_footprint 2514->2524)` for this pull request's own diff (`python3 tools/audit/archscore/score.py --diff 8eddad6c2393cb122a28d68a87776ccbd1f54b7b`, the batch below it). This round alone improves it: `--diff a1f7a189d92bab067bd0b42a51561971c582be04` reads `dS +0.0006 IMPROVES`, coord_footprint 2525 -> 2524, from `step_pending` having one writer, outside the coordinator.

The ten added statements are the new outcomes themselves: a release to an absent entity answers "still owed", a failed cycle hands back, a failed frequency or valve write is reported to the tick, and each log latch clears on recovery. The three sites sit in `coordinator.py` and `pump_arbiter.py` because those own the actuation and its retry; moving them out would need the owner's state passed back in. No budget is raised: `python3 tests/structure.py` passes with every recorded metric at or below its record.

## Red checks

`tests / class_ratchet`: red at `a1f7a189d9` on `P11` and `N-swallowed-failure`, repaired here. The tree's own enumerator still reads `N-swallowed-failure` 56 against 54 at this head and at `origin/main` alike: #4874's enumerator is its repair, and with it this head reads 54. `python3 tools/audit/classes/ratchet.py --class <id>` is the cheaper detector, it exists, and it answers in under a minute.

`tests / product_reads`: `--self-test` red at `a1f7a189d9` for the two modules missing from `HOLD_MODULES`, repaired here; that self-test is the cheaper detector, it exists, and it answers in seconds.

`tests / briefs`: `policy_lint.mjs --pr-body` finds it red on an earlier commit of this branch's history, which now holds the batch below. It is green at `dd75ca236c`, and at this head `node tools/policy/brief_lint.mjs` reads 0 errors across 46 files; that linter is the cheaper detector, it exists, and it answers in minutes.

`tests / typing`: read red the same way, on an earlier commit of that history. At this head `python3 tests/typing_ruler.py` passes with the pinned mypy census run; it is the cheaper detector, it exists, and it answers in minutes.

The earlier rounds' reds, each at the head it names; the `tests / mutation` entry's sites are now pinned:

`gate`: red at `28028f372e` because the runs beside it were still being judged, which is all its log names; `tests / mutation` and `tests / closures` below are the reds it waits on. The stand-in run of the scoped suite at that commit was red on `tests/stress.py` and `tests/harness_headers.py`, both CPU-cost bounds; the second passed alone. No cheaper detector exists for a cost bound than the run that measures it.

`tests / closures`: `UNDER-SCOPED` at `28028f372e` for `tests/features_actuation.py` (4 files), `tests/features_cycle.py` (1) and `tests/features_model.py` (1). `closures-autofix` owns the repair and was queued when this was written, so it is not duplicated here. The cheaper detector exists: `./tests/derive_closures.sh --single <script>` on each touched script.

The stress sweep (`tests/stress.py`): 68.90x in the gate and 76.60x alone against the 68.54x budget at `28028f372e`, on a shared cloud box (the stand-in run's record, on ref `probe/rev-4854-10589410`). Its recorded closure in `tests/closures.json` holds one file of this diff, `pump_mode.py`, whose change replaces a failed write's log call with `log_held`; no solver file is touched. The control, on ref `probe/r12-stress-main` (`fcfc63be6d`), one pass per tree on one four-core cloud box: main at this branch's merge base `c2f41ca8ac` reads 70.00x, main at `a1e6856484` 72.11x, `28028f372e` 70.97x, each over the budget. The head reads inside main's own range, so the red is the box's; the record itself says one pass is not a stable verdict.

`tests / mutation`: the sites under `## Unpinned sites` have no ledger row yet, and `mutation-autofix` pins each once the pull request is open. `python3 tools/pr/ci_predict.py --base origin/main --only mutation` is the cheaper detector, it exists, and it answers in about a minute; it found the 15 pins this diff made stale, which are deleted here.

`tests / class_ratchet`: red on this branch's own run before the handoff (`P11` and `N-silent-zero` above their counts), repaired in `f31ab27868`; `python3 tools/audit/classes/ratchet.py` is the cheaper detector, it exists, and it runs in minutes.

`tests / features`: three checks red on this branch's own runs before the handoff, the three named under `### What changes`. `tools/audit/seat/features_block.py` on that block is the cheaper detector, it exists, and it answers in seconds.

`tests / entities`, the `tests/features.py` freeze check: red on this branch's own run before the handoff, a section placed in a seam script that is not its home. Repaired by moving it to `tests/features_actuation.py`, `_rb_coord` shared from `tests/plants.py`. `python3 dev/audit/harnesses/features_freeze.py --check` is the cheaper detector, it exists, and it answers in seconds.

## Unpinned sites

None of this pull request's own: every site it adds against the batch below it (`8eddad6c23`) has a row in `tests/mutation_ledger/`. `python3 tools/pr/ci_predict.py --base origin/main` also lists 148 sites of the pull requests below it in the batch, on lines this diff does not touch; each is that pull request's to pin.

- `custom_components/heatpump_optimizer/battery.py:39 CMP_BOUND`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/battery.py:39 GUARD_OFF`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/battery.py:41 CLAMP_DROP`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/battery.py:41 RETURN_DEL`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/battery.py:73 RETURN_DEL`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/battery.py:392 CLAMP_DROP`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/config_flow.py:4009 RETURN_DEL`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/coordinator.py:1249 BOOLOP`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/coordinator.py:1249 GUARD_OFF`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/coordinator.py:5149 CLAMP_DROP`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/coordinator.py:9065 CLAMP_DROP`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/cop_law.py:135 CMP_BOUND`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/cop_law.py:135 RETURN_DEL`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/cop_law.py:141 CLAMP_DROP`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/cop_law.py:141 CMP_BOUND`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/cop_law.py:141 RETURN_DEL`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/cop_law.py:147 CLAMP_DROP`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/cop_law.py:147 CMP_BOUND`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/cop_law.py:147 RETURN_DEL`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/cop_law.py:163 CMP_BOUND`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/cop_law.py:163 GUARD_OFF`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/dhw_charges.py:189 RETURN_DEL`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/heat_price.py:85 RETURN_DEL`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/heat_price.py:99 BOOLOP`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/heat_price.py:99 CMP_BOUND*2`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/heat_price.py:101 RETURN_DEL`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/optimizer.py:258 BOOLOP`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/optimizer.py:258 GUARD_OFF`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/optimizer.py:263 GUARD_OFF`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/optimizer.py:265 RETURN_DEL`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/optimizer.py:365 RETURN_DEL`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/optimizer.py:397 BOOLOP`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/optimizer.py:397 GUARD_OFF`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/optimizer.py:400 RETURN_DEL`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/optimizer.py:1203 RETURN_DEL`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/optimizer.py:1374 CLAMP_DROP`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/optimizer.py:2003 BOOLOP`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/optimizer.py:2003 GUARD_OFF`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/optimizer.py:2005 RETURN_DEL`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/optimizer.py:2023 RETURN_DEL`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/optimizer.py:2387 CLAMP_DROP`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/optimizer.py:2387 RETURN_DEL`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/optimizer.py:3662 RETURN_DEL`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/optimizer.py:3671 RETURN_DEL`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/optimizer.py:3738 CLAMP_DROP*2`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/optimizer.py:3739 RETURN_DEL`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/optimizer.py:3742 CLAMP_DROP`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/optimizer.py:3887 CLAMP_DROP*2`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/optimizer.py:5311 RETURN_DEL`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/optimizer.py:5614 CLAMP_DROP`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/optimizer.py:6295 CLAMP_DROP`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/optimizer.py:6295 RETURN_DEL`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/optimizer.py:6498 CLAMP_DROP`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/scenario_savings.py:443 CLAMP_DROP*2`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/scenario_savings.py:443 RETURN_DEL`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/sensor.py:1411 RETURN_DEL`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/sysid.py:386 RETURN_DEL`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/sysid.py:390 RETURN_DEL`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/sysid.py:2073 CLAMP_DROP`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/sysid.py:2170 CLAMP_DROP`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:1234 BOOLOP`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:1234 GUARD_OFF`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:1237 GUARD_OFF`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:1239 RETURN_DEL`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:1394 BOOLOP`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:1394 RETURN_DEL`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:1450 RETURN_DEL`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:1464 RETURN_DEL`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:1494 GUARD_OFF`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:1497 BOOLOP`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:1497 RETURN_DEL`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:1509 BOOLOP`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:1641 RETURN_DEL`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:1646 RETURN_DEL`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:1695 BOOLOP`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:1696 GUARD_OFF`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:1698 RETURN_DEL`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:1708 BOOLOP`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:1708 RETURN_DEL`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:1855 GUARD_OFF`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:1857 CMP_BOUND*2`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:1857 GUARD_OFF`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:1859 CLAMP_DROP`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:1860 CLAMP_DROP*2`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:1860 RETURN_DEL`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:2086 RETURN_DEL`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:2236 RETURN_DEL`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:2248 RETURN_DEL`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:2588 GUARD_OFF`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:2591 RETURN_DEL`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:2604 RETURN_DEL`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:2637 GUARD_OFF`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:2638 CLAMP_DROP`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:2638 CMP_BOUND`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:2639 RETURN_DEL`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:2654 BOOLOP`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:2655 RETURN_DEL`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:2689 CLAMP_DROP`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:2689 RETURN_DEL`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:2699 CLAMP_DROP`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:2699 RETURN_DEL`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:2706 RETURN_DEL`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:2714 CLAMP_DROP*2`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:2715 RETURN_DEL`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:2732 GUARD_OFF`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:2734 GUARD_OFF`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:2736 RETURN_DEL`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:2744 RETURN_DEL`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:2766 GUARD_OFF`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:2769 CMP_BOUND*2`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:2769 GUARD_OFF`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:2771 RETURN_DEL`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:3832 GUARD_OFF`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:4006 CLAMP_DROP*2`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:4144 CMP_BOUND`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:4144 GUARD_OFF`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:4149 CMP_BOUND`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:4300 GUARD_OFF`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:4312 CMP_BOUND`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:4312 RETURN_DEL`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:4538 GUARD_OFF`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:4548 CLAMP_DROP`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:4563 CMP_BOUND`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:4588 CLAMP_DROP`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:4588 CMP_BOUND`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:4588 GUARD_OFF`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:4636 BOOLOP`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:4636 CMP_BOUND`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:4636 GUARD_OFF`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/thermal_model.py:4670 GUARD_OFF`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/topology.py:1623 RETURN_DEL`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/valve_store.py:38 RETURN_DEL`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/valve_store.py:44 RETURN_DEL`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/valve_store.py:52 CLAMP_DROP*2`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/valve_store.py:54 CLAMP_DROP*3`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/valve_store.py:54 RETURN_DEL`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/valve_store.py:65 CLAMP_DROP*2`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/valve_store.py:66 CLAMP_DROP`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/valve_store.py:66 RETURN_DEL`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/valve_store.py:194 CLAMP_DROP`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/valve_store.py:196 CLAMP_DROP`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/valve_store.py:197 CLAMP_DROP`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/valve_store.py:198 RETURN_DEL`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/valve_store.py:211 CMP_BOUND*2`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/valve_store.py:212 CMP_BOUND`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/valve_store.py:212 RETURN_DEL`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/wood_fuel.py:302 RETURN_DEL`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it
- `custom_components/heatpump_optimizer/wood_fuel.py:340 RETURN_DEL`: added by the batch below `8eddad6c23`, not by this diff; pinned by `mutation-autofix` on the pull request that adds it

## Forward-carry

n/a: no destination file for this round is on main. The two items under `### Routed here or on, not built` are already listed on their groups in the round-12 plan at `56aaa3b951`.

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
