A write counts as landed only once its entity can take it, and every cycle that stops writing hands back what it took over. Implements the nine member issues of `R12-SEAM-actuation-release` on the approved design `design/r12-seam-actuation-release-r2` (`b756ba1997`), rebuilt on main `f9d635d981`, which holds the round-12 batch the earlier rebuild stood on. No code of #4859 or #4871 is in this diff.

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

- `dev/audit/config/scopes.json`: D5 seat `s10` takes `tools/release/**` from `s2`. Main alone holds `s2` at 4473 text units of 4500, and this diff's checks add 51, so the check refused it at 4524. The move puts `s2` at 4352 and `s10`, which holds the sibling `tools/{plan,policy,pr}/**`, at 3999. The limit stays 4500 and no comment is cut.

### The architect's round

- `N-swallowed-failure`: `pump_arbiter._write` and `switch_supply` call the imported `log_held` by name; the `log_latch` import is gone.
- `P11`: `_actuate_plan` no longer assigns `step_pending`. `ArbiterState.run_tail` (`arbiter_record.py`), beside the field, is its one writer, for the cycle and for `_step_writes`, which each wrote it before. `step_pending` is the tail's answer to "is a write still owed", never a write booked as landed: a check of `tests/features_actuation.py` drives a cycle at an unavailable valve, which books nothing, and the next tail sends the target once. That check passes on the old code too: the seam was the enumerator's reading of an unrelated earlier write, `_apply_action`, before the assignment, and the class ratchet is the check that failed first.
- `_step_writes` now stamps `step_cut` before its tail runs, not after. Both sit under `tail_lock`, and the tail reads no `step_cut`.
- `tools/audit/product_reads.py`: `HOLD_MODULES` names `disinfection` and `pump_mode`.
- `tests/mutation_ledger/`: every site this diff adds is pinned, see `## Unpinned sites`. The row of `_step_writes BOOLOP`, whose line `run_tail` replaced, is deleted.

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

The texts of these findings are now on origin, `design-input/r12-finding-texts` at `50a5698172`. They stay unbuilt here: this merge keeps the pull request's own production diff unchanged.

- `circulation.command` still logs each failed write and answers nothing, so `_async_step_tail` cannot retry it: that file belongs to `R12-SEAM-actuation-lifecycle` (approved design, item dr-9). Carry: dismissed: already routed to that group by the approved design; the round-12 roster it stands on is not on a branch this audit reads
- `D1-s3-73`, `D16-s3-05`, `D1-s2-08`, `D1-s3-78`, `D16-s3-03`, `D16-s3-04`: routed to this group by plan revision 11 and not built. Origin holds their id, class and severity (the round-12 plan's register at `56aaa3b951`) and no claim, evidence or harness, on any `r12`, `r12pre`, `design` or `dispatch` ref; round 11 reuses two of the ids for other findings. Whether each is live at main is therefore unmeasured: they need the finders' reports first. #4765 and #3749 stay open for the three of their class. Carry: dismissed: not dropped, the round-12 plan already lists all six as carries of `R12-SEAM-actuation-release`, and that roster is not on a branch this audit reads

### The rebuild, for the delta reviewer

This branch is main `f9d635d981` plus the seven code, test and ledger commits of `ae205e4972`, replayed one by one, plus the scopes commit. It answers the block at `190613f137`: none of `bd5117ce66` (the head of #4854), `bf91b888b9` (#4871), `8eddad6c23` (#4859) or `ae205e4972` is an ancestor of it (`git merge-base --is-ancestor <sha> HEAD`, rc 1 for each).

Compared per file, the added and removed lines of `git diff da7d20be5e ae205e4972` with those of `git diff f9d635d981 HEAD`:

- Production: no line differs. The nine files, less `coordinator.py`, are byte-identical to the reviewed tree; `coordinator.py` differs only by what main changed.
- `tests/features_actuation.py`: one blank line. Main and this group each appended a section at the end of the file, and both are kept.
- `tests/structure_budgets.json`: the same four metrics fall by the same amounts, `class_excess_loc` now 16325 -> 16313 since main lowered it by one; `in_function_copies` 10 -> 9, `max_class_loc` 7410 -> 7393, `module_excess_loc` 21469 -> 21450. None is raised.
- `dev/programme/delivery/4854.md` is left out: no seat writes a per-PR row, and it named #4854 as open.
- `dev/audit/config/scopes.json` is new, as above.

### Alternatives refused

- The scopes cap, cutting 24 or more comments from the new checks: they say what each check drives. Moving `tools/audit/archscore/**` or a feature script instead: a larger block, and `s10` already holds the sibling tools of `tools/release/**`.
- `#4744`, setting the flag ahead of the arm and clearing it on a landed send: every exit would be covered by construction, but a second publish overlapping the first reads and clears the flag while the first is still armed, and the first then answers True for a failed send.
- `#4400`, closing an eagerly built coroutine: it guesses entity against topic from a dot in the name.
- `#4406`, a three-valued return from the arms: it breaks their bool callers. Reading the failure latch instead republishes healthy topics after W1 clears it.
- `#4409`, re-running the publish from `step_pending`: it spins every minute under a fault hold.
- `#4589`, deleting the attribute keys: they are public and templates read them.
- Recording the two new `P11` seams and the new `N-silent-zero` seam in `class_ratchet.json`: the first two were a real gap, closed above, and the third a None that meant "go".

## Head

96442c21724227d5c84905636690d5a3038d10d1

Stacked on nothing: it merges origin/main `9f4fa043ef2479bdf117be9265ed451635d18163` (with #4872) into `060eeb51f211f38ce34d8a7bf873e29479023dd3`, needs no other open pull request and goes first. #4855 and #4809 follow it. This pull request replaces #4854.

`coordinator.py`, the `finally` of `_async_update_data`: #4872 clears `_refresh_task` below the awaited disinfection follower, so the handle stays set while that runs. The hand-back of `#4398` awaits too, so it goes above that line. The order is hand-back (when not actuated and not released), follower, `self._refresh_task = None` once, `take_trailing`. `tests/features_cycle.py` gains one check, `#4398 with #4548`, which reads the handle at each step.

The production patch id moves from `8c2437543ecef5d0` to `ccfdddbcb60f5196` (`git diff <base> <head> -- custom_components | git patch-id --stable`, base `f9d635d981` before, `9f4fa043ef` after). The added and removed lines are identical, 0 lines of difference between the two lists; only the context around them moved.

Structure rows on the merged tree, each below both parents: `class_excess_loc` 16294 (16313, main 16306), `max_class_loc` 7364 (7393, 7381), `module_excess_loc` 21433 (21450, 21452). `in_function_copies` is 9 (9, 10).

Class counts at this head: `python3 tests/class_ratchet.py` exits 0, `N-stale-step-actuation` 25 against 26, `N-staleness` 18 against 18.

What follows describes the head before this merge, `060eeb51f2`.

Every figure below without another head named is taken on this tree, against main `f9d635d981b8afb2b3c771f0dd48fb6ca77b8244`, on 2026-12-24. Main has since moved to `d46b45d398`; the two merge with no conflict, and `check_scopes.py` on that merged tree reads rc 0, D5 `s2` 4352 and `s10` 3999. The scoped gate ran on the same tree with the one file `dev/programme/delivery/4854.md` more, before that commit was dropped. This pull request replaces #4854.

## Mutation proof

At this head, the order of the `finally`, each mutant alone: `self._refresh_task = None` moved above the hand-back, and the hand-back moved below it. Both turn `#4398 with #4548` red, 1 of 10 in `tests/features_cycle.py`; unmutated, 10 of 10 pass.

`python3 tools/audit/seat/mutant_run.py --probe --diff origin/main...HEAD --mutant <key> --cmd <check>`, all taken on this tree (44 proofs):

```text
PROOF custom_components/heatpump_optimizer/arbiter_record.py:143 STMT_DEL: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:10558 RETURN_DEL: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:5991 CONST_SWAP: killed by tests/features_cycle.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:6009 CONST_SWAP: killed by tests/features_cycle.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:6049 GUARD_OFF: killed by tests/features_cycle.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:6062 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:6733 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:7547 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:7549 RETURN_DEL: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:7556 RETURN_DEL: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:7569 RETURN_DEL: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:7581 RETURN_DEL: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/disinfection.py:205 GUARD_OFF: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/disinfection.py:219 CALL_DEL: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/heat_curve.py:172 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/heat_curve.py:196 RETURN_DEL: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/heat_curve.py:199 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/heat_curve.py:328 RETURN_DEL: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/heat_curve.py:387 CONST_SWAP: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/heat_curve.py:390 CONST_SWAP: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/heat_curve.py:393 GUARD_OFF: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/heat_curve.py:394 CMP_BOUND: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/heat_curve.py:396 CMP_BOUND: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/heat_curve.py:432 GUARD_OFF: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/heat_curve.py:440 GUARD_OFF: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/heat_curve.py:441 CONST_SWAP: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/heat_curve.py:458 GUARD_OFF: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/heat_curve.py:633 CONST_SWAP: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/heat_curve.py:634 RETURN_DEL: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/heat_curve.py:639 GUARD_OFF: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/off_restore.py:341 RETURN_DEL: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/off_restore.py:356 GUARD_OFF: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF tools/audit/product_reads.py:61 LINE_REVERT: killed by tools/audit/product_reads.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/pump_arbiter.py:1631 GUARD_OFF: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/pump_arbiter.py:1633 GUARD_OFF: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/pump_arbiter.py:1648 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/pump_arbiter.py:2012 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/pump_mode.py:381 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/sensor.py:954 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:6009 LINE_REVERT: killed by tests/features_cycle.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:6060 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/heat_curve.py:332 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/off_restore.py:345 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/pump_mode.py:51 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
```

The other `LINE_REVERT` sites its `--list` draws leave `tests/features_actuation.py` green and change no behaviour: `arbiter_record.py:13` (a type-only import name, under `from __future__ import annotations`), `coordinator.py:6057` and `heat_curve.py:384` (docstrings), `heat_curve.py:383` and `off_restore.py:346` (annotations and parameter lines) and `coordinator.py:6061` (the same `tail_lock`, reached by its longer spelling).


At the earlier heads, on lines this rebuild leaves unchanged:

- Applied by hand to the same checks, each reds one or more: either displace consumer without `stale=True`; `sent = True` for `sent and not failed`; dropping `not commanded(config)`, or the off-with-no-topic half; the tail's answer discarded in `_actuate_plan`; `valve_pending` dropped; `climate.py` with `has_curve = True`; the action sensor without its gate; the displace sensor on `ECL110_TOPIC_SLOTS`; and, for the boolean operators under `## Unpinned sites`, the operator swapped.
- By hand, `heat_curve.py`'s day-budget `return False` deleted: 1 check of `tests/features_model.py` fails, the budget check.
- By hand over a copy of the head, #4874's enumerator: `_actuate_plan` assigning `step_pending` again reads `P11` 20 against 19, and both failure handlers calling `log_latch.log_held` again read `N-swallowed-failure` 56 against 54.

## Null control

This head's tests over main's production code (`git checkout origin/main -- custom_components` in a worktree of the head):

- `tests/features_actuation.py`: 16 of 227 fail. The available-entity, unowned-switch and accepting-write controls pass. One of the 16, the valve write's refusals, fails there only on the answer: the old code writes the same values and answers None.
- `tests/features_cycle.py`: the read-failure, price-latch and once-per-cycle checks fail; it then stops at `_async_hand_back`, which main does not have.
- `tests/features_plan.py`: 1 of 365 fails, the `#4406` boundary check.
- `tests/features_model.py`: it stops at `heat_curve.NOT_HELD_RETRY_S`, which main does not have; with that constant supplied and nothing else changed, 13 of 369 fail.
- The finders' harnesses under `## Figures` carry their own null arms, flat at both ends.

## Figures

At this head (`96442c2172`), 10 scripts:

- `python3 tests/arch_score.py`: exit 0, `ALL 280 ARCHITECTURE SCORE CHECKS PASSED`
- `python3 tests/boost_drift_replay.py`: exit 0, `ALL 46 BOOST DRIFT CHECKS PASSED`
- `python3 tests/class_ratchet.py`: exit 0, `RESULT classes=24 controls_run=21 void=2 failed=0`
- `python3 tests/entities.py`: exit 0, `ALL 3293 ENTITY CHECKS PASSED`
- `GOLDEN_MODE=drift python3 tests/env_drift.py --all 9f4fa043ef`: exit 0
- `python3 tests/features.py`: exit 0, `ALL 6487 FEATURE CHECKS PASSED`
- `python3 tests/features_inputs.py`: exit 0, `ALL 186 FEATURE CHECKS (inputs) PASSED`
- `python3 tests/features_plan.py`: exit 0, `ALL 378 FEATURE CHECKS (PLAN SEAM) PASSED`
- `python3 tests/finite_boundary.py`: exit 0, `ALL 153 FINITE BOUNDARY CHECKS PASSED`
- `python3 tests/golden.py`: exit 0
- `tests/stress.py` and `tests/harness_headers.py` are not run here: both bound CPU cost and need the machine to themselves. They are left to CI.
- The other scripts of the 40 `closure.py select --diff origin/main` names did not run at this head. They ran green on `b1ba6677b1`, this head with #4855 merged in; `stress.py` and `harness_headers.py` are left to CI.

At the earlier heads named under `## Head`:

The finders' harnesses, unmodified, each run from an export, main `f9d635d981` against this head. `$EXPORT` is the ref named, under `r12pre/find/`; the sha1 of each was checked before the run.

- `#4398` `$EXPORT/harnesses/c_values.py` (`D16-k1`, sha1 `77b6e4ecca3b73d151f8a389c7cac6e57c1a89f6`): `update_fail_stale_baseline_miss` 2 -> 0, `price_raise_stale_baseline_miss` 2 -> 0. `solve_fail_runout_baseline_miss` stays 2: its header calls that synthetic plan unreachable in production.
- `#4398` `$EXPORT/harnesses/m5a/failed_cycle_no_handback.py` (`D16-k3`, sha1 `46d499d67cf9de80da29a82b90544f22ea179731`): `price_failed_cycle_handbacks` 0 -> 1, `update_failed_cycle_handbacks` 0 -> 1, null 0 at both.
- `#4399` `$EXPORT/harnesses/b_stale_displace.py` (`D16-k1`, sha1 `23ac8378ff66d4540f0cb4e3488452dd5114e108`): `displaced_after_letgo` 12 -> 0, nulls 0.
- `D6-s6-02` (`#4399`) `$EXPORT/harnesses/s6lead/v_stale.py` (`fe0be59819` on `handoff/audit-r12-verify-d6-late`, sha1 `6abd672f02a160a821f98d713ac95a88b2fc9581`), whole cycles: `displaced_at_end_stale` 3 of 3 -> 0 of 3; `displaced_at_end_off` 0 at both; a plan never stale keeps its displace, 3 at both.
- `#4399`, `#4400`, `#4412` `$EXPORT/harnesses/m6/restore_matrix.py` (`D16-k3`, sha1 `1cda1aa17637acc944e63ec52a28b132363fdcf1`): `heatcurve_unrestored` 3 -> 0, `unavailable_letgo_lost` 3 -> 0, `unavailable_unload_freq_after_off` 45 -> 70 Hz against a baseline of 70, `disinfection_off_writes` 2 -> 1; each arm's `--null` reads its baseline at both ends.
- `#4406`, `#4409` `$EXPORT/dev/audit/rounds/round12pre/D16/k2/m3_retry.py` (`D16-k2`, sha1 `2fab0776426c0a276b710125f590e7374a8cad24`): stale minutes for the displace entity and topic 45 -> 15, for valve and frequency 15 -> 1; `--null` 0 at both.
- `#4409` `$EXPORT/dev/audit/rounds/round12pre/D16/k2/m3_resolve.py` (`D16-k2`, sha1 `211a6351b46316fbcaed326674cd5e65c16539ba`): `freq_stale_minutes` 11 -> 2; `--null` 0 at both.
- `#4407` `$EXPORT/harnesses/m5b/w3_latch.py` (`D16-k3`, sha1 `3e0b51e9968956160b9d99b40a75a58f028dd4aa`): `offset_writes_after_latch` 0 -> 1 and `persistent_writes_after_latch` 0 -> 1, each reading then at its target; the three null arms 1 write at both.
- `#4499` `$EXPORT/dev/audit/rounds/round12pre/D1/k3/ex3/actuator_write_log_flood.py` (`D1-k3`, sha1 `90e1b494c627aa77263f8f99cda273f12b578cee`): loud records 12 -> 2 (one per topic), 6 -> 1, 6 -> 1, control 0.
- `#4499` `$EXPORT/dev/audit/rounds/round12pre/D1/k3/ex2/disinfection_warn_flood.py` (`D1-k3`, sha1 `c0679938315a6297bbb86df048dab6ef1a8a500e`): warnings 96 -> 1 raised, 96 -> 1 not read back, null 0.
- `#4589` `$EXPORT/dev/audit/rounds/round12/D12/k3_B_ecl_attrs.py` (`D12-k3`, sha1 `c8e4896037f46149ad357038970a66b6b87c5649`): `fabricated_fields` 6 -> 0; `--null` 0 at both.
- `#4589` `$EXPORT/m2_setup.py` (`D12-k2`, sha1 `d2375b0d30f939c59486ba73aab0c47849fdca3d`) was not run again: it runs at neither end, because it reads a `PLATFORMS` constant main no longer has. The check above replaces it.

The reviewer's `$EXPORT/ev/probe_publish_dropout.py` (ref `probe/rev-4854-10589410`, sha1 `1b2ea2d651549ae59e7937527b215ab9169c7795`), unmodified, `publish`'s answers and the sends at the next boundary:

| arm | main `f9d635d981` | this head |
|---|---|---|
| offset, drop-out | [True], 0 | [False, True], 1 |
| stored, drop-out | [True], 0 | [False, True], 1 |
| both kinds, no drop-out (null) | [True], 0 | [True], 0 |
| offset, the call raises | [True], 0 | [False, True], 1 |
| stored, the call raises | [True], 0 | [False, True], 0 |

`python3 tools/audit/classes/ratchet.py`, both ends read from the tree's own enumerators: `P11` 19 against 19 recorded, `N-swallowed-failure` 54 against 54, `N-silent-zero` 52 against 52, and every other class at its record except `P1`, 38 against 39, which is below it.

The suite at this head, `PYTHONPATH=tests/hastub python3 <script>`:

- Seam scripts: `features_actuation.py` 227 of 227, `features_cycle.py` 9 of 9, `features_model.py` 369 of 369, `features_plan.py` 365 of 365, `features_dhw.py` 29, `features_inputs.py` 186, `features_surface.py` 868. `tests/features.py`: 6487 of 6487.
- `tests/entities.py`: 3291 of 3291. `tests/structure.py`: the ratchet passes. `dev/audit/harnesses/features_freeze.py --check`: 0 refusals.
- `GOLDEN_MODE=drift python3 tests/env_drift.py --all origin/main` and `GOLDEN_MODE=drift python3 tests/golden.py`: 57 fixtures, none stale and no unclaimed drift, so nothing is claimed; `--claims-only` passes. Both claim files, `VERSION`, the manifest and the release notes are main's.
- `tools/audit/product_reads.py --self-test`: 634 arms. `tests/class_ratchet.py`: 18 classes, 0 failed. `tests/typing_ruler.py`: 12 of 12. `tests/doc_claims.py`: 478 of 478.
- Also passing, each run once: `arch_score_head.py`, `assistant.py`, `backtest.py`, `block_duty.py`, `boost_drift_replay.py`, `boost_duration.py`, `card_drift.mjs`, `config_flow_steps.py`, `card.mjs`, `cycle_lane.py`, `debug_collect.py`, `deployment_shape.py`, `edge.py`, `finite_boundary.py`, `guard_pins.py`, `harness_headers.py`, `layout.py`, `manual_plan.py`, `md_tables.mjs`, `optimality.py`, `plan_view.py`, `solar_alignment.py`, `validate.py`, `wood_advisor.py`, `closure.py selftest`.
- `python3 tools/audit/check_scopes.py --repo . --ref HEAD`: rc 0, D5 `s2` 4352 and `s10` 3999 of 4500; at main `f9d635d981`, `s2` 4473 and rc 0; at this head before the scopes commit, `s2` 4524 and rc 1.
- `tests/dst_checks.py`, run on its own and not through `tests/features.py`: 8 of 161 fail, the same count at main and at this head; driven by `tests/features.py` it passes.
- `python3 tools/pr/ci_predict.py --base origin/main`: no red predicted.
- `tests/arch_score.py`, the calibration of the score, was not run here and is left to CI, as at the reviewed head.
- `tests/stress.py`, one pass on a four-core cloud box: 136 of 136 pass.
- `tools/pr/prepr.sh`, scoped (`PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`, its log reads the code-keyed steps as skipped), on the committed tree: every step it runs passes.


The class rule of `#4499`, `#4400`, `#4409` and `#4589`, each command run at this head:

`python3 tools/audit/enumerate.py d1-excepts`: 258 rows. Of them 239 (167 narrow, 72 broad) hold no service, set-point, restore or publish call in their `try` body, read by an AST walk for the writers' names, and are no seam of this class. The other 19:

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

## Architecture score

`Architecture score: dS -0.0057 WORSENS (inadmissible: coord_footprint 2513->2523)` (`python3 tools/audit/archscore/score.py --diff origin/main`), the same dS and the same ten statements as at the reviewed head.

The ten added statements are the new outcomes themselves: a release to an absent entity answers "still owed", a failed cycle hands back, a failed frequency or valve write is reported to the tick, and each log latch clears on recovery. The three sites sit in `coordinator.py` and `pump_arbiter.py` because those own the actuation and its retry; moving them out would need the owner's state passed back in. No budget is raised: `python3 tests/structure.py` passes with every recorded metric at or below its record.

## Red checks

`tests / class_ratchet`: red at `a1f7a189d9` on `P11` and `N-swallowed-failure`, repaired here. Main holds #4874's enumerator, and against it this head reads `P11` 19 against 19 and `N-swallowed-failure` 54 against 54. `python3 tools/audit/classes/ratchet.py --class <id>` is the cheaper detector, it exists, and it answers in under a minute.

`tests / product_reads`: `--self-test` red at `a1f7a189d9` for the two modules missing from `HOLD_MODULES`, repaired here; that self-test is the cheaper detector, it exists, and it answers in seconds.

`tests / briefs`: `policy_lint.mjs --pr-body` finds it red on an earlier commit of the pull request's history, from the batch once merged into it. At this head `node tools/policy/brief_lint.mjs` reads 0 errors across 46 files; that linter is the cheaper detector, it exists, and it answers in minutes.

`tests / typing`: read red the same way, on an earlier commit of that history. At this head `python3 tests/typing_ruler.py` passes; it is the cheaper detector, it exists, and it answers in minutes.

The earlier rounds' reds, each at the head it names; the `tests / mutation` entry's sites are now pinned:

`gate`: red at `28028f372e` because the runs beside it were still being judged, which is all its log names; `tests / mutation` and `tests / closures` below are the reds it waits on. The stand-in run of the scoped suite at that commit was red on `tests/stress.py` and `tests/harness_headers.py`, both CPU-cost bounds; the second passed alone. No cheaper detector exists for a cost bound than the run that measures it.

`tests / closures`: `UNDER-SCOPED` at `28028f372e` for `tests/features_actuation.py` (4 files), `tests/features_cycle.py` (1) and `tests/features_model.py` (1). `closures-autofix` repaired it there; the rebuild records the same entries again with the tool, and `python3 tools/pr/ci_predict.py --base origin/main` predicts no red. The cheaper detector exists: `./tests/derive_closures.sh --single <script>` on each touched script.

The stress sweep (`tests/stress.py`): 68.90x in the gate and 76.60x alone against the 68.54x budget at `28028f372e`, on a shared cloud box (the stand-in run's record, on ref `probe/rev-4854-10589410`). Its recorded closure in `tests/closures.json` holds one file of this diff, `pump_mode.py`, whose change replaces a failed write's log call with `log_held`; no solver file is touched. The control, on ref `probe/r12-stress-main` (`fcfc63be6d`), one pass per tree on one four-core cloud box: main at this branch's merge base `c2f41ca8ac` reads 70.00x, main at `a1e6856484` 72.11x, `28028f372e` 70.97x, each over the budget. The head reads inside main's own range, so the red is the box's; the record itself says one pass is not a stable verdict. At this head, one pass on a four-core cloud box against main `d46b45d398`, is green: 136 of 136 checks, the whole-solve CPU median 1.109x of the baseline beside it.

`tests / mutation`: red before the review repair on sites with no ledger row; each now has one, and none is unpinned at this head. `python3 tools/pr/ci_predict.py --base origin/main --only mutation` is the cheaper detector, it exists, and it answers in about a minute; it found the 15 pins this diff made stale, which are deleted here.

`tests / class_ratchet`: red on this branch's own run before the handoff (`P11` and `N-silent-zero` above their counts), repaired in `f31ab27868`; `python3 tools/audit/classes/ratchet.py` is the cheaper detector, it exists, and it runs in minutes.

`tests / features`: three checks red on this branch's own runs before the handoff, the three named under `### What changes`. `tools/audit/seat/features_block.py` on that block is the cheaper detector, it exists, and it answers in seconds.

`tests / entities`, the `tests/features.py` freeze check: red on this branch's own run before the handoff, a section placed in a seam script that is not its home. Repaired by moving it to `tests/features_actuation.py`, `_rb_coord` shared from `tests/plants.py`. `python3 dev/audit/harnesses/features_freeze.py --check` is the cheaper detector, it exists, and it answers in seconds.

`check scopes` (`python3 tools/audit/check_scopes.py --repo . --ref HEAD`): red on the earlier rebuild once merged with main, D5 seat `s2` over 4500 units; repaired by the seat move under `### What changes`. That command is the cheaper detector, it exists, and it answers in seconds.

## Unpinned sites

None. `python3 tools/pr/ci_predict.py --base origin/main --only mutation` lists none.

## Forward-carry

n/a: no destination file for this round is on main. The two items under `### Routed here or on, not built` are already listed on their groups in the round-12 plan at `56aaa3b951`.

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
