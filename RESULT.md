Fix review: merge 3614f1660a590afcf6bd12d9b5ffb0045eeb79d3

Round 6, a delta review over 62196b68ea9f35f3ca89038843bfca6455c3fc3f: two commits, three files, no production code. Only that difference was read. Linux, 4 cores, git 2.43.0. No blocking finding and no note.

## 1. The three clones keep what their rows test

Each mutant alone, in its own worktree, at 62196b68ea and at this head. The set of red rows is the same at both ends for every mutant, and the unmutated trees are green at both.

| clone | mutant | red rows, both ends |
|---|---|---|
| `liveness.py`, `orig` to `clone` | `origin_head` answers from a local ref first | 5 of 46: a head origin does not hold; origin does not answer; without an origin; a head that moved on origin; watcher, an unreachable origin and a moved head |
| `liveness.py`, `clone` to `lone` | `origin_head` answers from a local ref only where no origin is configured | 1 of 46: `without an origin no local ref stands in for it` |
| `merge_train.py`, B1 | `train.sh` ignores the lease refusal | B1, 1 of 56 |
| the same | the exit trap leaves `train.pid` and the registration | B1, 1 of 56 |
| the same | `checkout_fresh` fetches a branch the clone's origin does not have | B1, 1 of 56 |
| the same | the child does not start in the checkout | B1, 1 of 56 |

56 is the count of rows in `_queue_self_test`, which was run alone for the B1 mutants (`harness/mut_b1.py`); the first two are `harness/mut_origin.py`. `mut_b1.py` also holds first versions of those two that crash on the row's NUL ref; they prove nothing, and `mut_origin.py` replaces them. The mutants and harness are the reviewer's own.

## 2. The read set

`selftest_scope.py record --step hooks-setup` was run twice at this head, 1 step, 0 failed, 0 broken traces each:

- over the table of 62196b68ea: the file written is byte-identical to the committed one, and one line differs from the old table, the `run_sha` of `hooks-setup`.
- over no table, since `record` unions and so could hide a difference: every file and directory measured is in the committed entry, and the flags are equal. The entry holds one file this run did not read, `tools/audit/seat/r10_disinfection_setpoint_mutants.py`; it was there before, and an extra entry is safe.

The step now also runs `liveness.py`, which the entry covers by `tools/audit/seat/hooks/**`: `select --change M:tools/audit/seat/hooks/liveness.py` runs `hooks-setup`; null, `M:docs/x.md` does not.

## 3. Checks at this head

- `throwaway_git.py --check`: 0 refused, 0 stale. Self-test 49 checks, 0 failed.
- `selftest_wiring.py --check`: 186 self-testing, 186 wired, 0 unwired, 0 index gaps.
- `selftest_scope.py static`: 145 gated steps, 0 problems. Self-test 188 checks, 0 failed.
- `liveness.py --self-test`: 46 checks, 0 failed.
- `merge_train.py --self-test`: 1003 checks, 0 failed.
- The version files, the notes heading and the claim files are untouched by the pull request's diff.

## 4. The merge with main

origin/main at 9fdad610b6dde673db474719a0c1ba8b0383131c: `git merge-tree --write-tree` rc 0, no conflict. On the joined tree `selftest_scope.py static` reads 145 gated steps, 0 problems; `throwaway_git.py --check` and `selftest_wiring.py --check` are clean too.

## Not read here

- When this was written the pull request's head was still 62196b68ea, so no CI run exists for this head.
- `prepr.sh --self-test`, `hooks_setup.py --self-test` outside the recording, the scoped gate and the body's own mutation proof were not run separately. Under the recording the `hooks-setup` step, which contains `hooks_setup.py --self-test`, exited 0.
- The body's figures from the earlier head were not taken again.
