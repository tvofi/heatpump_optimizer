e2de6e8092e97be3f4bbdcdbe51a46435f61e5d9

Branch `handoff-wip/r13-policy-one-source`: main 307d9a2dff98 with handoff-wip/r13-full-universe-2 at acd6c6020095, then two commits: the policy text (8de77e989f1d) and the cures of its review (this head). The delta for the reviewer: `git diff 8de77e989f1d e2de6e8092e97be3f4bbdcdbe51a46435f61e5d9`.

Checks at this head, and at 307d9a2dff98 as the control:

- `policy_lint.mjs`, all classes: 0 errors at both. Recorded known faults: one at the head, five at the base. The required-contexts check was skipped (no GitHub login on the server).
- `policy_lint.mjs --budgets`, `rules_sync.mjs --check`, `brief_lint.mjs`: exit 0 at both.
- `tests/doc_claims.py`, whole: all 493 pass at both.
- `tests/entities.py`, whole: 1 of 3529 fails at both, the same line. The coverage-cache step calls `python`, which is not on the server's path.

No cap is raised. Owed: the delta review, and tvofi's approving review. The licence box in BODY.md is left for whoever opens the pull request.
