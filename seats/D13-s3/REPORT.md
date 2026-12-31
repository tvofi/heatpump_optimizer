# D13-s3, round 13: DORA by job (M4) and CI seconds per merge (M5)

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. Window: pull requests merged 2026-12-12T14:15:42Z to 2026-12-31T19:15:35Z, 356 of them. It starts with the week whose values both instruments record, which serves as calibration.

## Method

`ciwindow.py` reads every head, earlier listed head and main commit once and caches it slimmed. The other harnesses drive the production functions of `governance_cost.py` and `dora_keys.py` over that cache. `d11lib.merged_prs` uses GraphQL, which this box cannot reach, so REST answers it with the same fields. Outputs are in `out/`.

Commands: run `ciwindow.py` first, then any harness, each as `PYTHONPATH=tests/hastub python3 <harness>`; `D13S3_OFFLINE=1` keeps a re-run on the cache.

## CI seconds per merge

| surface | governance | gate | share |
|---|---|---|---|
| merged head | 3489 | 13050 | 0.211 |
| earlier heads | 8881 | 57124 | 0.135 |
| main (with D13-s3-03 repaired) | 4554 | 11580 | 0.282 |

Per-job seconds are in `out/m5.txt`. The top decile of pull requests holds 0.554 of the seconds.

## Findings

### D13-s3-01 (medium, D13.M5): governance_cost.py counts closures and arch-instrument as gate; the governance share halves

governance_cost.py's GOV leaves out `closures` and `arch-instrument`, which tools/ci/gate.py MACHINERY_JOBS lists as jobs that grade the process and never the product, so it reports a 0.172 governance share of CI seconds where that list gives 0.339 (16924 against 33448 s/merge over 356 merges).

GOV is derived from the file a job is defined in (governance.yml plus named files); tests/entities.py pins that rule for those files and ci.yml only, so tests.yml's two machinery jobs are never sorted. MACHINERY_JOBS is derived from what a job grades. Whichever sorting is right, both are live. Differs from D13-s3-05, which concerns surfaces not read; all three are read here.

- Number: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D13/s3/findings.py gov` gives 0.172 governance share of all CI seconds (0.339 under the machinery list).
- Hooked symbol: `tools/audit/round4/D11/governance_cost.py:GOV`
- Perturbation: add gate.MACHINERY_JOBS' job ids to GOV in memory: 0.172 -> 0.339; head 0.211 -> 0.42, earlier heads 0.135 -> 0.282, main 0.282 -> 0.487.
- Control: the 5 machinery jobs already in GOV move nothing: only the two omitted ids change the share (calibration: over 2026-12-12..19 the instrument reproduces its recorded EXPECTED block exactly (115 merges)).
- Leave-one-out, cells are merge days: 20 cells, 0.07 to 0.301, 0.156 without the most favourable.
- Seams: bare ids of tools/ci/gate.py MACHINERY_JOBS minus governance_cost.GOV; at the baseline: arch-instrument, closures.
- Fix scope: One list for the split: derive GOV from MACHINERY_JOBS plus the non-required governance jobs, and have entities.py refuse a machinery job outside GOV.

### D13-s3-02 (medium, D13.M4): Cancelled main runs count as passes in cfr_ci and only as failures in cfr_merge_keyed

322 of the window's 405 main heads had their CI push run cancelled; dora_keys.py counts those as not failed in cfr_ci (0.064) and, where a job was already red, as failed in cfr_merge_keyed (0.574), while over the runs that concluded the two rates are 0.313 and 0.352.

merge_state returns `failed` for any red job, the run cancelled or not, but `passed` only on a green gate: 37 of the 62 failed merges were cancelled runs, while 230 cancelled runs with no red yet are unmeasured. cfr_ci divides by every head, 322 cancelled ones included. The first half follows #4515's stated rule; the bias it introduces is not printed.

- Number: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D13/s3/findings.py cancelled` gives 0.574 cfr_merge_keyed (0.352 over concluded runs; cfr_ci 0.064 against 0.313).
- Hooked symbol: `dev/audit/rounds/round4/D11/dora_keys.py:merge_state`
- Perturbation: in memory, count a merge or head only when its own ci.yml run concluded success or failure: cfr_merge_keyed 0.574 -> 0.352; cfr_ci moves the other way, 0.064 -> 0.313.
- Control: over the 71 merges whose gate concluded, both rules give 25 failed and 46 passed (with no cancelled run the two arms are identical).
- Leave-one-out, cells are merge days: 17 cells, 0.0 to 1.0, 0.545 without the most favourable.
- Seams: every rate(...) in dora_keys.py whose population includes ci.yml push runs of conclusion cancelled: cfr_any, cfr_ci, cfr_tests, cfr_governance, cfr_merge_keyed, cfr_merge_unexcluded.
- Fix scope: Measure all main-side rates over concluded runs and print the cancelled count beside them.

### D13-s3-03 (medium, D13.M5): One pull request landed inside a batch makes governance_cost.py's whole main row n/a

8 of the window's 356 merges (#4809 #4842 #4857 #4858 #4896 #4910 #4912 #4951) landed inside another pull request's merge, so their merge commit is on main but not first-parent; governance_cost.py then prints n/a for the main row and says to fetch, though that row is 16134 s/merge.

`absent` tests `mergeCommit.oid not in held`, held being first-parent commits only; a single member sets the main listing to None. No fetch can clear it. The merge commit was read over REST (merge_commit_sha), since this box cannot use GraphQL.

- Number: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D13/s3/findings.py mainrow` gives 8 merges on main but off its first-parent line, enough to void the row.
- Hooked symbol: `tools/audit/round4/D11/governance_cost.py:main`
- Perturbation: credit each such merge to the first-parent commit that landed it: main_governance_seconds_mean n/a -> 4554, main_gate_seconds_mean n/a -> 11580 s/merge, share 0.282.
- Control: main governance=5148 gate=14625 share=0.26, equal to the recorded EXPECTED (that week holds no batch-landed merge, and the row prints).
- Seams: merged pull requests with mergeCommit an ancestor of main and absent from `git log --first-parent`.
- Fix scope: Test ancestry instead of first-parent membership, and credit the landing commit; dora_keys.py drops the same merges silently (350 of 356 in its D13 window).

### D13-s3-04 (medium, D13.M5): mutation-pins spends 24% of pull-request CI seconds, and 41% of that is cancelled unfinished

mutation-pins, which measures pins for the bot to commit, ran 20175 s per merge, 0.244 of all pull-request CI seconds; 0.41 of those seconds ended cancelled, against 0.133 for every other job, and 0.262 were spent at heads whose pins were committed.

It needs `mutation` red, then up to 12 shards of up to 350 minutes; the next push cancels them. 69 bot commits came of 389 measured heads, 104094 s each. A measured head that commits nothing may still have told its author which mutants survive, so 0.262 is the landed share, not the useful share.

- Number: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D13/s3/findings.py pins` gives 0.41 share of mutation-pins seconds in executions that ended cancelled.
- Hooked symbol: `tools/audit/round4/D11/governance_cost.py:executions`
- Perturbation: drop the pull request with most cancelled mutation-pins seconds: 0.41 -> 0.368.
- Control: 0.133 of every other job's seconds ended cancelled over the same heads (merged since 2026-12-24: 0.325 cancelled and 0.232 of all seconds, so it persists).
- Leave-one-out, cells are merge days: 16 cells, 0.0 to 0.741, 0.372 without the most favourable.
- Seams: jobs whose cancelled-seconds share exceeds the 0.133 of the rest: `mutation-pins (*)` in tests.yml.
- Fix scope: Start the pin shards once the head has settled, or carry a cancelled shard's finished sites to the next head; judge against the cost of a later repair.

### D13-s3-05 (low, D13.M4): The head-keyed failure rate reads check runs that started after the merge

At 81 of 356 merges the red check names dora_keys.py reads at the pull-request head differ from those of the runs started by the merge: it reports 53 heads with a red `gate`, where the runs started by the merge give 86.

A body edit, label or gate sweep after the merge re-runs `gate` at the same head and replaces the run the merge saw. So a closed window's rate also drifts with every later run.

- Number: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D13/s3/findings.py late` gives 81 merges whose head-keyed red set changes when the read stops at mergedAt.
- Hooked symbol: `dev/audit/rounds/round4/D11/dora_keys.py:latest_by_name`
- Perturbation: pass latest_by_name only the runs started by mergedAt: heads with a red gate 53 -> 86; the red set moves at 81 merges.
- Control: 1 merge moves when all attempts are read with no cut (so the cut, not the attempt filter, moves the other 80).
- Leave-one-out, cells are merge days: 20 cells, 0.0 to 0.483, 0.205 without the most favourable.
- Seams: calls of latest_by_name over a head's check runs with no mergedAt bound: dora_keys.main's at_head.
- Fix scope: Bound the head reading by mergedAt.

## Non-findings

- C1: seconds at every head of every merge in the window are read, none left out: 356 of 356 heads, all earlier heads of 356 of 356, 406 of 406 main commits; api_failures=0. head 3489 + 13050, earlier heads 8881 + 57124 s/merge (governance + gate). (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D13/s3/m5_cost.py`)
- governance_cost.py reproduces its recorded week: all rows equal the EXPECTED block: 115 merges, 3483/15203, 15123/88268, 5148/14625. (`D11_WINDOW_END=2026-12-19T14:15:42Z D13S3_ROWS_ONLY=1 PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D13/s3/m5_cost.py`)
- GOV perturbation moves the split: head share 0.211 -> 0.202, earlier heads 0.135 -> 0.130. (`D13S3_ROWS_ONLY=1 D13S3_PERTURB=pr-contract PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D13/s3/m5_cost.py`)
- known D13-s3-05 does not reproduce: governance_cost.py now reads all three surfaces: head, earlier-head and main rows read; the main row's own fault is D13-s3-03. (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D13/s3/m5_cost.py`)
- known D13-s3-01 does not reproduce: dora_keys.py runs at the baseline: exit 0, api_failures=0; self-test 22 checks, 0 failed. (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D13/s3/m4_dora.py`)
- DORA over the window: 42 releases in 19.21 d (2.19/day); lead time median 4.32 h, p90 22.02 h; restore median 9.19 h, max 67.16 h (ci.yml); cfr_tests 0.059, cfr_governance 0.01. (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D13/s3/m4_dora.py`)
- dora_keys.py on its recorded week: release, cfr_any/ci/tests/governance, restore and head rates equal EXPECTED; cfr_merge_keyed 0.4 with 81 unmeasured against the recorded 0.389 with 80: one merge now reads unmeasured, cause not isolated. (`D11_WINDOW_END=2026-12-19T14:15:42Z D13_SINCE=dc0facbae733e874449a7733d8f349964c8c68a0 D13_HEAD=20d2f3a9e5 PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D13/s3/m4_dora.py`)
- The exclusion list moves the rate by its job: cfr_head_keyed falls to 0.296, the printed cfr_head_diff_dependent; the merge-keyed rate stays 0.574. (`D13S3_EXCLUDE=nightly-status PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D13/s3/m4_dora.py`)
- No merge of the window was reverted by a later one: 6961 commits read, 4 `This reverts commit` targets, each reverted inside its own pull request; 0 merged Revert pull requests. dora_keys.py has no revert term, which changes nothing in this window. (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D13/s3/m4_dora.py`)
- The 250-commit cap of a pull request's listing hides no CI seconds: 3 pull requests at the cap (#4952 #4977 #5033), 309 unlisted commits, none with a workflow run. (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D13/s3/probes.py`)
- Heads a force-push replaced are a small floor gap, as the instrument's header says: 82 heads, 534198 s, 1501 s/merge (about 1.8% of pull-request seconds). (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D13/s3/probes.py`)
- CI seconds started at a head after its merge are few: 110236 s of 5.89 M head seconds, 1.9%. (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D13/s3/probes.py`)
- Runs on no surface are mostly free: 2410 of 11958 runs; 905 are dependabot-automerge runs whose jobs were skipped, 963 are pages.yml dispatches (34015 s in all). (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D13/s3/m5_cost.py`)

## Leads

- At 82 of 356 merges no `gate` check run at the head had succeeded by mergedAt (73 last failed, 9 cancelled), and 48 had no completed one; probes.py; for a D11 seat to say which route merged them and whether a batch proof covers each.

## Unfinished

Nothing in M4 or M5. The brief's closing request to price `scorecard.py` and the two R11-PRE instruments per merge belongs to no M step, and this seat did not do it.

## Exposure

GitHub REST for tvofi/heatpump_optimizer: closed pull requests (number, title, author, head, base, dates), their commit listings, check runs at every head and main commit, workflow-run listings 2026-12-11..31. main's history. No verdict, comment, review or body. dev/audit/config/bugclasses.json, read for class ids, names earlier rounds' instances.
