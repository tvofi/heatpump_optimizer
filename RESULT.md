Fix done: 1e6cf57f7fbf8eee350e545ae11f445fd44c98ff

# R12-TEXT-dev-docs, repair after review

Code: `refs/heads/handoff-wip/r13-text-dev-docs`, fast-forward from 763eb053d8: origin/main 054dccdb97 merged (this branch's `fix-review.md` hunk dropped), then one repair commit. No pull request, no comment.

## Repaired
- The nine findings. Where the review's sentence did not fit a file cap, the wording is shorter with the same content: `finding-propagation.md`, `writing-for-agents.md`, `D12.md`, `D5.md`. `verifier.md` has the review's sentence, with "sends the finding" shortened to "sends it" below it.
- The notes: trailing spaces in `dev/README.md`, the blank line in `D0.md`, the `D8.md` step 4 sentence, the `true_offset_k` sentence, the comment indent, the `--approval-carry` trap.
- `HANDOVER.md`: 22 of the 23 units the finder script contradicted are corrected. The one left is the mold-floor ruling, named in the body.

## Checks at the head
- policy_lint: TOTAL 0. --budgets: every aggregate within cap plus band. rules_sync --check: ok. brief_lint: rc 0. --pr-body: 0 errors. carry_audit check on the body: 9 routed, 0 bad.
- tests/doc_claims.py: ALL 493 checks PASSED.
- tests/entities.py: 1 of 3533 failed, "the coverage job reuses only an entry main's push run saved". The step it runs calls `python`, which was not on PATH in this run (rc 127). The same command with the venv's bin on PATH answers `trusted`. The whole script was not run again.

## Not corrected
- The mold-floor ruling: `_fold_away` publishes no mold-floor term (Carry: R13-AWAY-TIME).
- `tools/audit/archscore/ABOUT.md`: 21 units the script still counts (Carry: R12-CLASS-CLOSE-GOV).
- `standing-merge.md` against `merge_fastpath.py`, and D6 before D5's comment pass against the dispatch: page wording kept (Carry: R12-CLASS-CLOSE-GOV).
- The carry destinations are named in the body only; no roster brief was written.
- origin/main moved to 4a56951fdb (pull request 5800) during the work; a trial merge is clean, and it was not merged.
