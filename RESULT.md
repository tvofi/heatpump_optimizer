VERDICT: ALL-OK

# Union check counts, round 12 (count-unions-r12)

main = d61fb33c08. Union refs resolved to the brief's SHAs: handoff-wip/r12-seam-modes-union = 3646cd391b, handoff-wip/r12-seam-learners-dhw-union = a8daaa5694, handoff-wip/r12-seam-money-tariff-union = 7de96fa1d2. PR heads: 4857 = 07d9785d, 4845 = 9a8f8189, 4809 = 097cb2df. Bases: 4857 = c2f41ca8ac, 4845 = 7aaeca63f4, 4809 = a8912b4682. All SHAs resolved; none moved.

Counts: ok = lines matching `^ +ok `, FAIL = lines matching `^ +FAIL `, total = ok + FAIL. Each run was `PYTHONPATH=tests/hastub python3 tests/<file>` in a detached worktree at the commit, one at a time.

Rule: merged total = main total + head total - base total.

## PR 4857, tests/features_model.py

| run | rc | ok | FAIL | total | final CHECKS line |
|---|---|---|---|---|---|
| base c2f41ca8ac | 0 | 332 | 0 | 332 | ALL 332 FEATURE CHECKS (MODEL SEAM) PASSED |
| main d61fb33c08 | 0 | 362 | 0 | 362 | ALL 333 FEATURE CHECKS (MODEL SEAM) PASSED |
| head 07d9785d | 0 | 336 | 0 | 336 | ALL 336 FEATURE CHECKS (MODEL SEAM) PASSED |
| merged 3646cd391b | 0 | 366 | 0 | 366 | ALL 337 FEATURE CHECKS (MODEL SEAM) PASSED |

Expected merged = 362 + 336 - 332 = 366. Merged = 366. **OK.**

## PR 4845, tests/features_inputs.py

| run | rc | ok | FAIL | total | final CHECKS line |
|---|---|---|---|---|---|
| base 7aaeca63f4 | 0 | 169 | 0 | 169 | ALL 169 FEATURE CHECKS (inputs) PASSED |
| main d61fb33c08 | 0 | 174 | 0 | 174 | ALL 174 FEATURE CHECKS (inputs) PASSED |
| head 9a8f8189 | 0 | 176 | 0 | 176 | ALL 176 FEATURE CHECKS (inputs) PASSED |
| merged a8daaa5694 | 0 | 181 | 0 | 181 | ALL 181 FEATURE CHECKS (inputs) PASSED |

Expected merged = 174 + 176 - 169 = 181. Merged = 181. **OK.**

## PR 4845, tests/features_model.py

| run | rc | ok | FAIL | total | final CHECKS line |
|---|---|---|---|---|---|
| base 7aaeca63f4 | 0 | 332 | 0 | 332 | ALL 332 FEATURE CHECKS (MODEL SEAM) PASSED |
| main d61fb33c08 | 0 | 362 | 0 | 362 | ALL 333 FEATURE CHECKS (MODEL SEAM) PASSED |
| head 9a8f8189 | 0 | 335 | 0 | 335 | ALL 335 FEATURE CHECKS (MODEL SEAM) PASSED |
| merged a8daaa5694 | 0 | 365 | 0 | 365 | ALL 336 FEATURE CHECKS (MODEL SEAM) PASSED |

Expected merged = 362 + 335 - 332 = 365. Merged = 365. **OK.**

## PR 4809, tests/features_inputs.py

| run | rc | ok | FAIL | total | final CHECKS line |
|---|---|---|---|---|---|
| base a8912b4682 | 0 | 169 | 0 | 169 | ALL 169 FEATURE CHECKS (inputs) PASSED |
| main d61fb33c08 | 0 | 174 | 0 | 174 | ALL 174 FEATURE CHECKS (inputs) PASSED |
| head 097cb2df | 0 | 170 | 0 | 170 | ALL 170 FEATURE CHECKS (inputs) PASSED |
| merged 7de96fa1d2 | 0 | 175 | 0 | 175 | ALL 175 FEATURE CHECKS (inputs) PASSED |

Expected merged = 174 + 170 - 169 = 175. Merged = 175. **OK.**

Every FAIL line in every run: none.

Note: for the main and merged runs of tests/features_model.py, the ok-line count exceeds the number on the final CHECKS line (362 vs 333; 366 vs 337; 365 vs 336). The brief's count rule is the ok-line count, so the tables use it. The gap is in the test's own output and was not investigated further.
