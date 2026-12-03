Fix review: merge 6e0da73e529bd139e50a098b128ce5d67a3fe6ff

bus-nonce: de735b626cbe57701a4cc204da206e1d

## Scope
Delta review (owner ruling 2026-11-09; fix-review.md step 12), round 2. Prior merge verdict covered 91b6284ed930608b0c496d9e7898d4c38fc16475; review_carry.py prints FRESH-REVIEW (head not a descendant), so the delta is the PR's own three-dot diff at both heads, compared line by line (ev/delta-of-diffs.txt). No custom_components/ path in either diff; nothing widens the scope.

## Evidence
- RESULT: delta is six delivery rows: #4029, #4039, #4053, #4056 move open -> merged; #4057, #4059 added. Each merged=true, merge-commit prefix and title match the GitHub API (ev/merged-prs.txt).
- RESULT: rows from the prior reviewed diff are unchanged at this head; no prior finding existed to stay resolved.
- RESULT: python3 tests/delivery_status.py at the head: DELIVERY STATUS OK, 15 rowed, 0 pending, 0 overdue, rc 0 (ev/delivery_status.txt).
- RESULT: mutant (delete dev/programme/delivery/4059.md) moves the check to report #4059 pending (ev/mutant-rm-4059.txt); rc stays 0 by design, as the check states it is not a required context. No production line is written, so no code mutant exists.
- RESULT: git merge-tree --write-tree origin/main <head> exits 0 (ev/merge-tree.txt).
- RESULT: VERSION, manifest and RELEASE_NOTES.md untouched (ev/version-untouched.txt).
- RESULT: merge_train.py classify: GREEN 6e0da73e529bd139e50a098b128ce5d67a3fe6ff pending: none red: none (ev/classify.txt).
- RESULT: tests / nightly-status is red in the packet digest; it is not in merge_train.py owed-reds (ev/owed-reds.txt), so no answer is owed.
- RESULT: no claim files, budgets, closures or finder harness touched; steps 2-4, 6, 14-16 have nothing to act on for a data-only record diff.
- RESULT: PR head re-read via API equals 6e0da73e529bd139e50a098b128ce5d67a3fe6ff.
