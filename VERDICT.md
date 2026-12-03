Fix review: merge 97fa90c9f2cb45a6bf46fdacd80a3f8db5ea4311

bus-nonce: 9ce3d447424f05e055697d2bd2403f01
pending-ci: gate

Round: second, a delta review (fix-review.md step 12). The prior verdict, `verdict.md` on `probe/rev-4039-rev4039-` (tip d2e451e430b8), reviewed head e5338054d1d129c96a74e6f4cde4f2426ac08207 and reported no findings. Its relay failed on a malformed nonce. This verdict covers `git diff e5338054d1d1 97fa90c9f2cb` and the live checks at this head. It is published under this seat's nonce.

## Findings

- Note: root-cause-detectable: tests / fast (3.14, 3/4) (job 143900431180, at e5338054). The red was `tests/doc_claims.py`'s comment ratchet, which refused five new sentences over 40 words. The body's `## Red checks` names the check and the repair. It does not answer the trigger's question: name a cheaper detector and its standing cost, or record that none exists. A cheaper detector did exist. `python3 tests/doc_claims.py` runs locally in about 24 s, by the CI log's timing, and passes 449 checks at this head. It was not in the body's list of local runs before the handoff. This is paperwork for this PR's body and is resolved at merge (C5). It does not block. Carry: dismissed: owed in this PR's own body before merge (defect-root-cause.md enforcement, card C5), not a later stage's work

## Evidence

- RESULT: the delta is one commit, 97fa90c9f "entities, mutation_table: split the five survivor-ledger comment sentences over 40 words". It changes 2 files, +9/-9 (ev/delta.diff). e5338054 is an ancestor of the head. `review_carry.py e5338054 97fa90c9` prints FRESH-REVIEW, because the branch's own content moved.
- RESULT: the delta is comment-only. In `tests/entities.py` the token stream without comments is identical at both heads. In `tests/mutation_table.py`, `ast.dump` with docstrings blanked is identical at both heads (ev/tokcmp.py, ev/delta_tokcmp.txt). The only non-comment change is the `record_survivors` docstring, and its tokens differ only inside that string. No code changed, so no production line changed. The prior round's nine hand mutants (all KILLED) and its figures carry unchanged. Re-wording a comment cannot move them. The wiring check reads `inspect.getsource(_mut.main)`, and `main`'s source is unchanged by the delta.
- RESULT: the five re-worded sentences keep every fact. Each split turns a `;` or `,` clause boundary into a sentence boundary, with no clause dropped or reworded (ev/delta.diff).
- RESULT: `python3 tests/doc_claims.py` at the head: `ALL 449 checks PASSED`, exit 0 (ev/doc_claims_head.txt). This is the check that was red at e5338054 (ev/fast_3of4_e5338054.log line 23803: `long units 405 -> 409` in tests/entities.py and `61 -> 62` in tests/mutation_table.py, which together are the five sentences this commit splits).
- RESULT: `PYTHONPATH=tests/hastub python3 tests/entities.py` at the head, run in a detached worktree: `ALL 2855 ENTITY CHECKS PASSED`, exit 0. That is the prior round's 2855 at e5338054, unchanged (ev/entities_head_full.txt, ev/entities_head_tail.txt). The indented `FAIL` lines in that log are nested positive-control output from embedded self-tests, not top-level checks.
- RESULT: prior findings: none, so there is nothing to resolve.
- RESULT: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty, so this contract is current.
- RESULT: `git merge-tree --write-tree origin/main 97fa90c9f2cb` exits 0 with no conflict (ev/merge_tree.txt).
- RESULT: VERSION, the manifest, RELEASE_NOTES.md and tests/golden are untouched in the three-dot diff (ev/protected_paths.txt is empty).
- RESULT: the reds the PR has shown, read from the check-runs API at both heads (ev/checks_nonsuccess.txt). At e5338054: `tests / fast (3.14, 3/4)` failed; `gate` failed because it mirrors that check; several jobs were cancelled when the head moved; `tests / nightly-status` failed. Only `tests / fast (3.14)` and `gate` are in `merge_train.py owed-reds` (ev/owed_reds.txt). `tests / fast` carries the note above, and `gate` mirrors it. `tests / nightly-status` is outside the set, so no answer is owed.
- RESULT: CI at this head: `merge_train.py classify 97fa90c9f2cb --pr 4039` polled 40 times, 01:58 to 02:39 UTC, printing `WAIT 97fa90c9f2cb45a6bf46fdacd80a3f8db5ea4311 pending: gate red: none` every time (ev/classify_log.txt). No required red at this head. `tests / nightly-status` is red but outside owed-reds. The review is complete, so this verdict returns with `pending-ci: gate`.
