Fix review: merge f5f894fba6402012414e2cdeca25744cff23772f

bus-nonce: 508fa8eafd3d8e988057c9316b721c79

## Round

This is a delta round. The last `merge` verdict was at `0108abf7f765306bc26ac53988927c15fc253f0a`, and this round reviews the change from there (fix-review.md step 12). `review_carry.py 0108abf7f7 f5f894fba6` prints `FRESH-REVIEW`, because `3c6955501759` is not the automatic merge of its parents: it resolves a conflict in `tests/features_plan.py` (ev/review_carry.txt).

## Evidence

- The PR's own three-dot diff is the same at both heads in 44 of its 46 paths. Each path's added and removed lines were compared at `0108abf7f7` and at this head (ev/pr_diff_delta.txt). Only `tests/closures.json` and `tests/structure_budgets.json` differ. No production (`custom_components/`) line differs, so the review does not widen.
- `tests/structure_budgets.json`: the PR's moves against its merge base are the same at both heads. `class_excess_loc` -10, `max_class_loc` -11, `module_excess_loc` +20 (now 21468 -> 21488) and `seam_cut_total` +2. The base values are main's newer ones. This is the raise the owner's mandate approved at earlier heads, re-based without change.
- `tests/closures.json`: CI re-recorded it (`d835760908 ci: re-record closures`), and the ledger driver merged it at each main merge (ev/remerge_3c69555017.txt). The required `tests / closures` and `tests / closure-scope` checks are success at this head.
- The `3c6955501759` resolution of `tests/features_plan.py` (`git show --remerge-diff`, ev/remerge_3c69555017.txt) keeps this PR's `R11-SEAM-inputs-freshness` block whole, keeps main's `R11-OUTSIDE-HONEST-DHW-RUNS` block, and moves only the closing parenthesis. The PR's diff of that file is the same as at `0108abf7f7`. At this head, `PYTHONPATH=tests/hastub python3 tests/features_plan.py` reads `ALL 88 FEATURE CHECKS (PLAN SEAM) PASSED`, and `python3 tests/structure.py` reads `STRUCTURE RATCHET PASSED` (ev/suites_at_head.txt).
- `git merge-tree --write-tree origin/main f5f894fba6` against origin/main `1b4070dfd4` exits 0, and `LEDGER-MERGE: resolved tests/closures.json` (ev/merge_tree.txt).
- The three-dot diff touches none of `VERSION`, the manifest or `RELEASE_NOTES.md`.
- CI: `merge_train.py classify f5f894fba6402012414e2cdeca25744cff23772f --pr 3930` exits 4. It prints `APPROVAL-OWED f5f894fba6402012414e2cdeca25744cff23772f 2 budget raise(s), first tests/structure_budgets.json: module_excess_loc: 21468 -> 21488 (a cap went up): a raise is the owner's (0013): tvofi's approval is on 27767eda6697, not this head f5f894fba640: an approval covers only the commit it was given on`. Per the brief, this head is judged GREEN, and the raise's approval comes after this verdict (ev/classify.txt).
- Red checks: `gate` and `budget-raise-gate` are red only on that owed approval. `tests / nightly-status` is red too, but it is not in the `merge_train.py owed-reds` set (ev/owed_reds.txt), so it is owed no answer and blocks nothing. Every other required check is success or skipped (ev/review-packet.md, gate digest).
- Mutation proof, null controls, harness figures and the claim-file check: no production or test line under them moved since `0108abf7f7`, so that verdict's measurements still hold. They were not re-taken in this round.
- Review packet: `## Refusals none`; carry_audit at the head reads `2 routed, 0 unrouted`.
