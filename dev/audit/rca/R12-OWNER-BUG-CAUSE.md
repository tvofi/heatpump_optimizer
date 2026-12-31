# R12-OWNER-BUG-CAUSE: the cause recorded for each round 12 bug

What the 370 `caused_by` rows of `dev/programme/rosters/wave-r12-groups.json`
(`origin/handoff/audit-r12-roster`) are, and what they are not. Each row names
this file in `confirmed_by`. **No reviewer confirmed the rows as filled.** They are
proposals read from line history, one per group; read none of them as the
established cause of a single bug.

## 1. How the rows were made

The 370 owed bugs (verdict verified or weakened, class `bug`, in
`dev/audit/rounds/round12/plan/REGISTER-r12.json`) sit in 69 groups: 319 of them
listed in their group's `findings`, 45 only named in a group's `brief` or `carries`
and 6 only in a `resume` note.
The blame was read against `main` at `0a62438dcd`, generated files left out.

| Method (each row's `note`) | Bugs |
|---|---:|
| `merge-diff-blame`: blame of the lines the group's own merge changed | 244 |
| `baseline-file-log`: history of the group's target files at `20d2f3a9e5` | 117 |
| `pre-pr-original`: the code is older than the first pull request | 9 |

361 rows name a pull request and 9 say `original`. How often each is named, for
those named ten times or more; these count rows, not established causes, and
section 2 says which are known to be wrong:

| Named in the row | Rows |
|---|---:|
| `#4349` | 32 |
| `#51` | 26 |
| `#1834` | 22 |
| `#4354` | 19 |
| `#1559` | 16 |
| `#2006`, `#2647`, `#4192` | 15 each |
| `#4883` | 14 |
| `#1273` | 12 |
| `#4154`, `#4301`, `#4325` | 10 each |

## 2. What limits them

- **A single row is a hint and not a finding**: the filled causes are one blame per
  group. A second derivation, per bug, proposed causes for the 19 bugs with the best
  support, and a second reader checked those by hand (`probe/pre-t-bug-cause-confirm`
  at `bceadfcf31`): 7 held, 11 were wrong, 1 is open. Of the 7 that held, the row
  filled here names the same cause once (`D14-k2-E5`) and another one six times.
- **One cause per group.** In all 57 groups that hold more than one bug, every
  bug has the same cause. Neither method looked at a bug's own lines.
- **`baseline-file-log` reads files, not lines.** It names a pull request that
  touched the file, which is weaker than blame.
- **17 rows cannot be right.** Their pull request merged after the tree the
  finding was measured on (`20d2f3a9e5` for ids `D<n>-k`, v11.0.0
  `8178ae9f36` for ids `D<n>-s`):
  - 14 bugs of `R12-GOV-metrics` name `#4883`, merged 2026-12-23. The other
    candidates in the rows are `#1433`, `#1919`, `#2629`, `#2673`, `#2954`,
    `#3285` and `#900`; which one is right is unread.
  - 3 bugs of `R12-OWNER-PROCESS-FLOW-OVERHAUL` (`D4-s1-01`, `D4-s1-02`,
    `D4-s3-03`) name `#4821`, merged 2026-12-22, the first part of the repair
    itself. The only candidate old enough is `#4359`.
- The other 353 rows passed that date test. It shows only that they are possible.
- `dev/audit/rounds/round12/bug-causes.json`, an earlier reading of 319 of
  these bugs (those `findings` lists), holds `found_by` and `owned_by` and
  leaves these causes unread.

## 3. The group row of R12-OWNER-PROCESS-FLOW-OVERHAUL

`caused_by` is `#4359`. `dev/audit/rca/r11-process-flow-shipped-defect.md` supports
it: the pipe strokes, the routing and the clipped labels are in the card view that
`#4359` added. The same record traces the unconnected hot-water pump to the plant
vocabulary of `#4331`, so `#4359` is the main cause and not the only one.

## 4. Process state

- **State (a), the process did not exist**: `loop_ledger.py --backfill` proposed a
  cause only for a merged group with a single finding, so the groups with several
  stayed empty until the round's end.
- **Cost test**: deriving the rows takes about a minute and a half once per round
  and adds no refusal to a pull request. Confirming them takes a reviewer's reading
  of each bug, and that has not been spent.
- **What the ledger checks**: `loop_ledger.py --require-recorded --round 12` accepts
  `rca:<id>` when a file of that name exists. Its exit 0 therefore says that the
  rows are present and well formed, not that they are true. `injected` counts from
  round 12 carry the limits of section 2.
