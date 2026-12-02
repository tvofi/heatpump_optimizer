Fix review: merge 3b9b5e708ad10610f3a4035dca35cb2c3573110e

bus-nonce: rev4020-1796239623
pending-ci: gate

## Summary

Round 1 (first review, full scope). The fix is to `tools/audit/seat/mutant_run.py`: `Workspace.apply` drops the target's cached `.pyc` after it writes the mutant and again after it restores the file, and the signal handler drops every target's `.pyc` before the restore. These are the three places where a mutated file's bytes change. Every deleted drop call fails the self-test, and the finder's harness moves from a false KILLED at the base to the correct SURVIVED at the head. The two contract carries (designer.md step 5, fixer.md step 17) say what the body says and stay within their caps.

Note: stale-figure: the body's mutation proof says that deleting the drop after the write fails one check (85 checks, 1 failed). At this head it fails two (the spec equal-size check and the SIGTERM --in-place check), because 0bc8ad6a82 made the in-place check also assert the mutant's flag. The proof is stronger than the body says.
Note: policy: fixer.md and designer.md are policy and merge only on the owner's approving review, as the body's `## Approval` states.

## Findings

none

## Evidence

- RESULT: mutation proof at head (ev/mutation-proof.txt). Unmutated: 85 checks, 0 failed. Each mutant fails the self-test: drop after write (2 failed), drop after restore (1 failed), drop loop in the signal handler (1 failed), `pyc.unlink` (2 failed). Null control with every drop inert: 85 checks, 2 failed, the same two checks as the body's null control.
- RESULT: finder's harness (ev/finder-harness.txt), the body's two-entry spec over `finder_overlap.py` under `--copy-tree` with `python3 -I`. At base 95e30c6d40, run together: KILLED twin ids, KILLED path pos; run alone: KILLED twin ids, SURVIVED path pos, so the combined `path pos` result was a stale-bytecode false kill. At head, run together: KILLED twin ids, SURVIVED path pos, which matches the runs alone. This matches the body.
- RESULT: class (ev/siblings.txt). `Workspace.apply` is the only place mutant_run writes a mutant (spec mode and diff mode both call it), and the signal path is covered. The other harnesses that write mutants either run without `-I` under PYTHONDONTWRITEBYTECODE=1, use `-B` and rmtree `__pycache__` (r10_gh_read_retry_mutants), or write mutants of a different byte length (ci3885_sampling), so a size-validated `.pyc` cannot be reused there. This is a one-seam class.
- RESULT: figures (ev/figures.txt). `policy_lint --budgets`: fixer.md 313/315 lines, 5215/5216 words; designer.md 59/60 lines, 871/878 words, which matches the body. `closure.py select --diff 5b5d86ff38` (the current merge base): MODE: SCOPED, 1 script run. Base greps for tail|reuse and convex print 0 and 0, which matches the body.
- RESULT: VERSION, the manifest and RELEASE_NOTES.md are untouched (the three-dot diff is empty).
- RESULT: `git merge-tree --write-tree origin/main 3b9b5e708a` exits 0 with no conflict (ev/merge-tree.txt).
- RESULT: the head re-read before return is still 3b9b5e708ad10610f3a4035dca35cb2c3573110e.
- CI: `merge_train.py classify` printed `WAIT 3b9b5e708ad10610f3a4035dca35cb2c3573110e pending: gate red: none` on every poll from 19:35 to 20:05 UTC (ev/classify-poll.log), so it was still WAIT at the cap. `tests / nightly-status` is red but not in the owed-reds set. The policy-docs red is inherited from main, as both the body and the orchestrator note say.
- No claim files or goldens moved, and no budget was raised, so step 4 and step 14 have nothing to measure beyond the caps above.
