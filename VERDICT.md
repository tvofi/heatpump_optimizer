# Pre-Review Verdict: `handoff/r12-batch-w-prep` (`603d84b4a04dea31826129d2213e567568f854ad`)

- **Job**: `r12-post1500-w3-rev-batch-w-prep`
- **Target ref**: `refs/heads/handoff/r12-batch-w-prep`
- **Target commit**: `603d84b4a04dea31826129d2213e567568f854ad`
- **Roster ref**: `origin/handoff/audit-r12-roster` (`b6b4b63c0a688f442d2d06e296ba940fc5176cf2`)
- **bus-nonce**: `b19e7369`

## Verdict: **HOLD**

Early adversarial `fix-review.md` pre-review found a **blocking mismatch** on `loop_ledger.py --roster-ref origin/handoff/audit-r12-roster --require-recorded --round 12`: `R12-OWNER-BUG-CAUSE.md` claims it exits `0`, but running it against the target commit and roster ref exits `2`.

## Verification Matrix

| # | Check | Result | Notes |
|---|---|---|---|
| 1 | 6 Round-12 RCA docs under `dev/audit/rca/` | **PASS** | All 6 present across `117aa5a023` (5 friction RCAs, 255 lines) and `603d84b4a0` (`R12-OWNER-BUG-CAUSE.md`, 54 lines, plus 1-line deletion in `r11-process-flow-shipped-defect.md`). |
| 2 | `python3 tools/audit/seat/loop_ledger.py --roster-ref origin/handoff/audit-r12-roster --require-recorded --round 12` | **FAIL (`EXIT=2`)** | Refused: `R12-OWNER-PROCESS-FLOW-OVERHAUL unrecorded: caused_by` and `round 12 has no verdict register (dev/audit/rounds/round12/plan/REGISTER-r12.json)`. Directly contradicts `R12-OWNER-BUG-CAUSE.md` §3. |
| 3 | `python3 tools/audit/fold_ledger.py check` | **PASS (`EXIT=0`)** | `88 classes, 1232 instances, 336 in-tree judge survivors (rounds [8, 10, 11]), 201 rca entries; 0 violation(s)`. |
| 4 | `node tools/policy/policy_lint.mjs` | **PASS (0 errors)** | Completed output shows `KNOWN-BAD: 5 of 5 recorded defect(s) still present, in 6 recorded occurrence(s)` and `TOTAL: 0 error(s) across 58 policy file(s)`. |
| 5 | `node tools/policy/brief_lint.mjs` | **TIMEOUT (`EXIT=124` at 30s)** | Last completed group before timeout: `.claude/workflows/wave-3l-groups.json` (`0 error(s), 0 warning(s)`). Re-run with longer timeout before final merge. |

## Required Actions Before Merge

1. Update `origin/handoff/audit-r12-roster` so `R12-OWNER-PROCESS-FLOW-OVERHAUL` has `caused_by` recorded (matching `#4359` per `R12-OWNER-BUG-CAUSE.md`).
2. Ensure `dev/audit/rounds/round12/plan/REGISTER-r12.json` is present when running `loop_ledger.py --require-recorded --round 12`, or amend the claim in `R12-OWNER-BUG-CAUSE.md` §3 with the exact command/ref that exits `0`.
3. Re-run `node tools/policy/brief_lint.mjs` without a 30s timeout and record its exit code.

## Evidence

Raw command outputs and stats are included in `evidence/`:
- `git_log.txt`, `head_stat.txt`, `parent_stat.txt`, `rca_ls.txt`, `rca_friction_docs.txt`
- `ledger_paths.txt`, `loop_ledger.out`, `fold_ledger.out`, `fold_ledger_check.out`
- `policy_lint.out`, `brief_lint.out`, `roster_group.json`
