Fix review: blocked a9e85e81f0c81b3342da079c09dc852a03050593 merge-conflict: head does not merge with origin/main 30f09756 (content conflict in custom_components/heatpump_optimizer/coordinator.py)

bus-nonce: eded9e4b2274508d71816e392c961392

## Block

`git merge-tree --write-tree origin/main a9e85e81f0c81b3342da079c09dc852a03050593` (origin/main at 30f0975604053fe1e69e8a39ccac77918404a416) exits 1 with `CONFLICT (content): Merge conflict in custom_components/heatpump_optimizer/coordinator.py`. The hunk is in the `from .inputs import (...)` list: origin/main imports `delivers_to` where the head imports `entry_reader`, at the same line. The resolution likely keeps both names, but it is a production-file merge the fixer owns and re-proves (fixer.md steps 2-8 re-execute after a merge); the review re-runs over the merged head. review_packet.py refuses the same way: `structure: tests/structure.py refuses the head merged with main: head does not merge cleanly with origin/main`.

## Evidence

- ev/HEAD.txt: reviewed head a9e85e81f0c81b3342da079c09dc852a03050593.
- ev/merge-tree.txt: full merge-tree output (tree, conflict stages 1/2/3 for coordinator.py, ledger merges of tests/structure_budgets.json and tests/closures.json).
- ev/review-packet.md: packet rendered here against reviewed head f5f894fba6402012414e2cdeca25744cff23772f; gate digest at render was red (gate, budget-raise-gate, tests / nightly-status failure).
- Delta review, mutation checks and the classify wait were not run: the head cannot merge, so any result would not carry to the merged head.
