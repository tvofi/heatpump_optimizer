Fix review: blocked 13a8ae4a444e785f3b77815f829a2f1e8d7e3a1a introduced-red: instrument-self-tests pr-args, open-pr and update-pr are red because pr_args.sh --pushers refuses session_yield.py as an undispositioned pusher

bus-nonce: 16f69a0353dceb3322e6ef9502e000d8

## Block

`python3 tools/audit/seat/merge_train.py classify 13a8ae4a444e785f3b77815f829a2f1e8d7e3a1a --pr 3955` exited 1:
`RED 13a8ae4a444e785f3b77815f829a2f1e8d7e3a1a pending: gate red: none introduced: 3`, the three being `Show the PR argument builder refusing its own fixtures`, `Show the PR opener (delivery_row.sh's and pr_args.sh's self-tests) refusing its own fixtures` and `Show the PR updater (delivery_row.sh's and pr_args.sh's self-tests) refusing its own fixtures` (`ev/classify.txt`). An instrument-self-tests step red at the head that the diff selects is the pull request's own finding and a block (defect-root-cause.md, fix-review.md step 11).

Cause, reproduced in this container: `bash tools/audit/seat/pr_args.sh --pushers` at the head prints `OPEN tools/audit/seat/session_yield.py: undispositioned -- it names a pusher; give it an entry in PR_PUSHERS` and exits 1; on origin/main 83cb59373f the same census exits 0 (null control, `ev/pushers-census.txt`). `session_yield.py` matches `PR_PUSHER_RULE` (`(app_)?push\.sh`) through its self-test fixture lines (`tools/pr/app_push.sh`, `tools/pr/push.sh`) and its docstring, and `pr_args.sh`'s `PR_PUSHERS` has no entry for it. The diff registered the file in `ref_privacy.py`'s `PUSHERS` but not in this second census.

Repair: one `PR_PUSHERS` line in `tools/audit/seat/pr_args.sh`, e.g. `tools/audit/seat/session_yield.py mention: its self-test fixture lines and docstring name the pushers as sample instruments; it runs no push`, then `pr_args.sh --pushers` exits 0. `pr_args.sh`'s self-test reads will need re-recording only if the census's reads change (they should not: it greps the tree). Everything else in this review stands and carries to a head whose only delta is that line (the delta-review rule).

## Red checks

Note: root-cause-detectable: governance / instrument-self-tests (pr-args, open-pr, update-pr): `bash tools/audit/seat/pr_args.sh --pushers`, a seconds-long local census, shows the red before the handoff; the body's `## Red checks` reads `none`. The `tests / nightly-status` failure in the packet's digest is outside the `owed-reds` set (`ev/owed-reds.txt`) and is neither answered nor a block.

## Scope

Round 1, full review (no prior reviewed head). Reviewed from a detached worktree at 13a8ae4a444e785f3b77815f829a2f1e8d7e3a1a; role contracts unchanged between the merge base and origin/main (`git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` empty). No `custom_components/` path in the diff; no actuator write path (step 16 not engaged).

## Evidence

- RESULT mutation (step 1): 23 targeted mutants of my own driver (`ev/mut_driver.py`, `ev/mutants.txt`) over `session_yield.py` (classify's not-run / killed / deferred-75 / declared wait codes / crash / usage arms, marker row, `and edited` in fix, the push-override arm, masked, hook parse, background unread, Workflow status match, NO-READ print, zero-filled loads, both `--since` window filters, `2>&1` separator rule, wrapper skip, interpreter script arg, subagent files, the git-push event, the no-checkout refusal) and the new `framed N times` rule in `role_pack.py`: all 23 KILLED (M17's first form was a syntax error, re-run as M17b, killed). No survivor.
- RESULT self-tests at head: `session_yield self-test: 22 passed, 0 failed`; `role_pack.py --self-test` `35 passed, 0 failed` (`ev/self-test.txt`, `ev/role-pack-self-test.txt`).
- RESULT harness (step 2): no finder's harness exists (owner-directed instrument cards); the body says so. At the merge base the instrument does not exist, so the cards read NO-READ there. Companion run on real input, this seat's own transcript, both ends: before a planted refusal `refusals 0 (fix 0, override 0, nothing 0)`, `scope masked 4` (`ev/live-run.txt`); after one `python3 -I tools/audit/seat/session_yield.py` with no args (exit 2, `session_yield: REFUSED ...`, not argparse's `usage:` form) it read `refusals 1 (fix 0, override 0, nothing 1)` with that line carried and outcome `nothing` (the next run passed with no edit between, as the rule says) (`ev/live-run-2.txt`). The real Bash error result shape `Exit code N\n...` matched the `EXIT` predicate in this transcript. The harness moves under its own perturbation.
- RESULT null control (step 3): the self-test's quiet session and the `--since` window control both re-ran green at head; mutants M9-M11 show each control fails when its mechanism is removed.
- RESULT figures (step 8), re-derived (`ev/figures.txt`): P1 enumerator at a59a1b0d9a prints 288; c-deferred enumerator prints 249 at a59a1b0d9a; the odd-character file count prints 0 (so the `whitespace_split` survivor is equivalent on the tracked set); the OVERRIDES seed prints 3 lines; `ref_privacy.py --check` 0 refused; `tests/structure.py` STRUCTURE RATCHET PASSED; `Architecture score: dS +0.0000 NULL`; origin/main's `role_pack.py --self-test` against this head's `INSTRUMENTS.md` passes 35/0 (the body's slack claim). Not re-derived: the body's split of the 288 literals into 170/64/29/25 and its 29-site list, a hand classification recorded only in the fixer's scratch; the transcript figures quoted from the fixer's own session (not reachable from this container).
- RESULT step 4/5: no golden fixture or claim file in the diff; `VERSION`, the manifest and `RELEASE_NOTES.md` untouched.
- RESULT step 13: `git merge-tree --write-tree origin/main 13a8ae4a44...` exit 0, tree 2d30a8b1bf (`ev/merge-tree.txt`).
- RESULT step 14: the moved numbers are `tests/closures.json` (one inert entry for the new file), `selftest_closures.json` (the new step's recorded reads: session_yield.py, token_ledger.py, tests/throwaway_git.py, matching the module's imports), and the EVALUATION.json `paths` — each earned by the new file; no budget moved.
- RESULT role_pack.py change: the size rule removed could refuse only a duplicated byte-equal frame (every frame is otherwise held byte-equal), which the path rule now refuses directly; mutant M22 shows the new rule is the one doing it.
- RESULT step 6 class: one-seam instrument; the body names its enumerators (P1, c-deferred, OVERRIDES seed) and each re-derives; WAIT_CODES lists exactly the four declared instruments.
- CI: classify rc 1 RED at this head, introduced 3 (see `## Block`); poll log `ev/classify-log.txt`. The review packet's `introduced-red: unreadable` refusal at render was the then in-progress instrument-self-tests job.
