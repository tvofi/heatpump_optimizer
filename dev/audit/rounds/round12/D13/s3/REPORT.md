# D13-s3: DORA keys and CI cost per merge (M4, M5)

Baseline `3b7bae2f984dbdc4b29666e326816db30af4c2ce`. Window: the 28 days before it, 581 first-parent commits, 497 merged pull requests; the head check runs of 482 were read.

## Method

`window.json.xz` holds the API records `fetch_window.py` collected. The other harnesses call the repository's own functions on it and make no request; a fresh fetch asks for about 9,000 records. `gate` and every other name are the check-run names the API delivers.

## Findings

### D13-s3-01 (D13.M4, medium, bug): dora_keys.py reaches none of its default window's merges and prints a change-failure rate of 0.0

With no window set, dora_keys.py matches 0 of its window's 128 merges and prints 0.0 for every change-failure rate, with no failure reported.

d11lib.merged_prs() stops after 12 pages of 100, newest created first; 2485 first-parent commits have landed after the window v6.6.0..e336cc2c53. cfr_keyings and cfr_by_name return 0.0 at n=0, so a window that was not read prints as one with no failures. If every merge of the window had failed the rate printed would still be 0.0.

- Measured: 0 merges reached, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D13/s3/m4_reach.py`
- Perturbation: --after 500: only 500 first-parent commits behind the window; becomes 128
- Null control: 581/581 first-parent commits of the 28 days before the baseline that the same call returns
- Property: A page cap that stops short of the window asked for, or a rate over zero merges, is reported as unread and never as a value.
- Fix scope: Page until the listing passes the window start, and refuse or print n/a when the window matched no merge.

### D13-s3-02 (D13.M4, medium, bug): 302 of 497 merges have no gate verdict on main, and the rate counts them as passes

At 302 of 497 merge commits the latest `gate` run is cancelled or absent, and cfr_keyings counts each as not failed on that name.

A later push cancels the run in progress, so the latest run concludes `cancelled`; dora_keys.main() keeps only `failure` and divides by every merge. `gate` fails at 0.103 of all merges and at 0.262 of the merges where it concluded. Conclusions at the merge commit: {"failure": 51, "absent": 13, "success": 144, "cancelled": 289}. The gate went red to green on main in 26 episodes, median 4.56 h, longest 38.78 h. The concluded merges are not a random sample, so the second rate is not an estimate for the rest.

- Measured: 0.608 share of merges, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D13/s3/m4_dora.py`
- Perturbation: --conclude: every cancelled gate run is delivered as failure; becomes 0.026
- Across 7 equal cells of the window: 0.338 to 0.901; without the most favourable cell 0.559
- Property: A check run that did not conclude is counted on its own row, never in the denominator as a pass.
- Fix scope: Print the unconcluded count per check-run name beside each rate, and give the rate over concluded merges too.

### D13-s3-03 (D13.M4, medium, bug): The exclusion list's one entry clears no merge; an unlisted nightly reader is most of the head-keyed rate

`record`, the only excluded name, clears 0 of 497 merges, while `tests / nightly-status` is the only red at 274 of the 382 pull-request heads that fail anything.

The list says `record` fails at every merge; it failed at none of the window's merges as the latest run, and its check run is now named `governance / record`, which the list's bare name does not match. tests/nightly_status.py reads the last nightly runs, not the pull request, so one red nightly marks every later head: 382 of 482 heads read fail something. The list's `_keying` note says nightly-status must not be added, on a round-6 rate of 7 in 67. Dropping it moves the head-keyed rate from 0.769 to 0.217.

- Measured: 0.769 share of merges, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D13/s3/m4_dora.py`
- Perturbation: --exclude 'tests / nightly-status'; becomes 0.217
- Across 7 equal cells of the window (share of heads where nightly-status is red): 0.507 to 0.971; without the most favourable cell 0.691
- Property: Each excluded name matches a delivered check-run name and clears a merge, and a check that reads a state outside the pull request is reported apart from the change's own failures.
- Fix scope: Key the list on the delivered name, re-derive each entry's stated rate, and report checks of outside state on their own row; whether nightly-status joins the list is the owner's.

### D13-s3-04 (D13.M4, low, bug): The merge-keyed rate charges merges for scheduled runs that landed on main's tip

24 of 497 merges count as failed only through runs of a schedule, a tag or a workflow_run, which attach to whatever commit is main's tip.

check_runs(sha) returns every run at the commit whatever started it, and latest_by_name does not separate them. Without those jobs the merge-keyed rate is 0.227, against 0.276.

- Measured: 24 merges, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D13/s3/m4_dora.py`
- Perturbation: --drop-tip: runs of schedule, tag and workflow_run jobs are withheld; becomes 0
- Across 7 equal cells of the window (as a share of merges): 0.028 to 0.07; without the most favourable cell 0.045
- Property: A merge is charged only for runs its own push or pull request started.
- Fix scope: Take the merge's failures from runs whose event is push, and report the scheduled lanes per day.

### D13-s3-05 (D13.M5, medium, bug): governance_cost.py reads under a fifth of the CI seconds a merge spends

governance_cost.py sees 10715 s of 58371 s a merge, a share of 0.184, over the 170 merges whose every listed head was read.

It sums one listing of the final head. That listing keeps the newest run per suite and name, so earlier attempts are missing: over 482 heads it holds 14606 s a merge against 37809 s with every attempt. Earlier heads and main's runs are never read. `sweep` is in GOV, but its 10540 runs all sit on main's commits and none at a pull-request head, so it adds nothing. Governance costs 9894 s a merge over all heads and 5349 s on main; the instrument reads 3179 s on the same merges.

- Measured: 0.184 share of CI seconds, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D13/s3/m5_ci_cost.py`
- Perturbation: --attempts all: check_runs serves every attempt (filter=all); becomes 0.492
- Across 7 equal cells of the window: 0.168 to 0.214; without the most favourable cell 0.187
- Property: A per-merge CI cost covers every run the merge caused: each attempt, each head, and the runs on main.
- Fix scope: Ask for filter=all, walk the pull request's commits, and add main's runs as their own row.

### D13-s3-06 (D13.M5, low, hygiene): The governance job set omits arch-score, so its seconds count as gate cost

GOV has no `arch-score`, a job that refuses an unexplained score rise; adding it moves governance's share from 0.23 to 0.249.

GOV is carried by hand from governance.yml, pr-contract.yml, budget-raise-gate.yml, gate-sweep.yml and `briefs`; arch-score.yml is in none of them. `nightly-status` and `ci-ratchet` in tests.yml are borderline: with all three the share is 0.25.

- Measured: 0.23 share of CI seconds, `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D13/s3/m5_ci_cost.py`
- Perturbation: --add arch-score; becomes 0.249
- Property: Every job that checks the process and no product code is in the governance set.
- Fix scope: Add arch-score to GOV and its file to the files the set is checked against.

## What held

- Reverts add almost nothing to the failure rate: 1 merge reverted; merge-keyed rate 0.276 becomes 0.278. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D13/s3/m4_dora.py`
- One more excluded name moves the rate by exactly the merges it alone fails: gate alone fails 16 merges; rate 0.276 becomes 0.243. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D13/s3/m4_dora.py --exclude gate`
- Stripping the unit prefix changes no rate at this window: merge-keyed 0.276, head-keyed 0.769. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D13/s3/m4_dora.py --bare`
- Releases and lead time compute from git and the pull records: 1.75 releases/day; merge to tag median 6.06 h, p90 20.62 h; open to merge median 10.46 h. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D13/s3/m4_dora.py`
- The rebuilt default listing equals the API's: 0 mismatched of 8 heads. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D13/s3/m5_ci_cost.py`
- Every GOV member is a job some workflow defines: GOV_not_derived=[]. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D13/s3/m5_ci_cost.py`
- Taking a job out of GOV lowers the share: 0.23 becomes 0.22. `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D13/s3/m5_ci_cost.py --drop pr-contract`

## Coverage

| step | universe | examined | not reached |
|---|---|---|---|
| D13.M4 | 166 | 166 | 0 |
| D13.M5 | 563 | 548 | 15 |

## Unfinished

- D13.M5: Seconds over every head of 327 merges: the account's shared API allowance ran out, so that figure rests on 170 merges. They skew to short pull requests, whose heads were likelier to be read in full.
- D13.M4: Head check runs of 15 merges, same reason: #3887, #3897, #3906, #4025, #4040, #4041, #4091, #4103, #4188, #4227, #4253, #4326, #4350, #4357, #4785
- D13.M5: Head check runs of 15 merges, same reason: #3887, #3897, #3906, #4025, #4040, #4041, #4091, #4103, #4188, #4227, #4253, #4326, #4350, #4357, #4785

## Leads

- `.github/workflows/ci.yml`, `gate`: At 74 of 482 merged heads the latest-started `gate` run begun before the merge had failed or been cancelled; whether the merge rule read another run is unmeasured.
- `.github/workflows/pr-contract.yml`, `pr-contract`: The red `tests / nightly-status` stands at most merged heads; whether each one costs a written answer in the pull-request body is unmeasured.

## Harness limits

- A head replaced by a force-push is in no listing, so the seconds over all heads can only be low.
- `m4_reach.py` treats each first-parent commit as one pull request and makes no request itself.
- dora_keys.py's workflow-run half was not run: it needs a listing the API caps at 1000 runs.

## Exposure

dev/governance/dimensions/D13.md, dev/governance/roles/COMMON.md, dev/audit/README.md; GitHub API: pull requests, their commits and check runs for the 581 first-parent commits of the 28 days before the baseline; git history and tags up to the baseline; dev/governance/config/cfr_exclusions.json, whose notes quote earlier D13 measurements; twelve entries of dev/audit/config/bugclasses.json, which list earlier instances by id.

## Seconds per merge by job

Final head's listing (heads read), all heads (merges read in full), main. G: in GOV; D: only in the re-derived set.

```
    fast                          2449.0    6067.6    3609.3
    closures                      2595.5    6840.2    1916.1
  G instrument-self-tests         1819.9    5254.7    3165.8
    coverage                      1955.4    4602.6    2070.4
    arch-instrument                707.2    1992.2    1479.8
    mutation-ledger                  0.0       0.0    3400.0
    Analyze                        204.0     762.2    1797.0
  G env-matrix                     615.9    1925.0     486.0
  D arch-score                     279.5    1104.1       0.0
    mutation-nightly                 0.0       0.0    1043.7
  G policy-docs                    301.4     736.6     289.5
  G sweep                            0.0       0.0    1023.8
    prelude                        256.2     879.7      95.6
    gate                           267.5     832.4      32.7
  G budget-raise-gate              242.3     768.8       0.0
    mutation                       980.8     636.2     100.9
    browser                        175.4     279.9     324.5
  G briefs                         140.3     446.7     151.0
  G pr-contract                    144.4     472.2       3.9
  G wave-script                     89.8     289.5     108.5
    cancel-superseded              123.3     378.5       0.0
    slow                             0.0       0.0     347.7
    graders-head-copy              119.7     329.2       0.0
    closure-scope                   72.4     239.1       0.1
    merge-main                       0.0       0.0     225.1
    mutation-ledger-plan             0.0       0.0     194.9
    typing                          48.2      95.0      96.9
    replay                         374.9     178.1       0.0
    validate-hacs                   31.9      93.7      48.7
    selftest-absorb                  0.0       0.0     137.6
  G record                           0.0       0.0     120.5
    record-autofix                   0.0       0.0     113.0
    coverage-ratchet                14.1      44.9      45.7
    main-cancel                      0.0       0.0      83.2
  D ci-ratchet                       0.0       0.0      79.5
    pages-build                      0.0       0.0      77.7
    mutation-pins                  489.6      70.0       0.0
    hassfest                        16.9      33.6      31.1
  D nightly-status                  18.3      62.2       0.0
    refresh                         20.7      57.4       0.0
    nightly-ha                      27.0      26.9      26.5
    CodeQL                           3.6      44.8       0.0
    pages-deploy                     0.0       0.0      33.4
    lane-proofs                      6.0      20.0       0.0
    sweep-self                      12.3      12.6       0.0
    release                          0.0       0.0       7.7
    Dependabot                       0.0       0.0       6.3
    claims-autofix                   1.2       6.0       0.0
    mutation-ledger-push             0.0       0.0       5.7
    nightly-gate                     0.0       0.0       3.4
    mutation-autofix                 0.5       1.3       0.0
    closures-autofix                 0.6       1.1       0.0
    check                            0.0       0.0       0.7
    update-pip-graph                 0.0       0.0       0.6
    nightly-gate-record              0.0       0.0       0.6
    submit                           0.0       0.0       0.4
    arm                              0.1       0.2       0.0
    .github/dependabot.yml           0.0       0.0       0.0
```

## Failures by check-run name

Merges failing on the name at the merge commit and at the head: count, share of all merges.

```
  CodeQL                                         merge    0 0.000   head    3 0.006
  Dependabot                                     merge    1 0.002   head    0 0.000
  budget-raise-gate / budget-raise-gate          merge    0 0.000   head    1 0.002
  cancel-superseded                              merge    0 0.000   head    1 0.002
  check                                          merge    3 0.006   head    0 0.000
  codeql / Analyze (actions)                     merge    1 0.002   head    3 0.006
  codeql / Analyze (javascript-typescript)       merge    1 0.002   head    3 0.006
  codeql / Analyze (python)                      merge    8 0.016   head    2 0.004
  gate                                           merge   51 0.103   head   53 0.107
  governance / env-matrix                        merge    0 0.000   head    5 0.010
  governance / instrument-self-tests             merge   18 0.036   head    9 0.018
  governance / policy-docs                       merge    1 0.002   head    3 0.006
  governance / wave-script                       merge    0 0.000   head    4 0.008
  instrument-self-tests                          merge    1 0.002   head    0 0.000
  mutation-ledger (1)                            merge    4 0.008   head    0 0.000
  mutation-ledger (2)                            merge    4 0.008   head    0 0.000
  mutation-ledger (3)                            merge    4 0.008   head    0 0.000
  mutation-ledger (4)                            merge    4 0.008   head    0 0.000
  mutation-ledger-plan                           merge    4 0.008   head    0 0.000
  mutation-ledger-push                           merge    5 0.010   head    0 0.000
  mutation-nightly                               merge    5 0.010   head    0 0.000
  nightly-ha (2025.2.0)                          merge    4 0.008   head    0 0.000
  nightly-ha (floor)                             merge    4 0.008   head    0 0.000
  nightly-ha (stable)                            merge    9 0.018   head    0 0.000
  pages-build                                    merge    6 0.012   head    0 0.000
  pages-deploy                                   merge    1 0.002   head    0 0.000
  pr-contract / pr-contract                      merge    2 0.004   head   14 0.028
  prelude                                        merge    2 0.004   head    1 0.002
  record-autofix                                 merge    1 0.002   head    0 0.000
  refresh                                        merge    0 0.000   head    1 0.002
  selftest-absorb                                merge    7 0.014   head    0 0.000
  slow                                           merge   16 0.032   head    0 0.000
  sweep                                          merge    1 0.002   head    0 0.000
  tests / ci-ratchet                             merge   30 0.060   head    0 0.000
  tests / closures                               merge    7 0.014   head   13 0.026
  tests / closures-autofix                       merge    0 0.000   head    7 0.014
  tests / coverage-ratchet                       merge    0 0.000   head    6 0.012
  tests / fast (3.14)                            merge    2 0.004   head    0 0.000
  tests / fast (3.14, 1/4)                       merge    9 0.018   head    8 0.016
  tests / fast (3.14, 2/2)                       merge    0 0.000   head    1 0.002
  tests / fast (3.14, 2/4)                       merge   12 0.024   head    5 0.010
  tests / fast (3.14, 3/3)                       merge    0 0.000   head    1 0.002
  tests / fast (3.14, 3/4)                       merge    9 0.018   head    1 0.002
  tests / fast (3.14, 4/4)                       merge   14 0.028   head    5 0.010
  tests / mutation                               merge    4 0.008   head    5 0.010
  tests / mutation-autofix                       merge    0 0.000   head    1 0.002
  tests / nightly-ha (2025.2.0)                  merge    0 0.000   head    9 0.018
  tests / nightly-ha (floor)                     merge    0 0.000   head    8 0.016
  tests / nightly-ha (stable)                    merge    0 0.000   head   16 0.032
  tests / nightly-status                         merge    0 0.000   head  352 0.708
  tests / replay                                 merge    0 0.000   head   24 0.048
  validate / validate-hacs                       merge    0 0.000   head    3 0.006
```

## Time to restore on main, by check-run name

Red-to-green episodes, median h, longest h, still red at the baseline.

```
  Dependabot                                       1 6.08 6.08 False
  check                                            1 120.03 120.03 False
  codeql / Analyze (actions)                       1 2.24 2.24 False
  codeql / Analyze (javascript-typescript)         1 2.32 2.32 False
  codeql / Analyze (python)                        5 9.21 19.65 False
  gate                                            26 4.56 38.78 False
  governance / instrument-self-tests              11 2.93 11.53 False
  governance / policy-docs                         2 1.24 1.24 False
  governance / record                              1 0.36 0.36 False
  instrument-self-tests                            1 168.4 168.40 False
  mutation-ledger (1)                              3 51.13 51.89 False
  mutation-ledger (2)                              3 51.15 51.36 False
  mutation-ledger (3)                              3 50.55 50.75 False
  mutation-ledger (4)                              4 50.66 51.92 False
  mutation-ledger-plan                             3 23.67 30.77 False
  mutation-ledger-push                             1 116.03 116.03 False
  mutation-nightly                                 4 50.58 51.94 False
  nightly-ha (2025.2.0)                            1 144.28 144.28 False
  nightly-ha (floor)                               1 77.9 77.90 False
  nightly-ha (stable)                              3 55.66 120.06 False
  pages-build                                      3 0.49 9.49 False
  pages-deploy                                     1 0.81 0.81 False
  pr-contract / pr-contract                        0 n/a 0.00 True
  prelude                                          3 0.74 11.10 False
  record-autofix                                   1 0.29 0.29 False
  release                                          1 6.42 6.42 False
  selftest-absorb                                 13 0.7 2.98 False
  slow                                             8 48.25 120.70 False
  sweep                                           28 0.03 0.58 False
  tests / ci-ratchet                              10 2.37 39.52 False
  tests / closures                                 5 5.54 18.53 False
  tests / coverage-ratchet                         3 3.47 5.21 False
  tests / fast (3.14)                              2 1.86 1.86 False
  tests / fast (3.14, 1/4)                         4 7.19 10.14 False
  tests / fast (3.14, 2/4)                         5 5.64 13.79 False
  tests / fast (3.14, 3/4)                         5 1.85 5.69 False
  tests / fast (3.14, 4/4)                         7 0.73 7.16 False
  tests / mutation                                 4 1.46 13.36 False
```
