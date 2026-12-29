# R11-RCA-CLASS-I2: a scope not derived from the reader it scopes

**Class.** I2 (`bugclasses.json`, barriered). **Issue.** #3761. **Instances.** The five
of round 11: D0-s3-01, D3-s2-01, D5-s2-07 and two seams of the round's sweep
(`dev/audit/rounds/round11/sweep-I2.md`).

## 1. Cause

| instance | the scope | the real reader | diverged by |
|---|---|---|---|
| D0-s3-01 | the keep set of `prepare_baseline.sh --strip` | `enumerate.py d15-installs`, through the `evidence` paths of `bundles.json` | the strip removed an evidence file; the enumerator printed 0 lines, rc 2 |
| sweep, `review_strength.py` | the same keep set | its `--self-test`, which reads `dev/audit/rounds/round10/D13/yield-probe.md` | the strip removed the file; `FileNotFoundError` in a finder tree |
| D5-s2-07 (seat D5-s2) | the plant target of `text_ledger.py check --plant`, always the first file | the D5 unit reader, which skips `README.md` | planted 0 units, refused 0, rc 1 on a complete ledger |
| sweep, `text_ledger.py` (seat D5-s1) | the same plant target | the same reader | the same |
| D3-s2-01 | file-level closures in `closure.py select` | the functions a script executes | 9 scripts selected for an edit none of them executes |

The first four are one cause: the scope was not derived from the program that reads
it. The keep set came from the gate's closures and the literals in `tests/`, so a
reader under `tools/` was not in it; the plant took a fixed position in the list. The fifth is over-scope, the
direction the class already refuses a barrier for (`RCA-BULK-2.md` section 1).

## 2. Process state

**(c)**, followed and without the intended result. The class was barriered when the
round ran, and its barrier did its work: `tests/closure.py` records what a gate
script reads under `strace`. It covers one scope, the gate's closures. The strip's
keep set and the plant's target are scopes of the same shape that no recorder reads.

## 3. Class search

`tools/audit/classes/i2_scope_divergence.py` enumerates both: every earlier-round
file named by a `bundles.json` evidence field or by a string in `tools/**/*.py` must
be in `prepare_baseline.sh --print-keep`, and `run_check` must refuse its plant for
a seat whose list starts with `README.md`. It reads 0 seams at 99585f95dd. The
over-scope family is left out by the refusal above.

## 4. Cost test

- `cost(countermeasure, recurring)`: 13.3 s for the enumerator, in each run of
  `tests/class_ratchet.py`.
- `cost(defect)`: not measured in wall-clock. Two instances stop an instrument in a
  finder's tree, where the seat has no copy of the missing file; two make a complete
  ledger fail its own control.
- `P(recurrence)`: four instances in one round.
- An instance of a barriered class owes the barrier whatever the test reads
  (`defect-root-cause.md`); the test only picked its form, a counter in the gate and
  not a second recorder.

## 5. Countermeasure (built in #4870, commit 0135e3f15f)

1. The keep set is derived: `keep_earlier_rounds` reads the evidence fields and the
   strings of the tools. The plant takes the first file that yields a unit.
2. The enumerator holds the count at 0 in `class_ratchet.json`.

| run | seams |
|---|---|
| tree | 0 |
| `--null` | 0 |
| `--perturb` | 1 |

There is no count at the parent of the fix: `--print-keep`, which the enumerator
asks, came with it. This group closes one more way to a false 0: an unparsable file
under `tools/` was skipped without a message, and is now refused by name.

**Refused:** a barrier for over-scope (D3-s2-01), as in `RCA-BULK-2.md`.
