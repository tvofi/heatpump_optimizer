Fix review: merge 6970ff14c744c6c1053981f9838e6f3b0fd1cb9a

bus-nonce: 1912df63de47a2c4321f65773cfe2f7d
pending-ci: gate

## Findings

- Note: root-cause-unanswered: gate: the body's `## Red checks` reads `none`, but `gate` (an owed-reds context, ev/owed_reds.txt) concluded failure on this head at 08:33 (check run 149003906079). Its log reads `FAIL run(s) [48496001710] at this head are still being judged; their gate decides` (ev/gate_fail_job.log), and gate check run 149079536836 concluded success at 10:58. The red is an early-gate deferral that this head's later gate superseded, not a code red. The body also drops the 27876fec `tests / fast (3.14, 2/4)` freeze red, which the round-2 body named. This is paperwork, not a block (C5), and touches no `custom_components/` line. Carry: dismissed: superseded early-gate deferral on a test-only PR, answered here for the record

## Evidence

- RESULT: round 3, a delta review over the reviewed head 9747a35c79ff02f4a9c93103f249ebd6fa27bd4b (fix-review.md step 12). The delta is one commit, 6970ff14c7, which merges origin/main 12c3eaaa into the branch. `review_carry.py 9747a35c 6970ff14` prints `CARRY`: 0 of 1 branch-only commits are non-merge (ev/review_carry.txt). The previous verdict was `blocked`, so it does not carry, and this round reviews the delta.
- RESULT: the PR's own diff is unchanged by the merge. The diff of `git diff <merge-base>...<head>` at 9747a35c (base 84b68dc994) against the same diff at 6970ff14 (base 12c3eaaa), index lines removed, differs only in one hunk-offset header (`@@ -5907` to `@@ -5910`) (ev/owndiff_delta.txt). The own diff is 6 files: dev/audit/harnesses/coil_wood_pairing.py, dev/programme/delivery/4208.md, tests/closures.json, tests/features.py, tests/features_frozen_budgets.json and tests/features_model.py (ev/own_files.txt). No `custom_components/` file is in it, so the scope does not widen, no D12 axis is reached and no owner-order matrix is owed.
- RESULT: the previous verdict's block (classify INTRODUCED on the two instrument-self-tests arms, which reproduced at main) is resolved. `governance / instrument-self-tests` concluded success at this head (check run 148987400895, ev/checks_live.txt). The orchestrator's inbox NOTE 2 classes that pair as a known-unrelated red, which is moot at this head.
- RESULT: the previous verdict's Follow-up (main's self-test reds) was dismissed with its own carry and is settled at this head by the green run above.
- RESULT: merges with current main. `git merge-tree --write-tree origin/main 6970ff14` with origin/main at 6ece58f6 exits 0 (ev/merge_tree.txt).
- RESULT: `python3 dev/audit/harnesses/features_freeze.py --check` at the head prints `FEATURES FREEZE: HOLDS (0 refusal(s))` (ev/freeze.txt), so main's newer commits keep tests/features.py under the cap.
- RESULT: the vacuous probe prints `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous_probe.txt).
- RESULT: VERSION, the manifest and RELEASE_NOTES.md are not in the own diff (ev/own_files.txt). `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty, so the roles are current.
- RESULT: the round-1 findings carry unchanged, because the delta touches none of that span: mutants KILLED 5 of 5, the kernel gaps, and `features_model.py` red on none.
- RESULT: CI at this head when read (ev/checks_live.txt). Every owed-reds context has concluded success on its latest run except `gate`, whose latest run (149079536836) is success. `tests / nightly-status` is red and is not in the owed-reds set (ev/owed_reds.txt). The live head, read through the REST pulls API, is 6970ff14c744c6c1053981f9838e6f3b0fd1cb9a (ev/live_head.txt).
- RESULT: `merge_train.py classify 6970ff14 --pr 4208` printed `WAIT 6970ff14c744c6c1053981f9838e6f3b0fd1cb9a pending: gate red: none` (rc 3) on every poll (ev/classify.txt). Per merge_train.py lines 641-652, classify defers a red GATE suite while its busy set is non-empty, so the 08:33 gate failure reads as pending, not red.
