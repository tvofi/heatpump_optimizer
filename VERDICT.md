Fix review: blocked 4aef3af30d552a03f5e42a1fc07cd8680c407c21 ci-red: gate red, mirroring tests / mutation lane-budget refusal (#4069)

bus-nonce: ba25d89a086344d32843df2c241cd580

## Block

The head is red. `merge_train.py classify 4aef3af30d --pr 4044` exits 1 and prints `RED 4aef3af30d552a03f5e42a1fc07cd8680c407c21 pending: none red: gate`, and a red head takes no `merge` verdict (C8). Gate job 144781577653 prints only `FAIL tests / mutation: failure (this run)` (`ev/gate-rerun-tail.txt`). That lane is `MUTATION TABLE REFUSED -- nothing was measured ... 10 not started for --budget-minutes`, a lane-budget refusal that #4069 (R11-HOTFIX-MUTATION-BUDGET, open) fixes. The code, tests and harness at this head show no defect: the delta adds no production line, and the hand mutant still kills. Once #4069 merges and `tests / mutation` is green at this head, this delta needs nothing further from review.

## Round

This is the fourth review round of this PR (2d665d77, ce521dad, 72bb9faf, this head). This round is a delta, not a re-cut: the review packet's `## Review scope` reads `delta` over the reviewed head 72bb9fafd09dca7157bf4b197ea96a564effa565 (verdict `merge`). `review_carry.py 72bb9faf 4aef3af3` prints `FRESH-REVIEW` because of the branch's own bot commit 01cab0beb4 `ci: re-record closures`. The other delta commit, 4aef3af30d, merges main (2747609a02). Of the files in the PR's three-dot diff, only `tests/closures.json` differs between the two heads. The `custom_components/` three-dot diff is byte-identical at both heads (md5 cd20c5c1, `ev/cc-diff-md5.txt`). The delta has no production change, so the review is not widened.

## Findings

- Note: carry-control: the earlier note is still open. The roster carry for R11-OUTSIDE-DHW-SHORT-CHARGE on `handoff/audit-r11-roster` (the group's `carry` in `dev/programme/rosters/wave-r11-groups.json`) still says only that n2/r3 are unmeasured. It does not state the control as a precondition: measure a contributor's tank series before `TANK_RISE_C` or the close window moves. Carry: R11-OUTSIDE-DHW-SHORT-CHARGE
- Note: figure-stale: the body's `## Head` still names f6023b9f8 as the PR's head, while `## Red checks` is read at 4aef3af30d. Its `tests / mutation` job id 144734840100 is attempt 1 of run 47241605449; the live check at this head is job 144772109813, which is attempt 2 and red with the same cause. Carry: dismissed: body paperwork, the head's code and checks are verified here

## Evidence

- RESULT delta: 01cab0beb4 (github-actions bot) adds `tests/golden.py` to three closures in `tests/closures.json` and re-times scripts (`ev/bot-commit-01cab0beb4.txt`). `tests / closures` and `tests / closure-scope` are green at this head.
- RESULT mutation re-run at this head, after the main merge: `if row.get("faulted"):` -> `if False:` at `duty_ledger.py:184` gives `2 of 194 BLOCK DUTY CHECKS FAILED` (`ev/m-faulted.txt`). The unmutated tree gives `ALL 194 BLOCK DUTY CHECKS PASSED` (`ev/m-base.txt`). Both were run in a detached worktree at 4aef3af30d, and the tree was restored afterwards.
- RESULT merge-tree: `git merge-tree --write-tree origin/main 4aef3af30d` exits 0, with no conflict and no MERGE-CLAIM marker (`ev/merge-tree.*`).
- RESULT VERSION, manifest and RELEASE_NOTES: untouched in the three-dot diff. The RELEASE_NOTES lines in the two-dot delta are main's v10.1.18 stamp, which the merge brought in.
- RESULT owed red: `tests / mutation` (job 144772109813, run 47241605449 attempt 2) prints `MUTATION TABLE REFUSED -- nothing was measured: 0 mutant(s) timed out, 10 not started for --budget-minutes` (`ev/mutation-lane-tail.txt`). This is the same lane-budget cause as at ce521dad and 72bb9faf. The body's `## Red checks` answers it as a recorded refusal and names #4069 (R11-HOTFIX-MUTATION-BUDGET, still open) as the fix. The first `gate` run (job 144777874926) failed only as `FAIL tests / mutation: failure` (`ev/gate-rollup-tail.txt`), and a new `gate` run is in progress.
- RESULT CI: `merge_train.py classify` returned rc 3 (WAIT, pending gate) from 02:59:31 to 03:03:40 UTC, then rc 1 at 03:04:42: `RED ... red: gate` (`ev/classify.log`).
