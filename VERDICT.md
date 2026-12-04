Fix review: merge 36825dce5205b85f5fa5e77cdec09458cc32c09e

bus-nonce: 8aad34403adb46521e89b215f5e18948

## Scope

Round 2 of R11-CARRY-RELAY-P12 part 1. This is a delta review over the reviewed head d4f808b49cb3b192098d93a7c77789aedc68562a. The delta is three commits (a053b96149, c5e19dc537, and the merge 36825dce52). It touches `tools/audit/seat/cloud_relay.sh` only, +19/-4, so it does not widen the review: there is no `custom_components/` change.

## Previous verdict's block: resolved

- The round-1 block was this: `job_run` recorded its pid as `$BASHPID`, which bash 3.2 leaves empty, so every live job read dead. The delta removes that line. The launching subshell now writes the wrapper's pid as its `$!` before it returns: `( set -m; job_run ... & echo "$!" > "$bd/pid" )`. `$!` is set in bash 3.2. With `set -m`, `$!` is the pid of the backgrounded `job_run` subshell, which is the wrapper that `wait`s on the update. The pid file now exists when the foreground `( ... )` returns, so deleting the 5 s pid poll is sound. The slot lock copy `cp -f "$bd/pid" "$sl/pid"` still runs after the pid is written, which covers (d).
- `self_test` now starts with `unset BASHPID`. Once unset, bash 5 drops the variable's special meaning, so every row runs with bash 3.2's pid semantics. That is the null control the round-1 verdict asked for. The new rows assert three things: the pid equals the running update's parent, `job_live` is true, and `job_locks` names the branch lock. A fourth row checks that the recorded process ends with the job.
- `git grep -n BASHPID` at the head: in `cloud_relay.sh`, the variable appears only in the launch comment (line 819) and the self-test (lines 1123, 1124, 2156). No executed production line reads it.

## Evidence

- Head reviewed: 36825dce5205b85f5fa5e77cdec09458cc32c09e (ev/HEAD.txt). Delta: ev/delta.diff.
- At the head, unmodified, Linux bash 5 with `unset BASHPID` in force: `cloud_relay self-test: 549 checks, 0 failed` (ev/selftest-head.log, 3m11s).
- My mutant `mut:bashpid` is the fix's own revert: `echo "$BASHPID" > "$jd/pid"` restored as `job_run`'s first line, the launcher's `echo "$!"` dropped and the pid poll restored (ev/mut-revert.diff). It gives `549 checks, 76 failed` (ev/selftest-mut-revert.log), the same as the body's figure. The first failing row is `a handoff ahead of its PR runs update_pr with branch and code sha (rc=2, want 0)`, as the body states. All three new pid/live/lock rows fail, and so does `once its status is written the next pass reaps it`.
- My mutant `mut:emptypid` writes `echo "" > "$bd/pid"` at the launch (ev/mut-empty.diff). It gives `549 checks, 9 failed` (ev/selftest-mut-empty.log). The three new pid/live/lock rows fail, and so does the reap row.
- `git merge-tree --write-tree origin/main 36825dce52...` at origin/main db1bf0b2f5: rc 0, tree fda28bb3b2, no conflict (ev/merge-tree.txt).
- CI: `merge_train.py classify 36825dce5205b85f5fa5e77cdec09458cc32c09e --pr 4078` printed `GREEN 36825dce5205b85f5fa5e77cdec09458cc32c09e pending: none red: none` (rc 0, ev/classify.log). The packet digest showed `tests / nightly-status` as a failure. That context is not in `merge_train.py owed-reds` and classify reads the head GREEN, so it owes no `## Red checks` answer.
- The body's null-control figure (`549 checks, 1 failed` with `unset BASHPID` removed) is not re-derived here.
- VERSION, the manifest version and the RELEASE_NOTES heading are not in the diff.

## Notes

- Body wording: the "bash-4 pid seams" evidence line says `cloud_relay.sh` holds `BASHPID` "only in the comment above the launch line". The self-test also names it at lines 1123, 1124 and 2156, but no executed production line reads it, so the claim's substance holds. Carry: dismissed: wording only; the self-test lines are the null control itself, and no production line reads BASHPID

## Friction

- In the reviewer's clone, `git status` shows one untracked path, `".git\n/"`. It is an artifact of the cloud environment, not of this PR, and was left untouched. Carry: dismissed: seat environment, not this PR
