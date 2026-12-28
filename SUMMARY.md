# r12-post1500-w3-remerge-4951-4962-r5

bus-nonce: c6c9ae93

## Step A (#4951 r5)
- Base: f8c4c917019b59ba9ae372ef07d4f52b76a9f3bf (origin/handoff/r12-pr4951-r4-on-4970r9)
- Merged: 2386678fec1195e252a556ede50afa058df8235b (origin/main)
- Conflicts resolved: tests/features.py (_ds_uses unioned), tests/features_frozen_budgets.json (lines: 105357, actual: 105290)
- Commit: 00464d2915d0be7d5b398530c93e30582bb06d1c
- Ref: refs/heads/handoff/r12-pr4951-r5
- Verification:
  - tests/structure.py: STRUCTURE RATCHET PASSED
  - tests/closure.py no-copies: passed
  - tests/guard_pins.py: ImportError in venv-ci (cannot import name util from homeassistant)
  - tests/mutation_table.py --scope changed --max 0: exit 1 (805 unpinned vs 247 ratchet base, 564 added)

## Step B (#4962 r5)
- Base: 44e1e9a9a084ef167457e01a98569a374bd97438 (origin/handoff/r12-pr4962-r4-on-4951r4)
- Merged: 00464d2915d0be7d5b398530c93e30582bb06d1c (handoff/r12-pr4951-r5)
- Conflicts resolved: tests/features_actuation.py (both blocks unioned)
- Auto-resolved ledgers: tests/structure_budgets.json, tests/closures.json
- Commit: 26e105a868c72ce1ec3388c52f7f5dce442eea43
- Ref: refs/heads/handoff/r12-pr4962-r5-on-4951r5
