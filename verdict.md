Fix review: blocked 120c233c1e4ddbab4fd1356dc5e419c4e8c58c35 budget: dev/governance/roles/proposal-triage.md is 44 lines and 645 tokens against its caps of 43 and 616, so policy_lint refuses the head

Second review: a delta from the block at 2f184224c4e1f39c8da17cb3e13f1b8dd1be2b80. The delta is one file, seven lines added and five removed. pending-ci: gate.

## Prior finding

Resolved in meaning. The Machinery paragraph is the merge base's text again: "A planned machinery group", the 10% bar and "at any severity" all stand. One added sentence exempts `scorecard.py`, `R11-PRE-ROUND-METRICS` and `R11-PRE-TOKEN-LEDGER` from the 20% bar only.

## Blocking

1. **The restored text puts the file over both of its caps, and per-file caps have no band.** `checkBudgets` over the tree (`ev/budget_only.mjs`, `ev/budget_only.txt`): merge base 0 findings, reviewed head 0, this head 2, both errors on this file (lines and tokens). The body cites `policy_lint.mjs --budgets` exit 0, but that mode only prints the table and exits 0 here with this file's row over its caps (`ev/budgets.txt`). The full `policy_lint.mjs` run applies the refusal.

   Repair: pay in this file, at least one line and 29 tokens, without dropping an obligation, and leave the Machinery paragraph's old wording as it is. No cap raise is needed for a sentence this size. Then check with the full `policy_lint.mjs`, not `--budgets`. Carry: #4603

## Checks

- `rules_sync.mjs --check` ok; the head merges cleanly with main; `policy_budgets.json` raises nothing.
- Not run: the full `policy_lint.mjs` (stopped on an overloaded machine; the budget comparison above is its own function run alone), `tests/entities.py`, the full gate.

## Notes

- Note: instrument: `--budgets` exits 0 on a tree with a file over its cap, which is how this reached the head. Carry: dismissed: the full lint refuses it, and the mode is a table
- Note: the first review's other notes stand as answered there. Carry: dismissed: no change in this delta
