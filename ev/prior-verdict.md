Fix review: merge 80700066c16bbd9bddd8cfa32ffb8c73aad2d32a

bus-nonce: rev4020-1796257068

Round: first (review scope full, no prior reviewed head).

## Evidence

- RESULT: classify at this head: `GREEN 80700066c16bbd9bddd8cfa32ffb8c73aad2d32a pending: none red: none`, rc 0 (ev/classify-final.txt).
- RESULT: `git merge-tree --write-tree origin/main 80700066c1` exits 0, no conflict (ev/merge-tree.txt).
- RESULT: roles currency: `git diff $(merge-base)...origin/main -- dev/governance/roles/` is empty.
- RESULT: mutation proof re-run at the head (ev/mutant-m*.diff, ev/st-*.txt), `python3 -I tools/audit/seat/mutant_run.py --self-test`: head 85 checks, 0 failed; m1 (delete the drop after writing the mutant) 2 failed, the equal-size spec check and the SIGTERM in-place check; m2 (delete the drop after restoring) 1 failed, the equal-size spec check; m3 (delete the signal handler's drop loop) 1 failed, the SIGTERM in-place check. Every production mutant is killed. The body states 1 failed for m1; measured 2, a stronger kill than claimed, not a defect.
- RESULT: class check: every write of a mutated file in `mutant_run.py` goes through `Workspace.apply` (spec mode and diff mode both call `ws.apply`), and the bytes also change at the in-place guard's restore on a signal; all three sites drop bytecode. No other write site to a target file.
- RESULT: `node tools/policy/policy_lint.mjs --budgets`: fixer.md 313/315 lines, 5215/5216 words; designer.md 59/60 lines, 871/878 words; no cap raised, matching the body.
- RESULT: the two cuts the contract carries pay with are pointers to rules stated in full elsewhere: `design-review.md` lines 36-40 carry the "Notes for the fixer" grammar; `tools/pr/prepr.sh` `stamp_paths` refuses a manifest `version` edit.
- RESULT: VERSION, RELEASE_NOTES.md, `custom_components/` and `tests/golden/` untouched (three-dot diff empty); no claim file touched, so `env_drift.py --all` owes nothing.
- RESULT: finder's harness: none named in the packet; the body's null control over `finder_overlap.py` was not re-run here (not re-derived); the self-test's no-drop baseline is reproduced by the three mutants above.
- RESULT: reds: classify reports none red at this head; the body's `tests / nightly-status` and `governance / policy-docs` answers concern reds outside this head's owed set.
- RESULT: the diff edits `dev/governance/roles/fixer.md` and `designer.md`, which are policy: merging needs the owner's approving review (or a mandate in force), as the body's `## Approval` states.
