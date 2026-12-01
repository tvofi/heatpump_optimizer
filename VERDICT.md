Fix review: merge ab27c2fd856754e289f10ed1210642a0c55e42b1

bus-nonce: 00b535876e0d5f06c4b9ff04822fe3e2

## Scope

Round 2 at the same head, ab27c2fd856754e289f10ed1210642a0c55e42b1. The head has not changed since the predecessor's blocked verdict (hpo-approver, 2026-12-01T06:13Z, nonce e8832dec). That verdict blocked only on the body's `## Red checks`. It found nothing blocking in the code, the tests or the harness. The PR's own diff is unchanged, so that review carries forward (fix-review.md: a verdict carries while the diff is unchanged). This round re-checks the body and CI.

## Evidence

- RESULT body: `## Red checks` now names `tests / closures` (inherited from main and green after main's merge) and `pr-contract / pr-contract` (red only until the body was fixed). Each carries a `Carry: dismissed:` reason. `node tools/policy/policy_lint.mjs --pr-body` was run at this head with `--red "tests / closures,pr-contract / pr-contract"`. It printed `PR-BODY: 0 error(s)`, and red-history over the range names only `tests / closures`. File: ev/pr_body_lint.txt, with the body as read at ev/body.md.
- RESULT carry_audit on the body: `CARRY-AUDIT: 5 finding item(s): 5 routed, 0 unrouted, 0 bad destination(s)`.
- RESULT CI: `merge_train.py classify ab27c2fd856754e289f10ed1210642a0c55e42b1 --pr 3995` read WAIT at 06:39Z and 06:40Z while `gate` re-ran. At 2026-12-01T06:43:16Z it read `GREEN ab27c2fd856754e289f10ed1210642a0c55e42b1 pending: none red: none`, exit 0. At this head `pr-contract / pr-contract` concluded success, at 06:28Z and again at 06:37Z. File: ev/classify.log.
- RESULT merge: `git merge-tree --write-tree origin/main ab27c2fd856754e289f10ed1210642a0c55e42b1` exits 0, a clean merge. File: ev/merge_tree.txt.
- RESULT code, tests and harness, carried from the prior round at this head. The `refused`, `exchange`, `gap` and `scan` figures were re-derived on Haswell and match the body. The reviewer's mutants on the `refused` ledger, the replay match and the `gap` detector were killed. The `exchange` counter mutant shows only as a printed figure, because the arm asserts nothing by design. Units are checked. No production, tests, golden, claim or VERSION file moves.
- Figures not re-derived, carried from the prior round: the non-Haswell per-kernel values, the `tail` arm (carry 21) and the design's `stage` figure.

## Notes

- Note: the body's `## Head` section repeats one paragraph twice and leaves a bare SHA line. This is paperwork only and blocks nothing.

## Findings

none
