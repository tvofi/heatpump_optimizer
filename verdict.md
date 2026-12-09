Fix review: merge c64b5535e4a861718c728cb8a3037eb36026848f

bus-nonce: cbba68d83dd108f9dc949789905cbf0e
pending-ci: gate

Round 1 (first review of #4205).

## Design departure ruling

Accepted as sound. design/R11-OUTSIDE-DHW-SHORT-CHARGE 4e70edba68 section 2 point 1 kept the exit side only because the running-heating case was "unmeasured for what followed it", and its fixer note d6 names the measurement that would settle it. The committed fixture now measures it: `dhw_short_charge.py series` at the head reproduces the body's table exactly (ev/series.txt). Of four charges entered from running heating the supply passed the tank after 14.5, 1.5 and 7.0 min, and the fourth (2026-12-07 12:51, 3.0 min) never did; my own read of the fixture's mode and frequency rows shows that charge ended `hot_water -> no_request` with the compressor at 0.0 Hz two minutes later, so it is a running-heating entry ended by a stop, as the new docstring states. So the design's own precondition for keeping the exit side no longer holds, and the change cuts at an idle step only (R2, `left`/`right` and the join to `before` unchanged), which is the narrowest reading of d6. The sample is small (n = 4 running-heating entries, one ended short by a stop); that limits how far the approach figures can be generalised, which is d3's forward-carry, not this change.

## Evidence

- RESULT: head c64b5535e4 carries from the body's measured head a7d1bacd4a (`review_carry.py`: CARRY; the delta is a main merge and the delivery row) (ev/review_carry.txt).
- RESULT: merges cleanly with origin/main 53a7d0b2c4 (`git merge-tree --write-tree`, exit 0) (ev/merge-tree.txt). The roles directory is unchanged between merge base and main.
- RESULT: mutation proof re-run by hand on `tests/features_plan.py` at the head (ALL 165 PASSED unmutated, ev/features_plan-head.log). Four mutants, each rc=1: m1 the fix's revert (`cut_end + 1` -> `e_idx + 1`) fails only the new `carry 0af54cf3` check; m2 the no-stop sentinel `idx[-1] + 1` -> `idx[-1]` fails it; m3 the clamp drop (`cut_end = next_stop - 1`, ci_predict's ADDED UNPINNED site) fails T3, T5, T6c; m4 the stop predicate inverted fails T1, T3, T5 (ev/mutant-*.diff, ev/mutant-*.result.txt).
- RESULT: round-note vacuous probe: `VACUOUS-PROBE: PASS -- rule A 0, B 0, C 0` (ev/vacuous_probe.txt).
- RESULT: under every kernel CI draws, `cloud-setup.sh --kernels python3 tests/features_plan.py`: ran SkylakeX Haswell Sandybridge Nehalem; red on none (ev/kernels.log).
- RESULT: harness: no finder's harness exists (outside report, design states "No finder harness"); `dhw_short_charge.py` is the fixer's instrument, committed in this PR. Its sweep, run by me with `--base` at the merge base worktree, reproduces the body: each space-first dhw_min-10 arm base 11664 -> head 0, moved 11664, moved_elsewhere 0; `TOTAL moved_elsewhere=0 moved_dhw_first_or_off=0` (ev/sweep.log). The harness moves under its own perturbation: the base column is the fix reverted.
- RESULT: class: `cut_run` has exactly one reader, R1's `dhw_run` in `_with_minimums` (`duty_legs.py:217-218`); a one-seam class.
- RESULT: D12 matrix: the change reads only the plan's power arrays, floor and LegRule; the body's rows (order x before x stopped x dhw_min x hot water present/absent) are each tested by a named check or the exhaustive sweep. Other D12 axes do not reach `_mode_runs`. The default rule (hot water first) and dhw_min 0 move nothing, so no golden can move.
- RESULT: claim files and VERSION, manifest version and notes heading untouched (three-dot diff touches six files, none of them).
- RESULT: `tests/closures.json` gains one INERT-READS line for the new harness, earned by the new file. No budget file moved.
- RESULT: no new actuator refusal (step 16 n/a): leg lengths change, no write is skipped.
- RESULT: figures: the series table, the sweep totals and the fixture sha1 `157920d1909fa63b43c490d36526a117d959955f` re-derived at the head. The 165-check counts re-derived at the head (passing); the base-side `1 of 165 FAILED` is implied by m1 (the revert fails only the new check), not re-run separately.
- RESULT: owed red `tests / mutation` is answered under the body's `## Red checks` (predicted by `ci_predict.py`, mutation-autofix pins the killed CLAMP_DROP site); `tests / nightly-status` is outside the owed set.
- RESULT: CI at the head: `merge_train.py classify` read WAIT for 30 min (`WAIT c64b5535e4a861718c728cb8a3037eb36026848f pending: gate red: none`); still running at return: tests / closures, tests / coverage, tests / fast (3.14, 2/4), tests / mutation-pins (1) (ev/classify.txt, ev/checks.txt).
