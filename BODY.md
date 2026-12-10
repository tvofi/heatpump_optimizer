Hotfix for main: since 0cd09e404c, `tests/entities.py` parses `tools/audit/seat/verify_eight.py`'s `worker` (the source_swapped pin), so every run of it reads that file. 4c658176d0 recorded the read under `inert_reads` only. `closure.py check` compares a fresh recording against the `closures` list alone, so every pull request whose scope selects `tests/entities.py` read `UNDER-SCOPED: tests/entities.py really reads 1 file(s) the committed closure does not list: tools/audit/seat/verify_eight.py` (PR #4211 run 48547059725, PR #4202 run 48547095905). closures-autofix could not repair it: merging that recording into the closure list, with the `tools/audit/seat/` prefix INERT, yields the INERT-and-recorded pair that check refuses (#357), hence `skip-merge-failed`.

The fix is the route `owed_watch.py` and the other `INERT_EXCEPT` entries took. `tools/audit/seat/verify_eight.py` joins `INERT_EXCEPT` in `tests/closure.py`, so the prefix stays INERT and the file moves from `inert_reads` to the recorded closure of `tests/entities.py` in `tests/closures.json`. An edit to `verify_eight.py` now selects `tests/entities.py`, which pins its `worker`. Alternatives considered:
- Leaving it in `inert_reads` (4c658176d0's route) does not satisfy `check`.
- Dropping the `tools/audit/seat/` prefix from INERT would move every seat instrument into the full-suite fallback.
- Dropping the `worker` pin from `tests/entities.py` would delete working functionality.

## Head

36bd116a38f57f818408eeb1b8ba8e7d5fff7c47, on base origin/main 513331e0b9f0bf7a4113aa37904115286b43f188 (measured 2026-12-10 UTC).

## Mutation proof

The added line is an `INERT_EXCEPT` entry, so it was mutated by hand (HAND-OWED). With `tests/closure.py` reverted to 513331e0b9 and the new `tests/closures.json` kept, `PYTHONPATH=tests/hastub python -u tests/closure.py check --in-dir <recording> --partial` exits 1 and prints:

    closure: files on the INERT list are inside a recorded closure (committed tests/closures.json):
      tools/audit/seat/verify_eight.py

With the `tests/closures.json` hunk reverted instead (the base tree), the same command exits 1 and prints `UNDER-SCOPED: tests/entities.py really reads 1 file(s) the committed closure does not list:` / `tools/audit/seat/verify_eight.py`. Each hunk is therefore necessary for the green.

## Null control

The recording is one Linux run of `tests/entities.py` at 513331e0b9. It was made with CI's command, `GOLDEN_REF=HEAD ./tests/derive_closures.sh --scripts-from <file naming tests/entities.py> --out-dir <D> --record-only` with the `*_NUM_THREADS=1` environment, and exited 0. That recording was checked with the closures job's own command, `PYTHONPATH=tests/hastub python -u tests/closure.py check --in-dir <D> --partial`, against three trees:
- unmodified tree (a `git archive` of 513331e0b9): exit 1, the UNDER-SCOPED line above, which reproduces CI's;
- head 36bd116a38: exit 0;
- head with only `tests/closure.py` reverted: exit 1, the #357 refusal above.

`tests/closures.json` was written by `closure.py merge --in-dir <D> --partial`, the merge `derive_closures.sh --single` runs after its recording. That avoided a second 41-minute recording of the same script on the same tree. The merge also sets the script's `rc` field to the recording's 0. It left the stale `inert_reads` copy, which was then deleted by hand, because the file is no longer INERT.

## Figures

- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED` at the head.
- `python3 tests/closure.py select --diff 513331e0b9f0bf7a4113aa37904115286b43f188 --workdir <D>`: `MODE: FULL`, reason `tests/closure.py changes the gate itself`. This is CI's to run, not a local reproduction.
- `python3 tests/mutation_table.py --pin-killed --base origin/main`: `PIN KILLED: nothing to pin`.

## Red checks

none

## Root cause

The process state is (c), followed and wrong: 4c658176d0 applied `ci_predict.py --apply-inert`, which files a read under `inert_reads`, and `closure.py check` never reads that table for the UNDER-SCOPED comparison, so the repair it ran could not clear the red. The cause, the cost test and any countermeasure are owned by the beside-seat RCA, topic `r11-rca-closures-verify-eight`, and are not built in this diff.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
