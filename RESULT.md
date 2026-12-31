Fix review: merge bafd9cb66cd229cf78d7c6b12f09ba438298e110

# review-r13-ha-deps-pr3b (second round, delta only)

**Nothing blocks. The blank line is back, the budget equals main's, and the four repairs do what they say.** Two notes, neither needs a new head.

Reviewed: `ad52e4eac4..bafd9cb66c`, seven files. Main is `f0bc7a277d`; it moved from `9fdad610b6` during the review. The scripts in `harness/` are mine, not the builder's.

**The first round's verdict on everything else carries to this head:** outside the seven files the trees are identical, and the one production change, the blank line in `config_flow.py`, leaves its syntax tree unchanged.

## 1. The block is resolved

`tests/structure.py` passes at the head, and `tests/structure_budgets.json` is byte for byte main's.

## 2. The old lock read from `PINNED`

**Can main move between `prepare` and `publish` unseen? No.** `harness/pinned.py` runs the workflow's own publish step and source step in the fixture of `tests/entities.py`, with the real `verify-bundle` in place of the fixture's stub:

| main's lock | stopped by | pushed or merged |
|---|---|---|
| stands still (control) | nothing | yes |
| moved before the checkout | first comparison, code 4 | no |
| moved after the checkout | second comparison, before the push | no |
| moved before and after | first comparison, code 4 | no |
| another file moved before the checkout | nothing, rightly | yes |

In the rows that go on, `verify-bundle` itself refuses the fixture's made-up lock (code 1), and my harness lets that pass so that the later step is reached. These rows therefore prove the two comparisons, not the lock checks.

**Can anything but main's own head get into `PINNED`? No path found.**

- The job checks out `ref: main`, and only `setup-python` runs between that and the source step. In every row the source step gave the checkout's `HEAD`. A branch and a tag named `main` at the origin did not change it. That was with `git clone`; the checkout action itself was read, not run.
- The triggers are `schedule` and `workflow_dispatch` only, so the `pull_request` fallback is always empty.
- If the source step gave nothing, git would read the lock from the index of the same checkout. A moved lock is still stopped there.
- A wrong pin fails safe. With the pull request's own branch as the pin, the first comparison stops the run, because it compares with the hash `prepare` sealed.

**N1, note. No row of the suite reads the source step.** The fixture works out the pin itself, so an edit to that step would not turn `tests/entities.py` red. I found this by search, not by a mutant run. The effect is small, since a wrong pin stops the run as shown above. One row that runs the step's own text would close it.
Carry: r13-ha-deps

**N2, note. The source step stays green when `git rev-parse` fails.** Inside `echo "sha=$(...)"` the failure is lost, and the output is empty (`rc 0`, `sha=`). It does no harm today, for the reason above. `sha=$(git rev-parse --verify HEAD)` on a line of its own would fail as intended.
Carry: r13-ha-deps

## 3. The stale-hash self-test

`harness/stale.py` runs the step's own text from `governance.yml`. Each of the four checks was broken alone, and each time the line reads `4 checks, 1 failed` and both the step and its `grep` refuse. With no checks at all it reads `0 checks` and is refused too. The untouched script passes.

My own recording (`selftest_scope.py record --step dependabot-stale-hash`) equals the committed entry. `selftest_scope.py static`: 146 steps, 0 problems.

## 4. The four git sites

`throwaway_git.py --check` is clean at this head; at the previous head it refuses exactly these four. `harness/rows.py` runs the suite's nine publish rows over mutants:

| mutant | what goes red |
|---|---|
| none (control) | nothing |
| the origin is not bare | the fixture stops: the hook folder of a bare repository is not there |
| the work tree is cloned from `src`, not from the origin | `good`, `refused push` |
| the step passes over a refused push | `refused push` |
| the step does not fetch main again | `main moved` |
| the second lock comparison is gone | `main moved` |

## 5. Whole runs

| check | head | head merged with main |
|---|---|---|
| `tests/entities.py` | all 3527 checks pass | all 3527 checks pass |
| `selftest_wiring.py --check` | 185 of 185 wired | pass |
| `ha_floor.py check` | 165 checked, 0 missing | pass |
| `throwaway_git.py --check`, `structure.py` | pass | pass |
| `finite_boundary.py`, `ha_contract.py`, `sweep.py --self-test` | not run | pass |

The head merges with main at `f0bc7a277d` without a conflict. Main moved there with #5041, which this branch already holds, so the merged tree is the same (`ce9636d364`) as the one merged with `9fdad610b6`, on which the whole runs were made. The cheap checks were repeated on it. No version, release-note or claim file is touched.

## Not done

The workflows were not run on GitHub. The red history, the mutation table and the browser lane are left to CI. The pull request's body was not read.
