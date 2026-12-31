# D11-s4, audit round 13: seat instruments a-o, steps M4 and M5

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. Machine: 4-core cloud box.

## Method

The seat's 75 cells hold 918 refusal sites (`sites.py`): a non-zero `exit` or `return`, a `raise`, a `die`. Each was turned into success in a private clone and the tool's own self-test run (`mutants.py`); `control.py` is the unperturbed arm. A site a self-test never executes was read from a log written by an instrumented copy, and driven as well where a run takes under 25 s. Cells with no such site had each function emptied (`empties.py`). Seconds quoted anywhere are provisional.

## Findings

### D11-s4-01 (high, bug): agy_cloud_admin_merge.py exits 0 saying 'restored' when it left main's ruleset disabled

When the PUT that re-enables ruleset main-protect-checks fails, or answers 0 without taking, agy_cloud_admin_merge.py prints `MERGED ... restored to active` and exits 0 with enforcement still `disabled`.

run_admin_merge's finally block prints CRITICAL to stderr on rc_res != 0 or a failed read-back, and nothing after it reads either result; the ledger line, the MERGED line and `return 0` follow. The PUT is tried once. A SIGTERM during the merge call skips the finally block and also leaves `disabled`.

- Number: 2 (failing-restore arms (2) that end exit 0, stdout 'restored to active', stubbed enforcement not active). `PYTHONPATH=tests/hastub /root/venv-ci/bin/python3 dev/audit/rounds/round13/D11/s4/ruleset_restore.py`
- Perturbation: raise SystemExit after the finally block when the restore PUT or its read-back fails (a copy, in the harness) -> 0
- Null control: the restore works: exit 0, enforcement active, RESULT null=0
- Property: A step that lifts a protection reports success only after it has read the protection back in place.
- Seams: `grep -rnE '"disabled"|enforcement' tools --include=*.sh --include=*.py --include=*.mjs`
- Fix: Retry the restore, exit non-zero naming the ruleset when the read-back is not the original enforcement, convert SIGTERM so the finally block runs, and add both arms to the self-test (its only restore case is a failed merge with a working restore).

### D11-s4-02 (medium, bug): a1_dispatch_arms.sh extracts the wrong workflow step by index and derives no case, exit 0

At the baseline a1_dispatch_arms.sh prints `<none derived>` for all 3 arms its header expects as skip, scoped and full, and exits 0.

It takes `jobs["closure-scope"]["steps"][2]`; steps[2] is now `laneskip`, and the `decide` step it is written for is at index 10 of 11. The missing case is printed as text and no status is set.

- Number: 0 (arms (of 3) whose printed closure-scope case equals the script's own EXPECTED RESULT line). `PYTHONPATH=tests/hastub /root/venv-ci/bin/python3 dev/audit/rounds/round13/D11/s4/a1_step_index.py`
- Perturbation: pick the step whose id is `decide` instead of steps[2] -> 3
- Property: An instrument that reads one step of a workflow finds it by its id, and fails when the step or its answer is missing.
- Seams: `grep -rnE '\["?steps"?\]\[[0-9]+\]' tools tests dev/audit/harnesses`
- Fix: Select by id, exit non-zero on an underived case, compare with the expected cases as a `--self-test`; or delete it, since nothing calls it and no page names it.

### D11-s4-03 (medium, bug): beatd.py --self-test checks out origin/main in the checkout it is run from

Run from a clean checkout that is behind origin/main on a seat path and holds no commit of its own, beatd.py --self-test moves that checkout's HEAD to origin/main and fails its own SIGTERM case.

case2's `_case2_term` starts the shipped beatd.py without --once, so after its job's PASS `fresh` runs against parents[3], the real checkout, and does `git checkout --detach origin/main` (`-B <branch>` on a branch). A tree pinned to a baseline or a review SHA is silently measured at another commit from then on; it happened to four of this seat's clones.

- Number: 1 (runs (of 1) of beatd.self_test(['2'], False) after which HEAD of the holding checkout differs). `PYTHONPATH=tests/hastub /root/venv-ci/bin/python3 dev/audit/rounds/round13/D11/s4/beat_checkout.py`
- Perturbation: `fresh` returns at once in the beatd.py the self-test starts -> 0
- Null control: origin/main equal to HEAD: HEAD unmoved, 0 failed checks; a dirty tree: unmoved
- Property: A self-test changes nothing outside its own temporary directory, the checkout it runs from included.
- Seams: `grep -nE '_beat\(prog|str\(prog\)' tools/audit/seat/beatd.py`
- Fix: Run the self-test's beats from a copy of the program in a throwaway repository, or refuse `fresh` under a self-test environment switch.

### D11-s4-04 (medium, hygiene): Five seat instruments have no self-test, and selftest_wiring.py --check passes them

5 of the 69 executable instruments in this seat's cells carry no self-test although dev/audit/README.md says each does, and selftest_wiring.py --check exits 0 on them and on a newly planted one.

selftest_wiring.py enumerates files that mention a self-test and asks whether CI runs it; a file with none is outside its universe, for wiring and for the INSTRUMENTS.md index alike. Three of the five (a1_dispatch_arms.sh, ancestry_calls.sh, ci_predict_replay.sh) have no caller and no page either. D11-s4-02 is what that costs.

- Number: 5 (non-selftest .sh/.py cells of D11-s4 whose text holds no self-test key). `PYTHONPATH=tests/hastub /root/venv-ci/bin/python3 dev/audit/rounds/round13/D11/s4/no_control.py`
- Perturbation: add a self-test to one of the five -> 4
- Null control: a planted self-testing, unwired instrument is refused (exit 1); the planted one with no self-test is not (exit 0)
- Property: Every tracked seat instrument has a control CI runs, or stands on a named exemption list.
- Seams: `for f in $(git ls-files 'tools/audit/seat/*.sh' 'tools/audit/seat/*.py'); do grep -qE 'self[-_]?test' $f || echo $f; done`
- Fix: Make --check refuse an instrument without a self-test unless listed with a reason; delete the uncalled ones and give autofix_statuses.sh and nightly_ha_local.sh a stubbed one.

### D11-s4-05 (medium, bug): 345 of 909 refusal sites can be turned into success with the tool's self-test still green

Of 909 refusal sites (nonzero exit or return, raise, die) in the seat's self-tested instruments, 345 can be neutralised and `--self-test` still exits 0; the six named in survivor_check.py include handoff_push.sh's `code head is not under handoff` and `MERGE CONFLICT`.

326 of them are never executed by the self-test, 19 are executed and nothing is asserted. Most are `could not read` arms: the case a fail-closed tool exists for. 318 sites are held.

- Number: 6 (of 6 refusal sites named in survivor_check.py, neutralised one at a time, those after which `--self-test` exits 0). `PYTHONPATH=tests/hastub /root/venv-ci/bin/python3 dev/audit/rounds/round13/D11/s4/survivor_check.py`
- Perturbation: add `main(['--bogus']) == 2` to gh_calls.py's self-test -> 5
- Null control: handoff_push.sh's case-twin REFUSE, neutralised the same way, turns its self-test red; a comment-only edit of bus.sh leaves its self-test green
- Property: Neutralising any refusal of an instrument turns its self-test red.
- Seams: `python3 dev/audit/rounds/round13/D11/s4/sites.py`
- Fix: One instrument (M5): run sites.py's enumeration over a changed tool in instrument-self-tests, log which sites the self-test reaches, and hold the unreached count per tool in a budget that only goes down.

### D11-s4-06 (low, bug): ci_predict_replay.sh reports 0 replay failures when the pull request's commits cannot be read

With the API failing on the pull read, the merged read or the commit listing, ci_predict_replay.sh prints `replay failures (API or worktree): 0` and exits 0, against its header's `counted and printed, never swallowed`.

The listing sits in `for sha in $(gh api ...)`, whose status is discarded: no commit is replayed and nothing is counted. The two pull reads send stderr to /dev/null and leave the base at origin/main, so the replay judges a merged pull request against the wrong base.

- Number: 3 (kinds of API call (of 4) whose failure leaves the printed failure count at 0 and the exit status 0). `PYTHONPATH=tests/hastub /root/venv-ci/bin/python3 dev/audit/rounds/round13/D11/s4/swallow.py`
- Perturbation: route the commit listing through the failure counter -> 2
- Null control: no call fails: count 0; a failing check-runs read is counted, 1
- Property: Every API read of an instrument that prints a failure count is in that count.
- Seams: `grep -nE 'gh api' tools/audit/seat/ci_predict_replay.sh`
- Fix: Count all three reads, or delete the script with D11-s4-04.

## Refusal sites per instrument

Held: neutralised, self-test red. Green: neutralised, self-test still 0. Never run: not executed by the self-test, so not driven again.

| instrument | sites | held | green | never run |
|---|---|---|---|---|
| a1_dispatch_arms.sh | 4 | no self-test | - | - |
| agy_board.sh | 1 | 1 | 0 | 0 |
| agy_capacity_sample.py | 3 | 2 | 1 | 0 |
| agy_cloud_admin_merge.py | 29 | 27 | 2 | 0 |
| agy_cloud_dispatch.py | 18 | 10 | 8 | 0 |
| agy_compact_done.sh | 2 | 1 | 1 | 0 |
| agy_dispatch_brief.py | 6 | 1 | 5 | 0 |
| agy_sync_from_claude.py | 4 | 1 | 3 | 0 |
| agy_wake.sh | 2 | 2 | 0 | 0 |
| ancestry_calls.sh | 1 | no self-test | - | - |
| autofix_statuses.sh | 2 | no self-test | - | - |
| bare_array.py | 2 | 2 | 0 | 0 |
| batch_build.py | 20 | 20 | 0 | 0 |
| beatd.py | 23 | 0 | 0 | 0 |
| body_patch.sh | 36 | 18 | 18 | 0 |
| body_push.sh | 15 | 2 | 13 | 0 |
| bus.sh | 199 | 26 | 0 | 110 |
| carry_fold.py | 2 | 0 | 2 | 0 |
| churn_guard.py | 11 | 11 | 0 | 0 |
| ci-watch.sh | 4 | 2 | 2 | 0 |
| ci_critpath.py | 5 | 3 | 2 | 0 |
| ci_pause.py | 1 | 0 | 1 | 0 |
| ci_predict_replay.sh | 0 | no self-test | - | - |
| ci_priority.py | 3 | 2 | 1 | 0 |
| ci_probe.py | 27 | 22 | 5 | 0 |
| ci_rerun.py | 1 | 0 | 1 | 0 |
| ci_supersede.sh | 3 | 1 | 2 | 0 |
| closeout.py | 11 | 6 | 5 | 0 |
| cloud-setup.sh | 3 | 3 | 0 | 0 |
| cloud_dispatch.py | 58 | 45 | 13 | 0 |
| cloud_relay.sh | 59 | 0 | 0 | 21 |
| content_guard.py | 8 | 2 | 6 | 0 |
| corpus_mirror.py | 13 | 9 | 4 | 0 |
| daemonize.py | 1 | 0 | 1 | 0 |
| delivery_row.sh | 2 | 0 | 2 | 0 |
| failure_logs.sh | 3 | 1 | 2 | 0 |
| features_block.py | 3 | 2 | 1 | 0 |
| finder_overlap.py | 8 | 6 | 2 | 0 |
| gh_calls.py | 5 | 1 | 4 | 0 |
| gh_read.py | 1 | 1 | 0 | 0 |
| gh_read_run.py | 1 | 1 | 0 | 0 |
| handoff_push.sh | 10 | 1 | 9 | 0 |
| head_ready.py | 3 | 1 | 2 | 0 |
| heartbeat.sh | 6 | 4 | 2 | 0 |
| hooks_setup.py | 3 | 0 | 0 | 0 |
| hpo_exec.sh | 3 | 2 | 1 | 0 |
| ledger.py | 25 | 10 | 15 | 0 |
| loop_ledger.py | 1 | 1 | 0 | 0 |
| merge_pr.sh | 23 | 18 | 0 | 5 |
| merge_train.py | 153 | 0 | 0 | 55 |
| mutant_router.py | 5 | 5 | 0 | 0 |
| mutant_run.py | 25 | 21 | 1 | 3 |
| nightly_ha_local.sh | 2 | no self-test | - | - |
| offline_spy.py | 2 | 0 | 2 | 0 |
| open_driver.py | 4 | 4 | 0 | 0 |
| open_pr.sh | 10 | 0 | 0 | 0 |
| orchestrator_tick.py | 2 | 0 | 2 | 0 |
| origin_scan.py | 4 | 2 | 2 | 0 |
| outside_intake.py | 5 | 1 | 4 | 0 |
| owed_unactioned.py | 11 | 8 | 3 | 0 |
| owed_watch.py | 9 | 9 | 0 | 0 |
| owner_only.py | 12 | 0 | 0 | 1 |

Totals: 918 sites, 318 held, 150 green, 195 never run, 9 without a self-test, 246 not driven.

A kill can come from the self-test's own mutant arm finding its anchor text changed, so `held` is an upper bound and the finding's count a lower one. Sites that guard the host's or an account's name are in the totals and are not named here.

Emptied functions, self-test green: `agy_cloud_health.py:_fmt_age`, `agy_cloud_health.py:main`, `beat_jobs.py:fold`, `beat_jobs.py:_last_err`, `beat_jobs.py:main`, `bottleneck_check.py:live_metrics`, `bottleneck_check.py:main`, `flow_metrics.py:main`, `gantt_drift.py:run`, `gantt_drift.py:main`, `flow_metrics.py:report`, `handover_prompt.py:main`, `moved_paths.py:main`, `beatd.jobs.json:unknown key`. `main` emptied never starts the self-test and exits 0; the CI step's tally grep is what catches that.

## The five without a self-test

Driven by hand: a1_dispatch_arms.sh with an interpreter lacking PyYAML (2) and outside a repository (1); ancestry_calls.sh without its helper (2); autofix_statuses.sh with a page count of `abc` (2) and a file as out-dir (2); nightly_ha_local.sh with no version (2) and as a non-root user (2). ancestry_calls.sh run as documented answers 520 and 2 calls for 520 and 2 commits. nightly_ha_local.sh's full run (a Home Assistant install) was not started: M4 needs its refusals only.

## M5: what to mechanise

1. A refusal-site ratchet in instrument-self-tests (D11-s4-05): sites.py and the reach log exist in this directory; one extra self-test run per changed tool; no policy line.
2. selftest_wiring.py refusing an instrument with no self-test and no listed exemption (D11-s4-04): a second set difference over the file list it already reads.
3. A guard around every self-test step comparing `git rev-parse HEAD` and `git status --porcelain` before and after (D11-s4-03): two git calls per step in tools/ci/selftest_step.sh, no policy line.
4. Deleting a1_dispatch_arms.sh, ancestry_calls.sh and ci_predict_replay.sh, which nothing calls and no page names, costs nothing and closes D11-s4-02 and D11-s4-06.

Ranked by the standard they serve: D11-s4-01 (NIST AI 100-1 GOVERN; OpenSSF Branch-Protection), then 1, 2, 3, 4.

## Non-findings

- Every cell that owns a self-test passes it unperturbed at the baseline (beatd.py once its checkout is not behind origin/main; bus.sh was red in 2 of its first 4 unmodified runs, on the loaded box, the failing check not captured): exit 0 for each; 6 further cells own no --self-test of their own. `PYTHONPATH=tests/hastub /root/venv-ci/bin/python3 dev/audit/rounds/round13/D11/s4/control.py CLONES OUT.jsonl 4`
- A sound share of refusals is held by the self-tests: 318 of 909 neutralised sites turn the self-test red. `PYTHONPATH=tests/hastub /root/venv-ci/bin/python3 dev/audit/rounds/round13/D11/s4/mutants.py mutate CLONES OUT.jsonl 4`
- The reach log is trustworthy: no site it calls unreached can turn the self-test red: 0 of 127 driven. `PYTHONPATH=tests/hastub /root/venv-ci/bin/python3 dev/audit/rounds/round13/D11/s4/mutants.py mutate CLONES OUT.jsonl 4`
- bus.sh's self-test reddens on behaviour, not on the file having been edited: exit 0. `comment-only edit of bus.sh, then bash tools/audit/seat/bus.sh --self-test`
- merge_pr.sh, churn_guard.py, batch_build.py, mutant_router.py, open_driver.py, owed_watch.py and cloud-setup.sh hold every refusal their self-test reaches: 0 reached survivors. `PYTHONPATH=tests/hastub /root/venv-ci/bin/python3 dev/audit/rounds/round13/D11/s4/mutants.py mutate CLONES OUT.jsonl 4`
- A job table beatd.py would refuse does not pass CI: hooks_setup.py's self-test goes red on it (beatd, beat_jobs, carry_fold and selftest_wiring stay green): controls_red=1, null 0. `PYTHONPATH=tests/hastub /root/venv-ci/bin/python3 dev/audit/rounds/round13/D11/s4/job_table.py`
- A self-testing instrument that no workflow runs is refused: selftest_wiring.py --check exit 1. `PYTHONPATH=tests/hastub /root/venv-ci/bin/python3 dev/audit/rounds/round13/D11/s4/no_control.py`
- The refusals of the five instruments without a self-test fire when driven by hand: 8 of 9 sites exit non-zero; the ninth (a failed cd in repo_root) has no input that reaches it. `see REPORT.md, `The five without a self-test``
- autofix_statuses.sh reports a total API outage as failures beside its zero counts: page failures: 1, exit 0. `gh stubbed to fail; bash tools/audit/seat/autofix_statuses.sh OUT 1`
- M5: no further mechanisation is proposed for the 59 cells code already runs: 59 of 75 named by code. `python3 dev/audit/rounds/round13/D11/s4/wired.py`

## Coverage

- D11.M4: 75 of 75. Below the 75 cells the unit is the refusal site: `python3 dev/audit/rounds/round13/D11/s4/sites.py` prints 918. 9 sit in the five instruments without a self-test (each refusal driven by hand, and it fires); of the other 909, 318 are held by the self-test, 150 were neutralised with it green and 195 are never executed by it (reach log; of 127 unreached sites also driven, 0 turned it red). 246 sites undriven. The 7 .py cells with no site had each top-level function emptied: 90 mutants, 13 green, 7 of those `main`. The 5 *_selftest.py cells are the controls of their parents and were perturbed through them; beatd.jobs.json by an unknown key. C11's file was removed before the baseline (e5f88abab7). C1-C5, C14-C88 and C90 lie in other D11 seats' cells; of C89 and C91 this seat's share is examined, the rest is theirs.
- D11.M5: 75 of 75. `dev/audit/rounds/round13/D11/s4/wired.py`: 59 of 75 cells are named by code outside their self-test, 16 are run by hand, 4 of those named by no page (one, open_driver_selftest.py, is imported by its parent). The mechanisation proposals are in REPORT.md.

## Leads

- .github/workflows/governance.yml (instrument-self-tests step outside-intake (line 516)): runs outside_intake.py --self-test on exit status alone, without the `N checks, 0 failed` grep its neighbours carry; a self-test emptied to return 0 would pass
- tools/audit/seat/selftest_wiring.py (--check): the seam rule of D11-s4-04 over the p-z instruments: count those with no self-test
- tools/audit/seat (instruments p-z): the refusal-site census of D11-s4-05 (sites.py, mutants.py) applies unchanged to them

## Unfinished

refusal sites not driven: beatd.py:147, beatd.py:150, beatd.py:154, beatd.py:159, beatd.py:164, beatd.py:168, beatd.py:170, beatd.py:174, beatd.py:177, beatd.py:179, beatd.py:181, beatd.py:183, beatd.py:185, beatd.py:276, beatd.py:278, beatd.py:284, beatd.py:286, beatd.py:451, beatd.py:511, beatd.py:521, beatd.py:546, beatd.py:657, beatd.py:912, bus.sh:492, bus.sh:493, bus.sh:494, bus.sh:511, bus.sh:512, bus.sh:519, bus.sh:527, bus.sh:530, bus.sh:569, bus.sh:573, bus.sh:601, bus.sh:617, bus.sh:630, bus.sh:631, bus.sh:633, bus.sh:650, bus.sh:655, bus.sh:657, bus.sh:694, bus.sh:697, bus.sh:717, bus.sh:756, bus.sh:771, bus.sh:799, bus.sh:809, bus.sh:818, bus.sh:825, bus.sh:832, bus.sh:837, bus.sh:854, bus.sh:944, bus.sh:955, bus.sh:956, bus.sh:971, bus.sh:980, bus.sh:1001, bus.sh:1018, bus.sh:1020, bus.sh:1030, bus.sh:1045, bus.sh:1049, bus.sh:1078, bus.sh:1086, bus.sh:1123, bus.sh:1133, bus.sh:1136, bus.sh:1144, bus.sh:1170, bus.sh:1205, bus.sh:1207, bus.sh:1208, bus.sh:1245, bus.sh:1252, bus.sh:1263, bus.sh:1269, bus.sh:1305, bus.sh:1347, bus.sh:1360, bus.sh:1364, bus.sh:3197, bus.sh:3209, bus.sh:3211, bus.sh:3212, cloud_relay.sh:181, cloud_relay.sh:231, cloud_relay.sh:232, cloud_relay.sh:233, cloud_relay.sh:237, cloud_relay.sh:239, cloud_relay.sh:248, cloud_relay.sh:252, cloud_relay.sh:264, cloud_relay.sh:265, cloud_relay.sh:280, cloud_relay.sh:287, cloud_relay.sh:322, cloud_relay.sh:327, cloud_relay.sh:331, cloud_relay.sh:360, cloud_relay.sh:364, cloud_relay.sh:386, cloud_relay.sh:387, cloud_relay.sh:556, cloud_relay.sh:566, cloud_relay.sh:570, cloud_relay.sh:571, cloud_relay.sh:594, cloud_relay.sh:600, cloud_relay.sh:644, cloud_relay.sh:691, cloud_relay.sh:699, cloud_relay.sh:709, cloud_relay.sh:775, cloud_relay.sh:786, cloud_relay.sh:787, cloud_relay.sh:1000, cloud_relay.sh:1002, cloud_relay.sh:1022, cloud_relay.sh:1129, cloud_relay.sh:1236, cloud_relay.sh:1243, hooks_setup.py:120, hooks_setup.py:568, hooks_setup.py:570, merge_train.py:326, merge_train.py:633, merge_train.py:649, merge_train.py:652, merge_train.py:1212, merge_train.py:1409, merge_train.py:1412, merge_train.py:1414, merge_train.py:1895, merge_train.py:2084, merge_train.py:2277, merge_train.py:2282, merge_train.py:2289, merge_train.py:2456, merge_train.py:2620, merge_train.py:2622, merge_train.py:2686, merge_train.py:2704, merge_train.py:2714, merge_train.py:2748, merge_train.py:2771, merge_train.py:2793, merge_train.py:2806, merge_train.py:2920, merge_train.py:3072, merge_train.py:3149, merge_train.py:3323, merge_train.py:3604, merge_train.py:3614, merge_train.py:3624, merge_train.py:3702, merge_train.py:3708, merge_train.py:3800, merge_train.py:3808, merge_train.py:3814, merge_train.py:3829, merge_train.py:3834, merge_train.py:3866, merge_train.py:3880, merge_train.py:3911, merge_train.py:3932, merge_train.py:3977, merge_train.py:3986, merge_train.py:4124, merge_train.py:4134, merge_train.py:4142, merge_train.py:4170, merge_train.py:4299, merge_train.py:4315, merge_train.py:4340, merge_train.py:4346, merge_train.py:4363, merge_train.py:4375, merge_train.py:4462, merge_train.py:4468, merge_train.py:4470, merge_train.py:4473, merge_train.py:4478, merge_train.py:4482, merge_train.py:4501, merge_train.py:4513, merge_train.py:4520, merge_train.py:4536, merge_train.py:4552, merge_train.py:4576, merge_train.py:4582, merge_train.py:4597, merge_train.py:4609, merge_train.py:4612, merge_train.py:5015, merge_train.py:5158, merge_train.py:5166, merge_train.py:5325, merge_train.py:5353, merge_train.py:5375, merge_train.py:5378, merge_train.py:5440, merge_train.py:5640, merge_train.py:5664, merge_train.py:5666, merge_train.py:5717, merge_train.py:5755, merge_train.py:5834, merge_train.py:5969, merge_train.py:5985, merge_train.py:6004, merge_train.py:6079, merge_train.py:6378, merge_train.py:6392, merge_train.py:6443, merge_train.py:6516, merge_train.py:6526, merge_train.py:6542, merge_train.py:8716, merge_train.py:14925, merge_train.py:14929, merge_train.py:14940, merge_train.py:15017, open_pr.sh:28, open_pr.sh:31, open_pr.sh:32, open_pr.sh:33, open_pr.sh:34, open_pr.sh:38, open_pr.sh:40, open_pr.sh:42, open_pr.sh:125, open_pr.sh:143, owner_only.py:296, owner_only.py:298, owner_only.py:323, owner_only.py:326, owner_only.py:329, owner_only.py:334, owner_only.py:344, owner_only.py:348, owner_only.py:353, owner_only.py:399, owner_only.py:677

## Exposure

none beyond the brief: the two known-open entries it lists. No GitHub record was read; two git log lines (a1_dispatch_arms.sh, codeql-triage-poll.sh) and one diffstat of main against the baseline were.
