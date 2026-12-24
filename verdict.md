Fix review: blocked c2efbac305ed47c78fba77291c5c512b1a5b9c77 no-hot-water-regression: on an install without hot water the Hot water page refuses an untouched save, over windows the install does not have

R12-SEAM-services-repairs-F, first review. Head `c2efbac305ed47c78fba77291c5c512b1a5b9c77`, merge base `7e94959af0a127d22db05755fe12af788637afbf`.

## Blocking

### B1. The overlap rule judges default hot-water windows on installs without hot water

Carry: R12-SEAM-services-repairs-F

`config_flow.py` `_hot_water_errors` ends in `_off_window_errors(submit, current)`. The submit is judged as posted. The page always shows the default schedule, `06:00-08:30, 17:00-22:00`, and an untouched save posts it. `_omit_unstored_defaults` drops that pair for an entry without hot water, but only later, in `_hot_water_finish`. So `save_overlap` compares "no windows" with the default ones, calls it a change, and refuses it against any stored off window inside those hours.

Driven through the real options step `async_step_hot_water`, posting the form's own prefilled values (reviewer's probe, not a finder's harness):

| install | posted windows | merge base | head |
|---|---|---|---|
| no hot water, never set; off 06:00-07:00; untouched | default | saved | refused, `dhw_windows_overlap_off` |
| no hot water, switch off; off 06:00-07:00; untouched | default | saved | refused |
| no hot water, switch off; off 06:00-07:00; idle minimum set to 31 | default | saved | refused |
| null: no hot water; off 02:00-03:00; untouched | default | saved | saved |
| null: no hot water; no off window; untouched | default | saved | saved |
| control: hot water on; off 06:00-07:00; own windows 09:00-10:00; untouched | 09:00-10:00 | saved | saved |

The user can only save the page by changing a schedule for a tank they do not have. A changed non-default schedule can also switch hot water on (`dhw_windows_save_updates`, #4433).

Perturbation: in a copy of the head, `_off_window_errors(_omit_unstored_defaults(submit, current), current)`. The three refused rows save, and the nulls and the control do not move. An install without hot water whose user types 06:30-08:00 is still refused, as it should be, because that save enables hot water. This shows the cause; the fix is the author's to choose.

The same row fails in `simulate_plan`: with `dhw_enabled` off and a stored off window 06:00-07:00, a call with `dhw_windows: 06:30-08:00` ran at the merge base and is refused at the head as `quiet_windows_overlap_hot_water`. `apply_schedule` drops the windows and `set_thermal_parameters` refuses them as having no tank, both the same as at the merge base.

The body's setup table says of "no hot water" that "no window is judged". That is false for these two writers. The tests cover this row for `apply_schedule`, and for calls that name only an off window. They do not cover the page, or a what-if that names hot-water windows. Owed: a check that drives the page's prefilled save without hot water, with the 02:00-03:00 null, and one for the what-if.

## Notes

### N1. A stale schedule on an install without hot water still refuses an off window

Carry: R12-SEAM-services-repairs-F

With `dhw_enabled` off and `dhw_windows` 06:30-08:00 still stored, all three services refuse an off window of 06:00-07:00. The merge base does the same, so this is not a regression, but it is the same false table row. `_hot_water_spec` asks whether hot water is enabled only when the windows are unset.

### N2. Body figures

Carry: dismissed: paperwork only, corrected with the next body

- The body gives the architecture score as `dS +0.0000 NULL`. Against the merge base I read `dS +0.0011 IMPROVES` (`coord_footprint` 2512 to 2510).
- The `closure.py select` line appears four times.
- The body does not mention the `dev/audit/config/scopes.json` change (`tools/release/**` moved between scopes). Only a commit subject does.

## What holds

Finders' harnesses, run by me at both ends; each file's sha1 matches the one the body quotes:

| finding | metric | merge base | head | control |
|---|---|---|---|---|
| D6-s6-03 | `notices_left`, 36 scenarios | 35 | 0 | the live arm clears at both, wherever it applies |
| D6-s6-07 | dialog against write, maximum 55 | says 60, writes 55 | says 55, writes 55 | maximum 70: says 60, writes 60 at both |
| D6-s11-04 | `english_placeholders` of 21 | 21 | 0 | its English null goes 0 to 21, a harness fault the body discloses; the check "D6-s11-04" covers an English install |
| D6-s11-06 | `accepted_overlaps` | 2 | 0 | `null_quiet_field_sent` 0 and `control_no_overlap_accepted` 2 at both |
| D6-s11-09, D6-s8-01 | `false_services` of 5 | 5 | 0 | `errored` 0 at both |

D10-s2-02, D1-s3-79 and D17-s3-05 have no finder's harness in the material I was given. I relied on the author's checks: green at the head, and for D10-s2-02 and D17-s3-05 red under the mutants below. I did not run their merge-base figures or mutate the D1-s3-79 lines.

Mutants, each in its own copy of the head and run against `tests/features_surface.py`. All nine are killed, by the checks named for that behaviour and no others: `setpoint_check.py:204`, `services.py:553` (the body's two), `issues.py:96`, `:98`, `:118`, `quiet_windows.py:744`, `services.py:1392`, `coordinator.py:3729`, `solve_gate.py:229`. I did not re-run the body's other unpinned sites.

Suites at the head, all passing: `features_surface.py` (898), `entities.py` (3294), `features_plan.py` (377), `guard_pins.py` (636), `block_duty.py` (285), `debug_collect.py` (201), `manual_plan.py` (174). `dst_checks.py` fails 8 of 161 here, and the same 8 at the merge base, under two timezones, so the diff does not cause them; I did not look for the cause. I did not run `features.py`, the gate or the mutation table. The seven new text keys are in all six languages and `strings.json`, with equal placeholders.

Ratchets: `tests/structure.py` passes at the head and on the tree merged with main at `b669484a`. The three re-recorded rows only go down: `class_excess_loc` 16306 to 16296, `max_class_loc` 7381 to 7362, `module_excess_loc` 21452 to 21450. The movement comes from code removed when hand-written notices moved to `issues.set_issue`. No budget is raised.

`VERSION`, the manifest, `RELEASE_NOTES.md` and `tests/golden/` are untouched, so no claim is owed or moved. I did not run `env_drift.py --all`. The new repair dialog and notice are text only, with no card or diagram change, so no visual check applies.

Main merges cleanly: `git merge-tree --write-tree` against `0ad00ad3c490ca5b405179bdf6f703acc335f069` exits 0. The ledger driver resolved `tests/structure_budgets.json` and `tests/closures.json`.

RESULT blocking=1 count
RESULT notes=2 count
RESULT mutants_killed=9 of 9
RESULT merges_cleanly=yes
