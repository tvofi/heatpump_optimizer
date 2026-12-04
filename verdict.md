Fix review: merge 2015d1f50c7b32f84bfd79c71fb2db8f85ef5d4c

bus-nonce: b62012edf2b1d1f0caa0553629d3e87e
pending-ci: gate

## Evidence

- Round: third. Delta review 09960176bf04715abf4fe704ee48f42ffdaabf5b..2015d1f50c7b32f84bfd79c71fb2db8f85ef5d4c: one file, tools/audit/seat/bus.sh, 2 insertions and 2 deletions, self-test lines 1812-1813 only (ev/delta.txt). The head is the merge of 27cbaf896a onto the PR branch. Its tree f6c9f50666 is identical to 27cbaf896a's. No production code is touched, so the review does not widen.
- Check 1, the C8 compound has its own expect: the refusal compound (`[ $rc != 0 ]`, the not-ready line, nothing in state/posted, calls unchanged, no `BUS posted`) is now joined by `&&` to the signed-not-posted and stage-verdict conjuncts. One `expect "card C8: ..." $?` at line 1815 reads the whole chain, and no statement sits between them (ev/delta.txt).
- Check 2, the inversion mutant: changing line 1811 `[ $rc != 0 ]` to `[ $rc = 0 ] && false`, run in a detached worktree at the head, gives `bus self-test: 252 checks, 1 failed`, rc 1, with FAIL on "card C8: a merge verdict at a head the verdict stage reads not ready ..." (ev/mut-c8dead.diff, ev/mut-c8dead.txt). Round 2 showed that 0 failed at 09960176bf, so the arm is now live.
- Check 3, snp-rc0: changing line 1045 `return 1` to `return 0` gives `bus self-test: 252 checks, 2 failed`, rc 1. Both card C8 and "part B: a poster refusal ... and confirm exits nonzero" fail (ev/mut-snprc0.diff, ev/mut-snprc0.txt).
- Check 4, the baseline at the head: `bash tools/audit/seat/bus.sh --self-test` gives `bus self-test: 252 checks, 0 failed`, rc 0, wall 1m46s (ev/baseline.txt). The diff touches nothing outside those two lines.
- Body figures: the body's head, c8-dead and snp-rc0 lines (252/0, 252/1, 252/2, with the named FAIL arms) reproduce exactly at this head.
- The body's `## Red checks` names code-scanning alert 70 (py/overly-permissive-file, open on main since 2026-11-30 in tests/case_select.py, not touched by this diff) (ev/body-red-checks.txt).
- Merge: `git merge-tree --write-tree origin/main 2015d1f50c7b32f84bfd79c71fb2db8f85ef5d4c` exits 0 with tree 5d6b99f20f, against origin/main 2747609a02 (ev/merge-tree.txt).
- CI: `merge_train.py classify 2015d1f50c7b32f84bfd79c71fb2db8f85ef5d4c --pr 4068` read rc 3 `WAIT ... pending: gate red: none` at every poll from 01:10:28 to 01:50:27 UTC, 32 polls (ev/classify-poll.txt). The review was complete, so this verdict carries the `pending-ci:` line. The check list is in ev/checks.txt.

## Red checks

- gate (job 144732351554, in the owed-reds set): failed at 01:14:49 UTC with `FAIL repos/tvofi/heatpump_optimizer/actions/runs/47239943125/jobs: HTTP 502 Server Error`. That is a GitHub API outage inside the job's read of the run, outside this repository and this diff (ev/gate-red.txt). classify still reads it as pending (`red: none`), so it is not a block. The relay posts only once classify reads GREEN at this head.
- tests / nightly-status and the cancelled budget-raise-gate and tests / briefs are not in the owed-reds set (ev/owed-reds.txt), so they are neither answered nor a block.

## Findings

None. This delta settles round 2's block, and no new defect, survivor or deferral was found.

## Friction

- The frugal routing hook refused the reviewer's own classify polling after 5 inline Bash calls. The wait was handed to a scout subagent. Carry: dismissed: a seat-environment hook, not a defect of this pull request
- The session's checkout had an untracked path literally named `.git\n/` that this seat did not create. A stop hook asked for it to be committed and pushed. This was not done, because the brief allows writing only the probe ref. Carry: dismissed: a stray path in the cloud checkout, not in this pull request
