Closes #3881

R11-CARRY-D0-CONTINUATION, Carry 0 (the D0 carry from `dev/programme/carries/carry-3881.json`, moved here by the roster un-defer), is built here. The carry's control is re-run at this merge base: the on/off sweep over its seven tank starts and four kernel classes, under `## Figures`. The no-regression guard the carry asks to be measured is the fix. `_optimize_space_only`'s `move_starts` (the two-zone half-price continuation, R9-F2.1) replaced the multi-start's first plain start with its half-price refinement. The plain start was never solved, so wherever the half-price basin is the worse one under the true objective the multi-start shipped a plan worse than the one it reaches without the continuation. The refined start now joins the starts before the plain one it came from (`cands[:first] + [moved] + cands[first:]`). The cross-candidate minimum in `_multi_start_minimize` ships the better of the two, and so it can ship no plan worse than the continuation-off arm: the candidate set is a superset of that arm's, and each start's solve is deterministic.

Alternatives, and why each lost: (a) a guard after the multi-start that re-solves without the continuation and keeps the lower score. That is a second multi-start (every start re-solved, not one) and a parallel mechanism beside the cross-candidate minimum that already exists. (b) Pick between the moved and plain start by their scored value before refinement. That ranks starting points, not the plans they reach, so it keeps the loss: the 35 C loss is a basin outcome. (c) Deleting the continuation drops the gains the sweep measures at 40 to 55 C (up to 0.561). The taken fix costs one more L-BFGS-B run and its polish per two-zone space solve (see `## Figures`). Single-zone solves are untouched.

## Head

2c0891b376dac79d5b8683cd90f3bd48a6a55f6f, on origin/main 83cb59373f5d7dfb95e44096094beed13caea606 (merge base; origin/main read 6050fc1ffa at 2026-11-29T00:50Z, and `git merge-tree --write-tree origin/main HEAD` reports no conflict). The sweep and CPU figures were taken at c0d4592677. That commit's production code is byte-identical to the head's except for the `move_starts` docstring, which 58ed0c7465 shortened to pay two structure lines. The commits after it change only tests and data.

## Mutation proof

The mutant is the fix's production line restored to the base's `cands[first] = ...; return cands`: the merge base's optimizer.py with this branch's tests.

- `PYTHONPATH=tests/hastub python3 tests/optimality.py`: at the merge base it fails `from a 35 C tank the two-zone continuation ships no plan worse than the same solve without it` with shipped 105.697133 against 105.640213 (`1 of 85 OPTIMALITY CHECKS FAILED`). At the head: `ALL 85 OPTIMALITY CHECKS PASSED`.
- The hand-off block of tests/features.py: `python3 tools/audit/seat/features_block.py --prelude "exec(open('<prelude>').read())" "# The continuation refines the plain first start under the multi-start's budget" '# D2-s3-02 (N-sign-floor)'`. The prelude comes from `features_block.py --emit-prelude` plus `_Min234`'s class (see `## Friction`). At the merge base it fails `R9-F2.1 P3: the continuation refines the first plain start, after the extra starts, within the multi-start's own iteration budget`, rc 1. At the head: `ALL 2 FEATURES BLOCK PASSED`. This check needs no kernel. It reads the hand-off with both solvers stubbed and now asserts that the start after the refined one is the plain first start the multi-start was handed, so it kills the replace-instead-of-insert mutation on every BLAS class.

## Unpinned sites

- `custom_components/heatpump_optimizer/optimizer.py:5635 RETURN_DEL` (`return cands[:first] + [moved] + cands[first:]`): pinned by `mutation-autofix`. Measured kill: the site's `pass` mutant at 2c0891b376, in a scratch worktree, runs the hand-off block above to `1 of 2 FEATURES BLOCK FAILED`, rc 1, failing the same check. The superseded pin `HeatPumpOptimizer._optimize_space_only.move_starts.RETURN_DEL.61286074` (old line `return cands`) is deleted by hand, as `ci_predict.py` instructs for a STALE PIN.

## Null control

Single-zone arm, exact: `move_starts` returns its candidates untouched unless `two_zone_enabled`, so the single-zone solve must ship the same schedule bit for bit with the continuation on and off. `single_zone_<t>c_bit_identical=1` reads 28 of 28 (7 starts x 4 kernel classes) at both the base and the head; a 0 there would mean the sweep reads noise. Two-zone, the base's gains are the control on the fix: every start where the base's continuation gained reads the same figure, to the sixth decimal, at the head. The guard removes losses and no gain.

## Figures

The sweep is `bash tools/audit/seat/cloud-setup.sh --kernels python3 dev/audit/harnesses/r11_carry_d0_continuation_sweep.py` (sha1 d786da7e95f0573cbdcc1e759f4cea6cd21d1598, landed here). It runs at the merge base (the harness copied into a detached worktree) and at the head. `regression` is `j_on - j_off`: the shipped objective with the continuation minus the objective with `move_starts` forced to identity, both solved in one run. Positive is the defect. Per class, by tank start 35/38/40/42/45/50/55 C:

- base SkylakeX: +0.043197 +0.000000 -0.474831 +0.000000 +0.175750 +0.000000 -0.191224
- base Haswell: +0.056920 +0.000000 -0.368625 -0.087192 -0.340166 +0.000000 -0.468679
- base Sandybridge: +0.049534 +0.000000 -0.437073 -0.217575 +0.419327 +0.000000 -0.189064
- base Nehalem: +0.049278 +0.000000 +0.027861 -0.560991 -0.124508 +0.000000 -0.189028
- head SkylakeX: +0.000000 +0.000000 -0.474831 +0.000000 +0.000000 +0.000000 -0.191224
- head Haswell: +0.000000 +0.000000 -0.368625 -0.087192 -0.340166 +0.000000 -0.468679
- head Sandybridge: +0.000000 +0.000000 -0.437073 -0.217575 +0.000000 +0.000000 -0.189064
- head Nehalem: +0.000000 +0.000000 +0.000000 -0.560991 -0.124508 +0.000000 -0.189028
- `RESULT worst_regression` (max over the seven starts), base: +0.175750 / +0.056920 / +0.419327 / +0.049278; head: +0.000000 on all four. `cloud-setup kernels: ran SkylakeX Haswell Sandybridge Nehalem; red on none` at both ends.

The carry's 35 C loss is re-measured at this base and holds (0.043 to 0.057 on all four classes). The base also loses at 45 C on SkylakeX (+0.176) and Sandybridge (+0.419) and at 40 C on Nehalem (+0.028), which the carry's sweep did not report. The head closes those too.

- `PYTHONPATH=tests/hastub python3 tests/optimality.py`, Haswell: `RESULT continuation_low_tank j_on=105.640213 j_off=105.640213 regression=+0.000000` at the head; `j_on=105.697133 ... regression=+0.056920` at the merge base. tests/features.py's R9-F2.1 P3 55 C check, in the scoped gate's full features.py run at c0d4592677: `continuation_gain=+0.468679`, the base's figure, so the 55 C check is unmoved.
- CPU, `time.process_time()` around one two-zone `optimize()` of the sweep's solve, `OPENBLAS_NUM_THREADS=1`, three runs, Haswell. Base 35 C: 6.09/6.29/6.43 s; head: 6.73/6.95/7.80 s. Base 55 C: 5.96/6.62/6.63 s; head: 6.59/6.89/7.00 s. That is about +10% at the minimum, the one extra start's run and polish. `tests/stress.py`'s per-scenario CPU budgets grade it in CI.
- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED. The first commit's docstring read `class_excess_loc` and `module_excess_loc` +2 each; the second commit paid them by shortening the docstring it had lengthened.
- `python3 tools/audit/archscore/score.py --diff $(git merge-base origin/main HEAD)`: `Architecture score: dS +0.0000 NULL`.
- `python3 tools/pr/ci_predict.py`: after `--apply-inert` (the harness into `harness_headers.py`'s INERT READS) and the stale pin's deletion, it predicts no closures, fast, governance or instrument red; one ADDED UNPINNED warning, answered under `## Unpinned sites`.
- `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)`: `MODE: SCOPED`. `GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=$(git merge-base origin/main HEAD) PYTHONPATH=tests/hastub ./tests/run.sh` ran at c0d4592677..160e1d6b57 and read three scripts red: optimality.py, doc_claims.py and entities.py. The fixes: optimality.py's `refined == candidates` capture counted the starts handed to `_multi_start_minimize`, before `move_starts`; it now counts the ones it solves (null control: at the merge base the two counts are equal, and the check passes there). doc_claims.py's comment ratchet refused a sentence over 40 words in a features.py comment, which is now gone. entities.py's features.py freeze refused the 45 lines this branch first added to tests/features.py; the value check moved to optimality.py and the hand-off check is strengthened in place, so `git diff --stat 83cb59373f -- tests/features.py` reads 5 insertions, 5 deletions. After the moves, at 2c0891b376: optimality.py `ALL 85 OPTIMALITY CHECKS PASSED`; doc_claims.py `ALL 445 checks PASSED`; entities.py `3 of 2801 ENTITY CHECKS FAILED`. All three are the freeze's line count: the live check and its two null controls, which read the live text. All three read `tests/features.py has 105273 lines, above the 104695` (next item); none is this diff's.
- `python3 dev/audit/harnesses/features_freeze.py --check` at the merge base itself: `lines: tests/features.py has 105273 lines, above the 104695 tests/features_frozen_budgets.json records`, REFUSED. It reads the same at origin/main 6050fc1ffa. This branch leaves the count at 105273, so that refusal is main's, not this diff's.

## Red checks

- `mutation`, predicted: the one RETURN_DEL site the diff adds (`optimizer.py:5635`) has no pin yet. Cheaper detector: `tools/pr/ci_predict.py` predicts it locally, and prepr.sh already runs it, so it adds no standing cost. The kill is measured under `## Unpinned sites`, and `mutation-autofix` pins the site after the push.
- Predicted: `tests/entities.py`'s features.py freeze (three checks), which is red at the merge base and at origin/main 6050fc1ffa with the same 105273-line count, since this diff adds no line to tests/features.py. Cheaper detector: none is owed by this branch. The red is main's own, carried in by an earlier merge, and the freeze check that reads it already is the cheapest detector.

## Forward-carry

none

## Friction

- features_block-emit-prelude: unclear: `features_block.py --emit-prelude` misses a class that a stubbed solver raises a NameError for inside production's own exception handling (`_Min234` for the R9-F2.1 hand-off block). The block then fails at the base and at the head alike, which reads as a real red. Carry: dismissed: a seat-side instrument gap answered here by adding the class to the prelude; one instance, no destination stage reads it
