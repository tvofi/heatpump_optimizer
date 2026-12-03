Fix review: merge 80700066c16bbd9bddd8cfa32ffb8c73aad2d32a

bus-nonce: ef6a301c72b44783ba738a153454ce6f

Round: re-fire of the unrelayed verdict on probe/rev-4020-rev4020- (tip 91d22fae0dc4, malformed nonce), whose reviewed head is 80700066c16bbd9bddd8cfa32ffb8c73aad2d32a, the same as this head. Review scope: `git diff 80700066c16bbd9bddd8cfa32ffb8c73aad2d32a 80700066c16bbd9bddd8cfa32ffb8c73aad2d32a`, which is empty.

## Evidence

- RESULT: the prior verdict (ev/prior-verdict.md) reviewed head 80700066c16bbd9bddd8cfa32ffb8c73aad2d32a (its ev/HEAD.txt), equal to this head; the delta to review is empty, and it carried no finding, so nothing is left to resolve.
- RESULT: classify re-run at this head: `GREEN 80700066c16bbd9bddd8cfa32ffb8c73aad2d32a pending: none red: none`, rc 0 (ev/classify.txt).
- RESULT: `git merge-tree --write-tree origin/main 80700066c16bbd9bddd8cfa32ffb8c73aad2d32a` exits 0, no conflict, against current origin/main (ev/merge-tree.txt).
- RESULT: `python3 -I tools/audit/seat/mutant_run.py --self-test` re-run in a detached worktree at the head: 85 checks, 0 failed (ev/st-head.txt). The prior verdict's mutants m1-m3 (ev/mutant-m*.diff on the prior ref) were not re-run, because the head has not changed.
- RESULT: the diff edits policy (`dev/governance/roles/fixer.md`, `designer.md`): merging still needs the owner's approving review or a mandate in force, as the body's `## Approval` states.
