`tests/mutation_table.py` swapped a mutant (and the null control's comment) into a worker tree with a bare `write_text`, and restored it the same way. CPython validates a `.pyc` on its source's size and whole-second mtime. So a same-width mutant written within the second the tree last ran keeps both, and the next import runs the cached bytecode. Two directions: an eager baseline followed by a mutant reads the mutant as the original (a false SURVIVED); a lazy baseline run right after a mutant's restore reads the mutant (a red baseline, the INCONCLUSIVE that CI's shard 1 drew on `features_inputs.py` at `85c3aba161`). The drive and `null_edit` now swap through one context manager, `source_swapped`, which unlinks that file's own `__pycache__/<stem>.*.pyc` at both writes.

Alternatives, and why each lost:
- Setting `PYTHONDONTWRITEBYTECODE=1` in `run_script`'s environment, the carry's reading. It does not reach a driver's `python3 -I` child, which ignores the variable (the same reason `tools/audit/seat/mutant_run.py`'s `_drop_bytecode` exists). It would also recompile every module on every driver run.
- Importing `mutant_run.py`'s `_drop_bytecode`. `tests/mutation_table.py` imports nothing from `tools/`, and a 3-line loop does not justify the dependency. The two copies share the docstring's rule, and each is pinned by its own self-test.

Carry 0 re-measured at the merge base `84b68dc994`: the bare write is still on `origin/main` (`git show origin/main:tests/mutation_table.py | grep -c source_swapped` prints 0).

## Head

7dcc81caa941c5beaa225490e101f6a802097fa4, measured against merge base 84b68dc994c068ca1a6516f5b3c12b2bb4f152ab (origin/main at 2026-12-09T23:35Z).

## Mutation proof

`mutant_run.py --list --diff 84b68dc994...HEAD` draws no line: every added line is under `tests/`, so each is hand-owed and was mutated by hand on the committed tree. The killing check is the new `tests/entities.py` check ("a mutant swapped into a worker tree within one mtime second ..."), run through a driver that execs that check's own block against the mutated `tests/mutation_table.py`, with that module's cached `.pyc` unlinked after every write:

```
KILLED M1 unlink->pass: swapped {'eager': (0, 0, 0), 'lazy': (1, 1), 'null': (1, 1)} | CHECK FAIL
KILLED M2 glob stem.*.pyc->stem.pyc: swapped {'eager': (0, 0, 0), 'lazy': (1, 1), 'null': (1, 1)} | CHECK FAIL
KILLED M3 swap-in write without drop: swapped {'eager': (0, 0, 0), 'lazy': (1, 0), 'null': (1, 0)} | CHECK FAIL
KILLED M4 restore without drop: swapped {'eager': (0, 1, 1), 'lazy': (1, 1), 'null': (1, 1)} | CHECK FAIL
KILLED M5 drive reverted to base: drive [(False, ['p.write_text', 'path.write_text', 'path.write_text'])] | CHECK FAIL
KILLED M6 null_edit reverted to base: swapped {..., 'null': (1, 1)} | CHECK FAIL
NULL (unmutated): CHECK ok rc 0
```

Each fails for the reason the fix states. M3 drops only at restore, so the eager mutant reads the cached original (`(0, 0, 0)`, a false survivor). M4 drops only at swap-in, so the restored baseline reads the mutant's bytecode (`lazy (1, 1)`, CI's red baseline). M5 and M6 restore the base's bare writes at the two call sites.

A disclosed self-correction: the first pass of this driver did not unlink `tests/__pycache__/mutation_table.*.pyc` between mutants. M4 is the same byte size as M3, so M4 ran M3's bytecode and printed M3's tuple. That is this defect, reproduced by accident. The figures above are from the corrected driver.

## Null control

- The check's own control: the same sequences through a bare `write_text` swap read `eager (0, 0, 0)` and `lazy (1, 1)`, the stale-bytecode results. So the check cannot pass on a host that never caches.
- The mechanism's boundary, measured in a scratch directory: `python3 -I m.py` leaves 0 `m.*.pyc` files, and a script importing `m` leaves 1. A file run as `__main__` is compiled from source and never cached; only an imported source is exposed.
- At the merge base, `tests/mutation_table.py` has no `source_swapped`, so the new check fails there with an `AttributeError`.

## Figures

- Scope: `python3 tests/closure.py select --diff 84b68dc994 --workdir $D` prints `MODE: SCOPED -- 3 script(s) run, 37 scoped out` (`tests/doc_claims.py`, `tests/entities.py`, `tests/harness_headers.py`).
- `PYTHONPATH=tests/hastub python3 tests/entities.py`: `ALL 2927 ENTITY CHECKS PASSED`, the new check `ok` (run at 72f1f67ef6; 7dcc81caa9 changes only comment wording).
- `PYTHONPATH=tests/hastub python3 tests/doc_claims.py` at 7dcc81caa9: `ALL 462 checks PASSED`. At 72f1f67ef6 it read `1 of 462 checks FAILED`, the 40-word comment ratchet on three new sentences; 7dcc81caa9 splits them.
- `PYTHONPATH=tests/hastub python3 tests/harness_headers.py`: rc 0. `python3 tests/structure.py`: rc 0.
- `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base origin/main` at 7dcc81caa9: `PIN KILLED -- 0 new unpinned site(s) against 84b68dc994... to drive`, rc 0.
- Vacuous probe (`proto/vacuous-probe`, `--head HEAD --base 84b68dc994`): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`.
- The finder's harness, `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base 2d6151ee67 --jobs 4`, run on the finder's tree at `85c3aba161` (the #4108 head, PR base `2d6151ee67`) without this fix: `baseline tests/features_inputs.py: rc=0 failed=0 0s`. The red did not recur on this run. The defect needs a restore and the next import within one second, so this harness reads it only some of the time. The new entities check pins each write to one mtime and reads it every time.
- Class seams (`fixer.md` step 8). Rule: `git grep -lE "mutated|mutant" -- 'tests/*.py' 'tools/*.py' 'tools/**/*.py' 'dev/audit/harnesses/*.py' 'dev/audit/harnesses/**/*.py' | xargs grep -lE "write_text\(|write_bytes\(" | xargs grep -lE "subprocess\.(run|Popen|check_output|call)"`. It lists 116 files, sorted by this rule into four categories:
  - `tests/mutation_table.py` is closed in this diff.
  - `tools/audit/seat/mutant_run.py`, the tracked mutant driver, is already guarded (`_drop_bytecode`, `PYTHONDONTWRITEBYTECODE`).
  - A seam whose subprocess runs the mutated file itself (`python3 [-I] <mutant>`, or `runpy.run_path`, as `tools/audit/seat/loop_ledger.py` does in a fresh temp directory per mutant) is not exposed, per the `__main__` control above.
  - The remainder are round evidence harnesses under `dev/audit/harnesses/` whose driver imports the mutated file. Those are one-shot records, not gates. Carry: dismissed: round evidence harnesses are records, each verdict taken at its round; later rounds drive mutants through `mutant_run.py`, which carries the guard.

## Red checks

none

## Forward-carry

- `dev/programme/rosters/wave-r11-groups.json`, group R11-MUTATION-SURVIVOR-ROUTING's brief: survivor rows recorded under the unfixed table may be stale-bytecode false survivors. The eager direction (an eager baseline, then a same-width mutant written within that second) reads the mutant as the original; the entities check's bare-write control reads `eager (0, 0, 0)`. That mechanism is measured, but which recorded rows it produced is not. A row routed as a gap should be re-driven at a head carrying `source_swapped` first. Carry: R11-MUTATION-SURVIVOR-ROUTING

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
