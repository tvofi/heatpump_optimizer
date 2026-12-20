Fix review: merge 341252a478a1eb46daeecc3949f86c8e763d0965

bus-nonce: b0741d0f13fdd925871f8a5b3b884fbb

## Evidence

- Round: first review of #4775. Head reviewed 341252a478a1eb46daeecc3949f86c8e763d0965, from a detached worktree; the body names it as the head. Its tree has no difference from 89753d6c3d outside dev/programme/ (where the body's repair figures were taken).
- RESULT ci: `merge_train.py classify 341252a4... --pr 4775` printed `GREEN 341252a478a1eb46daeecc3949f86c8e763d0965 pending: none red: none`, rc 0 (ev/classify-1.txt). The packet's `tests / nightly-status` failure is not in the owed-reds set and is not answered.
- RESULT merge: `git merge-tree --write-tree origin/main <head>` exits 0, so there is no conflict (ev/merge-tree.txt).
- RESULT mutation: at the head, `python3 -I tools/audit/check_scopes.py --self-test --repo .` exits 0 and prints `yardstick records: covered=True, refused without the exclusion=True` (ev/selftest-head.txt). With the one added statement `recs |= {f for f in tree if f.startswith(YARDSTICK)}` deleted, it exits 1 and prints `refused without the exclusion=False`. Every other arm stays True (ev/selftest-mutant-stmtdel.txt). Killed. I restored the tree afterwards and confirmed it clean.
- RESULT soundness: the arm still compares coverage's refusal list exactly with the expected set, so a refused non-yardstick path or a missed record still fails it. Widening the set to the tracked files under the yardstick directory makes it follow each round's records, with no round hard-coded. The class is a single seam: this arm is the only reader of records(11) whose expected set is exact.
- RESULT figures re-derived (ev/figures.txt): 633 first-parent merges and 731 first-parent commits in v10.0.0..b29766d502; 54 releases; 363 roster groups at b175b825ac; production 181 (`machinery_ratchet.py --measure`); v10.0.0 = 13cbe48de4; record `tree` e02e84f7ba = the tree of b29766d502. All 13 terms are present, in objective.json's order, and each carries either a value or a no_read/would_read/builder; the top-level keys match round 10's record. I did not re-run regret_oracle, product_reads, flow_metrics, review_strength or round_metrics (heavy or GitHub-bound), so the regret, generality, first_pass, lead_time, closure_slip and unexamined values are not verified by me. figure_lint resolves all 10 enumerator commands at the head.
- RESULT paperwork: VERSION, the manifest and the RELEASE_NOTES heading are untouched (3 files changed: ev/diffstat.txt). No claim file was changed and no golden moved. No budget file was changed.
- The packet's head-ready refusal comes from the GraphQL 403 in its own classify read. The classify run above uses REST and read GREEN.

## Findings

- Note: figure: the body says the record has "7 values and 6 no-reads". At the head, counting `value` keys gives 6 values (regret, generality, unexamined, first_pass, lead_time, closure_slip) and 7 no-reads (operation, unowned, escapes, injected, product_green, coverage, tokens_per_change). The record itself is consistent; only the body's count is swapped. Carry: dismissed: paperwork in the PR body; the record file is correct and the body is not merged into the tree
- Note: figure: the body says "measured at c3e4829c60 (tree e02e84f7ba)". e02e84f7ba is the tree of b29766d502, the record's until_sha. c3e4829c60's own tree is c6262d1e52. The record's `tree` field (e02e84f7ba = the measured tip) is right. Carry: dismissed: paperwork in the PR body; the record's tree field matches its until_sha
