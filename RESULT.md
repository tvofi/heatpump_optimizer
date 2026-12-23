VERDICT: ALL-OK (PR 4857 only so far; PRs 4845 and 4809 pending)

# Union check counts, round 12 (count-unions-r12)

main = d61fb33c08. Union refs resolve to the brief's SHAs: handoff-wip/r12-seam-modes-union = 3646cd391b. PR 4857 head = 07d9785d, base = c2f41ca8ac.

Counts: ok = lines matching `^ +ok `, FAIL = lines matching `^ +FAIL `, total = ok + FAIL.

## PR 4857, tests/features_model.py

| run | rc | ok | FAIL | total | final CHECKS line |
|---|---|---|---|---|---|
| base c2f41ca8ac | 0 | 332 | 0 | 332 | ALL 332 FEATURE CHECKS (MODEL SEAM) PASSED |
| main d61fb33c08 | 0 | 362 | 0 | 362 | ALL 333 FEATURE CHECKS (MODEL SEAM) PASSED |
| head 07d9785d | 0 | 336 | 0 | 336 | ALL 336 FEATURE CHECKS (MODEL SEAM) PASSED |
| merged 3646cd391b | 0 | 366 | 0 | 366 | ALL 337 FEATURE CHECKS (MODEL SEAM) PASSED |

Expected merged total = main + head - base = 362 + 336 - 332 = 366. Merged total = 366. **OK.**

Every FAIL line: none in any run.

Note: the ok-line count exceeds the number printed on the final CHECKS line for main and merged (362 vs 333, 366 vs 337). The brief's count rule is the ok-line count, so the table uses it. The gap is in the test's own output, not in this count.
