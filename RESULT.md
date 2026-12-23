# ciproxy-4885-c9c44ad6-r2: scoped CI, #4885 repair merged with #4900 and main

NOT FINAL: the real head with this resolution does not exist yet.

head=c9c44ad65ff945663215ebedaee084a85d8ffc53
main=d92805c868dc0cd558f0b95c643a9781fc9f41a7
merged-head=8da9af66075964213dbf0e55dfd0b79ad3396a5e
tree=52181deacf19fbc516201a6421cf000433961e6c (origin/main tree)

## Merge steps

- `python3 tests/env_drift.py --install-merge-driver`: rc=0 (MERGE-CLAIM: already-installed)
- `git merge --no-edit origin/main`: rc=0 (already up to date)
- `git merge --no-edit e5bc927d6319c5377c6349de002bbdc888c9a68b`: rc=1, one conflict in tools/policy/field_coverage.mjs (the only conflict).
  Resolved by deleting the reviewer's line `'pinned tests/structure.py': ...` and the conflict markers, as the brief directs. The resolved file equals c9c44ad's version, so the merge adds only dev/programme/delivery/4900.md against c9c44ad.
  `node --check tools/policy/field_coverage.mjs`: rc=0. Merge commit made, rc=0.

## Commands and rc

- `GATE_SCOPE=auto ./tests/run.sh origin/main`: rc=0. Log ends "7 TEST SCRIPT(S) PASSED; 39 SCOPED OUT AND NOT RUN" and "(see the NOT RUN block above -- this is not a full gate)". Mode line: `MODE: SCOPED -- 4 script(s) run, 40 scoped out.`
- `python3 tests/structure.py`: rc=0
- `node tools/policy/policy_lint.mjs`: rc=0
- `node tools/policy/brief_lint.mjs`: rc=0
- `python3 tests/closure.py no-copies`: rc=0

## FAIL lines

- The gate log matched 294 lines case-insensitively for FAIL/Traceback. Most are `ok` lines for tests named after failure cases, or failure-path tests whose traceback is expected output. Only the first 60 were extracted, so the rest are not individually reviewed.
- structure.log line 229: `_solve_failures: coordinator:_note_solve_failure`. This is an identifier, not a failure.
- brief_lint.log line 209: `ERROR   [carry-990004.json] carry: issue 990004 already has a live roster group (wave-probe-groups.json PROBE-G1), whose brief is that stage's destination. Two destinations is the failure this file replaces: carry it to the group instead.` The command still exited 0, so it counts as passed under the verdict rule, but this ERROR line is a real finding for the reviewer.

## Verdict

VERDICT: PASS
(Every listed command returned 0. The gate is scoped, not full: 39 scripts were scoped out and not run. The brief_lint ERROR above is reported as printed.)
