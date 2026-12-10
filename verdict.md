Fix review: merge b0eb2ecaa6905e25008c2b849ab5a9005445b3f4

bus-nonce: 32dcb103b63302b290c8801fca105108
pending-ci: gate

## Findings

- None. The previous verdict's block (`ci-red` at `cbc65ea7`: main's `check_scopes` self-test red and `guard_pins` on the merge ref) was main's and is answered by this head's CI, read live below. Carry: dismissed: resolved at this head

## Evidence

- Review round: fourth, a delta over `cbc65ea7d56bb81daf50dd86ea3cb3224c149ba1`. The delta is the single merge commit `b0eb2eca` (parents `cbc65ea7`, origin/main `12c3eaaa`); it adds no branch-only non-merge commit. `review_carry.py cbc65ea7 b0eb2eca` prints `CARRY` (`ev/review_carry.txt`). The previous review's code, test and mutant figures therefore carry. No `custom_components/` path is in the PR's own diff, so the review does not widen and no kernels or D12 matrix are owed. The round count is the fourth review, but each round after the second was a CI-only block or a main merge, not a re-cut of the code.
- RESULT own diff: the three-dot diff at `cbc65ea7` and at `b0eb2eca` differ only by one hunk header offset (`@@ -6232` to `@@ -6252`), index lines aside (`ev/own_diff_compare.txt`). 6 files, 374+/17-.
- RESULT self-test at head: `selftest_scope self-test: 185 checks, 0 failed`, rc 0 (`ev/selftest_head.txt`), matching the body's 185.
- RESULT vacuous probe: `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (`ev/vacuous_probe.txt`).
- merge-tree with origin/main `12c3eaaa` (the head's own second parent): clean, rc 0 (`ev/mergetree.out`).
- The three-dot diff does not touch VERSION, the manifest or RELEASE_NOTES.md.
- The PR head read by REST equals `b0eb2ecaa6905e25008c2b849ab5a9005445b3f4` (`ev/HEAD.txt`).
- Finder's harness: none named. The body's fold-timing and census figures were not re-derived, so they are not verified.
- CI: `merge_train.py classify b0eb2eca --pr 4203` printed `WAIT b0eb2ecaa6905e25008c2b849ab5a9005445b3f4 pending: gate red: none` (rc 3) on every poll from 07:55 to 08:25 UTC (`ev/classify_poll.log`). Most lanes were still queued or running when it was last read (`ev/check_runs.txt`). The one completed red, `tests / nightly-status`, is outside the owed set `merge_train.py owed-reds` prints (`ev/owed_reds.txt`), so it is neither answered nor a block. The relay posts this verdict only once CI is green at this head.
