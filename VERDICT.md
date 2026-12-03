Fix review: merge 8cdc92a0d5f4669c61e30b48834add0d1a12349e

bus-nonce: 0fa581f921e4bcdf04842d4c8f1894d2
pending-ci: gate

Round 2 (re-fire of the round-1 review at e492ae72a0, whose verdict was unrelayed over a malformed nonce; review scope: the delta e492ae72a0..8cdc92a0d5 and the round-1 findings).

## Findings

- Follow-up: C1 changes what a `Prepr:` trailer means (its sha may be a strict ancestor of `Code:`, and a receipt carried past a non-merge commit is written although `reuse_verdict` refuses it), but `dev/audit/rca/open_prepr_receipts.py` still reads any `Prepr:` as a receipt at the code: `opens` grades such an open `receipt` and `tips` classes a carried-trailer tip `trailer`, skipping its merge-only/non-merge/tree_equal split, so the RCA section 5 cost test and C1's re-measure are biased once C1 bodies accumulate. Round-1 finding; the delta does not touch it. Carry: R11-CLOSEOUT-CLEANUP
- Follow-up: surviving mutant on body_push.sh's parent arm: `grep -c .` `!= 1` replaced by `= 0` (accept a parent tip with two or more `Prepr:` trailers) leaves `--self-test` at 61 checks, 0 failed; nothing pins "exactly one". Bounded harm (reuse_verdict re-proves and refuses a two-trailer tip). Round-1 finding; the delta does not touch that line. Carry: R11-CLOSEOUT-CLEANUP
- Follow-up: surviving mutant on open_prepr_receipts.py: deleting the `RESULT never_by ...` print leaves `--self-test` PASS. Round-1 finding; the delta does not touch the file. Carry: R11-CLOSEOUT-CLEANUP

## Evidence

- Head: 8cdc92a0d5f4669c61e30b48834add0d1a12349e (ev/HEAD.txt). One commit past the round-1 head e492ae72a0: `body_push: the C1/C2 self-test arms take the throwaway git identity`, +4/-1 in tools/audit/seat/body_push.sh only: a `throwaway_git_env` call (the helper the file's other arms already use inside subshells) before the C1/C2 receipt arms, plus a comment (ev/delta-and-merge-tree.txt). No other path changed, so round 1's evidence on every other file carries.
- Defect reproduced and fixed: body_push.sh --self-test run in a worktree with no git identity (GIT_* identity vars unset, HOME empty, GIT_CONFIG_GLOBAL=/dev/null, GIT_CONFIG_NOSYSTEM=1): at e492ae72a0 `61 checks, 2 failed` (C2 not-ancestor read `local=malformed`, and the parent non-ancestor null control read `parent=no-parent`) -- exactly the 2 failures the commit message attributes to governance / instrument-self-tests (ev/selftest-noident-e492ae72a0.txt); at 8cdc92a0d5 `61 checks, 0 failed` (ev/selftest-noident-8cdc92a0d5.txt). The pre-fix head is the mutant that deletes the added line: it fails 2, so the change is load-bearing.
- Scope of the identity: `throwaway_git_env` is called inside the `--self-test` branch, which exits; production paths do not run it.
- RESULT body_push.sh --self-test at head with identity: 61 checks, 0 failed (ev/selftest-head.txt). open_prepr_receipts.py --self-test at head: PASS, 0 failed (ev/opr-selftest-head.txt).
- Round-1 findings: none resolved by this delta (it touches neither the parent-arm trailer count nor open_prepr_receipts.py); all three re-carried under ## Findings.
- Merge with main: `git merge-tree --write-tree origin/main 8cdc92a0d5` rc=0, no conflict; head is 1 commit behind origin/main (ev/delta-and-merge-tree.txt).
- Roles current: three-dot diff of dev/governance/roles/ from merge-base to origin/main is empty.
- Not re-run: gate, structure.py, archscore, prepr.sh --self-test: cited from CI.
- CI: `merge_train.py classify 8cdc92a0d5f4669c61e30b48834add0d1a12349e --pr 4035` polled every ~72 s from 02:00 to 02:30 UTC, every run rc=3: `WAIT 8cdc92a0d5f4669c61e30b48834add0d1a12349e pending: gate red: none` (ev/classify-log.txt). No red at this head, so no `## Red checks` answer is owed; returned with pending-ci after ~30 min.
