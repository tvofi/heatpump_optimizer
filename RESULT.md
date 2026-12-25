VERDICT: PASS

# ciproxy-4921-da51-arch: #4921, the required architecture-score pair

head=da51cdb5ffded89eaffa4b9f22a5135e2c149029 (PR #4921)
main=659aa761a9d82437857193287e2270798c9fe431 (origin/main)
tree=d1ebca108e27688b429aa68460082d1bffcce03d (identical for both forms below)

Box: python 3.14.7, numpy 2.5.5, scipy 1.18.1, nproc=4, lanes=3, cpu Intel Xeon 2.10GHz, blas Haswell.
requirements: tests/requirements-ci.txt installed, rc 0.

## Form 1: PR head merged with origin/main (CI's PR merge)
Commit a548c350d2 (parents: da51cdb5 PR head, 659aa761 main).
Command: `RUN_PART=arch GATE_SCOPE=auto GATE_SCOPE_BASE=origin/main ./tests/run.sh`, detached.
Gate: MODE: SCOPED -- 10 script(s) run, 34 scoped out (as the log's mode line states; the arch part ran the two scripts below).

arch_score.py rc=0 seconds=1952
arch_score_head.py rc=0 seconds=120
total rc=0 seconds=2074 (19:57:20Z -> 20:31:54Z)
FAIL lines: none. Output: ALL 603 ARCHITECTURE SCORE CHECKS PASSED; ALL 18 ARCHITECTURE SCORE HEAD CHECKS PASSED.

## Form 2: push form (main's push run, after merge)
Commit d49ef0daf9 (parents: 659aa761 previous main = HEAD^1, da51cdb5 PR head = HEAD^2; same tree).
Command: `RUN_PART=arch GATE_SCOPE=full GATE_SCOPE_BASE=659aa761a9d82437857193287e2270798c9fe431 ./tests/run.sh`.
Scope: prelude.py derives `scope: full` for a push event (line 676); range base = HEAD^1 = previous main.

arch_score.py rc=0 seconds=1819
arch_score_head.py rc=0 seconds=122
total rc=0 seconds=1943 (20:32:08Z -> 21:04:31Z), under the 3000 s threshold.
FAIL lines: none. Output: ALL TEST SCRIPTS PASSED.

## Notes
- Both trees are identical (d1ebca10), so the two forms compare the same content; only the parent order and gate scope differ.
- The line "FAIL" in the logs appears only inside an 'ok' check name ("named FAIL and rc 1"), not as a failure.
- Logs: arch-run.log (form 1) and push-run.log (form 2) are published beside this file, host paths replaced.
- The red-history lint was not read here (boxlint); it is read once per head before merge.
- Nothing was pushed to any branch other than this result ref; no PR, comment or other write.
