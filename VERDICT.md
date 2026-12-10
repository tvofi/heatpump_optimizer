Fix review: blocked 730c8dffcf9d581cef73700e76c9973d33cac376 ci-unread: classify exits 2, the head's only CI run (48469028590) was cancelled, and the two instrument-self-tests steps the last completed run read as INTRODUCED still fail at this head while they pass at origin/main d30c3c1c; re-merging main clears them, nothing in this PR's own diff is owed

bus-nonce: dae914a5e203b6548444df72e55d5957

## Block

- `merge_train.py classify 730c8dffcf9d581cef73700e76c9973d33cac376 --pr 4164` exits 2: `REFUSE selftests: the head's governance / instrument-self-tests job 148891590162 concluded cancelled, which reads no step: re-run it: an introduced red cannot be ruled out (fail closed)` (ev/classify.txt). Workflow run 48469028590 (workflow_dispatch at this sha) concluded cancelled at 04:45 UTC, and every required lane in it is cancelled (gate, governance / instrument-self-tests, tests / fast (3.14, 1-4/4), tests / typing, tests / closures, tests / coverage-ratchet). No newer run existed after three polls to 04:50 UTC (ev/runs.txt). Card C8 refuses a merge verdict without a green head.
- The previous round's block at this same head (review/4164, probe 71030cb1: introduced-red, governance / instrument-self-tests) still reproduces locally at this head. `tools/audit/check_scopes.py --self-test --repo .` prints `FAIL D1`, `FAIL D2` and `SELF-TEST FAILED`, and `dev/audit/harnesses/owner_only_channel.py` prints `RESULT arms=48 failed=1` and `OWNER-ONLY CHANNEL BROKEN` (ev/selftests_head.txt).
- At current origin/main d30c3c1c4c02b9b1fd23f88ea2d16907d6d38cfb both commands pass: `SELF-TEST passed (every perturbed scope refused)`, `RESULT arms=48 failed=0` and `OWNER-ONLY CHANNEL HELD` (ev/selftests_main_d30c3c1.txt). Main fixed this after 84b68dc9, through dev/audit/config/scopes.json.
- What clears it: merge origin/main into the branch. `git merge-tree --write-tree origin/main 730c8dff` exits 0 (ev/merge_tree.txt). Then let CI run at the new head. The new head is a main merge, so its review is that merge's delta. No change to this PR's own files is owed.

## Findings

none

## Evidence

- RESULT round: round 3 at this PR. The previous rounds were `merge` at e16d1d6c0b (probe fc7cbaa7, no findings) and `blocked introduced-red` at this head (probe 77c469d6 / review/4164). This round reviews the delta over e16d1d6c0b (fix-review.md step 12).
- RESULT delta: `review_carry.py e16d1d6c0 730c8dffc` prints FRESH-REVIEW (ev/review_carry.txt). 730c8dffc's tree equals b150c1cfb7's. The only difference between `git merge-tree --write-tree e16d1d6c0b 84b68dc994` and b150c1cfb7 is the conflicted line in docs/configuration.md (ev/resolution_vs_mergetree.txt). Its resolution keeps main's label *Floor or radiator loop return temperature sensor* and this PR's "**Sensors and entities** page". Both strings are the head's en.json `floor_return_temp_entity` label and the `entities` step title, and they match the body's `## Head` account. No custom_components/ or www/ path is in the PR's diff (ev/pr_files.txt), so the review does not widen, no `--kernels` run is owed and no D12 row applies.
- RESULT checks at the head (a detached worktree): `PYTHONPATH=tests/hastub python3 tests/doc_claims.py` printed `ALL 470 checks PASSED` with rc 0, the number the body quotes (ev/doc_claims.txt). `python3 tests/structure.py` printed `STRUCTURE RATCHET PASSED` with rc 0 (ev/structure.txt).
- RESULT vacuous-probe: `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0 (0 line revert(s), 0 hand-owed)` (ev/vacuous_probe.txt).
- RESULT version: VERSION, manifest.json and RELEASE_NOTES.md are not in the three-dot diff (ev/pr_files.txt).
- RESULT owed-reds: the earlier pull_request run's `tests / nightly-status` failure is outside the `owed-reds` set, so it is owed no answer. That run's `tests / fast (3.14, 4/4)` failure (148745341338) at merge sha 56126085 is superseded at this head by the cancelled dispatch run and is not read here. The previous reviewer's classify did not list it among the introduced reds.
- Note: review_packet refused `head-ready` and `required-red` only because its classify read goes through GraphQL, which returns HTTP 403 in this cloud seat. I ran classify directly over REST, and the result is above.
