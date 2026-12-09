Fix review: merge 442433e46f8828b1ffd39a5ac811be403a18310d

bus-nonce: 8ef53d58741a8a51ad5105d3b587b661

## Summary

Round 1 handoff review of r11-hotfix-ci-ratchet-d09 at 442433e46f8828b1ffd39a5ac811be403a18310d (one file, tests/ci_ratchet.py, +64/-4), measured on origin/main 2d1d24a48c9c99978c9cfd8a8a82f57d9ad1fabe. Both production changes in the ratchet (the jobs read via _jobs_pages, the startup_failure skip in _walk) are killed by the self-test; every figure in the body re-derived at this head.

## Evidence

- RESULT: no pull request exists yet; there is no review packet and no CI to wait on before the PR opens, so no check run was read and no red is answered (owed-reds set printed by merge_train.py owed-reds: tests / mutation, tests / typing, validate / validate-hacs; none applies to a PR without checks).
- RESULT: roles drift since merge base: git diff merge-base...origin/main -- dev/governance/roles/ is empty (contract current).
- RESULT: self-test at head: ci-ratchet self-test: 89 checks, 0 failed (ev/selftest-head.txt).
- RESULT: M1 (_walk startup_failure guard -> if False:) killed: FAIL a startup_failure CI run with no jobs is out of the window ... CI push run 7 has no completed tests / * job (fail closed); 89 checks, 1 failed (ev/M1.txt).
- RESULT: M2 (jobs read reverted to main's --paginate --jq .jobs[] line) killed, rc 1: FAIL a run whose jobs read answers an empty jobs list ... failed (rc 0) : gh printed nothing, main's CI message verbatim; the next arm (two pages back to back) then raises JSONDecodeError in the self-test's fake, so no count line prints (ev/M2-full.txt). The body quotes only the FAIL line, which matches; the crash is a second kill, not a survivor.
- RESULT: both mutants together are the fix's full revert, so no pinned new arm passes with the fix reverted.
- RESULT: vacuous probe (proto/vacuous-probe): VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0 (ev/vacuous-probe.txt). Diff is under tests/ only; mutant_run.py draws no mutant, so the hand mutants above are the proof.
- RESULT: live read: gh api .../runs/47899994413/jobs?per_page=100 -> {"total_count":0,"jobs":[]} rc 0; run 47899994413 and 47899772944 both CI push completed startup_failure (ev/live-run-reads.txt).
- RESULT: live gather: head prints push runs: 16 (16 CI) (ev/gather-head.txt); main's ci_ratchet.py over the same live window refuses gh api repos/tvofi/heatpump_optimizer/actions/runs/47899994413/jobs?per_page=100 failed (rc 0) : gh printed nothing (ev/gather-main.txt).
- RESULT: critical_path_minutes over the head-gathered window: head 42.162, unread []; main's _walk over the same window refuses unread 11 consecutive times, escalated (fail closed): CI push run 47899994413 has no completed tests / * job; _walk is None on both startup_failure runs (ev/critical-path.txt; its first block is my own call with a str path, the TypeError there is the harness's, the re-run with Path follows).
- RESULT: attack, a window of nothing but startup_failure runs: still refuses no completed push CI or Tests runs in runs.json; cannot derive critical_path_minutes (fail closed) (ev/attack-all-startup-failure.txt): the skip cannot empty the window into a pass. The skip is narrow: jobs non-empty or any other conclusion still walks or refuses (null arms for failure, success, None pass).
- RESULT: closure select --diff 2d1d24a48c: MODE: SCOPED -- 2 script(s) run, 38 scoped out (ev/closure-select.txt); doc_claims: ALL 461 checks PASSED (ev/doc_claims.txt); structure.py: STRUCTURE RATCHET PASSED (ev/structure.txt).
- RESULT: git merge-tree --write-tree origin/main 442433e46f8828b1ffd39a5ac811be403a18310d: exit 0, tree 78565e16e3089393dc4a431786365d39de76b155; origin/main is still 2d1d24a48c, the body's base.
- RESULT: VERSION, manifest version, RELEASE_NOTES heading and both claim files untouched (diff names only tests/ci_ratchet.py); no golden moved, env_drift owes nothing.
- RESULT: D12 (owner order): the diff touches neither custom_components/ nor www/; no axis is reached, no matrix owed.
- RESULT: class: one seam (the jobs read in gather_runs is the only --jq '.jobs[]' read in the file); the body names the alternative of filtering startup_failure at listing and why it loses.
- RESULT: body head SHA equals the reviewed head; Forward-carry none, Red checks none, consistent with a pre-PR handoff.
- Instruments: the gather and critical-path calls are my own invocations of the file's own entry points (--gather-runs, critical_path_minutes), not a finder's harness; the finder's harness here is CI's ci-ratchet job, which this reproduces on the live window.
- Comms: seat_comms.sh init resumed a snapshot 7552c203 that is the head itself with no changes; no inbox command arrived.

## Findings

none
