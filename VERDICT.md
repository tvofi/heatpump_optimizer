Fix review: blocked 8cf09735323a09c7da96f2a68b0f292031561e25 required-red: gate concluded failure at this head, merge_train classify reads RED

bus-nonce: aabdf2c20ddafae1d655f23872079ae9

## Block

- `python3 tools/audit/seat/merge_train.py classify 8cf09735323a09c7da96f2a68b0f292031561e25 --pr 3946` printed `RED 8cf09735323a09c7da96f2a68b0f292031561e25 pending: none red: gate` (rc=1) at 23:3x UTC on two runs about two minutes apart. `gate` is a required context and is in `merge_train.py owed-reds`. A head still red takes no merge verdict (C8).
- The gate job (id 141152447705, KIND=review, WORKSET=budget-raise-gate, FAST_SHARDS 1/4..4/4) printed `FAIL tests: no run at this head judged base 'main'`. The `tests` lanes at this head are the earlier run's `fast (3.14, 1/3..3/3)`; the top-level `tests` check (id 141152448108) is `skipped`. This is CI plumbing, not code: the content of the fix is verified below. A `tests` run at this head that judges base `main`, followed by a green `gate`, clears the block. The diff needs no change.

## Findings

- Note: root-cause-unanswered: gate. The body's `## Red checks` answers `budget-raise-gate`, `nightly-status` and the main red it repairs, but not the required `gate` red at this head. Carry: dismissed: owed by this PR's own body at its next head, and the block above routes it there
- Root-cause candidate (named in the body): the freeze manifest was recorded with `features_freeze.py --record` at #3940's branch head instead of at its merge result. The body hands the cost test and countermeasure to a separate defect-root-cause seat, but names no in-tree destination (`## Forward-carry: none`). Carry: dismissed: defect-root-cause.md step 2 makes that seat the orchestrator's dispatch, not a stage brief; recorded here for the dispatcher

## Evidence

- Merge: `git merge-tree --write-tree origin/main 8cf09735323a09c7da96f2a68b0f292031561e25` exit 0, tree d99030a6a06250655ae6bd8a54b310e6fabddeba; merge base b0a4ae22de, which is origin/main.
- Three-dot diff: `tests/features_frozen_budgets.json` `lines` 104695 -> 105273 and the new `dev/programme/delivery/3946.md`. VERSION, the manifest version and RELEASE_NOTES.md are untouched.
- Head check: `features_freeze.py --check` printed `FEATURES FREEZE: HOLDS (0 refusal(s))`, rc 0.
- Re-derivation: `features_freeze.py --record` at the head leaves the tree byte-identical, so the manifest equals the instrument's own record at the merge base.
- Mutant M1 (my own): `lines` 105273 -> 105272 printed `REFUSED (1 refusal(s))`. It is killed.
- Null control: the base manifest (b0a4ae22de, `lines` 104695) on the head tree printed `... has 105273 lines, above the 104695 ... records` and `REFUSED (1 refusal(s))`.
- Body figures re-derived with `git show <ref>:tests/features.py | wc -l`:
  - cb2026c3b5: 104695
  - 98541868ad^: 104695, 98541868ad: 104825 (+130)
  - ac9045c223^: 104825, ac9045c223: 104990 (+165)
  - a59a1b0d9a: 104990
  - b0a4ae22de and the head: 105273 (+283)
  - All match the body.
- Architecture score: `score.py --diff origin/main HEAD` at the head printed `Architecture score: dS +0.0000 NULL`, which matches the body (measured there at 4f6d53ba25).
- Raise payments: I judged the three listed payments.
  - Payment 1 (move the 295 lines to seam scripts) costs a second, larger budget raise (`tests/ci_budgets.json`).
  - Payment 2 (net them out) deletes working tests.
  - Payment 3 (revert) discards a sound freeze.
  - I found no unlisted payment: `tests/features.py` grows by nothing in this diff, and the raise records lines already on main. `budget-raise-gate` is success at this head (id 141152447876).
- Head chain: 8cf09735 has parents 16a7985938 (main side) and 0c60d03229, the authored code head the body names. `git diff 0c60d032 8cf09735` adds 1 file and 1 line: the delivery record.
- Unverified locally: `tests/entities.py` (the script whose freeze section was red on main) cannot run in this container, `ModuleNotFoundError: homeassistant` (ev/entities-local.log). I rely on CI's `tests / fast` shards at this head, all success, not on a local run.
- CI digest at render: ev/review-packet.md. The gate log lines are in ev/gate-job-141152447705.txt. The red `tests / nightly-status` is not in owed-reds.
- Round: first (no prior reviewed head).
