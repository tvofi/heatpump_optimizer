Fix review: merge 0e9d2eaae03e82a54e2b987b810c60975bb40d7f

bus-nonce: 23b246b563fd70607828df6cd8a22cf1

Round: 2 (a later round over the reviewed head 26cd0864ffd28bbe6007d32a70a461eb86ce7c15; the scope is the delta).

## Scope

The delta `git diff 26cd0864ff 0e9d2eaae0` touches one file: `tests/finite_boundary.py`, +46 lines (`_DUTY_PAIR`, `_DUTY_EDGES`, `_duty_written_pair_check` and its call in `_main`). It adds no production line, so the review is not widened (fix-review.md step 12).

## Previous verdict

- Block (mutation-vacuous, store.py:589/:592/:593 LINE_REVERT unanswered): resolved. `## Mutation proof` now carries the three PROOF lines. `vacuous_probe.py` at this head prints `VACUOUS-PROBE: PASS -- 2 changed production file(s); rule A 0, B 0, C 0 (4 line revert(s), 0 hand-owed)` (ev/vacuous_probe.txt).
- The round-1 night_before item (an out-of-clock reading) was dismissed at that round, and the delta does not change it. Carry: dismissed: unreachable on a clock-ranged register, as ruled in round 1
- Note (body-stale `## Head`): resolved. `## Head` names 0e9d2eaae0, which is the live head.
- Note (body-figure `.whole` grep): the wording is unchanged. Carried below as a paperwork note.

## Findings

- Note: body-figure: the D12 matrix still says `git grep -n "\.whole\b" custom_components/` "returns only store.py's own declarations". At the last head it returned nothing. Its conclusion holds: no production code reads `.whole`. Carry: dismissed: paperwork; the conclusion holds and only the wording is off

## Evidence

- Head: the PR's live head is 0e9d2eaae03e82a54e2b987b810c60975bb40d7f (pulls API), which is the head reviewed here (ev/HEAD.txt).
- CI: `merge_train.py classify 0e9d2eaae03e82a54e2b987b810c60975bb40d7f --pr 4170` printed `GREEN 0e9d2eaae03e82a54e2b987b810c60975bb40d7f pending: none red: none`, rc=0. The check-runs API at the head lists 68 runs: 42 success, 26 skipped, none red (ev/checks.txt). No red is owed an answer.
- Merge: `git merge-tree --write-tree origin/main 0e9d2eaae0` exited 0, so it merges cleanly.
- Roles: `git diff merge-base...origin/main -- dev/governance/roles/` is empty.
- Kernels: `cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/finite_boundary.py` printed `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`, with `ALL 129 FINITE BOUNDARY CHECKS PASSED` under each kernel (ev/kernels_head.txt). That matches the body's 129.
- Targeted mutants of the new check, each applied by hand at this head and run under `tests/finite_boundary.py`. Each diff and each FAIL line is in ev/mutants.txt. On every mutant, `_duty_written_pair_check` ("a bad silent value or an out-of-clock night register drops that slot's (value, at) pair ...") FAILS, for the reason the body states:
  - store.py:589 LINE_REVERT (`_FLAG,`): rc=1, 2 of 129 failed (the pair check and the cell-only check)
  - store.py:592 LINE_REVERT (whole= removed): rc=1, 2 of 129
  - store.py:593 LINE_REVERT (whole= removed): rc=1, 2 of 129
  - store.py:592 hi 23 to 24: rc=1, 2 of 129 (the pair check and `_duty_night_bounds_check`)
  - store.py:593 hi 59 to 60: rc=1, 2 of 129
  - arbiter_record.py:231, the fix reverted to the base line (unbounded): rc=1, 3 of 129 (the domain sweep, the night-bounds check and the pair check). The pinned test fails with the fix reverted.
  - arbiter_record.py:230 `top = 24`: rc=1, 2 of 129
  - arbiter_record.py:230 `else 60`: rc=1, 2 of 129
- A first copy of this run had a sed bug and applied no mutant. Its output is not evidence, and it is not in ev/.
- Not re-derived at this head: the domain RESULT figures. They were re-derived at 26cd0864ff in round 1, and the delta adds a check without touching the seed or the sweep. Also not re-derived: prepr's diff-mutants line and archscore `dS +0.0000` (CI's `arch-score` is green at the head).
- VERSION, the manifest, RELEASE_NOTES.md and both claim files are untouched by the delta.
- D12: the delta is test-only and reaches no new axis. The round-1 matrix check stands.
