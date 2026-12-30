# m4-objective: round 12's objective record, measured on a5b4956115

VERDICT: COMPLETE AS A DRAFT. 6 of 13 terms have a value and 7 have none. Three of the 7 (coverage, unexamined, closure_slip)
can get a value before the close if the round's own records land on main. The other four need rulings or data that do not exist yet.

`OBJECTIVE.json` here is the draft. `objective_r12.py` measures every term again in one go.

## The terms

Tree: a5b4956115. Window: v11.0.0 to that commit, 175 merges (66 production, 92 machinery, 17 record). Roster: 5d6f3f166d.
`round_metrics.py` always reads origin/main, which was 5f85c2f174. The full commands are in `OBJECTIVE.json` and `logs/`.

| term | value | round 11 | command | can it still move? |
|---|---|---|---|---|
| regret | 0.0258 (2se 0.0252, 40 of 40 cells) | 0.0384 (2se 0.0432) | `regret_oracle.py grid` | yes: late repairs and the big batch change the solver's code |
| operation | 4 of 1,022 cells examined (0.0039) | no read | `product_reads.py operation` | yes: sites and lines change |
| generality | 3 of 28,671 cells examined | 3 of 27,719 | `product_reads.py generality` | yes: the big batch changes the config flow |
| product_green | 18 of 27 = 0.667 (184 more runs were cancelled) | no read | `round_metrics.py report` | yes, with every concluded CI run of main |
| first_pass | 108 of 123 = 0.878; 121 of 139 = 0.871 | 0.516; 0.548 | `flow_metrics.py`; `review_strength.py` | yes, with every merge |
| lead_time | p50 57.5 h, p90 93.9 h (28 groups) | 69.4 h, 199.9 h | `round_metrics.py report` | yes, with every merge |
| escapes | no read | no read | `loop_ledger.py` | not by code, only by rulings on the roster |
| unowned | no read | no read | the same | the same |
| injected | no read | no read | the same | the same |
| coverage | no read | no read | `round_metrics.py report` | only by landing finder reports |
| unexamined | no read | 175 of 181 | the same | by landing finder reports, then with every production merge |
| closure_slip | no read | 1.20 | the same | by landing JUDGE.json, then with every plan page |
| tokens_per_change | no read | no read | `token_ledger.py collect`, then the report | only with the transcripts |

Against round 11, by 0018's bands: regret is a tie, first_pass rose, lead_time p50 is a tie (17% lower, band 20%) and p90 fell by 53%.
product_green is below its floor of 0.9, and main has been red since 2026-12-29T02:39Z by that read.

Checks on the reads: regret, operation and generality were run twice with the same result lines. Regret is 0 in every
flat-price cell, as it must be. `operation` and `generality` say how little was examined, not that the other cells are wrong.

## What cannot be measured now, and why

1. **escapes, unowned.** The ledger prints 0, but that is not a count. It takes a group for an escape only by `source: outside`, a HOTFIX
   name, or kind bug or hotfix. 14 product groups of kind defect or fix carry `source: user` with no found_by and no owned_by, and one of
   them is R12-OUTSIDE-REPORT-LEARN-WHY, an outside user's report. Some of the 14 are wishes and not defects, so 14 is no count either.
   Beside them, 12 issues labelled bug were opened in the window (#4926 to #4932, #4934, #4938, #4939, #4941, #4942), and each names a released
   version with the fault. They were not checked against the finders' own findings.
2. **injected.** On this tree the ledger reads 0 of 370 bugs, because the cause file the roster cites is not in it. With batch W's tree it prints 361 of 370.
   That is not the term either:
   - It counts a cause of any age. 0018 counts causes merged in this window or the last: 165 + 17 = 182. Another 179 are older and 9 name no pull request.
   - The cause was set per group, not per bug: all 57 groups with more than one bug give all their bugs one and the same cause.
   - 17 bugs name #4883 or #4821 as their cause. Both merged after the finders' baseline 3b7bae2f98, so they cannot have caused what was found there.
3. **coverage, unexamined, closure_slip.** `round_metrics.py` reads `reports-*.json` and `JUDGE.json` under `dev/audit/rounds/round12/` on main, and neither is there.
   No head or tag on origin has them. Reports exist only for 25 late seats, on `handoff/audit-r12-find-*`.
   In a throwaway clone with those 25 reports, and a stand-in JUDGE.json dated as REGISTER-r12.json on plan/r12 (2026-12-22T22:25:11+01:00), the tool prints:
   - unexamined 60 of 66 = 91%
   - closure_slip 1.91 days per day (ceiling 0.2)
   - coverage 1 of 19 dimensions at 1 (D13; D6 0.939, D14 0.767). The other dimensions print 0, most of them because their seats' reports are not on origin.
   These are previews and are not in the record.
4. **tokens_per_change.** It needs the transcripts of the orchestrator, the local seats and the cloud seats. The cloud telemetry ref does not exist, and a cloud seat sees none of the others.

Two limits of the values themselves: 36 of the 66 production merges name no roster group, so lead_time covers 28 groups only; and no install-day
regret was read, because no bundle is in the tree.

## What was wrong in the earlier draft (916ab6e31d)

- `coverage` held the floors of `tests/coverage_budgets.json`. That is test coverage; the term is the share of its universe each finder examined.
  Its command, a `cat`, names no script, so the round-start check would refuse it.
- `escapes` 0 and `unowned` 0 were recorded as values; see 1. `injected` 361 was recorded as a value; see 2.
- Its builder R12-CLOSEOUT-CLEANUP is `carries-open`, and the round-start check refuses that as a builder.

`check_scopes.py --round 13` over this draft and the current roster leaves one gap: round 13's own evaluation is not written.
The draft names four cards that evaluation must hold: E13-ESCAPE-FIELDS, E13-CAUSE-PER-BUG, E13-FINDER-RECORDS, E13-TOKEN-LEDGER.

## Proposed (nothing was edited)

1. Land the finder reports as `dev/audit/rounds/round12/reports-*.json`, and the judge's record as `JUDGE.json`, with or before M4. Three terms then get a value.
   The register's date is the commit time of JUDGE.json's first commit on main, so landing it at the close makes closure_slip read from that day and not from 22 December. That needs a ruling or a by-hand figure.
   The reports of the seats that are not on origin have to come from wherever they are kept.
2. On the roster: `source: outside`, found_by and owned_by for each of the 14 groups that is a defect of a released version, and a ruling for the rest.
   R12-OUTSIDE-REPORT-LEARN-WHY is the clear one. The script withholds the value while any product group of kind defect or fix has `source: user` and no found_by.
3. Land `operation.tsv` at `dev/audit/rounds/round12/product-reads/operation.tsv`, regenerated by the script at the final tree. Its rows name line numbers.

## Measuring again at the end

    git fetch --tags origin
    python3 objective_r12.py --repo <checkout at the final tree> --out <dir> --jobs 2

It took about 8 minutes on four cores and needs GITHUB_TOKEN for about 30 calls. It writes `<dir>/OBJECTIVE.json`, `<dir>/operation.tsv` and every log.
A term changes from no read to a value by itself once its records are there; that was tested for coverage, unexamined and closure_slip, not for escapes, unowned, injected and tokens.
Merge the final tree to main first: `round_metrics.py` reads main. For product_green and lead_time the script calls `round_metrics.py produce` with
its CI listing cut to main's push runs and its job listings to the concluded ones; `--all-runs` runs the tracked command as it is, about 1,600 calls.
The full and the cut listing were not compared; two cuts (jobs of all main runs, jobs of concluded ones) gave the same 18 of 27.

The heartbeat loop ran as a detached process and not under Monitor. No security or privacy finding was met.
