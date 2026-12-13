Fix review: merge 0d5a2f3556d9e6467cd614480b2c25450a83013a

bus-nonce: 61a29d851dce88bffadf91a60cfbb269

## Evidence

Round 1, full review (no prior reviewed head). Diff, three-dot from merge base 72445a43ec: `tools/pr/prepr.sh` +10 (fixture-only, inside `--self-test`'s 6d block) and `dev/programme/delivery/4277.md` +1.

- RESULT mutation M1 (the `tests/structure.py --record --allow-regression=...` line deleted, worktree at head, this host in budget): `604 passed, 4 failed`, rc 2; the four FAIL lines are the body_push arms the body names (session-link null control, V147 Code: trailer, CARRY 11, roster-unreadable rc 3). `ev/selftest-m1.log`.
- RESULT mutation M2 (the `class_excess_loc` 0 plant line deleted): `607 passed, 1 failed`, rc 2; the FAIL is the added precondition check. `ev/selftest-m2.log`. The plant is what makes M1 killable on an in-budget host; the added check guards the plant.
- RESULT head: `608 passed, 0 failed`, rc 0. `ev/selftest-head.log`.
- RESULT null control, CI's tree `ab8a7ce201` (fetched): `tests/structure.py` reads `FAIL class_excess_loc 16782 > 16779 (+3)` (`ev/ci-tree-structure.txt`). Unchanged prepr.sh there: the same four FAILs and `fatal: ambiguous argument 'refs/heads/handoff-body/zz-lint'` lines as CI job 151021816769 (`ev/selftest-cired.log`). The head's prepr.sh on that tree: every body_push arm `ok` (`ev/selftest-cigreen.log`). Both runs stopped after the block.
- RESULT figures in the body all re-derived at this head: 608/0, 604/4, 607/1, the CI-tree ratchet line, `structure.py` rc 0 at head (`ev/structure-head.txt`), `closure.py select` `MODE: SCOPED -- 0 script(s) run, 41 scoped out` (`ev/closure-select.txt`), vacuous probe `PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (`ev/vacuous_probe.txt`). Main's 607/0 was not re-run here; it follows from head 608/0 minus the one added check, and is not load-bearing.
- RESULT step 4/5: no claim file, golden, `VERSION`, manifest or notes heading in the diff (`ev/version-untouched.txt`).
- RESULT step 6/D12: no `custom_components/` or `www/` path touched; D12 matrix not reached. The class is one seam (the fixture's origin/main inheriting the host's ratchet verdict).
- RESULT step 13: `git merge-tree --write-tree origin/main 0d5a2f35` exit 0 (tree 25e1cead78).
- RESULT step 14: no tracked budget, closure, INERT or ledger moves; the re-record is inside the throwaway clone.
- RESULT step 8: the fixture's `--allow-regression` re-record is the fixture's own tree, never a tracked file; no budget raise in the diff.
- RESULT roles: `git diff <merge-base>...origin/main -- dev/governance/roles/` empty.
- RESULT CI: `merge_train.py classify 0d5a2f35 --pr 4277` rc 0: `GREEN 0d5a2f3556d9e6467cd614480b2c25450a83013a pending: none red: none`. `governance / instrument-self-tests` (the check this PR repairs) concluded success at this head (id 151094442628). The earlier `gate` failure (id 151094909062) printed `FAIL run(s) [49118448911] at this head are still being judged; their gate decides` and was superseded by the gate's re-run once those runs concluded; classify reads no red, so no `## Red checks` answer is owed.
- RESULT review_packet's `head-ready` refusal was its GraphQL read of the live head (HTTP 403 in this session); the head was re-read over REST: `0d5a2f3556d9e6467cd614480b2c25450a83013a`, unchanged at verdict time.
