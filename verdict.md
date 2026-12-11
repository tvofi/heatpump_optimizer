Fix review: merge c8d14f4b881683118d9a93535ee2b34f54c80233

bus-nonce: 782fd6f5ddcd263d733cdecd0f960a0f
pending-ci: gate

## Evidence

- Round 1 (first review), full scope. Head c8d14f4b881683118d9a93535ee2b34f54c80233 = body's head (code head 4992abf0 plus the delivery row only); merge base fdb191b0 = origin/main at review time.
- Diff: one comment in tests/features.py (4 lines to 3) and dev/programme/delivery/4238.md. No production, VERSION, manifest, release-notes, golden or claim-file path touched (empty three-dot diff over those paths).
- Line count: `git show <c>:tests/features.py | wc -l` gives 106245 at fdb191b0 and 106244 at the head; `tests/features_frozen_budgets.json` `lines` is 106244 at both. merge-tree with origin/main exits 0, and the merged tree has 106244 lines. No budget moves.
- Finder's harness (dev/audit/harnesses/features_freeze.py `tree_refusals`), run by the reviewer: at fdb191b0 it prints the `lines: ... 106245 ... above the 106244` refusal; at the head it prints `[]` (ev/freeze-*.txt). The body's figure re-derives.
- Detector control: at the head, appending one comment line to tests/features.py brings the refusal back, and restoring the file clears it (ev/plant-control.txt). So the harness detects a +1 line of any content, not just the old comment.
- tests/entities.py: the check "tests/features.py keeps the freeze" FAILs at fdb191b0 and passes at the head (ev/entities-*.log). Both runs were still going when this was written, so the body's totals (3073 checks) were not re-derived. Only the freeze check's line was read.
- Mutation (step 1): this is n/a because no production line changed. vacuous_probe prints `PASS -- 0 changed production file(s); rule A 0, B 0, C 0`. The revert to fdb191b0 is the kill and goes red as shown above.
- Step 14 (is the metric earned?): with the clause removal undone, the old wording does not re-wrap into 3 lines of 79 columns, so re-wrapping alone could not pay the line. The dropped clause "and the month's others stand" is still covered by "quarantined alone", and the check below the comment asserts exactly that (2025-06 keeps its line when its meta leaf is bad). The dropped tag is provenance that `git blame` carries. The comment stays accurate to the code it describes.
- Step 6 / D12: not reached, because nothing under custom_components/ or www/ changed. Class: the cause is a merge-skew between a branch's +1 and main's re-recorded cap. The body names it as one seam (#4221's merge), and the head's tree has no other overage.
- Step 11: the reds at the head when read were `gate` and `tests / nightly-status`. `gate`'s log says `FAIL run(s) [48725503929] at this head are still being judged; their gate decides`, which is a pending re-judgement and not a defect. `tests / nightly-status` is not in `merge_train.py owed-reds`, so it is neither answered nor a block.
- CI wait: merge_train.py classify printed `WAIT c8d14f4b881683118d9a93535ee2b34f54c80233 pending: gate red: none` (rc 3) on every run from 06:18 to 06:47 UTC (ev/classify.log). Returned with pending-ci per the brief.
