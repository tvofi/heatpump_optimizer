Fix review: merge f0fca11d46be6658cabd43f0c2dffb939a735ff1
pending-ci: gate

The join of the outside reporter's batch: main 659aa761, why-now 9a1f7442 (merge: `probe/pre-outside-why-now-9a1f7442-local`) and learn-freeze 72f45c77 (merge: `probe/pre-outside-learn-freeze-72f45c77-local`). Two merge commits, no other commit. This verdict is on the join; the members' verdicts stand for the changes themselves.

## Both members are kept

- Every tracked file was compared by content (`ev/join.py`). A file only one member changed is that member's, without exception.
- In the 14 files that hold both members' lines, the join adds to each member exactly the lines the other one's own change holds. The only differences are the version strings, which are main's.
- coordinator.py: why-now removes one line at 5617, far from learn-freeze's lines. No line of either names something the other removed.
- strings.json and the six translations parse, and hold both members' keys.
- Ledger pins: each deletion and addition follows the member that made it.

## The one hand resolution

`tests/features_frozen_budgets.json`, the frozen line cap: 105744. That is the exact line count of tests/features.py in the join, and lower than either member's cap. Main's lowered count and both members' deletions add up in it, so nothing is loosened.

`tests/structure_budgets.json` was merged by its driver: no row is above main's.

## Private words

None in the merge messages or in the added lines.

## Notes

- Note: body: no body for the batch was on origin when this was written, so its sentences are not reviewed. The two members' bodies were; both name the right heads, and the last wording of learn-freeze's was read. If the batch body carries sentences of its own, they need a reading before the pull request merges.
  Carry: R12-OUTSIDE-REPORT-LEARN-WHY

## Not run

No test script was run on the join; the whole scripts are left to its cloud boxes. tests/structure.py, tests/features.py, tests/features_model.py, tests/features_surface.py, tests/features_actuation.py, tests/card.mjs and tests/entities.py are the ones the merged files need.
