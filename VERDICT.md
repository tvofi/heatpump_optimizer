Fix review: merge 38006b98dd49e1f0adc5b60fc262ac5bc8686cda

bus-nonce: 7c046c589840a8539a2256a13b1a005f

Round 1 (first review, scope full). Contract current: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty.

## Evidence

- RESULT: diff at merge base 17c0fdfc7927e2872870825bb03cc9a2f3d098fb is two paths: one appended entry in `dev/governance/config/outside_contributors.json` and the PR's own delivery row `dev/programme/delivery/4056.md`. No production line, so no mutant is owed (body: n/a, config-only); confirmed by the diff.
- RESULT: the entry's id is right: issues #4001 and #4002 report user `Markus8510`, id 200849483, type User (repo issues API; `users/` is not reachable from this seat). The file parses as JSON at the head.
- RESULT: null control and its inverse, by `tools/pr/outside.py`'s own `read_allowlist`/`allowlisted` (ev/allowlist_probe.py, ev/allowlist_probe.txt): at the base Markus8510 is not admitted, at the head it is; Bankaifan admitted at both; the right login with a wrong id is refused at both. Removing the entry (the base) removes the admission, so the movement is earned by the change.
- RESULT: class: every reader of the allowlist found by `git grep outside_contributors` at the head (`tools/pr/outside.py`, `tools/audit/seat/merge_train.py` OUTSIDE_MAIN_COPIES, `bus.sh` self-test fixtures) reads it by ref or uses its own fixture; no second list of admitted contributors exists. One-seam class.
- RESULT: the body's second-order claim re-derived: GitHub search `is:pull-request` excluding tvofi, tvofi-seat-author, hpo-author, hpo-approver, github-actions, dependabot, Bankaifan and claude returns 0; `author:Markus8510 is:pull-request` returns 0, `is:issue` returns 2. The body's 2960 PR count reads 2961 now, by `search/issues q=repo:tvofi/heatpump_optimizer is:pull-request`, consistent with PRs opened since.
- RESULT: VERSION, the manifest and RELEASE_NOTES.md untouched (empty diff). No claim file, golden, budget or closure moved.
- RESULT: `git merge-tree --write-tree origin/main 38006b98dd49e1f0adc5b60fc262ac5bc8686cda` exits 0 (ev/merge_tree.txt).
- RESULT: CI: `merge_train.py classify 38006b98dd49e1f0adc5b60fc262ac5bc8686cda --pr 4056`: `GREEN 38006b98dd49e1f0adc5b60fc262ac5bc8686cda pending: none red: none` (ev/classify.txt). The packet's `tests / nightly-status` failure is outside the `merge_train.py owed-reds` set, so owed no answer.
- RESULT: review packet: carry_audit 0 items, figure_lint 0, refusals none.
- Code-owned path (`.github/CODEOWNERS:63`): the owner's approving review is still needed to merge, as the body says.
