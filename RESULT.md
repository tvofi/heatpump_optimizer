Fix review: merge 4f332347cfb971b818a61a9c5ac0eb1744405e26

Pull request 5031. This part read only `git diff 9d8268147f09bd81193a81fa91d125c9e2050c68 4f332347cfb971b818a61a9c5ac0eb1744405e26`. The rest of the head is covered by the earlier verdicts: everything up to 9d8268147f by 29a60cf40fe93e0e7a4da36f51c107429cccc070 and the two it names. No blocking finding.

## 1. It is a rename and nothing else

Four files change. Replacing the old name by the new one in the old head's text gives the new head's text exactly, for each of them:

- `arbiter_record.py`: `def read(` of `LiveRead` is now `def at(`.
- `coordinator.py`: its one call, `.live.read((`, is now `.live.at((`.
- The two ledger rows `LiveRead.read.GUARD_OFF.ce6fe08f` and `LiveRead.read.RETURN_DEL.381aa566`: file name and anchor only.

No `LiveRead.read` or `.live.read` is left anywhere in the tree, tests included.

## 2. Suites at the head

Run side by side in a detached worktree at the head, with full history and origin/main fetched.

| script | result |
|---|---|
| `tests/entities.py` | 3501 of 3501, 26 minutes |
| `tests/guard_pins.py` | 1092 of 1092 |
| `tests/features_actuation.py` | 739 of 739 |
| `tests/cycle_lane.py` | 30 of 30; `loop_calls` 11607 to 12203, limits 12932 to 13606, as at the earlier head |
| `tests/structure.py` | passed |
| `tests/comment_ratchet.py` | OK, 1859 long units at base and head |
| `tests/mutation_table.py --scope changed --base e6494df9f1ae41f006d10eac922fbf4f9bd0d47b --max 0` | exit 0: 0 unpinned sites, the ledger agrees with the inventory |

`--max 0` drives no mutant (it prints `PASSED (empty pool)`), so that row proves the ledger's agreement and no kill. The two renamed rows were therefore planted by hand, each alone in its own copy of the head, then `tests/guard_pins.py`:

| fault | guard_pins |
|---|---|
| `LiveRead.at` GUARD_OFF (`if False:`) | red, stops with `AttributeError` |
| `LiveRead.at` RETURN_DEL (`pass`) | red, stops with `AttributeError` |

## 3. entities.py shows no other red

The check the rename is for, "every InputReader key is an options-flow entity field, so the Health card has its label", passes. The run has no other failing check. The old head was not run again here; that it was red comes from the brief.

## 4. CI at this head, read once after the suites ended

- `tests / coverage`: red, `SLOW_RUNNER: host_probe=38.461s (>35.0s) on attempt 1`. It stopped before measuring anything, so it says nothing about the code; it needs a run again.
- `tests / coverage-ratchet`: red only because that job left no artifact to grade.
- `gate`: red because the run was still being judged.
- `tests / nightly-status`: red. Its log was not read here; the earlier verdict found it red as well and not a required check.
- Still running: the four `tests / fast` parts, `closures`, `replay`, `arch-instrument`, `mutation`, `env-matrix`, `instrument-self-tests`.

The merge still needs the required checks green. VERSION, manifest version and notes heading are untouched, and the merge into main at dfbf802919 is clean.

Note: ci-rerun: `tests / coverage` has not measured this head; it stopped on a slow runner.
Carry: dismissed: a machine fault, cured by a second run and not by a change

## What was not checked

The red history of earlier heads was not read. The body's figures were not measured again.
