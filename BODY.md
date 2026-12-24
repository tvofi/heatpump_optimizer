When the optimizer lets go of the pump, every entity it wrote goes back to its own value, once. Before this, the pump's night-mode switch stayed on, a circulation pump removed from the settings stayed as it was left, a moved entity was restored twice, and a pump whose earlier state was unknown was switched on. Builds `R12-SEAM-actuation-release-F` on the parent's approved shape, ADR-R12-008.

stacked on f452357c7f3f660bd2367f16ba45f03e7cc067bb (`handoff/r12-batch-b`). "The base" of a before-figure is that commit.

Closes #4765

Refs #3749: ADR-R12-029 closes this round-11 roll-up with #4765, but the roster's list for this group does not hold it and preflight refuses the keyword. It can close at this merge.

### What changes

- `D16-s3-05`: the night-mode switch is returned to what it read before the first write (`ArbiterState.keep_own`, `pump_arbiter._return_own`), on Off, unload, removal, disable and a change of pump duty. Clearing the silent windows returns it at once, and the pump's night-mode schedule with it; a change made by hand after that stands. A record written by an earlier release holds no such reading, and a switch that did not read has none: both go back to not silent.
- `D16-s3-03`: both circulation pumps register their writer with the restore, so one cleared from the settings is returned to its prior state. The record of its last command goes too, so the same pump configured again is commanded afresh.
- `D16-s3-04`: `off_restore._arm_restorer` saves once the old entity is restored, before it reads the new one.
- `D1-s2-08`: a stored entry with no usable value is dropped with a warning (`off_restore._armed_of`), never read as an entry with no baseline, which switched the pump on.
- `D6-s6-14`: a circulation pump that reads neither on nor off is not commanded until it does, so nothing is owed and nothing switches it on. Consequence: a switch entity that never reports a state is not scheduled until it reports one. A record an earlier release armed with no state still restores to on, as that release promised, because it cannot be told from a pump left off.
- `D6-s6-13`: the space pump's floor rail reads each usable room of the room list beside the house reading (`pump_schedule.zone_temps`). The power guard's floor hold reads the house only, as before.
- `D6-s1-84`, decided under mandate 7995383668: the three passages in `docs/configuration.md` and `docs/heat-curve.md`, and the comments in `__init__.py` and `off_restore.py`, say that a Home Assistant stop writes nothing. No write is added at a stop.
- Text rule (ADR-R12-049): `docs/configuration.md`'s passage on what Off hands back named the circulation pumps as switched back on. It now names what each entity goes back to (`D6-s6-13`, `D6-s6-14`).
- `tests/features.py`, `tests/dst_checks.py`: the circulation-pump fixtures stored a bare string where Home Assistant gives a state object, so the pump read as unknown; they now hold a state, and the pump tick keeps its own restore record. Two checks of the stored-entry parse follow `D1-s2-08`. `tests/finite_boundary.py`: the seed stores the switch's own value beside its write, as this release does.
- To pay for the lines, the record's own operations (`forget`, `own_space_write`, `miss`, `drop`, `returned`) moved from `pump_arbiter.py` onto `ArbiterState`, which holds that record.

### Not reproduced, not built

- `D1-s3-73`: not reproduced. With one failed read of the disinfection record, the record is still on disk after the next save, and the next start reads the owned switch back (1 failed read, 0 records lost). `QuarantiningStore.async_save` refuses to save over a document it could not read (#4496). No change.
- `D1-s3-78`: not reproduced. 0 of 2 infinite night-register states raise; `pump_arbiter._observed` catches the overflow. No change.
- The fallback `power switch back on at a stop` is an open question to tvofi and is not built.
- Limit, as before this change: the row's own values are kept per slot, not per entity. A night-mode switch replaced by another in the settings while it is held on leaves the old one on.
- The finders' harnesses for the six D1 and D16 findings were not found on origin under those ids. Their metrics are re-taken by the checks named below, run at the base and at the head.

### Each supported setup

All rows are in `tests/features_actuation.py`, section `R12-SEAM-actuation-release-F`.

| Setup | Behaviour | Pinned by |
|---|---|---|
| night-mode switch with silent windows | returned to its prior state, on or off, by eight kinds of let-go | `D16-s3-05: every let-go` |
| the same, heat pump cooling at the let-go | returned | `D16-s3-05 controls` |
| the same, a reload under duty control | the hold stays | `D16-s3-05 controls` |
| night-mode registers (GCHV) | returned as before; also when the windows are cleared | `ruling B`, `D16-s3-05: the own value` |
| night-mode switch, no silent window | never written | `D16-s3-05 controls` |
| space pump and hot-water pump, each | cleared, moved, unread, unusable baseline | `D16-s3-03`, `D16-s3-04`, `D6-s6-14`, `D1-s2-08` |
| one zone and two zones, with a room list | a cold room holds the pump on; a warm, stale or unreadable one does not | `D6-s6-13` |
| no room list | unchanged | `D6-s6-13`, its `no list` arm |
| state from the previous release | restored as that release promised | `D1-s2-08 control`, `D6-s6-14 control`, `D16-s3-05 controls` |
| null: none of these keys set | goldens unchanged, no fixture claimed | `tests/env_drift.py` |

## Head

15307de9520035025aa92764b0a1b3a810a91974

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --probe --diff f452357c7f...HEAD --mutant "custom_components/heatpump_optimizer/circulation.py:93 LINE_REVERT" --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_actuation.py'`

```
PROOF custom_components/heatpump_optimizer/circulation.py:93 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
```

By hand, 21 further breaks of the predicates, writes and one docs passage above, one at a time, against the same script: all 21 go red. The first passes left seven standing, each now with a check of its own or a check that reads it: `keep_own` reading over a standing write and again after a miss, `baseline_row` writing the switch, the cleared window's record kept or not saved, `own_space_write`'s return, and `_held_back`'s return.

## Unpinned sites

Each was broken against `tests/features_actuation.py` and killed; `mutation-autofix` writes the pin. The 14 pins of lines this diff rewrote are deleted.

- `custom_components/heatpump_optimizer/arbiter_record.py:149 GUARD_OFF`: killed, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/arbiter_record.py:150 BOOLOP`: killed, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/arbiter_record.py:151 GUARD_OFF`: killed, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/arbiter_record.py:168 RETURN_DEL`: killed, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/arbiter_record.py:174 RETURN_DEL`: killed, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/arbiter_record.py:264 GUARD_OFF`: killed, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/off_restore.py:252 GUARD_OFF`: killed, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/off_restore.py:254 BOOLOP`: killed, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/off_restore.py:254 GUARD_OFF`: killed, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/off_restore.py:256 GUARD_OFF`: killed, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/off_restore.py:260 RETURN_DEL`: killed, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/off_restore.py:361 BOOLOP`: killed, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/off_restore.py:361 GUARD_OFF`: killed, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/off_restore.py:363 RETURN_DEL`: killed, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/pump_arbiter.py:1536 CMP_BOUND`: killed, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/pump_arbiter.py:1536 GUARD_OFF`: killed, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/pump_arbiter.py:1734 GUARD_OFF`: killed, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/pump_arbiter.py:1736 RETURN_DEL`: killed, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/pump_arbiter.py:1779 GUARD_OFF`: killed, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/pump_arbiter.py:1782 RETURN_DEL`: killed, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/pump_arbiter.py:1793 BOOLOP`: killed, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/pump_arbiter.py:1793 GUARD_OFF`: killed, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/pump_arbiter.py:2263 RETURN_DEL`: killed, pinned by mutation-autofix
- `custom_components/heatpump_optimizer/pump_arbiter.py:2284 GUARD_OFF`: killed, pinned by mutation-autofix

Sites the prediction lists in other files, or at other lines of these, are the stacked base's and are answered in its own pull requests.

## Null control

`tests/features_actuation.py` of this head, run on the base's production code and docs: 15 of 300 checks fail: 12 name a finding above; three read a symbol or a log line the base does not have (the dropped entry's log line, the moved `own_space_write`, the arm step's in-flight guard). On this head all 300 pass. The control arms pass on both, except those that state the new behaviour.

## Figures

- `PYTHONPATH=tests/hastub python3 tests/features_actuation.py`: the checks above, at the base and at the head.
- The finder's harness for `D6-s1-84`, `$EXPORT/dev/audit/rounds/round12/D6/catchup-m2/findings2.py` from an export of 12b16f0910 (sha1 82d20d0594e9), run for its one finding `ha_stop_writes_missing`: 9 at the base; at the head it prints `GONE`, because the sentence it quotes is no longer in the docs. The 9 unwritten actuators are left as they are, by the decision above.
- `python3 tools/audit/classes/n_unreleased_hold.py custom_components/heatpump_optimizer`: 1 seam at the base and at the head, `pump_mode.write_mode`. It is the writer the arbiter calls for a slot the row's release owns, already in the class record, and not changed here. The enumerator looks for an owner at each write site, so it does not see these findings, whose owner existed and returned the wrong thing.
- `python3 tests/structure.py`: no budget raised; `module_excess_loc` was re-recorded down before the merge of the stacked base.
- `python3 tests/env_drift.py --all origin/main`, run with `GOLDEN_MODE=drift` against the merge base 5d92b1e54c: exit 0.
- The scripts this diff reaches, by `python3 tests/closure.py select --diff f452357c7f`: all pass but the two checks under Red checks, which the base fails too (2 of 3331 in `tests/entities.py` at both ends). `tests/features.py`, `finite_boundary.py`, `doc_claims.py`, `guard_pins.py`, `block_duty.py`, `features_surface.py`, `edge.py` and the drift check ran on c8068b8219, one joined line of `tests/features.py` before this head. The rest ran on 0e370c81ed, and the production lines changed since are one docstring and the body of `off_restore._armed_of`; `tests/stress.py`, `tests/typing_ruler.py`, `tests/structure.py`, `tests/features_actuation.py` and `tests/entities.py` ran after that change.
- `tests/closures.json`: `features_actuation.py` re-measured for its docs reads, and `features_cycle.py`, `features_dhw.py` and `guard_pins.py` for an import of the stacked base.

## Architecture score

`python3 tools/audit/archscore/score.py --diff f452357c7f`

Architecture score: dS +0.0006

## Approval

This group changes no policy file. `dev/governance/dimensions/D15.md` is in the diff against `main` only through the stacked base, whose own pull request records its approval; none is claimed here.

## Red checks

- `tests/entities.py`, "the unpinned total may only fall": 804 sites against a cap of 779. The stacked base reads 780, so it is over the cap without this change; the other 24 are the sites above, which `mutation-autofix` pins once the pull request exists. Cheaper detector: `tools/pr/ci_predict.py` already lists the sites as a warning, at no added cost.
- `tests/entities.py`, "R12 N-log-flood barrier owners": inherited. It names `price_model.series_error`, which this change does not touch, and fails the same way on the stacked base. Cheaper detector: none here; it belongs to the pull request that adds that call.
- `tests / mutation` at 15307de95200: red by construction on the 274 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
