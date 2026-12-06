Fix review: merge ff96d1b6d9781fe8cf3bb287b4ffe405ca3cab6b

bus-nonce: 8a6e56d57d6ec02f617e66522faf3a95
pending-ci: gate

## Round

Round 2. The round-1 verdict (verdict/4013 b0462621e4) blocked 98d90ba99b for mutation-vacuous, naming seven surviving mutants. Following fix-review.md step 12, this round reviews the delta `git diff 98d90ba99b ff96d1b6d9781fe8cf3bb287b4ffe405ca3cab6b`. The delta touches `tests/features_model.py` (+84) and `tests/closures.json` (+7) and nothing under `custom_components/`, so the review does not widen (ev/delta.diff, ev/delta-stat.txt). The head is a merge of 0e43d481fd into 98d90ba99b, and its tree equals 0e43d481fd's.

## Evidence

- RESULT mutation: I applied each of the seven round-1 survivors alone in a detached worktree at ff96d1b6d9781fe8cf3bb287b4ffe405ca3cab6b and ran `PYTHONPATH=tests/hastub python3 tests/features_model.py`. All 7 were KILLED and production was restored (ev/mutants-head.txt, driver ev/mutants.py). The failing readings match the body's figures: 0.7213862122028966 for flow_lift_factor, (0.75, 'lift') for the tag, "writes 0, anchor None" for law_moved, and cop_map_invalid for the comment skip.
- RESULT head checks: features_model at ff96d1b6d9781fe8cf3bb287b4ffe405ca3cab6b prints ALL 31 FEATURE CHECKS (MODEL SEAM) PASSED, rc 0 (ev/head-features_model.txt). This matches the body's figure.
- RESULT doc example: the test's example map equals `docs/configuration.md` lines 1186-1190 verbatim.
- RESULT merge: `git merge-tree --write-tree origin/main ff96d1b6d9781fe8cf3bb287b4ffe405ca3cab6b` exits 0 with no conflict (ev/merge-tree.txt).
- RESULT version: VERSION, manifest.json and RELEASE_NOTES.md are untouched three-dot against the merge base 7c9ffb609d.
- RESULT claims: the delta touches no golden or claim file. The round-1 env_drift and structure results carry, since the delta moves no production line and no budget row.
- RESULT CI: `merge_train.py classify ff96d1b6d9781fe8cf3bb287b4ffe405ca3cab6b --pr 4013` printed `WAIT ff96d1b6d9781fe8cf3bb287b4ffe405ca3cab6b pending: gate red: none` (rc 3) from 06:13 to 06:44 UTC (ev/classify.log). The mutation-pins shards were still queued or running.
- Red checks (owed set: ev/owed-reds.txt). `budget-raise-gate` is the missing approving review for the raises under mandate 6893738184, as the body answers it. `tests / mutation` at this head prints `MUTATION TABLE REFUSED -- 1160 unpinned site(s) against 1094 ... 66 of them added by this diff` (ev/mutation-lane-line.txt). That is the unpinned-site refusal mutation-autofix repairs, and it names no survivor, so the body's answer holds. `gate` mirrors these. `nightly-ha (stable)` and `nightly-status` are not in the owed set.
- Note: figure: the body's Red checks quote the mutation lane at 98d90ba99b (1181 against 1115 at 7c9ffb609d). At this head the lane reads 1160 against 1094 at ratchet base 50d703a588. The added count, 66, is unchanged.
- Note: figure: the round-1 note stands. The Raise justification quotes structure figures from the earlier merge base 6aee1e5b92.

## Findings

- Residual: `tests/features_model.py` holds a copy of the guide's example map rather than reading `docs/configuration.md`. A later edit to the guide's example would not be re-checked by this test, though today the two are identical. Carry: dismissed: the copy is verbatim at this head, and the doc-claims lane owns the guide's text
- Residual: `cop_law._row_values`'s `np.isfinite` refusal is near-equivalent. The range rule still refuses a nan or inf token, under another key (carried from round 1). Carry: dismissed: near-equivalent mutant, refused by the range rule under another key
