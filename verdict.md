Fix review: blocked 64e893421b5939679c75b4686a79acd83f4587e6 harness: fixture-not-production-shape: the cited partial re-runs list carried-over codeql jobs with run_attempt equal to the run's, so the fix never fires and check 26 pins the real failure as expected

bus-nonce: 480eb3c520a4bcd8f9f065d7559805cd

## Block

The fix rests on the premise that a partial re-run lists a carried-over codeql job with a `run_attempt` below the run's. The two runs the body cites contradict that. Read through the REST jobs API at review time:

- Run 48272629671 (#4154). At attempt 3, the jobs whose pr-contract job 148249533702 failed list each codeql leg under a new job id with `run_attempt: 3` and `steps: []`. Their `started_at`/`completed_at` are copied from attempt 2: python is 148247557699 against 148195888307, started 09:40:24Z. At attempt 4, the `filter=latest` listing has the codeql legs at `run_attempt: 4` with `steps: []`.
- Run 48023103397 (#4120, job 147957456207). At attempt 3 the codeql legs list `run_attempt: 3` with `steps: []` and attempt 2's 2026-12-08T08:50:05Z `started_at`. At attempt 4 they list `run_attempt: 4`.

I replayed these listings through the head's `settled(jobs, attempt)` and `legs_uploaded(jobs, attempt)`. All three return `settled False`, `legs []` (ev/replay-real-listings-at-head.txt). So at this head `pr-contract` still fails closed on both cited runs with "this run's codeql jobs were not listed finished after 600 s".

The self-test explains why it stays green:
- Check 25's fixture (`run_attempt` 1 under a run at attempt 2) is a shape GitHub did not produce in either cited run.
- Check 26 (`run_attempt` equal to the run's, `steps: []`) is the production shape, and it asserts that this shape FAILs.

The "failing test first" null control therefore shows that the fixture fails, not that the production failure is fixed.

Signal that does separate the two cases, offered rather than prescribed: a carried-over job's `started_at` predates the attempt's `run_started_at` (`actions/runs/{id}/attempts/{n}`; attempt 4 of 48272629671 started 11:36:18Z, its codeql legs 09:40-09:41Z). A current-attempt leg that is mid-write starts after it. A re-cut must pin a fixture taken from a real listing (the ev/ JSON files), and must keep 23b and the mid-write control.

## Findings

none

## Evidence

- RESULT: head reviewed 64e893421b5939679c75b4686a79acd83f4587e6 (ev/HEAD.txt); round 1, full scope. Carry: dismissed: evidence, not a finding
- RESULT: `python3 -I tools/ci/codescan_wait.py --self-test` at head: 28 checks, 0 failed (ev/selftest-head.txt), matching the body's figure. Carry: dismissed: evidence, not a finding
- RESULT: real listings replayed through the head's code: settled False and no legs on all three (ev/run*-jobs*.json, ev/replay-real-listings-at-head.txt). Carry: dismissed: evidence, not a finding
- RESULT: `git merge-tree --write-tree origin/main <head>` rc=0, no conflict (ev/merge-tree.txt). Carry: dismissed: evidence, not a finding
- RESULT: `merge_train.py classify` printed `GREEN 64e89342... pending: none red: none` (ev/classify.txt). CI is green; the block is on the harness and the fix, not on CI. Carry: dismissed: evidence, not a finding
- RESULT: mutation re-run, D12 matrix, vacuous probe: not run. The block does not turn on them, and the diff touches no `custom_components/` or `www/` (D12 not reached). Carry: dismissed: evidence, not a finding
