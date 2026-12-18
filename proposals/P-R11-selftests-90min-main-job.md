# governance / instrument-self-tests: "beat's job rows" step hang — diagnosis (2026-11-19 17:51Z)

## Verdict
No hang. The premise is wrong. The step "Show the beat's job rows refusing their own fixtures" on main run 44567897866
(job 135716032632) **started 17:45:50Z and finished success at 17:49:41Z** (3m51s). It is the *job* that is long,
not the step: on a push to main every self-test step runs under strace (tools/ci/selftest_step.sh), and the job
started 16:43:02Z. At 17:51Z it was on "Show the hook installer...".

## 1. What the step runs
.github/workflows/governance.yml:1368 (origin/main 9d65fe80b0, worktree ~/hpo-orch/r10s6/r11/wt-selftests-hang):
`python3 -I tools/audit/seat/beat_jobs.py --self-test | tee ...; grep -Eq '^beat_jobs self-test: N checks, 0 failed$'`.
This calls tools/audit/seat/beat_jobs_selftest.py:run. It has 173 cases and 121 mutants, and each mutant re-runs every case.
Everything goes through a fake runner, with no network, no gh and no token. The one real-process part is the loop-cwd arms:
a `sleep 120` child, then pgrep polled at most 100 times x 0.05 s, then real lsof through bj.sh, whose subprocess timeout is 3000 s.
There is no retry loop on the rate limit and no wait on the token. The fixture loops are bounded.

## 2. Timeouts
The step has no timeout-minutes. The job has `timeout-minutes: ${{ github.event_name == 'push' && 90 || 30 }}` (governance.yml:310),
so main's job is killed at 18:13:02Z at the latest.
Measured step durations: the cancelled run 44532235137 log (job 135588811032) shows the step 14:23:16 to 14:27:07, "294 checks, 0 failed".
On the last 10 main push runs the step lasted 1.8 to 3.9 min every time and always succeeded.

## 3. Capacity cost now
In-progress runs (17:48Z): 44571154175 (#3806), 44570828690 (#3734), 44567897866 (main), 44567349242 and 44567333335 (#3728),
44558475815 (#3711), 44540132172 (#3738), plus a stale Hassfest 39698473844.
**Jobs with this step in progress > 15 min: 0.** The only one with it in progress was main's, for 4 min.
- #3806 bd7eb6b2 (run 44571154175): instrument-self-tests completed **success** 17:24 to 17:48; this step took 29 s.
- #3821 1e0e175c: no run at that SHA. Its runs at 8c4cfd99 (44574465559 and 44574475298) are queued; the job is in progress since 17:33 with this step **skipped** by scope.

The capacity sink is real but it is elsewhere. Main's push job takes 47 to 91 min. 5 of the last 10 completed main push runs ran 87 to 90 min,
and 44532235137 was cancelled at the 90-min wall. Every one concluded failure or cancelled at the final drift step
"Refuse a self-test read set the committed table misses" (6 to 10 min, the last of the job).

## 4. Does #3806 touch it?
No. #3806 (head bd7eb6b2, base e893cd3d) changes only tools/ci/selftest_closures.json (+601) and dev/programme/delivery/3806.md (+1).
It fixes the **drift step's** red: the table lists the round-11 audit and survivor-triage dirs.
It does not change the beat step, beat_jobs*.py or any timeout.

## 5. Log
Withheld for the in-progress job. The cancelled main run 44532235137, job 135588811032, gives the log through REST
(`gh api --allow-escape-sequences repos/.../actions/jobs/135588811032/logs`; without the flag, gh refuses on escape sequences).
In it the beat step ran clean, and the job died at 14:50:10Z in the drift step: "##[error]The operation was canceled."

## Recommendation
(a) No action on the beat step, and **do not cancel 44567897866**: it is past the step, and its remaining steps
ran 15 to 27 min after this step on earlier runs. It will conclude by 18:13Z at the latest, almost certainly red or cancelled at
the drift step, which is main's known red. The train's wait ends then on its own. Then land #3806 (its instrument-self-tests is
already green), which turns main's drift step green.

(b) A one-line hotfix is not needed for this step. A step `timeout-minutes` on it would not change anything (worst case observed is 4 min).
If a guard is wanted, the real risk is the job's 90-min push wall: 5 of the last 10 runs ended within 3 min of it. That is a
proposal for round-end triage (shard the push job, or raise the push wall), not a hotfix on #3806 under the tooling freeze.

(c) The GraphQL quota is irrelevant here, because the step makes no API calls.
