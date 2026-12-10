`tests/mutation_table.py` swapped a mutant (and the null control's comment) into a worker tree with a bare `write_text`, and restored it the same way. CPython validates a `.pyc` on its source's size and whole-second mtime. So a same-width mutant written within the second the tree last ran keeps both, and the next import runs the cached bytecode. Two directions: an eager baseline followed by a mutant reads the mutant as the original (a false SURVIVED); a lazy baseline run right after a mutant's restore reads the mutant (a red baseline, the INCONCLUSIVE that CI's shard 1 drew on `features_inputs.py` at `85c3aba161`). The drive and `null_edit` now swap through one context manager, `source_swapped`, which unlinks that file's own `__pycache__/<stem>.*.pyc` at both writes. `tools/audit/seat/verify_eight.py`, a tracked seat instrument whose `worker` writes `early_cutoff.py` mutants in place in reused worktrees that `tests/features.py` imports from, wrote and restored (`git checkout -- EC`) with no bytecode guard; its `worker` now swaps through `mutation_table.source_swapped` too, which also restores the original, so the `git checkout` is gone.

Alternatives, and why each lost:
- Setting `PYTHONDONTWRITEBYTECODE=1` in `run_script`'s environment, the carry's reading. It does not reach a driver's `python3 -I` child, which ignores the variable (the same reason `tools/audit/seat/mutant_run.py`'s `_drop_bytecode` exists). It would also recompile every module on every driver run.
- Importing `mutant_run.py`'s `_drop_bytecode`. `tests/mutation_table.py` imports nothing from `tools/`, and a 3-line loop does not justify the dependency. The two copies share the docstring's rule, and each is pinned by its own self-test.

Carry 0 re-measured at the merge base `84b68dc994`: the bare write is still on `origin/main` (`git show origin/main:tests/mutation_table.py | grep -c source_swapped` prints 0).

## Head

4c658176d0c5fca7200476f1c62ff877ff601f0c, measured against merge base 44bcd608243a2333aecde2f6be61460c67f2bc58 (origin/main at 025e1231ea at 2026-12-10T03:10Z). It is `69dce95ccd` (fix review: blocked `class-open: tools/audit/seat/verify_eight.py`) plus a commit changing `tools/audit/seat/verify_eight.py` and the new entities check's wiring arm, and a commit recording in `tests/closures.json` that `tests/entities.py` reads `verify_eight.py` (`tools/pr/ci_predict.py --apply-inert`, which then printed no predicted red). `git merge-tree --write-tree origin/main HEAD` exits 0, so main was not merged. Figures below not re-taken at this head are named with the SHA they were taken at; the delta reaches neither `tests/mutation_table.py` nor the check's behavioural arms.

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

Taken at 7dcc81caa9; the delta does not touch `tests/mutation_table.py` or the arms these mutants read.

The `verify_eight.py` arm (`_PYC_SEAT`, this head). `mutant_run.py --list --diff 44bcd60824...HEAD` draws `verify_eight.py:94 STMT_DEL`, `:95 CONST_SWAP` and `:97 CONST_SWAP`, no `LINE_REVERT`: the `with mt.source_swapped(...)` line is added, so it was mutated by hand, reverting the guard to the base's bare write (`ec.write_text("".join(lines))` then `if True:` in its place), in a git worktree of this head, the whole `PYTHONPATH=tests/hastub python3 tests/entities.py` run:

```
KILLED verify_eight.py worker: guard reverted to a bare write (worktree of 0cd09e404c)
  FAIL a mutant swapped into a worker tree within one mtime second ... [... drive=[(True, ['p.write_text'])] seat=[(False, ['ec.write_text'])]]
  1 of 2934 ENTITY CHECKS FAILED   rc=1
NULL (unmutated, 0cd09e404c): ALL 2934 ENTITY CHECKS PASSED   rc=0
```

The same arm read in isolation (`_pyc_wiring`/`_pyc_fns` exec'd from `tests/entities.py` against one file): this head's `verify_eight.py` `CHECK ok [(True, [])]`; the base's (`git show 69dce95ccd:tools/audit/seat/verify_eight.py`) `CHECK FAIL [(False, ['ec.write_text'])]`, so the arm fails with the fix reverted. The arm's behaviour is the existing behavioural arms': it pins that the worker's only write is a `source_swapped` context, which those arms drive.

Each fails for the reason the fix states. M3 drops only at restore, so the eager mutant reads the cached original (`(0, 0, 0)`, a false survivor). M4 drops only at swap-in, so the restored baseline reads the mutant's bytecode (`lazy (1, 1)`, CI's red baseline). M5 and M6 restore the base's bare writes at the two call sites.

A disclosed self-correction: the first pass of this driver did not unlink `tests/__pycache__/mutation_table.*.pyc` between mutants. M4 is the same byte size as M3, so M4 ran M3's bytecode and printed M3's tuple. That is this defect, reproduced by accident. The figures above are from the corrected driver.

## Null control

- The check's own control: the same sequences through a bare `write_text` swap read `eager (0, 0, 0)` and `lazy (1, 1)`, the stale-bytecode results. So the check cannot pass on a host that never caches.
- The mechanism's boundary, measured in a scratch directory: `python3 -I m.py` leaves 0 `m.*.pyc` files, and a script importing `m` leaves 1. A file run as `__main__` is compiled from source and never cached; only an imported source is exposed.
- At the merge base, `tests/mutation_table.py` has no `source_swapped`, so the new check fails there with an `AttributeError`.

## Figures

- Scope at this head: `python3 tests/closure.py select --diff 44bcd60824 --workdir $D` prints `MODE: SCOPED -- 3 script(s) run, 37 scoped out` (`tests/doc_claims.py`, `tests/entities.py`, `tests/harness_headers.py`).
- `PYTHONPATH=tests/hastub python3 tests/entities.py` at 0cd09e404c (this head less the closures.json line): `ALL 2934 ENTITY CHECKS PASSED`, the check `ok` with its new wording ("... the drive and verify_eight.py's worker swapping through it ..."); 15m0s wall
- `PYTHONPATH=tests/hastub python3 tests/doc_claims.py` at this head: rc 0. `PYTHONPATH=tests/hastub python3 tests/harness_headers.py`: rc 0. `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base origin/main` at this head: `PIN KILLED -- 0 new unpinned site(s) against 44bcd608243a2333aecde2f6be61460c67f2bc58 to drive`, `PIN KILLED: nothing to pin`, rc 0; nothing committed
- Vacuous probe (`proto/vacuous-probe`, `--head HEAD --base 44bcd60824 --body BODY.md`): `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`
- The finder's harness, `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base 2d6151ee67 --jobs 4`, run on the finder's tree at `85c3aba161` (the #4108 head, PR base `2d6151ee67`) without this fix: `baseline tests/features_inputs.py: rc=0 failed=0 0s`. The red did not recur on this run. The defect needs a restore and the next import within one second, so this harness reads it only some of the time. The new entities check pins each write to one mtime and reads it every time.
- Class seams (`fixer.md` step 8). Rule: `git grep -lE "mutated|mutant" -- 'tests/*.py' 'tools/*.py' 'tools/**/*.py' 'dev/audit/harnesses/*.py' 'dev/audit/harnesses/**/*.py' | xargs grep -lE "write_text\(|write_bytes\(" | xargs grep -lE "subprocess\.(run|Popen|check_output|call)"`. At `69dce95ccd` it lists 116 files; at this head 115, because `tools/audit/seat/verify_eight.py` no longer calls `write_text` (its write moved into `source_swapped`), so the rule stops returning it by the route that closed it, not by an absent defect. The 116 sort into five categories:
  - `tests/mutation_table.py` is closed in this diff.
  - `tools/audit/seat/verify_eight.py`, a tracked seat instrument whose `worker` writes mutants in place into reused worktrees that an importing subprocess (`tests/features.py`) runs, is closed in this diff: it swaps through `mutation_table.source_swapped`, and the entities check's `_PYC_SEAT` arm reads that wiring (mutation proof above). It is the only file the rule returns outside `dev/audit/harnesses/` that imports a same-tree mutant without a guard; the reviewer's own read of the other `tools/audit/seat/r10_*` drivers, `plant_recall.py` and `loop_ledger.py` found each runs its mutant as a script or in a fresh temp copy.
  - `tools/audit/seat/mutant_run.py`, the tracked mutant driver, is already guarded (`_drop_bytecode`, `PYTHONDONTWRITEBYTECODE`).
  - A seam whose subprocess runs the mutated file itself (`python3 [-I] <mutant>`, or `runpy.run_path`, as `tools/audit/seat/loop_ledger.py` does in a fresh temp directory per mutant) is not exposed, per the `__main__` control above.
  - The remainder are round evidence harnesses under `dev/audit/harnesses/` whose driver imports the mutated file. Those are one-shot records, not gates. Carry: dismissed: round evidence harnesses are records, each verdict taken at its round; later rounds drive mutants through `mutant_run.py`, which carries the guard.

## Red checks

- `governance / instrument-self-tests`: main's D5 cap red (owner-only canary; self-tests outside `tools/audit/seat/`), cured by hotfix #4209; not in the `owed-reds` set (`merge_train.py owed-reds` prints neither it nor `nightly-status`), not repaired here.
- `tests / nightly-status`: main's, not in the `owed-reds` set.

## Forward-carry

- `dev/programme/rosters/wave-r11-groups.json`, group R11-MUTATION-SURVIVOR-ROUTING's brief: survivor rows recorded under the unfixed table may be stale-bytecode false survivors. The eager direction (an eager baseline, then a same-width mutant written within that second) reads the mutant as the original; the entities check's bare-write control reads `eager (0, 0, 0)`. That mechanism is measured, but which recorded rows it produced is not. A row routed as a gap should be re-driven at a head carrying `source_swapped` first. Carry: R11-MUTATION-SURVIVOR-ROUTING

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

