Fix review: merge 93b78cf4dec53237709d8efa01efba6c8447123d

bus-nonce: 4c33feb61e8b665da58a71d971afd049

## Summary

Round 1 (first review, full scope). The diff touches only dev/audit/harnesses/r10_ci_layout_u5/run_part.py (one line: the child env now also drops HPO_FAST_SHARD and HPO_CI_EVENT) and the PR's own delivery row. There is no production code. VERSION, the manifest and the release notes are untouched, and so are both claim files.

Note: figure: the body's null control gives "unset ran 37, fast ran 35". At this head and at the base 14c2dbc9fb I measured unset ran 38 and fast ran 36 (ev/head-runs.txt, ev/base-runs.txt). The pass/fail claims hold; the counts don't match what I re-derived.

## Findings

- The HPO_CI_EVENT half of the scrub is an equivalent mutant. With it removed, the harness still passes under HPO_CI_EVENT=push and under pull_request (ev/mutant-ci-event.txt). The reason is that tests/run.sh:778 reads HPO_CI_EVENT only when GATE_SCOPE != full, and the harness pins GATE_SCOPE=full. It is defensive and harmless, and nothing pins it. Carry: dismissed: equivalent mutant, inert under the harness's pinned GATE_SCOPE=full

## Evidence

- RESULT mutation: I reverted the HPO_FAST_SHARD/HPO_CI_EVENT scrub at the head and ran with HPO_FAST_SHARD=2/4. Result: RESULT FAIL (2 failed), "unset ... ran 0 script(s)" and "arch ... ran []". The mutant is killed, and this reproduces the main red. Unset, it gives RESULT PASS (ev/mutant-scrub-reverted.txt).
- RESULT both ends: at the base, HPO_FAST_SHARD=2/4 gives RESULT FAIL (2 failed) and unset gives RESULT PASS. At the head, it gives RESULT PASS (0 failed) unset and under 1/4, 2/4, 3/4, 4/4, 1/3 and 2/3 (ev/base-runs.txt, ev/head-runs.txt).
- The finder's harness is the U5 harness the tests/entities.py check drives, and I ran it directly at both ends. No separate finder harness is named. The defect is main's own red.
- Class: run.sh's routing env read from the inherited environment is HPO_FAST_SHARD (run.sh:276) and HPO_CI_EVENT (run.sh:778). Both are scrubbed, so the class is closed at this harness.
- Head: the body names 93b78cf4 with authored code head 857cb27a. `git diff 857cb27a 93b78cf4` is only dev/programme/delivery/3974.md.
- Merge: `git merge-tree --write-tree origin/main <head>` gives rc=0 with tree 7530ecda (ev/merge-tree.txt). The roles diff from the merge base to main is empty.
- CI: classify gives `GREEN 93b78cf4dec53237709d8efa01efba6c8447123d pending: none red: none` with rc=0 (ev/classify.txt). Of the packet's digest, only the red `tests / nightly-status` is outside the owed-reds set (ev/owed-reds.txt), so it is neither answered nor a block. The body's Red checks section answers main's `tests / fast (3.14, 2/4)` with cause and state (d).
- Figures: figure_lint gives 0 and carry_audit gives 0 at the head (review packet).
