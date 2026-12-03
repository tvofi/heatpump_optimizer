Fix review: merge 91b6284ed930608b0c496d9e7898d4c38fc16475

bus-nonce: 39ebc754332a09ef99e625757a33fce2

## Round
Second round over #4055, but scope is **full**: the reviewed head 66a6a0ae1 is not an ancestor of 91b6284ed930608b0c496d9e7898d4c38fc16475 (force-push), and review_carry.py prints FRESH-REVIEW. The review covers the whole three-dot diff.

## Evidence
- RESULT: three-dot diff (merge base 9b6fd49) is 10 one-line files under dev/programme/delivery/ (4024, 4027, 4036, 4042, 4046, 4047, 4048, 4049, 4050, 4055). It touches no custom_components/, test, instrument or policy file (ev/three-dot-stat.txt).
- RESULT: each "merged `<sha7>`" row matches GitHub's merged=true and the merge_commit_sha prefix for that PR, and each row title is GitHub's PR title (ev/rows-vs-github.txt). 9/9 match. The 4055 row reads "open", which is correct for this PR.
- RESULT: VERSION, the manifest version and the RELEASE_NOTES heading are untouched.
- RESULT: step 1 (mutation): the diff writes no production line, so there is no mutant to draw. Step 2 (finder's harness): none is named, and the packet says the same. No golden or claim file moves (step 4 is vacuous).
- RESULT: `git merge-tree --write-tree origin/main 91b6284ed930608b0c496d9e7898d4c38fc16475` exits 0 (tree f3154d0a7) against origin/main 9b6fd49 (ev/merge-tree.txt).
- RESULT: `merge_train.py classify 91b6284ed930608b0c496d9e7898d4c38fc16475 --pr 4055` prints `GREEN 91b6284ed930608b0c496d9e7898d4c38fc16475 pending: none red: none` with rc=0 (ev/classify.txt).
- RESULT: the packet digest shows `tests / nightly-status` as failure. It is outside the `owed-reds` set (ev/owed-reds.txt) and outside classify's required set, so it is neither answered nor a block.
- RESULT: the packet's carry_audit and figure_lint ran clean at the head (0 finding items; FIGURES 1 resolved, 0 refused).
