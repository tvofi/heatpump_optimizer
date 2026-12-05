Fix review: merge 565149cf7c7b59fff31e9809fd419b544d868412

bus-nonce: 2c5877cc44380eab05f76ebbd5f7ddb7

## Round

Round 2, a delta review: `git diff 906ea2f3c48e77e3ce27dc8b7e92282b531a9695 565149cf7c7b59fff31e9809fd419b544d868412` touches only `tests/features_surface.py` (+146) and `tests/features_actuation.py` (+46). There is no production delta, so the scope does not widen (fix-review.md step 12). No pull request exists yet, so there is no review packet and no CI run at this head to read; `merge_train.py owed-reds` is recorded in `ev/owed-reds.txt`, and no check run exists to owe an answer.

## Prior block resolved

Review f1576f0f (review/4104) blocked 906ea2f3 as mutation-vacuous on five survivors. Each was applied alone at this head, both touched scripts were run, and the file was restored (driver `ev/mutants.py`, output `ev/mutants.txt`):

- RESULT dhw_schedule.py:183 `reason="invalid_minute"` -> `"invalid_hour"`: KILLED, "apply_schedule refuses dhw_windows '06:75-07:00' as windows_invalid_minute ..." got `('windows_invalid_hour', {'token': '06:75'})`.
- RESULT dhw_schedule.py:189 `token=token` -> `token=f"Invalid hour in '{token}'"`: KILLED by 4 checks (apply_schedule dhw_windows, set_thermal_parameters quiet_off_windows, simulate_plan quiet_silent_windows and dhw_windows), each failing on English text in `{token}`.
- RESULT quiet_windows.py:683 `("silent", ...)` -> `("hot_water", ...)`: KILLED, the silent-kind overlap check got `quiet_windows_overlap_hot_water`.
- RESULT quiet_windows.py:689 `format_day_selector([day])` -> `_DAY_NAMES[day]`: KILLED by both overlap checks (`{day}` read "Tuesday" and "Wednesday", not "Tu" and "We").
- RESULT services.py:490 `if error in WOOD_SLOT_ERRORS` -> `if False`: KILLED by both wood checks, which got `simulate_plan_failed` with `plan=True` (a real solve ran, so the failure is the key rule and not a missing plan).
- RESULT null: a comment-only edit on services.py:490 SURVIVED. The unmutated head reads `ALL 526 FEATURE CHECKS (surface) PASSED` and `ALL 102 FEATURE CHECKS (ACTUATION SEAM) PASSED` (`ev/surface-head.txt`, `ev/actuation-head.txt`).

Each kill fails on the mutated rule's own key or placeholder value, the reason the body states.

## Evidence

- RESULT vacuous_probe.py (proto/vacuous-probe) at this head, base 7eec6bb935: `VACUOUS-PROBE: PASS -- 8 changed production file(s); rule A 0, B 0, C 0 (19 line revert(s), 0 hand-owed)` (`ev/vacuous-probe.txt`).
- RESULT fix reverted: with `custom_components/` restored to the merge base under this head's tests, `tests/features_surface.py` exits 1 at import (`ImportError: cannot import name 'WOOD_SLOT_ERRORS'`), so no new check passes with the fix reverted (`ev/reverted-fix-surface.txt`). The per-line reverts are the probe's rule C, above.
- RESULT kernels: `cloud-setup.sh --kernels python3 tests/features_surface.py` reads `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (`ev/kernels-surface.txt`). The wood rows run a real solve, so the kernel sweep covers them.
- RESULT `git merge-tree --write-tree origin/main 565149cf7c7b59fff31e9809fd419b544d868412` exit 0 at origin/main 004f30d3f57ac9e9c82076b3eeba6d30821c2e62 (`ev/merge-tree.txt`).
- RESULT VERSION, manifest, RELEASE_NOTES.md and tests/golden/ are untouched against merge base 7eec6bb935 (`ev/untouched.txt` is empty above its footer), so no golden moved and no claim is owed.
- RESULT D12: the body's matrix lists the delta's rows: the silent and hot-water overlap kinds, the 6 hot-water window reasons, the quiet-window refusal through 3 services, the wood fuel missing and 0 l rows, and the diagnose worker down through both the action and the button. Each is a check this head runs and passes. The mutants above move them. Buffer, mixing valve, emitters, zones, cooling and the control surface are not reached by any branch the diff edits.
- RESULT the body's head (`## Head`) is 565149cf7c7b59fff31e9809fd419b544d868412, the head measured here.
- The body's own Carry 4 (buffer named a tank, to R11-CLOSEOUT-CLEANUP) belongs to the fixer and was already routed. This delta does not change it.
