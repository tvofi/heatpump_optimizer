Fix review: merge cc440faccaffe9f0a324a9c601e70b9e2d53dd1e

bus-nonce: 3906b4749bbf40d6e1ce60f6d84c6829

Re-fire round (delta review). The earlier reviewer's verdict (probe/rev-4010-rev4010-, tip 77856fc885af, nonce malformed, unrelayed) reviewed cc440faccaffe9f0a324a9c601e70b9e2d53dd1e, which is this head. Under fix-review.md the delta is `git diff <reviewed-head> <this head>`, so it is empty here; the earlier merge verdict's evidence is carried in `ev/prev_*`.

## Evidence

- RESULT head: the reviewed head and this head are both cc440faccaffe9f0a324a9c601e70b9e2d53dd1e (`ev/HEAD.txt`, `ev/prev_HEAD.txt`); `git diff cc440faccaffe9f0a324a9c601e70b9e2d53dd1e cc440faccaffe9f0a324a9c601e70b9e2d53dd1e` is empty, so there is no delta to review.
- RESULT prior findings: the earlier verdict's `## Findings` was `none` and its only open item was `pending-ci: gate`; nothing else stays unresolved.
- RESULT CI: `merge_train.py classify cc440faccaffe9f0a324a9c601e70b9e2d53dd1e --pr 4010` now exits 0 and prints `GREEN cc440faccaffe9f0a324a9c601e70b9e2d53dd1e pending: none red: none`, which settles the earlier `pending-ci: gate`; the review packet's digest lists `gate` id=143931197680 as success.
- RESULT merge with main: `git merge-tree --write-tree origin/main cc440faccaffe9f0a324a9c601e70b9e2d53dd1e` exits 0 against origin/main 1951a954a9 with no conflict (`ev/rerun.txt`).
- RESULT red checks: classify reports no red, so no `## Red checks` answer is owed.

## Findings

none
