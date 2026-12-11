Fix review: merge 37293114e6f9b5f1bdb9c39e5a074c34bc9862f3

bus-nonce: 8b4cca1ef8a2b7460673f3fcd280b929
pending-ci: gate

## Scope

This is a CI-only re-verdict at the same head as verdict a984c748, as the dispatch note asks. The head has no code delta: PR #4211 still points at 37293114 (REST `pulls/4211`). The code review, mutation proof and claimed_drift resolution in a984c748 still apply, and I did not re-review any code. This is round 2 at this head.

## Evidence

- Is the closures red gone? Not proven yet. On GitHub, the `tests / closures` job (149596738093) is re-running as attempt 2 of the pull_request run 48637271003, at head 37293114. That run merges with current main, which contains 41b8feb2. Its state at 00:00Z was `in_progress`, in the step "Re-record the closures". Hence the `pending-ci: gate` line above: per its brief, the relay posts this verdict only once CI is green at this head and refuses it over a red. The old red was UNDER-SCOPED tests/entities.py -> tools/audit/seat/verify_eight.py, from main's closures.
- ciproxy/4211-37293114 (ref 79382186) reads VERDICT: PASS, with run.sh rc=0 (SCOPED, 31 scripts), 43 selftests ok, and structure, policy_lint and brief_lint all rc=0. Its merge used main=3fe682eb, which does **not** contain 41b8feb2 (`git merge-base --is-ancestor` says no), so it cannot show whether the closures red is cured. ciproxy/4211-37293114-m41b had not landed by 00:00Z (polled from 23:27Z, see ev/classify-poll.log).
- I polled `merge_train.py classify 37293114… --pr 4211` from 23:27Z to 00:00Z. Every poll printed `WAIT 37293114e6f9b5f1bdb9c39e5a074c34bc9862f3 pending: gate red: none`.
- The `gate` check run 149596752639 is `failure`, logged as "FAIL run(s) [48637271003] at this head are still being judged; their gate decides". That is a pending marker on the tests run that is re-running, not a red; classify reads it as pending.
- `tests / nightly-status` is `failure`. That name is not in the `merge_train.py owed-reds` set, so it is owed no answer and blocks nothing (defect-root-cause.md).
- Merge check: `git merge-tree --write-tree origin/main(faedc1c7) 37293114` exits 0 (tree 24fd0556), so there is no conflict. 41b8feb2 is an ancestor of origin/main.
- review_packet refused `head-ready` only because GitHub GraphQL is not reachable from this seat (HTTP 403). I re-read the live check-runs over REST (ev/live-checks-and-merge.txt).

RESULT: merge, conditional on CI turning green at 37293114 (pending-ci: gate)
