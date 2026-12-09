Fix review: blocked 4c01523a86935868cd79ce6da5ce900ed49502a4 code-defect: group_costs.py at this head lacks the body's repairs; simulate's carries-open arm still raises TypeError on a sparse history and the state paths still hard-code r11

bus-nonce: 107ddfa19cba21b90e1cb1b451d04a6b

## Block

The body's "Red repair" and "Mutation proof" sections describe a `tools/plan/group_costs.py` that this head does not contain. At `4c01523a86935868cd79ce6da5ce900ed49502a4`:

- `simulate`'s carries-open arm is still `pool, fired, size_used = dist.get("S") or dist.get(size), ...` (tools/plan/group_costs.py:367) with no fallback. `ONE_SEAT_POOL` does not occur in the file. The body says this crash is repaired, and that deleting `or ONE_SEAT_POOL` is a killed mutant. The reviewer's harness `ev/repro_sparse.py` runs `group_costs.build` on the self-test's own fixture plus one carries-open L group, with a closed history of M groups only. It prints `carries-open group -> RAISED TypeError: object of type 'NoneType' has no len()`. The control without that group prints `OK`.
- `main` still writes `os.path.join(S, "r11/capacity/capacity.json")` and `os.path.join(S, "r11/capacity/group-costs.json")` (tools/plan/group_costs.py:597-598). The body says the default state paths "take the round from that roster's name, or from `--round`". There is no `--round` or `--roster-path` argument, and no `REFUSED` path. A run in round 12 would read and write under `r11/`. roster_lib's "no tools/ default names a round" check reads only argparse defaults, so it does not see this path and CI is green.
- `group_costs.py --self-test` prints `ok (null control, zero-sample stability, spike isolation, clamp, min samples)`. The body claims it also covers roster resolution and state paths. The throwaway-repository arm the body describes, and the 11 mutants it lists as killed (capf, out, the no-round guard, the fixture round, the roster round, --round, REFUSED, --roster-ref, --roster-path, ONE_SEAT_POOL), have no site in this tree. Those mutants are vacuous at this head.
- The commits the body names (`50fa979290`, `3d77f9168c`, `a79bca5f6d`, `9c04f91418`, `9ae9441f52`) are not objects in origin. The branch history is a58779919d..4c01523a86. They look lost from the branch.

Owed: land the repairs the body describes (ONE_SEAT_POOL fallback, state paths that name no round, the roster-resolution self-test arms) with their killing checks, or rewrite the body to match the tree and repair the sparse-history crash.

## Evidence

- RESULT head reviewed: 4c01523a86935868cd79ce6da5ce900ed49502a4 (`ev/HEAD.txt`). Round 1, full scope.
- RESULT CI: `merge_train.py classify 4c01523a86935868cd79ce6da5ce900ed49502a4 --pr 4172` printed `GREEN 4c01523a86935868cd79ce6da5ce900ed49502a4 pending: none red: none`, rc 0. review_packet's classify read failed on GraphQL 403, so it was re-read by the command above.
- RESULT merge with origin/main (11409a606b): `git merge-tree --write-tree` rc 0, no conflict.
- RESULT vacuous_probe: `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`.
- RESULT self-tests at head: `group_costs.py --self-test` rc 0; `plan_page.py --self-test` `163 checks, 0 failed` (the body says 160); `replan.py --self-test` (REPLAN_MUTATION_CHILD=1) `0 failed`. Logs are in ev/.
- RESULT replan mutants, re-run by the reviewer: capacity-warp (`left -= room` to `pass`) gives rc 1 with three capacity FAILs; capacity-defer (`if waits_for_window(...) is not None:` to `if False:`) gives rc 1, `naive ordering misses a closure deadline` FAIL. Both are killed as claimed. `replan.py` imports `gh_calls.STAMP` as `_ISO_IN_TEXT` (line 122), as claimed.
- RESULT check_scopes at head: `ok D5 ... s6:115f/0loc/3858u ... s10:439f/0loc/4456u`. The body's s6 4263 / s10 4381 are from before main moved. No `scopes.json` change is in this PR's three-dot diff; the D5 re-cut the body describes is not part of this diff.
- D12: no `custom_components/` or `www/` path is in the diff, so no matrix is owed.
- VERSION, the manifest version and the notes heading are untouched.
- Body figures not re-derived: the r11-roster closure (2026-12-14T07:05Z / 2026-12-12T00:20Z, 52.75 h, 36 cut), the plan.json byte-identity sha, and the selftest_scope record time.
- Owed reds: none. CI is GREEN at this head; `tests / nightly-status` (failure in the packet digest) is not a required context.
