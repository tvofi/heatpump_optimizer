R11-HOTFIX-MUTATION-BUDGET. #4034 gave the per-PR `tests / mutation` step `--budget-minutes 120` at `--jobs 3`. `drive_pool` admitted a mutant only if its whole SERIAL sweep plus its EXCLUSIVE tail ended by the deadline, so a mutant ~25 drivers reach was never started and the table ended `MUTATION TABLE REFUSED -- nothing was measured` (#4051 run 47135484752; #4044 runs 47187070184, 47159735807), reddening the required `gate` on every PR with production mutants.

Fix: both pools admit through one predicate, `overruns()` in `tests/mutation_table.py`: the outstanding shared work of admitted undecided mutants plus the candidate's, spread over the workers, and never under the candidate's longest single run, against the time left. Both run the EXCLUSIVE tail through one `exclusive_tail()`, admitted when a survivor reaches it (`SKIP-BUDGET-TAIL` when it no longer fits), which is what `drive_pin_pool` already did since R9-CI-1. The spread model is sound for `drive_pool`'s schedule because a worker with no mutant left to start helps sweep the undecided mutants' remaining shared drivers (its `take` helper branch), so outstanding work is shared across trees.

Alternatives: deleting `--budget-minutes` (lost: the job then reaches its 160-minute timeout, the cancellation #4034 fixed); routing the PR lane through `drive_pin_pool` (lost: changes the lane's kill attribution and dispatch, a larger behaviour change than a hotfix needs); adding the floor only to `drive_pool` (lost: two predicates for one concept; the pin pool shares the same single-run blind spot).

## Head

ce6c6c03e8d24a93e28eea60dfa4105c3be7be32, on base 180261f94a3212996580a1c5b39755ccaf406769 (origin/main at 2026-12-03 22:12 UTC).

## Mutation proof

Hand mutants (the changed lines are in `tests/`, outside `prepr.sh`'s draw), each applied to a detached copy of the head and killed by `PYTHONPATH=tests/hastub python3 tests/entities.py`:

- M1, the defect itself: `overruns(owed, need, workers, ...)` -> `overruns(owed, need, 1, ...)` in `drive_pool` (charge the serial sweep): KILLED, rc=1, `FAIL budget admission spreads the outstanding work over the workers ... [out={'pr-lane': (['SKIP-BUDGET'], 0), ...`
- M2, the longest-run floor: `return max(spread, max(need, default=0.0)) > left_s` -> `return spread > left_s`: KILLED, rc=1, `FAIL budget admission spreads ... [out={'pr-lane': (['LIVES'], 25), 'one-run-too-long': (['LIVES'], 1), ...` -- the null control arm is what kills it.

Mutants were applied to the first commit's `tests/mutation_table.py`, byte-identical at the head (the head's last commit touches only comments in `tests/entities.py`).

## Null control

The new check run against the base's `tests/mutation_table.py` (head's `tests/entities.py` copied into a base worktree): `FAIL budget admission spreads the outstanding work over the workers ... [out={'pr-lane': (['SKIP-BUDGET'], 0), 'one-run-too-long': (['SKIP-BUDGET'], 0), 'unbounded': (['LIVES'], 25)}]` -- the refusal reproduced: 25 drivers of 400 s, deadline 7200 s, 3 workers, nothing started. At the head: `pr-lane` `(['LIVES'], 25)`. In-check null controls: `one-run-too-long` (one 400 s driver, 300 s budget, 3 workers) still `SKIP-BUDGET` with 0 runs at the head; `unbounded` (no deadline) drives all 25 at both ends.

The existing R9-F10.12 check's `exclusive` arm encodes the old up-front EXCLUSIVE reservation and changes deliberately: base `(['killed by tests/a.py', 'LIVES', 'SKIP-BUDGET'], [0, 1], 50.0)`, head `(['killed by tests/a.py', 'LIVES', 'SKIP-BUDGET-TAIL'], [0, 1, 2], 60.0)`: mutant 2's shared driver now runs and only its tail is cut, the pin pool's semantics. Every other drive_pool/drive_pin_pool budget check (`small`, `none`, `unbounded`, the anchor-boundary cut, BG2, reach_skip freeing, R9-CI-1 tail) reads `ok` at the head unchanged.

## Figures

- Scope: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD) --workdir "$D"` -> `MODE: SCOPED -- 3 script(s) run, 35 scoped out` (doc_claims.py, entities.py, harness_headers.py).
- `PYTHONPATH=tests/hastub python3 tests/entities.py` at the head: rc=0; at the base with the head's test file: rc=1, the two budget checks above the only top-level FAILs (the `hb:` FAIL lines are nested self-test output, identical at both ends).
- `PYTHONPATH=tests/hastub python3 tests/doc_claims.py`: `ALL 449 checks PASSED` (first run refused two hotfix comment sentences over 40 words; split).
- `PYTHONPATH=tests/hastub python3 tests/harness_headers.py`: `ALL 112 HARNESS HEADER CHECKS PASSED`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.

## Red checks

`tests / mutation` (and the `gate` reading it) is red on #4044 and #4051 because of #4034's `--budget-minutes 120` against `drive_pool`'s serial admission; this PR is its fix. Cheaper detector: a unit check of the admission at the lane's real parameters (the check this PR adds, part of `tests/entities.py`, sub-second); #4034 added the flag without one because the existing budget checks ran `drive_pool` at one worker only, where serial and spread admission coincide. Standing cost of the countermeasure: the added check's runtime inside `entities.py`, under a second.

## Forward-carry

none

## Friction

none
