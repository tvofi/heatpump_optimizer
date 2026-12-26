Group R12-SIMPLIFY-P12 of the special-case audit (audit/r12-special-cases-judge b752a0e03207), file `off_restore.py`. Stacked on batch F's candidate c19f3a29a94d, not yet merged.

The heat pump's power switch is turned back on when the optimizer lets go of it, unless somebody else has used it since. That was decided by a listener that ended with the entry's unload, and by a guess from the switch's state afterwards. Two cases came out wrong: a pump a person had turned off was switched on again. The listener now lasts as long as the hold does, and both cases come out right.

**It is not smaller.** Code lines 465 to 466, branches 151 to 152. Three rows had to stay (below), and the listener that outlives an unload costs what the second stop hook and the deadline gave back.

## What went, and what decided it

| row | rule | now |
|---|---|---|
| a6 F-123, F-151, F-152 | a stop event hook beside the shutdown job, and a deadline the two shared | one shutdown job; a try that failed is made once more inside one `STOP_WAIT_S` |
| a4 r170, r178 | arming asked `closing` and `abandoned()` itself, beside `may_write` | arming asks `may_write` |
| a6 F-144, F-145, in part | the state's last writer read after a reload or a failed unload | the listener stays while the switch is held, and ends the hold as it happens |

## What stayed, and why

- **`_disarm_unwatched` and its call at a removal (F-144, F-145, F-149).** The judge's rule was "over once the switch changed after the hold was saved". Home Assistant gives every state a new `last_changed` at a start, so after a restart that rule would end every hold, also one nobody touched, and leave the pump off. Without the check, a person's on and off between a restart and the setup, or before the removal of an entry not loaded, is undone: cases 15 and 16 below go from right to wrong. The brief says such a row stays.
- **`_PLAIN_NAMES` (r176, r177): not done.** Names carried by the registration need one argument at each registration in `pump_arbiter.py`, `heat_curve.py`, `number_restore.py` and `circulation.py`, and at the `guarded` call in `coordinator.py`. The brief gives this group `off_restore.py` alone. Asked on the comms ref, no answer. It fits P04 or P13.
- The early exit in `async_let_go` (F-150) is marked KEEP. It has no effect: with it always true every check passes.

## Rules and constants added

- The listener outlives an unload that left the switch held (`_unwatch(owed=True)`). Reason: nobody else sees the switch then. Without it: cases 8 and 9 wrong.
- Two tries at a stop. Not new: the job and the event were two tries. Without the second: a switch that refuses one call stays off.
- No threshold, setting or time was added.

Changed for a user: an on and off that names nobody (the wall, an automation) while no entry is loaded now ends the hold too, as it already did with the entry loaded.

## Combination matrix

The change is reached only with a power switch configured, and touches no plan, plant or solver input, so zones, emitters, valves, stores, heat sources and sensors do not enter it. Its own combinations, each driven through the real setup, write, unload, stop and removal in `tests/features_actuation.py`:

| dimension | rows | result |
|---|---|---|
| switch kind | switch, input_boolean, climate (all the slot accepts) | 16 histories each, three ways out: green |
| way out | stop, unload, mode Off, removal, removal in a process that never loaded the entry | green |
| who holds it off | plan, early cut-off, experiment, shared with hot water, same entity as the disinfection switch, duty control off | green |
| entry | loaded, unloaded with the switch held, restarted, never loaded | green |
| no power switch | nothing is watched, armed or written at a stop | green |

## Head

6a2c63ed62eea4664f915e3662053706851cb949, on c19f3a29a94ddd3cababa9cc05b0fa74af44c47a (handoff-wip/r12-batch-f) with main fa4cebecc866 merged in, because batch F's closure records conflict with it on GitHub.

That merge touches no production file. Run again after it: the switch harness, `features_actuation.py`, `class_ratchet.py`, `structure.py`, `typing_ruler.py`, all green. The mutants, `entities.py`, `golden.py` and the other scripts the diff reaches ran before it.

## Mutation proof

Each mutant ran the power-switch section of `tests/features_actuation.py` on a copy of the tree; the unmutated copy passed. Killed:

- `off_restore.py` `_changed`, the entry's task replaced by the run's (the old line): "no entry loaded, back and still off, then a removal: turned on".
- the hold's end deleted; `_holds` answering None; `_unwatch` without `owed`, without `_holds`, with `or`, without the cancel; `owed=False`; the listener not kept, not ended at a setup, an unload or a stop; `closing` left True.
- `range(2)` as 1 and as 3; the exit in `async_let_go` as False; the arm test off, and without `may_write`.
- `_disarm_unwatched`: the guard off, each of its three terms dropped, the setup call deleted, the removal test always and never.

Survived: that exit as always true, or reading `armed` alone (no effect, see above).

`key in held.busy` dropped from the arm test is killed by the whole script: "D16-s3-05: no write, and no reading kept, while the row's own restore is in flight".

## Unpinned sites

none

## Null control

- No held switch, or none configured: the stop writes nothing (checks in the same section).
- `tests/golden.py` in drift mode against batch F: rc 0, no claim file edited.
- Case 14 below, a hold nobody touched across a restart, is still turned on.

## Figures

- the switch harness of part a6 (its eff_switch script, on audit/r12-special-cases-a6), base: 11 of 13 right, 8 and 9 wrong. Head: 13 of 13, with one line added to the harness: its test Home Assistant drops every task, and the hold's end is now a task of the entry, not of the run. Unmodified at the head it reads 8 of 13 for that reason alone.
- Five cases added to it, base then head: 14 held, restarted, untouched: right, right. 15 restarted, a person's on and off before the setup: right, right. 16 the same, then a removal: right, right. 17 as 15 with an attribute written since: wrong, wrong. 18 as 15 by somebody at the wall: wrong, wrong. Without `_disarm_unwatched` 15 and 16 are wrong.
- Production lines against batch F: 37 added, 29 removed (git's own diff count).
- Code lines without comments and docstrings 465 to 466, branches 151 to 152 (counted from the syntax tree).
- Architecture score: 24 of its values equal on both trees, the score tool's delta reads NULL. `hub_solve_writes` is not measured: see Red checks.
- Tests: `features_actuation.py` all green; removed there: "the stop event alone", and the two on a try at the deadline, which pinned the second hook. Changed: a switch turned on and off by nobody named with no entry loaded is now left off.
- Mutation rows: four of removed lines and one triage leave, three are added, one moves with its line.

## Red checks

- `mutation`: red on an earlier commit below this branch, in batch F or main; it is theirs, no commit of this group has run in CI. Every site this diff adds is pinned.
- `tests/arch_score_head.py`: killed for lack of memory here. `hub_solve_writes` passes 11 GB on batch F itself, without this change; on main it takes 16 s and 402 MB. main's newer score tool does the same on this tree. It belongs to batch F and will stop its own check.
- `tests/entities.py`: killed for the same reason, it runs that metric. In a copy with that one metric answered as 0, the rest ran: all 3357 checks passed.
- `tests/typing_ruler.py --mypy`: 7 errors on the base and 7 here, none added; the interpreter here is 3.14.
- The red history of the branch was not read here.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.

Third-party: none
