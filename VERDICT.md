Fix review: merge b88bf3b559f461c2245fedecc9d0b81c3f41fb46

bus-nonce: d3930d2db7c8f20ae3880630e78f1f9c

## Summary

Round 1, full scope. The diff is test-only: it changes the `prepr.sh --self-test` ancestry-keep arm and adds the delivery row `dev/programme/delivery/4100.md`. The arm no longer measures the kept reads' age by waiting. A `date` stub on `PATH` answers `+%s` from `FAKE_NOW`, and `os.utime` stamps the kept reads 5 s or 40 s before that clock. Production `ancestry_reds` and `file_age_s` are untouched; the three-dot diff shows only the two files.

## Evidence

- RESULT mutation (the body's mutant): `ancestry_reds`'s keep bound rounded down to whole minutes (`-lt "$(( ttl / 60 * 60 ))"`), ev/mutant-m1.diff. `FAIL a bound under a minute keeps a read made seconds ago ... (got 0:closures:520, wanted 0:closures:1)`. Killed. ev/selftest-m1.arms.txt.
- RESULT mutation (mine, aimed at the new 40 s arm): the age test replaced by `true`, so a read is always kept. `FAIL and a read 40 s old is read again under the same bound and clock (null control: the bound bites) (got 0:closures:1, wanted 0:closures:520)`. Killed, so the new null control bites. ev/mutant-m2.diff, ev/selftest-m2.arms.txt.
- RESULT reproduction: the merge base's prepr.sh with a stub `gh` that sleeps 0.07 s per call fails the same arm main's CI failed (`got 0:closures:520, wanted 0:closures:1`). This head with the same slow stub passes both arms. ev/selftest-slowmain.arms.txt, ev/selftest-slowhead.arms.txt, ev/mutant-slow*.diff. The slow stub was my scratch copy, built to the body's description; it is not the fixer's file.
- RESULT null control: at this head, unmodified and on Linux, the TTL-0 null-control arm, the 5 s arm and the 40 s arm are all `ok` (ev/selftest-head.arms.txt). I stopped the full local self-test run partway, at about 300 arms with no FAIL. Per rule 11 I cite CI's `governance / instrument-self-tests` success on this head for the whole suite rather than re-running it.
- The arms are now deterministic. `file_age_s` subtracts the stubbed `date +%s` from an mtime set relative to the same `FAKE_NOW`, so the ages are exactly 5 s and 40 s, whatever the runner's speed. The stub hands every other `date` form to `/bin/date`, so the `cutoff` computation is unaffected. The `$LONG.clock` directory is removed in the arm's cleanup line.
- CI: `merge_train.py classify` prints `GREEN b88bf3b559f461c2245fedecc9d0b81c3f41fb46 pending: none red: none` (rc 0). The live PR head equals the reviewed head.
- Merge: `git merge-tree --write-tree origin/main <head>` exits 0, so there is no conflict (ev/ci-and-merge.txt).
- Steps 4 and 5: no claim file, golden fixture, `VERSION`, manifest or notes heading is touched.
- Step 6: this is a one-seam class (one timing-dependent arm). The body names no enumeration rule; I did not read that absence as compliance.
- Step 14: no budget, ledger, closure or score moves.
- Not re-derived: the body's `601 passed, 1 failed` for main's run 47443200354, which I did not open. The red it answers is on main, not in this PR's `owed-reds` set, so no `## Red checks` answer is owed here.
- Note: body-stale: the body's `## Head` section carries two unlabelled 40-hex lines (7dea7aa…, 7027257…) beside the head statement. This is paperwork and does not block.

## Findings

none
