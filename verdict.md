Fix review: blocked 1ce14cdedade21353eab5e6faba1abf7f0545e9a mutation-vacuous: R12

bus-nonce: c49c4ad55497f1ab6f25587885aa7c45

## Block

Round 5 (the body's re-cut after round 4's `mutation-vacuous: M17, M18`). M17 and M18 are now killed, but one targeted mutant on a production line this PR adds survives the full self-test at this head:

- R12, `Train.readmit_refusal` (`tools/audit/seat/merge_train.py:3952` at 1ce14cdedade21353eab5e6faba1abf7f0545e9a): `if code != 0:` -> `if code not in (0, 4):`. Under it, a READMIT_ON_GREEN skip whose live head classifies APPROVAL-OWED (rc 4, which `classify_cmd` can return for a pull request's head: red state plus `approval_owed`) is admitted, not refused. `merge_train.py --self-test` still prints `854 checks, 0 failed` (ev/R12_selftest_tail.txt, ev/R12.diff). The body and the docstring say the live head "must be GREEN". The `ra_add` stub's `lclass` only ever answers 0, 1, 3 or a Stop (its label table `['GREEN', 'RED', '', 'WAIT']` has no index 4), so nothing checks the refusal at APPROVAL-OWED. What the fix owes: one more null in the "live head RED or WAIT" check, `green=4` -> `ADD REFUSED #9 readmit:` rc 1, nothing spooled, review_carry.py never asked. Or, if admitting at APPROVAL-OWED is the intended behaviour, change the production line and the body to say so, with a check that pins it.

## Evidence

- Head reviewed: 1ce14cdedade21353eab5e6faba1abf7f0545e9a (ev/HEAD.txt). Its tree is identical to the authored head 9d692d260894960484f74ed3ac82522e7649cbe0 (`git diff 9d692d26 1ce14cdedade21353eab5e6faba1abf7f0545e9a` is empty). Merge base 81301a74629aaf6b23763caf75b6c8ba9398edb4. The diff from round 4's dc3e3327 is `merge_train.py` only, +45/-3, all in `_skip_readmit_self_test`, as the body says.
- `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty, so the role contract is current.
- `git merge-tree --write-tree origin/main 1ce14cdedade21353eab5e6faba1abf7f0545e9a` gives rc 0 (ev/merge_tree.txt).
- VERSION, the manifest, RELEASE_NOTES.md and tests/golden are untouched in the three-dot diff (0 lines).
- Re-derived at the head: `python3 tools/audit/seat/merge_train.py --self-test` gives `854 checks, 0 failed`; `bash tools/audit/seat/train.sh --self-test` gives ok. Both match the body.
- Targeted mutants (ev/muts.py, ev/run.sh, ev/mutant_results.txt). Each ran the full self-test in its own worktree at the head. NULL: 0 failed. KILLED: M17 (1 failed) and M18 (1 failed), both copied from the body's spec. Also killed: R1 (drop READMIT_ON_GREEN from READMIT_SAME_VERDICT, 4), R2 (HeadRed cls on any TIMEOUT, 1), R3 (land without HEAD_MOVED, 1), R4 (mandate approval, 1), R13 (carried approval, 1), R5 (review_carry rc 2 counted as carry, 1), R6 (no fetch before review_carry, 1), R7 (live_classify on_main True, 1), R8 (WAIT admitted, 1), R9 (`--only` ignored, 2), R10 (is_sha guard off, 1), R11 (verdict match dropped, 2). SURVIVED: R12.
- Class: every `raise Stop` or `HeadRed` for a moved head or a CI-wait timeout outside the self-tests (`merge_train.py` lines 2917, 3110, 3452 and HeadRed 1298) carries HEAD_MOVED or CI_TIMEOUT. MainMoved keeps its existing class.
- The body's 8 prepr survivors are in self-test fixtures and are dispositioned there. Not re-run: they are CI-heavy and cited by the body.
- CI: `merge_train.py classify 1ce14cdedade21353eab5e6faba1abf7f0545e9a --pr 3949` still printed `WAIT 1ce14cdedade21353eab5e6faba1abf7f0545e9a pending: gate red: none` (rc 3) at the last read, so there is no red yet and none is owed an answer (ev/classify.log). I stopped waiting because the block rests on code and tests, not CI.
- Finder's harness: none. The body says the group is a proposal measured on train 2's log; the packet shows the same.
