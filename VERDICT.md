Fix review: merge 1b2adc434730fb364ef09d6796db1a5265de1619

bus-nonce: 9b81c521b5958c76532fc26d3421ad76
pending-ci: tests / fast (3.14, 1/4), tests / fast (3.14, 2/4), tests / fast (3.14, 3/4), tests / fast (3.14, 4/4), tests / closures, tests / coverage, tests / typing, tests / mutation, tests / browser, tests / arch-instrument, governance / env-matrix, governance / instrument-self-tests

Round 1 (first review; full scope).

## Evidence

- RESULT: scope. Three-dot diff at the head is `tests/closure.py` (one `INERT_EXCEPT` entry plus comment), `tests/closures.json` (`verify_eight.py` moved from `inert_reads` to the `tests/entities.py` closure; that script's `rc` 1 -> 0), and the PR's own delivery row. No `custom_components/` or `www/` path: D12 matrix not reached. `VERSION`, manifest version and `RELEASE_NOTES.md` untouched (diff over them empty). `git diff <merge-base>...origin/main -- dev/governance/roles/` empty: this contract is current.
- RESULT: merge. `git merge-tree --write-tree origin/main 1b2adc43` exits 0: no conflict.
- RESULT: mutation proof (step 1) re-run by hand, reproducing all three of the body's outcomes. A 41-minute strace recording was not re-taken; instead a synthetic recording (reviewer's instrument, disclosed: `ev/synthetic-recording-base.json`; the committed `tests/entities.py` closure and `inert_reads` at the head, plus `verify_eight.py` as an in-process read, filed also under `inert_reads` where that tree's `is_inert` says so, which is how `record` splits it) was checked with the closures job's command `PYTHONPATH=tests/hastub python3 -u tests/closure.py check --in-dir <D> --partial`:
  - head 1b2adc43: rc 0, `committed closures cover every file this run touched` (`ev/check-head.txt`);
  - merge base 3fe682eb: rc 1, `UNDER-SCOPED: tests/entities.py really reads 1 file(s) ...: tools/audit/seat/verify_eight.py` (`ev/check-base.txt`), CI's red as the body quotes it;
  - head with `tests/closure.py` reverted to the base: rc 1, the #357 INERT-and-recorded refusal naming `verify_eight.py` (`ev/check-mut.txt`).
  Both hunks are necessary. `tests/entities.py` at the head does name `tools/audit/seat/verify_eight.py` / `worker` (around line 37709), so the read is real, not recorder over-approximation.
- RESULT: selection. At the head, a commit appending one line to `tools/audit/seat/verify_eight.py` gives `MODE: SCOPED -- 1 script(s) run` with `RUN tests/entities.py` (`ev/select-verify-eight.txt`): the stated effect (an edit to it selects the script that pins its `worker`) holds.
- RESULT: `python3 tests/structure.py` at the head: `STRUCTURE RATCHET PASSED` (`ev/structure.txt`), matching the body's figure.
- RESULT: round-note vacuous probe: `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (`ev/vacuous-probe.txt`).
- RESULT: figures. `closure.py select ... MODE: FULL` and `mutation_table.py --pin-killed` are CI's; not re-run (cite CI's heavy runs). The `rc: 0` for `tests/entities.py` comes from the fixer's Linux recording, which I did not re-take (41 min); not re-derived, accepted as the recording's field per `merge`'s behaviour.
- RESULT: claim files. Diff touches no golden or claim file; `env_drift` comparison has nothing to compare.
- RESULT: step 6 class. One-seam class (one recorded read that `check` reads only from `closures`); the body names the sibling `INERT_EXCEPT` route used by `owed_watch.py`; no enumeration rule owed beyond that.
- RESULT: forward-carry `none`; root cause owned by the beside-seat RCA (`r11-rca-closures-verify-eight`), checked as answered, not judged.
- RESULT: CI. `merge_train.py classify 1b2adc43 --pr 4230` printed `WAIT ... pending: gate red: none` on every poll over about 30 minutes (full-mode run: `tests/closure.py` changes the gate). The REST check-runs API showed `gate` and `tests / nightly-status` completed failure while the required lanes (`tests / fast`, `closures`, `mutation`, `typing`, governance) were still queued or in progress. Neither red is in the `merge_train.py owed-reds` set (`tests / coverage-ratchet`, `tests / fast (3.14)`, `tests / mutation`, `tests / typing`, `validate / validate-hacs`), so neither is owed a `## Red checks` answer. The relay posts this verdict only once the head's required checks are green.
