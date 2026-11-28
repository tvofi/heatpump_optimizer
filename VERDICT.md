Fix review: blocked 8cf09735323a09c7da96f2a68b0f292031561e25 ci-red: gate red at this head (classify RED, pending: none red: gate)

bus-nonce: f09254d9d070be45d67c1fe6842133a6

Round 1 (first review, scope full).

## Block

- `merge_train.py classify 8cf09735323a09c7da96f2a68b0f292031561e25 --pr 3946` exited 1 at 22:43:22Z: `RED 8cf09735323a09c7da96f2a68b0f292031561e25 pending: none red: gate` (ev/classify.log). A red head takes no `merge` verdict (C8).
- The red `gate` is job 141142383616 of the `pull_request_review` run 46192610774 (KIND review, WORKSET budget-raise-gate, FAST_SHARDS `["1/4","2/4","3/4","4/4"]`). It prints only `FAIL tests: no run at this head judged base 'main'`. The code run 46192548339's own `gate` job 141142078668 is success, and its fast shards are `tests / fast (3.14, 1/3..3/3)`, all success. So gate.py's `fresh`/source loop (tools/ci/gate.py:229-252) looks up `tests / fast (3.14, n/4)` names that the only tests source at this head never ran, and finds no source. I read nothing in this PR's diff (one JSON value plus a delivery row) as causing it. On the code, tests and harness this verdict would be `merge`: every RESULT under ## Evidence holds. Once `gate` is green at this head (for example, a code-run re-run, or the review run's gate judging the 3-shard source), the head needs a fresh classify GREEN or APPROVAL-OWED and this verdict re-issued as merge. A head move with the same own diff carries (review_carry.py).

## Red checks

- `gate` (owed set): the review-event run's prelude and the code run disagree on the fast-shard count at one head (4 against 3), so the review run's gate cannot find its tests source. That's an instrument defect in tools/ci, not this branch's. A cheaper detector would be a gate.py check that the prelude's `fast_shards` matches the shards the source run executed, reported as a mismatch rather than `no run at this head`. Answered here, because the body predates it.
- `tests / nightly-status`: outside the owed set; not answered, no block.

## Evidence

- RESULT head: measured 8cf09735323a09c7da96f2a68b0f292031561e25, the head the body names; three-dot diff against merge base b0a4ae22de is two files: `tests/features_frozen_budgets.json` `lines` 104695 -> 105273, and the delivery row `dev/programme/delivery/3946.md` (ev/three-dot.diff). VERSION, manifest version and RELEASE_NOTES heading untouched.
- RESULT figures: every line count the body quotes re-derived with `git show <ref>:tests/features.py | wc -l` (ev/linecounts.txt): #3940 head a30b4c9bb1 104695, 98541868ad 104825, ac9045c223 104990, a59a1b0d9a 104990, b0a4ae22de 105273, head 105273, current origin/main 83cb59373f 105273. origin/main's manifest still reads 104695, so main stays red on the freeze until this lands; no later main commit grows `tests/features.py`.
- RESULT harness at head: `features_freeze.py --check` prints `FEATURES FREEZE: HOLDS (0 refusal(s))` (ev/harness.txt).
- RESULT mutation: M1 `lines` 105273 -> 105272 prints `FEATURES FREEZE: REFUSED (1 refusal(s))`; restored.
- RESULT null control: the merge base's manifest (104695) against the head tree prints `lines: tests/features.py has 105273 lines, above the 104695 ... records` / REFUSED. The fix is not vacuous.
- RESULT re-record: `features_freeze.py --record` at head leaves the tree byte-identical, so the value is the instrument's own recording, not a hand edit; `spans` and `seam_pins` unchanged in the diff.
- RESULT step 14 (metric earned): removing the mechanism (reverting the one value) reproduces the refusal; the raise records growth already merged on main by #3925, #3934 and #3883, and this diff adds 0 lines to `tests/features.py`. The listed payments are judged sound: moving 578 lines to seam scripts needs a second, larger `ci_budgets.json` raise and closure work; netting them out deletes working tests (rule 2); reverting #3940 drops a sound freeze. I found no missed payment that improves code at hotfix size.
- RESULT archscore: `score.py --diff origin/main <head>` prints `Architecture score: dS +0.0000 NULL` (ev/archscore.txt), matching the body's line.
- RESULT merge: `git merge-tree --write-tree origin/main <head>` exits 0 (ev/merge-tree.txt); the head is behind main but merges cleanly.
- RESULT class: one-seam class: the freeze manifest has one `lines` key and the diff moves only it.
- RESULT entities.py: not re-run locally: this container has no `homeassistant` module (ev/entities.txt, ModuleNotFoundError); cited from CI's `tests / fast (3.14, n/3)` shards at this head.
- CI: classify polled every ~77 s from 22:17:44Z: WAIT (pending: gate) until 22:43:22Z RED (ev/classify.log). `tests / coverage` completed success at 22:34:02Z; `budget-raise-gate` success; `arch-score` success.

## Findings

- Follow-up: root-cause-unrecorded: main's red `tests / fast` came from a manifest recorded at a branch head rather than the merge result, and it recurred inside this PR's own life (#3883 landed 283 more lines against the stale 104695 manifest, forcing a second re-record). The body names the cheaper detector (`features_freeze.py --check` on the merge result at train admission) but leaves the cause, process state and cost test to a separate root-cause seat that no destination in the tree yet holds. Carry: dismissed: the red is on main (#3940's merge), not a commit of this branch, so trigger 2 binds the root-cause seat defect-root-cause.md assigns, not this PR; the body's ## Red checks records the candidate and no receivable owner exists (R11-OWNER-FEATURES-SPLIT is done, #3394 has no carry file)
- Follow-up: the review-event CI run (46192610774) computed FAST_SHARDS 1/4..4/4 while the code run at the same head ran 1/3..3/3, so `gate` on a `pull_request_review` event reads `tests: no run at this head judged base 'main'` and reddens a head whose code run is green. This recurs on any PR whose approval arrives after its code run, including this PR's own budget-raise approval. Carry: dismissed: a tools/ci instrument defect outside this PR's diff and seam with no receivable roster owner; surfaced in this verdict's ## Block for the orchestrator, who owns tools/ci repair under ci-autofix.md
