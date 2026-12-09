Fix review: blocked cbc65ea7d56bb81daf50dd86ea3cb3224c149ba1 ci-red: head red on gate, tests / fast (3.14) 4/4 and instrument-self-tests, reds that reproduce off this diff; the delta review is otherwise clean

bus-nonce: 035d2d60418a5289cbfa51de0c69d8fe

## Block

The code, tests and harness of this round pass review (see Evidence): the previous block is resolved. The verdict is `blocked` only because the head is red, and a head still red takes no merge verdict (C8). `merge_train.py classify cbc65ea7... --pr 4203` exited 1: `RED cbc65ea7d56bb81daf50dd86ea3cb3224c149ba1 pending: gate red: none introduced: 2`, with `INTRODUCED Show a planted owner-only canary reaching no public path of the audit pipeline` and `INTRODUCED Show the self-tests outside tools/audit/seat/ refusing their own fixtures` (`ev/classify.txt`). CI ran on the merge ref `420b7af0` (head merged into main `84b68dc994c068ca1a6516f5b3c12b2bb4f152ab`). The reds:
- `governance / instrument-self-tests` (id 148735163744), step 57: `tools/audit/check_scopes.py --self-test --repo .` gave `SELF-TEST FAILED`, with every `custom_components/heatpump_optimizer/*.py` file `unowned` for M3/M4/M5. Step 25 is `dev/audit/harnesses/owner_only_channel.py` `SCOPES null ... passes check_scopes`, the same instrument. Reproduced locally: rc 0 `SELF-TEST passed` at this head and at the merge base `d6da72aa`, rc 1 with the same `unowned` lines at main `84b68dc9`, which does not contain this diff (`ev/check_scopes_local.txt`, `ev/check_scopes_main84.txt`). The red is main's, not this PR's.
- `tests / fast (3.14, 4/4)` (id 148737394149): `tests/guard_pins.py` ended with `KeyError: 'Buffer tank: 35 L'`, and the same log carries an `OSError: disk full` traceback (`ev/fast4_fail_excerpt.txt`). This diff touches no `custom_components/` or `tests/guard_pins.py` input, so the red is not this diff's either. Not reproduced locally: the seat has no `homeassistant` module (`ev/guard_pins_main84.txt`).
- `gate` (id 148739388282): step `Judge this head`, which follows the reds above.
- `tests / nightly-status`: outside the owed set (`ev/owed_reds.txt`), so it blocks nothing.
Re-dispatch once main's `check_scopes` red is fixed and CI is green on this head or a carried one. `review_carry.py` carries this review's figures to any head whose own diff is unchanged.

## Findings

- Follow-up: main `84b68dc9` fails `python3 tools/audit/check_scopes.py --self-test --repo .` (rc 1: every `custom_components/heatpump_optimizer/*.py` file is `unowned` for M3/M4/M5), and that reddens `instrument-self-tests` on every PR merge ref. Main's tip `2c2d7a2d` was still running its own run when this verdict was read. Carry: dismissed: main's lane red, the orchestrator's to fix on main, not this PR's

- None. The previous verdict's block (`98543848` mutation-vacuous: fork-path survivor `fork-parent-global`) is resolved at this head: the new jobs=2 race arm kills it 3/3, and the serial jobs=2 null control stays green under it. Carry: dismissed: resolved at this head

## Notes

- Note: root-cause-unanswered: `gate` and `tests / fast (3.14)` are in the owed set and red at this head. The cause is outside this diff (see Block): main's `check_scopes` red, and `guard_pins` on the merge ref. Carry: dismissed: inherited from main, the orchestrator's to route on main

- Note: stale-head: the body names `8cd3ea21480dab54784ddbb27296f5399c8bc792` as its head; the PR head `cbc65ea7` is a merge of it onto `98543848` with an identical tree (`git diff --stat 8cd3ea21 cbc65ea7` empty), and `review_carry.py 8cd3ea21 cbc65ea7` prints `CARRY`. Carry: dismissed: paperwork, tree identical to the measured head

## Evidence

- Review round: third, a delta over `98543848ec10615a066f19bd28ca8196feb7fea5`. The delta touches only `tools/ci/selftest_scope.py`'s self-test (65+/30-). No `custom_components/` path is touched, so the review does not widen, and no kernels or D12 matrix are owed.
- RESULT self-test at head: `selftest_scope self-test: 185 checks, 0 failed`, rc 0, 6 runs out of 6 (`ev/selftest_head.txt`, `ev/selftest_head_repeat.txt`). This matches the body's 185.
- RESULT mutants, each run 3 times against `python3 -I tools/ci/selftest_scope.py --self-test`, restored after (`ev/mutants.txt`):
  - `M2-fork-parent-global` (the previous survivor: `globals()["_FOLD_CTX"] = ctx` plus `Pool(jobs)` without the initializer) is killed 3/3. Only the arm `fold: two forked folds (jobs=2) at once, the first held before its pool forks ...` fails, and the null control `two forked folds (jobs=2) one after another` stays green. So the arm measures the concurrency, not the fork path alone.
  - `M1-global-ctx-inproc` (in-process module global) is killed 3/3 by the jobs=1 race arm.
  - `M4-initializer-deleted` (`Pool(jobs)` alone) gives rc 1 3/3, which is the worker crash.
- The arm requires `held.is_set()` (`raced[2] == (True, alone)`), so a hold that never engages fails the check rather than passing vacuously. The other root carries three traces, so `min(2, 3) = 2` and both folds take the fork branch.
- RESULT vacuous probe: `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (`ev/vacuous_probe.txt`).
- merge-tree with origin/main: clean, rc 0 (`LEDGER-MERGE: resolved tests/closures.json`) (`ev/mergetree.err`).
- The three-dot diff does not touch VERSION, the manifest or RELEASE_NOTES.md.
- The PR head read by REST equals `cbc65ea7d56bb81daf50dd86ea3cb3224c149ba1` (`ev/HEAD.txt`).
- Finder's harness: none named. The body's fold-timing and census figures were not re-derived, so they are not verified. The previous reviewer's `race_fork.py` was not re-run: its copy is not in this tree.
