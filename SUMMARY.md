STATUS: FINAL
# R12 pre-intake: D13, slice 3 of 3 (seat D13-s3, steps M4 and M5)

Baseline `20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674`, read from a detached worktree.
Slice: `scopes.json` D13 `seats` = [s1, s2, s3]; index 2 % 3 = k-1 = 2, so the slice is s3.
`python3 tools/audit/check_scopes.py --repo . --ref HEAD --seat D13-s3` prints
`M4+M5  -  (any file: no file axis)`.

## Window and population
- Window: 2026-12-12T14:15:42Z .. 2026-12-19T14:15:42Z, seven days ending at the baseline's committer date.
- Enumerator: `git log --first-parent --merges --since=2026-12-12T14:15:42Z --format=%H 20d2f3a9e5`
  gives **universe=116 merges, examined=116**. Each one's PR comes from REST
  `commits/<sha>/pulls`, and its check runs from `commits/<sha>/check-runs` at the merge commit and
  at the PR head (`harness/d13_collect.py`: `RESULT merges=116 api_failures=0`).
- Push-event runs on main in the window: 606 of `total_count` 606 (7 pages, below the 1000-result cap).
- PR bodies: 116 of 116 (`harness/d13_redchecks.py`, `api_failures=0`).
- GraphQL is refused in this seat, so `d11lib.merged_prs` cannot run here. The harnesses drive
  the production `dora_keys.main` and `governance_cost.main` with d11lib's
  api/merged_prs/check_runs fed from the REST cache. Every other line is production code.

## Coverage
| step | enumerator | universe | examined | not_reached |
|---|---|---|---|---|
| M4 DORA per check-run name, both keyings, exclusion list | the merge enumerator above x check-run names at the merge commit and the head (`cfr_by_name` lists all 25 names failing at either surface) | 116 merges, 606 push runs | 116 merges, 606 runs, 25 failing names | none |
| M5 CI seconds per merge, governance against the gate | the same merges x bare job names at the head (59 names) | 116 merges (115 inside `governance_cost`'s merged_at bound) | 116 / 59 names | none |

## Findings: 8 (findings.jsonl)
- D13-k3-1 (medium): dora_keys keys runs by run name. CI's sha-bearing run-name sets cfr_tests and cfr_governance to 0 by construction.
- D13-k3-2 (medium): the exclusion entry `record` never matches the delivered name `governance / record`, so the exclusion does nothing.
- D13-k3-3 (medium): the merge keying counts Nightly and Selftest-absorb runs at the merge commit. They make up 6 of the 20 failing merges.
- D13-k3-4 (medium): 90 of 116 merge commits have a cancelled gate (main-cancel), yet the rate's denominator still counts them. Over measured merges the rate is 0.172 -> 0.24.
- D13-k3-5 (high): `tests / nightly-status` is red at 66 of 116 heads in one continuous time block. It does not depend on the diff. It lifts head-keyed CFR from 0.293 to 0.681 and cost 44 `## Red checks` answers.
- D13-k3-6 (medium): body_rounds counts skipped caller rows: 3.07 against 0.97 executed.
- D13-k3-7 (medium): governance_cost omits the merge-commit CI surface. Seconds per merge go 18,222 -> 31,548 and the share 0.188 -> 0.215.
- D13-k3-8 (low): GOV omits `sweep-self` and `arch-score`, twins of `sweep` and `budget-raise-gate`. The share goes 0.188 -> 0.203.

Security/privacy findings: 0.

## Non-findings (held, with the number)
- Deployment frequency and lead time compute at this window: `releases_per_day=3.14` (22 tags in 7.0 d), `lead_time_median_h=2.87`, `p90=12.68`, `n=112`, `unreleased=3` (`d13_dora.py`, mode none).
- The exclusion artifact exists beside `policy_budgets.json` (`dev/governance/config/cfr_exclusions.json`) and every entry carries a reason and a citation. The defect is its key (k3-2), not its absence.
- Every GOV member is a job some workflow defines, and every job of the four GOV files is in GOV (`tests/entities.py:35595` pin). No stale member was found.
- api_failures=0 in every harness. The push-run listing is under the 1000 cap (606).

## Ambiguous rows (not findings)
- ci.yml's orchestration jobs `prelude` (220 s/merge), `cancel-superseded` (108) and `gate` (246) are neither governance nor code gate by any written rule. `governance_cost` counts them as gate (574 s/merge, 3.2% of head seconds).

## Leads (outside M4/M5; owner seat D11)
- 15 of 116 merged heads have a latest `gate` check run that concluded failure (`cfr_by_name` gate head 0.129).
- 19 of 115 merged heads have no executed `pr-contract / pr-contract` run, only skipped rows (`d13_govcost.py --perturb=executed-rounds`, bucket 0:19).

## Coverage gaps
- None in M4 or M5.
- `governance_cost.py` and `dora_keys.py` were not run through their own GraphQL path, because GraphQL is refused in the seat. The REST substitution is named in each harness header.

## Harnesses (harness/)
Run each from a worktree at the baseline with `D13_CACHE=<cache dir>`. The commands and perturbation modes are in each header:
- d13_collect.py
- d13_dora.py
- d13_govcost.py
- d13_nightly_status_blocks.py
- d13_redchecks.py
