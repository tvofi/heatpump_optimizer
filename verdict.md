Fix review: merge c17fbfbcee02b91c288a1c002439680afedc7f39

bus-nonce: f1b7e9bcd004f4df5689b7d6bd95f0ab

Round 2: the delta since the blocked head 71c1cc423f37422ba397533f7eb27a0d39de9324 (fix-review.md step 12). Diff scope: policy prose only.

## Prior finding

- Resolved. Round 1 blocked on policy-text-broken because the new fixer.md step 17 bullet split the architect-note bullet from its continuation, the step-14 exception. Commit 64c5476ecf moves the new bullet in front of the architect-note bullet. The continuation ("one step 14 forces is made, then raised. ... measure the order before building.") is attached to the architect-note bullet again, as it is on main (ev/fixer-head-232-246.txt). The delta is one moved line in dev/governance/roles/fixer.md (ev/delta-71c1cc42-c17fbfbc.diff). Commit c17fbfbce merges that commit in and changes nothing else.

## Findings

- Follow-up: the body says `roster_sync.py` and `roster_edit.py` still repeat the old "else the producer" fallback in their refusal text, which the tooling freeze leaves unchanged. After this merges, that text contradicts the rule until proposal P-R11-CARRIES-STRANDED lands. Carry: dismissed: the body routes it to proposal P-R11-CARRIES-STRANDED, which owns it

## Evidence

- RESULT: reviewed head c17fbfbcee02b91c288a1c002439680afedc7f39 (ev/HEAD.txt). The PR API head matches, and the body's `## Head` names this SHA (ev/pr-body.txt).
- RESULT: `review_carry.py 71c1cc42 c17fbfbc` printed FRESH-REVIEW, so this round reviews the delta.
- RESULT: `git merge-tree --write-tree origin/main <head>` rc=0, no conflict (ev/merge-tree.txt).
- RESULT: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty, so the contract is current.
- RESULT: classify printed `GREEN c17fbfbcee02b91c288a1c002439680afedc7f39 pending: none red: none`, rc=0 (ev/classify-1.txt). `tests / nightly-status` is red, but it is not in the `merge_train.py owed-reds` set (ev/owed-reds.txt), so no answer is owed.
- RESULT: `policy_lint.mjs` reports 0 errors across 58 policy files. `--budgets` rc=0: role policy ~9996 against cap 9958 + band 500; role fixer ~6269 against cap 5852 + band 500; corpus ~72320 against cap 72206 + band 500. All are inside the band. `rules_sync.mjs --check` is ok and `brief_lint.mjs` is ok (ev/lints.txt).
- RESULT: the three-dot diff leaves VERSION, the manifest, RELEASE_NOTES.md and tests/golden untouched (ev/version-untouched.txt is empty).
- Steps 1-4, 6 and 14 are n/a: the diff is prose-only policy, with no code path, test, instrument, fixture or budget file. The packet names no finder's harness. carry_audit at the head finds 0 items, and figure_lint finds 0 figures.
- Note: approval: this changes policy, so it merges only on the owner's approving review at the head (decision 0009 step 6). This verdict is not that approval. Carry: dismissed: evidence, not a finding
