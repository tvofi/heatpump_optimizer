Fix review: merge 0329ceae97302f25e1b8b578853267271b57495f

bus-nonce: 710eb4c1d5f7bc3c7a8ae3a686082812

## Evidence

- Round 2 (a later round over the reviewed head 1c1655cbbaff6d22ff0060eb4c4bdbb8a6597b71, scope: delta). The head I reviewed is 0329ceae97302f25e1b8b578853267271b57495f, which matches the live head (REST pulls/4161, mergeable_state clean) and the body's Head section. The roles directory is current: the diff from the merge base to origin/main under dev/governance/roles/ is empty.
- RESULT delta: 1c1655cbba..0329ceae97 contains only merges of origin/main (dee0557b9d, 5c6af99af0, 0329ceae97). The PR's own diff against merge base 0f62c9d2cc still has the same 4 files and the same added content. The only difference is the merge resolution in tests/features_surface.py: the R11-MUTPIN-narrative section now sits before main's R11-MUTPIN-snapshots section, and the script's single `sys.exit(R.close(...))` is still at its end (ev/own-diff.patch). The delta makes no custom_components/ change, so the review is not widened. No `_nr_`/`_NR_` name is defined outside the PR's section.
- RESULT previous findings: the previous verdict had no findings. Its stale-body note is resolved: the body now states the current head and merge bases.
- RESULT mutation proof at the head, hand-applied: NULL gives `ALL 577 FEATURE CHECKS (surface) PASSED`. narrative.py:142 `i <= len(prices)` fails "a step past the end of the price list..." with IndexError on the short-price rows, and its null row is unchanged. narrative.py:195 `entry["kwh"] <= 0.05` fails the noise-floor check on all three DHW rows (ev/mutants.txt). Each fails for the reason the fix states, and the tree was restored to clean.
- RESULT vacuous probe: `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0 (0 line revert(s), 0 hand-owed)` (ev/vacuous-probe.txt).
- RESULT figures at the head: narrative.py UNPINNED counts are CMP_BOUND 0, BOOLOP 0, CLAMP_DROP 0, GUARD_OFF 0, RETURN_DEL 0. Closure select prints `MODE: SCOPED -- 3 script(s) run, 37 scoped out.`. Also `STRUCTURE RATCHET PASSED`, `FEATURES FREEZE: HOLDS (0 refusal(s))`, and `mutation_table.py --normalize` leaves git status empty. tests/doc_claims.py `ALL 461 checks PASSED` and tests/features_surface.py `ALL 577` both match the body.
- RESULT not re-derived: the body's `ALL 2926 ENTITY CHECKS PASSED`. tests/entities.py exceeded my 220 s bound on this host and was terminated. I rely instead on CI's green tests / fast shards at this head.
- RESULT claims: `env_drift.py --all` prints `NO STALE FIXTURE: 56 committed fixture(s) still match what this tree computes`, and the claim files and goldens are untouched. VERSION, manifest.json and the RELEASE_NOTES heading are untouched (the three-dot diff stat is empty).
- RESULT D12: there is no custom_components/ or www/ change. The DHW axis the checks reach is enumerated (space only, hot water only, both), and every row is asserted.
- RESULT kernels: no solve is touched, so no --kernels run is owed.
- RESULT merge: `git merge-tree --write-tree origin/main 0329ceae97` exits 0 against origin/main 11409a606b, so there is no conflict (ev/merge-tree.txt).
- RESULT CI: `GREEN 0329ceae97302f25e1b8b578853267271b57495f pending: none red: none` (classify rc 0, ev/classify.txt). The only failing run is tests / nightly-status, which is not in the owed-reds set (ev/owed-reds.txt), so no answer is owed.

## Findings

none
