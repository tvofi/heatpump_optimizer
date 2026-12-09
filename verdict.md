Fix review: merge 4568312881245f370ee4c901b0aa459315b2cd9a

bus-nonce: 501fc2a90203db09e3f51069efbc7eec

## Scope

Round 2 of the review, delta over the reviewed head `4c01523a86935868cd79ce6da5ce900ed49502a4`. The delta is `tools/plan/group_costs.py` only (four commits, plus a merge). It is an instrument, not production code, so the review does not widen. No `custom_components/` or `www/` path is in the PR's three-dot diff, so no D12 matrix is owed.

## Previous verdict's findings

- `simulate`'s carries-open arm crashing on a sparse history is resolved. The arm now falls back to `ONE_SEAT_POOL`. The previous reviewer's harness `ev/repro_sparse.py` prints `carries-open group -> RAISED TypeError` at `4c01523a` and `carries-open group -> OK, 2 groups` at the head. Its control prints `OK` at both. These are the lines the body quotes.
- The hard-coded `r11/` state paths are resolved. The defaults are now `<state>/r<N>/capacity/...`, where `<N>` comes from `--round` or from `roster_lib.roster_round` of the roster's path. A `--roster` fixture with no round and without both `--capacity` and `--out` is refused with rc 2. `--repo`, `--roster-ref`, `--roster-path` and `--round` exist, and a missing roster raises `group_costs: REFUSED: ...`.
- The self-test now has arms for roster resolution (over a throwaway repository), for the state paths (driving `main`) and for the sparse carries-open case. They print `ok (..., roster resolution, state paths)`.
- The commits the body names are now on the branch. The exception is `9ae9441f52`, which the body itself says never reached origin and was rebuilt. See `ev/body-commits.txt`.

## Evidence

- RESULT head reviewed: 4568312881245f370ee4c901b0aa459315b2cd9a (`ev/HEAD.txt`). The PR's live head, read over REST, matches.
- RESULT CI: `merge_train.py classify 4568312881245f370ee4c901b0aa459315b2cd9a --pr 4172` printed `GREEN 4568312881245f370ee4c901b0aa459315b2cd9a pending: none red: none`, rc 0 (`ev/classify.txt`). review_packet's own classify read failed on a GraphQL 403, so it was re-read by the command above. `tests / nightly-status` (failure in the packet digest) is not in the owed-reds set (`ev/owed-reds.txt`).
- RESULT merge with origin/main (d6da72aa8c): `git merge-tree --write-tree` rc 0, no conflict (`ev/merge-tree.txt`).
- RESULT vacuous_probe: `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0` (`ev/vacuous_probe.txt`).
- RESULT self-tests at the head: `group_costs.py --self-test` rc 0, also under `python3 -I` as `instrument-self-tests` runs it (`ev/selftest-head.txt`). `roster_lib.py --self-test` prints `135 checks, 0 failed`, as the body says.
- RESULT mutants, re-run by the reviewer (`ev/mutants.txt`). Each of the 10 mutants the body lists was applied to the head and gave rc 1 with the failure the body names: capf r11, out r11, no-round guard `if False:`, fixture round 11, roster round 11, `--round` ignored, REFUSED replaced by an empty roster, `--roster-ref` ignored, `--roster-path` ignored, and `or ONE_SEAT_POOL` deleted from the carries-open arm. All 10 are KILLED.
- RESULT the `--repo` default is now `.` (the cwd), where `4c01523a` used the script's own repository root. This matches `replan.py`'s `--repo` default (`default="."`). A cwd outside a checkout refuses through `RosterNotFound`; it does not read a wrong roster silently. There is no other caller apart from CI's `--self-test`.
- Body figures not re-derived (carried from round 1): the r11-roster closure figures, the plan.json byte-identity sha, and the selftest_scope record time.
- VERSION, the manifest version and the release-notes heading are untouched.

## Findings

- Residual: deleting `or ONE_SEAT_POOL` from `simulate`'s non-carries-open arm (`pool = dist.get(size_used) or ONE_SEAT_POOL`) survives the self-test with rc 0 (`ev/mutants.txt`, `one-seat-pool-other`). That fallback is not pinned. The arm already existed with an inline literal and was reviewed at full scope in round 1. This delta only renames the literal to the shared constant, and the body claims no kill for it. Carry: dismissed: pre-existing arm reviewed in round 1, only renamed by this delta, and the body claims no pin for it
