Fix review: blocked c5a8801ae565233a86f25244cf84690123a0d684 ci-red: required context gate is red because tests / closures was cancelled at its own 100-minute limit

bus-nonce: 3c2939e9a2a8c95517463e8941ff1539

First review round, full scope.

## Block

- The required context `gate` is red at this head: `FAIL tests / closures: cancelled (this run)` (check-run 158221560173, CI run 51202238782 attempt 1). `merge_train.py classify --pr 4840` exits 1. Release: a re-run of that run's failed jobs in which `tests / closures` finishes, with `classify` then GREEN. No defect was found in the diff and no code change is asked for; this reviewer did not trigger the re-run.

## Findings

- `tests / closures` (`timeout-minutes: 100`, tests.yml:2163) has almost no margin on a full re-record. Here check-run 158149333572 was stopped by "The job has exceeded the maximum execution time of 1h40m0s", with 29 of 30 finished recordings at exit 0 and tests/stress.py at exit 1 (see Evidence); successful runs on main in the sampled window reach 95 to 98 minutes (ev/closures-history.txt). It is the same fault class this PR repairs in two other jobs, and it will recur. The scout search of the round-12 roster found no open group that owns it. Carry: #3394
- `field_coverage.mjs` took 370.6 s on job 158028547696, past the follow-up trigger the R10 root-cause record set (five minutes alone). The body dismisses making it incremental as "tracked separately" but names no tracker, and the same search found none. Carry: #3394

## Notes

- Note: root-cause-unanswered: the body's `## Red checks` says `none`; `gate` and `tests / closures` are concluded reds at this head and are not named.
- Note: stale-line: the body cites governance.yml:74; at this head the key is on line 75, since the comment grew by one line.
- Note: wording: "on base" describes job 158028547696, which ran on PR #4834's run at ddc487de with the check source restored from its base, not on a main commit.

## Evidence

- RESULT why closures ran out of time: recording tests/stress.py took 48m 35s here, against 16 to 42 minutes in the 27 other runs read (ev/stress-history.txt), which fits a slow runner. Its exit 1 does not by itself fail the lane: job 157391877254 on main recorded the same exit 1 and concluded success at 98 minutes. The diff does not touch stress.py or any production file. The reason for the exit 1 is unread: the job log does not carry the script's output, and the artifact host is refused by this seat's network policy.
- RESULT mutation proof, re-run with a reviewer-built driver (ev/mut.py) that executes the tree's own `_PT_` block: head 3 of 3 checks pass; tests.yml back to 10 fails 2 (`10 != 20`); `_PT_JOB_CANON` back to 10 fails 2 (`20 != 10`); merge base 7aaeca63f4 passes 3 of 3. Output in ev/mutants.txt.
- RESULT the policy-docs value is read by none of those three checks: setting it to 10 or deleting it leaves them passing. The body claims an exact-match pin for graders-head-copy only, so nothing it states is contradicted.
- RESULT timings re-derived from the Actions API: both attempts of run 51167226096 ran 10m 15s, with checkout 82 s, policy_lint 42 s and field_coverage cancelled at 484 s and 486 s; job 158028547696 in eastus took 9m 47s, field coverage 370.6 s.
- RESULT null control: at c6dc0116 both jobs read `timeout-minutes: 10`.
- RESULT population: the jobs that run the full field_coverage.mjs program are policy-docs and graders-head-copy, and the diff raises both. The third call, governance.yml:635, belongs to another job with its own limit.
- RESULT the raised limit was not exercised past 10 minutes at this head: policy-docs passed in 6m 7s (field coverage 216.9 s), and graders-head-copy skipped its grader steps because this diff touches no pinned grader.
- RESULT merge: `git merge-tree --write-tree origin/main c5a8801ae565233a86f25244cf84690123a0d684` exits 0 against main c2f41ca8.
- RESULT the diff touches no production file, golden, claim file, closures.json, VERSION or notes heading, so env_drift, the D12 matrix and the visual check have no subject, and a green mutation lane is no evidence here.
- RESULT not verified: the body's "hung past 34m" local run of entities.py. CI's four fast shards passed at this head.
