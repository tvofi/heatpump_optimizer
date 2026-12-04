R11-HOTFIX-MUTATION-BUDGET. #4034 gave the per-PR `tests / mutation` step `--budget-minutes 120` at `--jobs 3`. `drive_pool` admitted a mutant only if its whole SERIAL sweep plus its EXCLUSIVE tail ended by the deadline, so a mutant ~25 drivers reach was never started and the table ended `MUTATION TABLE REFUSED -- nothing was measured` (#4051 run 47135484752; #4044 runs 47187070184, 47159735807), reddening the required `gate` on every PR with production mutants.

Fix: both pools admit through one predicate, `overruns()` in `tests/mutation_table.py`: the outstanding shared work of admitted undecided mutants plus the candidate's, spread over the workers, and never under the candidate's longest single run, against the time left. Both run the EXCLUSIVE tail through one `exclusive_tail()`, admitted when a survivor reaches it (`SKIP-BUDGET-TAIL` when it no longer fits), which is what `drive_pin_pool` already did since R9-CI-1. The spread model is sound for `drive_pool`'s schedule because a worker with no mutant left to start helps sweep the undecided mutants' remaining shared drivers (its `take` helper branch), so outstanding work is shared across trees.

Alternatives: deleting `--budget-minutes` (lost: the job then reaches its 160-minute timeout, the cancellation #4034 fixed); routing the PR lane through `drive_pin_pool` (lost: changes the lane's kill attribution and dispatch, a larger behaviour change than a hotfix needs); adding the floor only to `drive_pool` (lost: two predicates for one concept; the pin pool shares the same single-run blind spot).

Round 2 (review block on fc98361a2c, `owed = 0.0` survived): a `drive_pool` arm with two 25-driver mutants at two workers under 7200 s now reads the owed term. A barrier holds each worker's first run until both are in flight, so the second admission always sees the first mutant's 24 unstarted drivers: 9800 s spread, refused. It is not deterministic without the barrier, since one worker could otherwise sweep the first mutant before the second is considered.

The review's two follow-ups, both in this round:
- `partial_note` counts `SKIP-BUDGET-TAIL` (`N exclusive tails cut`), since `drive_pool` now returns it; a run whose only shortfall is a tail cut no longer prints a bare `MUTATION TABLE PASSED`.
- Decision: `--drain`'s `_drained` holds a `SKIP-BUDGET-TAIL` anchor back exactly as it holds a `SKIP-BUDGET` one. Why: a tail cut has no verdict, because its EXCLUSIVE driver never ran. `pin_summary` already counts it apart from a survivor ("a later run pins or cuts it further"), and `drain_survived` never records it. Listing it in `survivors.txt` would ask a human for a verdict on half a sweep, while returning the anchor to the stock lets a later night drive the tail. Alternative lost: listing it with a "tail cut" tag, which adds a third survivor state that nothing downstream reads.

## Head

4243f41f86101dbc3533a90045246d5802cd373d, merge base 60bf20fb40194468d6edf4f81dba2632449dd37d; `git merge-tree --write-tree origin/main HEAD` clean against origin/main e648b60aaeb6c4bd77fcbc8c9ecd2e235413c25e (2026-12-04T00:19:34Z).

## Mutation proof

Every changed line is under `tests/`, outside `prepr.sh`'s draw, so each mutant is applied by hand to a detached worktree of the head and judged by `PYTHONPATH=tests/hastub python3 tests/entities.py`. `mutant_run.py --spec` was tried first. It printed `UNMEASURED NULL` because `entities.py` exits 1 in its git-archive copy (no `.git`), so the instrument measures nothing for this script. Each kill line below is a top-level FAIL absent from the head's run. The `a8:`/`hb:` FAIL lines are nested self-test output that varies run to run at every end, and they are excluded.

- M1, the original defect: `overruns(owed, need, workers, ...)` -> `overruns(owed, need, 1, ...)` in `drive_pool`. KILLED, rc=1: the owed arm `(['SKIP-BUDGET', 'SKIP-BUDGET'], 0)` and pr-lane `(['SKIP-BUDGET'], 0)`.
- M2, the longest-run floor: `return max(spread, max(need, default=0.0)) > left_s` -> `return spread > left_s`. KILLED, rc=1: `'one-run-too-long': (['LIVES'], 1)`.
- M3, the block: `owed = sum(...)` -> `owed = 0.0` in `drive_pool`. KILLED, rc=1, by the new arm alone: `FAIL budget admission charges the shared runs an admitted, undecided mutant still owes ... [out=(['LIVES', 'LIVES'], 50)]`.
- M4, no `SKIP-BUDGET-TAIL` in `exclusive_tail` (the assignment -> `pass`). KILLED, rc=1: the R9-F10.12 `exclusive` arm and the split's tail check.
- M5, `partial_note`'s tail count -> `tail = 0`. KILLED, rc=1: `FAIL a run whose mutants all timed out or went unstarted ... and the tails cut`.
- M6, `_drained` holding back only `SKIP-BUDGET` (`if v in ("SKIP-BUDGET",)`). KILLED, rc=1: `FAIL the drain lists no site of an anchor the budget split, nor one whose EXCLUSIVE tail was cut [survivors=[] tail=['x.py:0 CLAMP', 'x.py:1 CLAMP', 'x.py:2 CLAMP']]`.

## Null control

The fix's `tests/entities.py` against fc98361a2c's `tests/mutation_table.py` (the round-1 head, in a detached worktree): rc=1, and the two round-2 follow-up checks FAIL. The drain arm reads `tail=['x.py:0 CLAMP', 'x.py:1 CLAMP', 'x.py:2 CLAMP']`, so the tail-cut anchor `x.py:U` was listed for a human. The partial note lacks the tail count. The owed arm reads `ok` there, as it must, because fc98361a2c already charges `owed`. Its own null control is M3 above, the term removed: `(['LIVES', 'LIVES'], 50)`, both mutants admitted on 2 trees. In-check controls: `one-run-too-long` still refuses at the head, and `unbounded` drives all 25 at both ends. The owed arm's stability (an instrument for the barrier claim): a direct `drive_pool` probe of the same arm read `(['LIVES', 'SKIP-BUDGET'], 25)` 20 times in 20 at the head and 0 in 20 under M3.

## Figures

- Scope: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir "$D"` -> `MODE: SCOPED -- 3 script(s) run, 35 scoped out` (doc_claims.py, entities.py, harness_headers.py).
- `PYTHONPATH=tests/hastub python3 tests/entities.py` at the head: rc=0. With fc98361a2c's `tests/mutation_table.py`: rc=1.
- `PYTHONPATH=tests/hastub python3 tests/doc_claims.py`: `ALL 449 checks PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/harness_headers.py`: `ALL 112 HARNESS HEADER CHECKS PASSED`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.

## Red checks

`tests / mutation` (and the `gate` reading it) is red on #4044 and #4051 because of #4034's `--budget-minutes 120` against `drive_pool`'s serial admission; this PR is its fix. Cheaper detector: a unit check of the admission at the lane's real parameters (the checks this PR adds, part of `tests/entities.py`, sub-second). #4034 added the flag without one because the existing budget checks ran `drive_pool` at one worker only, where serial and spread admission coincide. Standing cost of the countermeasure: the added checks' runtime inside `entities.py`, under a second.

## Forward-carry

none

## Friction

- mutant_run: cost: `mutant_run.py --spec --cmd 'env PYTHONPATH=tests/hastub python3 tests/entities.py'` prints `UNMEASURED NULL` (the unedited command exits 1 in the git-archive copy), so a `tests/`-only diff's mutants cannot go through the instrument and are applied by hand in worktrees. Carry: dismissed: reported here for the instrument's owner; this seat may write no carry
