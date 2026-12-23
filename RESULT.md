head=c541b389b3e5ed98125b78111a1cca2af1615ab9
main=352b31b694022c01ad6bd86f11ead7f905a88638
merged-tree=95dc696190d55941c7c63aa9e9b5e2fe52ef4fc0 (matches the full run)

VERDICT: FAIL

## Commands, rc and time

1. Replay of the merge: `git merge --no-edit 352b31b6...` into c541b389 in a detached worktree. rc=0, merged-tree=95dc6961 (match). Not timed.
2. Lease: `python3 tests/gate_lock.py take --label r2-4851` rc=0; `renew` rc=0 before each long run; `release` at end (see below).
3. `PYTHONPATH=<worktree>/tests/hastub python3 tests/harness_headers.py` (lease held):
   - First attempt capped at 230 s by my own `timeout 230`: killed, rc=124 at 230 s. Not a verdict; discarded.
   - Uncapped re-run: rc=1, wall time not recorded. 111 of 112 checks ok. One FAIL: dev/audit/rounds/round4/D7/sysid_estimator_frontier.py costs at most 50% of its CPU bound, cpu=306.1s against 240s (480s bound). Every other RESULT line matched its header.
   - The full run at this head reported the same check at cpu=248.1s, and a solo re-run there gave 229.1s. Main gave 230.4s. The timing varies across runs on this box.
4. `bash tools/pr/app_approve.sh --self-test` with PREPR_SKIP_CODE and PREPR_SKIP_CLOSURES unset, five runs:
   - run 1: rc=0, 54 s
   - run 2: rc=0, 54 s
   - run 3: rc=0, 53 s
   - run 4: rc=0, 52 s
   - run 5: rc=0, 55 s
   No rc 143 occurred, so no SIGTERM trace was needed.

## Reading

Self-tests are green in all five runs. The one red item is the harness-header CPU-time bound on sysid_estimator_frontier.py. It failed again on the uncapped re-run (306 s against 240 s). The brief's rule is VERDICT: PASS only if every run is rc 0, so the verdict is FAIL. No change was made to the branch.
