Fix review: merge 4193d9379b88a19c3da9b872f2291e93c9f27a00
pending-ci: gate

Move M8, the learners leave the coordinator. Round 1. Read against the joined base a40114bcd44ab8c243fa8c2bf2fc0a0f3278d494; only M8's own diff is judged. The circulation code in that base was not judged.

**No learned value, parameter, plan or diagnostics byte changed in anything measured here.** This move cannot merge before its two parents.

## The body's harness, run again at both ends

`learner_state_bits.py BASE HEAD`: `installs=36`, `differing=0`, `planted_seen=1`, 783 lines on each install. The sample counts match the body's table where compared.

The harness is the fixer's, not a finder's: this is a move, no finding stands behind it. So this seat wrote two comparisons of its own (below).

## What this seat added

| comparison | result | control |
|---|---|---|
| Stored documents: 10 installs, 16 documents each (none, legacy without an anchor, corrupt, not finite, swapped sensor, other basis), then rollbacks, both resets and a new nameplate. State, parameters, saves and log lines are compared | 160 of 160 the same | the document-memory port cut: 130 of 160 differ; the correction port cut: 160 of 160 |
| A pump that loses its efficiency, so that the COP watch trips and raises its issue | the same | 158 lines differ with the port cut |
| A house read through room thermometers that drop out, one floor and two floors | the same | 399 and 286 lines differ with the port cut |

The last two are reached by none of the 36 installs. They need no repair, see note 1.

Every moved function was also compared with its old text, after renaming. What is left is the order of plain reads, and names. Two differences were followed up: the learners take the cycle's state at the top of a function, as the old code did through its immutable context; and a configured COP scale that is not finite is replaced by 1.0 in the configuration, before either version reads it.

## Mutation proof

All 14 edits of the body were planted again; each turns the named check red. The rows on `tests/entities.py` ran on the suite's own rule code, not in the whole script.

Four edits of this seat cut one port each. All are caught: corrections and rooms in `features_model`, COP watch and document memory in `features`.

Five more changes were planted against the two ownership rules (an alias, `getattr`, `setattr`, and two records asked with the coordinator). All are refused.

## Suites and figures

- Green at the head: `features`, `features_model`, `features_cycle`, `features_inputs`, `features_actuation`, `features_surface`, `guard_pins`, `structure`.
- `entities`: one red at the head, the cap on unpinned sites the body declares (927 against 779; the base has 848). This is read from two runs: a first, complete one had a second red, the cached-bytecode check, caused by a variable this seat had set; without the variable that check is green at both ends.
- `env_drift.py --all`: 57 scenarios, no drift, no stale fixture. No claim, version or notes line is touched.
- No check was dropped: 12786 before, 12791 after. Five were reworded to follow the move.
- Architecture score: dS +0.6357 IMPROVES, each term as the body gives it. The structure budgets only fall. The gain comes from code that left the coordinator for the module that owns its store, not from the instrument: the one classes-tool edit (`p2_fact_twice.py`) lets a control follow a renamed function.
- `git merge-tree` against main: clean.
- Not run: `stress.py`, `golden.py`, the optimality and backtest scripts, `ha_contract`, the card browser tests, `mypy`. The red history was not read here.

## Combination matrix and the owner's rules

No row can be worse by the one number: the plan, the parameters and the state are the same bytes, so an independent plant would be fed the same plan twice. It was not run. The move adds no gate, threshold, constant or branch on the kind of house to the product. The null control holds.

## Notes, none blocks

1. Note: matrix-row: the matrix has no row for a house read through room thermometers without an indoor sensor, nor for a pump whose COP watch trips. Both were measured here and are the same. Add the two installs to `learner_state_bits.py` when it is next touched.
   Carry: dismissed: measured the same at both ends here
2. Note: root-cause-detectable: `check_scopes.py` D5 is red. s2 (4802) and s10 (4507) were over on the base already; this move takes s4 to 4581 and s9 to 4519, against 4500. All figures confirmed. The body names the repair for s4: `thermal_learning.py` to s3, which holds 4240. s2, s9 and s10 need their own. The check is red until all four are done.
   Carry: R12-MOVE-M8-LEARNER-STATE
3. Note: unpinned-sites: `tests/entities.py` counts 927 unpinned sites against a cap of 779, the base 848. `mutation-autofix` must pin them before the merge.
   Carry: R12-MOVE-M8-LEARNER-STATE
4. Note: stale-body: the base is written `a40114bcd40`, which names no commit. The commit is a40114bcd44ab8c243fa8c2bf2fc0a0f3278d494. The two commands that carry the short name fail as written.
   Carry: R12-MOVE-M8-LEARNER-STATE
5. Note: visible change: the learners' log lines carry the logger name `thermal_learning`. A user's log filter on `coordinator` no longer catches them. The body says so.
   Carry: dismissed: stated in the body, no function depends on it
