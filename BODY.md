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
- `#4399`: both displace consumers register `stale=True`, so a stale plan hands them back.
- `#4398`: `_async_hand_back` also runs from `_async_update_data`'s `finally` when the cycle raised before its actuation finished.
- `#4409`: a failed frequency or valve write sets `step_pending`, so the minute tick retries it.
- `#4412`: a landed `turn_off` is dropped from `owned` at once.
- Three checks of `tests/features.py` pinned the old behaviour and are updated in place, at the same line count: a switch still owned after its landed `turn_off` (`#4412`), the warning on the disinfection module's own logger (`#4499`), and a displace read kept by an install with no heat-curve output, which now configures one (`#4589`).
- `#4499`: the six actuator write failures go through `log_latch.log_held`.
- `#4589`: with no heat-curve output configured, `publish` sends nothing, the `ecl110_*` attributes read `None` with their keys kept, and `ECL110DisplaceSensor` is unavailable.
- `#4744`, beyond the design: an entity that goes unavailable while its restore is being saved. Home Assistant drops that call without raising, and the arm booked it as written. `_send` and `_write_persistent_target` read the entity again after the save. `_decide` now answers a bool: its None meant "write", and no caller read its reasons.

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

- `#4400`, closing an eagerly built coroutine: it guesses entity against topic from a dot in the name.
- `#4406`, a three-valued return from the arms: it breaks their bool callers. Reading the failure latch instead republishes healthy topics after W1 clears it.
- `#4409`, re-running the publish from `step_pending`: it spins every minute under a fault hold.
- `#4589`, deleting the attribute keys: they are public and templates read them.
- Recording the two new `P11` seams and the new `N-silent-zero` seam in `class_ratchet.json`: the first two were a real gap, closed above, and the third a None that meant "go".

## Head

eb351f6d7147c211e7b98042bd5fce00a4fb12f6

Merged with `origin/main` `7aaeca63f4714c93fc586e68efb0b3bde8ec762a`, 2026-12-23T02:03:59Z.

## Mutation proof

`tools/audit/seat/mutant_run.py --probe --diff origin/main...HEAD`:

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
PROOF custom_components/heatpump_optimizer/heat_curve.py:629 GUARD_OFF: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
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

The head's tests over main's production code (`7aaeca63f4`):

- `tests/features_cycle.py`: the read-failure, price-latch and once-per-cycle checks fail, the supply switch, frequency and valve left at off, 45 and 18; it then stops at `_async_hand_back`, which main does not have. The fresh-plan and released-entry controls pass.
- `tests/features_actuation.py`: 14 of 222 fail. The available-entity, unowned-switch and accepting-write controls pass. One of the 14, the valve write's refusals, fails there only on the answer: main writes the same values and answers None.
- `tests/features_model.py`: with `NOT_HELD_RETRY_S` supplied, which main does not have, and nothing else changed, 11 of 344 fail, both drop-out checks among them.
- `tests/features_plan.py`, the `#4406` boundary check: fails, the failed arm's value never resent.

## Figures

- `PYTHONPATH=tests/hastub python3 tests/features_cycle.py`: 9 of 9 pass.
- `PYTHONPATH=tests/hastub python3 tests/features_actuation.py`: 222 of 222 pass.
- `PYTHONPATH=tests/hastub python3 tests/features_model.py`: 344 of 344 pass.
- `PYTHONPATH=tests/hastub python3 tests/features_plan.py`: 365 of 365 pass.
- `python3 tools/audit/classes/ratchet.py`: every class at its recorded count; `P11` and `N-silent-zero` equal main's.
- `python3 tests/structure.py`: the ratchet passes, no metric above its record.
- `python3 dev/audit/harnesses/features_freeze.py --check`: no refusal.
- `GOLDEN_MODE=drift python3 tests/env_drift.py` and `GOLDEN_MODE=drift python3 tests/golden.py`: no stale fixture, so nothing is claimed.
- `python3 tests/arch_score.py`, the calibration of the score, was stopped here unfinished and is left to CI.
- `PYTHONPATH=tests/hastub python3 tests/features.py` at `97a3b842d2`: 6487 of 6488 pass, the displace-lag check failing; the head changes that check's fixture alone, and its block (`tools/audit/seat/features_block.py`) passes there, 4 of 4.
- `PYTHONPATH=tests/hastub python3 tests/entities.py` at `97a3b842d2`: 3254 of 3254 pass.
- Receipt of `tools/pr/prepr.sh`, scoped (`PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1`, the code steps read as skipped): `PRE-PR: eb351f6d7147c211e7b98042bd5fce00a4fb12f6 0000000000000000000 rc=0 elapsed=201s`.

The finders' harnesses, main against `7c803c888e`, whose later production commit changes `heat_curve.py`'s drop-out guard and `_decide` alone; the five harnesses that drive that file read the same again at `97a3b842d2`, the last commit before a test-only one. Each is unmodified and run from an export; `$EXPORT` is the ref named, under `r12pre/find/`.

- `#4398` `$EXPORT/harnesses/c_values.py` (`D16-k1`, sha1 `77b6e4ecca3b73d151f8a389c7cac6e57c1a89f6`): `update_fail_stale_baseline_miss` 2 -> 0, `price_raise_stale_baseline_miss` 2 -> 0. `solve_fail_runout_baseline_miss` stays 2: its header calls that synthetic plan unreachable in production.
- `#4398` `$EXPORT/harnesses/m5a/failed_cycle_no_handback.py` (`D16-k3`, sha1 `46d499d67cf9de80da29a82b90544f22ea179731`): `price_failed_cycle_handbacks` 0 -> 1, `update_failed_cycle_handbacks` 0 -> 1, null 0 at both.
- `#4399` `$EXPORT/harnesses/b_stale_displace.py` (`D16-k1`, sha1 `23ac8378ff66d4540f0cb4e3488452dd5114e108`): `displaced_after_letgo` 12 -> 0, nulls 0.
- `#4399`, `#4400`, `#4412` `$EXPORT/harnesses/m6/restore_matrix.py` (`D16-k3`, sha1 `1cda1aa17637acc944e63ec52a28b132363fdcf1`): `heatcurve_unrestored` 3 -> 0, `unavailable_letgo_lost` 3 -> 0, `unavailable_unload_freq_after_off` 45 -> 70 Hz against a baseline of 70, `disinfection_off_writes` 2 -> 1.
- `#4406`, `#4409` `$EXPORT/dev/audit/rounds/round12pre/D16/k2/m3_retry.py` (`D16-k2`, sha1 `2fab0776426c0a276b710125f590e7374a8cad24`): stale minutes for the displace entity and topic 45 -> 15, for valve and frequency 15 -> 1.
- `#4409` `$EXPORT/dev/audit/rounds/round12pre/D16/k2/m3_resolve.py` (`D16-k2`, sha1 `211a6351b46316fbcaed326674cd5e65c16539ba`): `freq_stale_minutes` 11 -> 2.
- `#4407` `$EXPORT/harnesses/m5b/w3_latch.py` (`D16-k3`, sha1 `3e0b51e9968956160b9d99b40a75a58f028dd4aa`): `offset_writes_after_latch` 0 -> 1 and `persistent_writes_after_latch` 0 -> 1, each reading then at its target.
- `#4499` `$EXPORT/dev/audit/rounds/round12pre/D1/k3/ex3/actuator_write_log_flood.py` (`D1-k3`, sha1 `90e1b494c627aa77263f8f99cda273f12b578cee`): loud records 12 -> 2 (one per topic), 6 -> 1, 6 -> 1, control 0.
- `#4499` `$EXPORT/dev/audit/rounds/round12pre/D1/k3/ex2/disinfection_warn_flood.py` (`D1-k3`, sha1 `c0679938315a6297bbb86df048dab6ef1a8a500e`): warnings 96 -> 1 raised, 96 -> 1 not read back, null 0.
- `#4589` `$EXPORT/dev/audit/rounds/round12/D12/k3_B_ecl_attrs.py` (`D12-k3`, sha1 `c8e4896037f46149ad357038970a66b6b87c5649`): `fabricated_fields` 6 -> 0.
- `#4589` `$EXPORT/m2_setup.py` (`D12-k2`, sha1 `d2375b0d30f939c59486ba73aab0c47849fdca3d`) runs at neither end: it reads a `PLATFORMS` constant main no longer has. The check above replaces it.

## Architecture score

`Architecture score: dS -0.0063 WORSENS (inadmissible: coord_footprint 2515->2526)` (`python3 tools/audit/archscore/score.py --diff origin/main`).

The eleven added statements are the new outcomes themselves: a release to an absent entity answers "still owed", a failed cycle hands back, a failed frequency or valve write is reported to the tick, and each log latch clears on recovery. The three sites sit in `coordinator.py` and `pump_arbiter.py` because those own the actuation and its retry; moving them out would need the owner's state passed back in. No budget is raised: `python3 tests/structure.py` passes with every recorded metric at or below main's.

## Red checks

`tests / mutation`: the sites under `## Unpinned sites` have no ledger row yet, and `mutation-autofix` pins each once the pull request is open. `python3 tools/pr/ci_predict.py --base origin/main --only mutation` is the cheaper detector, it exists, and it answers in about a minute; it found the 15 pins this diff made stale, which are deleted here.

`tests / class_ratchet`: red on this branch's own run before the handoff (`P11` and `N-silent-zero` above their counts), repaired in `f31ab27868`; `python3 tools/audit/classes/ratchet.py` is the cheaper detector, it exists, and it runs in minutes.

`tests / features`: three checks red on this branch's own runs before the handoff, the three named under `### What changes`. `tools/audit/seat/features_block.py` on that block is the cheaper detector, it exists, and it answers in seconds.

`tests / entities`, the `tests/features.py` freeze check: red on this branch's own run before the handoff, a section placed in a seam script that is not its home. Repaired by moving it to `tests/features_actuation.py`, `_rb_coord` shared from `tests/plants.py`. `python3 dev/audit/harnesses/features_freeze.py --check` is the cheaper detector, it exists, and it answers in seconds.

## Unpinned sites

- `custom_components/heatpump_optimizer/coordinator.py:10578 RETURN_DEL`: proof above; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:3554 BOOLOP`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:3555 RETURN_DEL`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:6046 GUARD_OFF`: proof above; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:6732 BOOLOP`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:6732 GUARD_OFF`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:7548 RETURN_DEL`: proof above; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:7559 RETURN_DEL`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/coordinator.py:7580 RETURN_DEL`: proof above; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/disinfection.py:204 GUARD_OFF`: proof above; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/heat_curve.py:194 RETURN_DEL`: proof above; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/heat_curve.py:344 BOOLOP`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/heat_curve.py:345 RETURN_DEL`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/heat_curve.py:385 RETURN_DEL`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/heat_curve.py:388 RETURN_DEL`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/heat_curve.py:391 CMP_BOUND`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/heat_curve.py:391 GUARD_OFF`: proof above; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/heat_curve.py:392 CMP_BOUND`: proof above; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/heat_curve.py:394 CMP_BOUND`: proof above; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/heat_curve.py:394 RETURN_DEL`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/heat_curve.py:427 CMP_BOUND`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/heat_curve.py:430 GUARD_OFF`: proof above; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/heat_curve.py:454 GUARD_OFF`: proof above; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/heat_curve.py:612 BOOLOP`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/heat_curve.py:616 BOOLOP`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/heat_curve.py:616 CMP_BOUND`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/heat_curve.py:616 GUARD_OFF`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/heat_curve.py:626 RETURN_DEL`: killed by hand, by the budget checks of `tests/features.py` alone; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/heat_curve.py:629 GUARD_OFF`: proof above; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/heat_curve.py:635 GUARD_OFF`: proof above; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/heat_curve.py:639 RETURN_DEL`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/off_restore.py:341 RETURN_DEL`: proof above; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/off_restore.py:356 BOOLOP`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/off_restore.py:356 GUARD_OFF`: proof above; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_arbiter.py:1631 BOOLOP`: killed by hand; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_arbiter.py:1631 GUARD_OFF`: proof above; pinned by `mutation-autofix`
- `custom_components/heatpump_optimizer/pump_arbiter.py:1633 GUARD_OFF`: proof above; pinned by `mutation-autofix`

## Forward-carry

n/a: no destination file for this round is on main. The two items under `### Routed here or on, not built` are already listed on their groups in the round-12 plan at `56aaa3b951`.

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
