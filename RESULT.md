# ciproxy-disinfection-57c-nocap: result

Decision: whether the hot water missed inside use windows on the 57 C pump is caused by the pump's limit or by the test house.

## Setup

- harness tree H: 2c4d51f60e0283d16a77a14e8c31b80d39da5e40, harness patched with the brief's script (PATCHED; copy in harness/disinfection_cycle.patched.py)
- arm tree T: v11.2.0, ab7f45c2ad693af71ac60614e56cfc76a5e91581, plain pump (harness kind "taps", no "cap57"), heat_pump_max_outlet_temp unset
- command, per seed: `HPO_SEED=<s> PYTHONPATH=tests/hastub python3 dev/audit/harnesses/disinfection_cycle.py --tree <T> --hours 168 --only "disinfection off" --jobs 2`
- seeds: 0 and 1. Note: the patch applies the perturbation only when HPO_SEED is nonzero (`if seed:`), so the seed 0 draw is the unperturbed harness; seed 1 is perturbed.
- outlet_read = null (unset) in all 4 rows. Not 57.0. Named here as the brief requires.
- windows used: 06:00-08:30, 17:00-22:00
- disinfection off in every row. No disinfection-on rows were run.
- no ERR in any row. Each log holds exactly two rows (the two houses) and no traceback (stderr was captured into the log). The script did not record each run's exit code separately, so rc 0 is inferred from the logs, not captured.
- python 3.14.7, numpy 2.5.5, the box's own interpreter. The canonical CI environment from ci.yml was not reproduced here.
- The brief's `/tmp/p57.py` was run from the scratchpad copy; content unchanged.

## missed_in and missed_out per house over the two draws, beside the v11.2.0 rows of 239c56e227 (57 C, disinfection off)

Hours in the harness's unit. Columns: this run (unset, plain pump) | 239c56e227 v11.2.0 at 57.

| house | seed | missed_in unset | missed_in @57 | missed_out unset | missed_out @57 |
|---|---|---|---|---|---|
| taps | 0 | 0.761 | 0.998 | 19.485 | 12.971 |
| taps | 1 | 0.727 | 0.660 | 18.419 | 9.945 |
| taps, house with room to spare | 0 | 6.482 | 2.112 | 42.443 | 28.901 |
| taps, house with room to spare | 1 | 5.869 | 2.437 | 40.697 | 26.280 |

Mean over the two draws:

| house | missed_in unset [mean] | missed_in @57 [mean] | missed_out unset [mean] | missed_out @57 [mean] |
|---|---|---|---|---|
| taps | 0.744 | 0.829 | 18.952 | 11.458 |
| taps, house with room to spare | 6.176 | 2.275 | 41.570 | 27.591 |

## Per row

Columns: water_short (hours), water_short_days (the harness prints per-day values over 7 days; the list is given as printed, and every day is nonzero in all four rows), tank_starts, pump_starts, bill (price-weighted running hours at equal power, not money), peak (store temperature reached, C).

| house | seed | outlet | water_short | water_short_days (as printed) | tank_starts | pump_starts | bill | peak |
|---|---|---|---|---|---|---|---|---|
| taps | 0 | unset | 20.58 | [4.4, 5.4, 0.9, 1.1, 1.0, 4.7, 2.9] | 103 | 33 | 127.38 | 56.8 |
| taps | 1 | unset | 19.45 | [5.2, 1.3, 0.8, 0.4, 2.9, 2.5, 6.4] | 101 | 34 | 127.691 | 57.1 |
| taps, house with room to spare | 0 | unset | 49.56 | [3.5, 5.4, 2.4, 8.8, 11.4, 7.3, 10.8] | 102 | 126 | 74.645 | 54.5 |
| taps, house with room to spare | 1 | unset | 47.16 | [2.1, 7.9, 3.2, 8.2, 7.4, 7.8, 10.6] | 102 | 129 | 75.066 | 55.2 |

Comparison rows from 239c56e227 (v11.2.0 at 57, disinfection off), water_short_days given there as a count of nonzero days out of 7:

| house | seed | water_short | water_short_days (count) | tank_starts | pump_starts | bill | peak |
|---|---|---|---|---|---|---|---|
| taps | 0 | 14.24 | 7 | 122 | 39 | 127.404 | 57.0 |
| taps | 1 | 10.79 | 7 | 122 | 32 | 128.563 | 57.0 |
| taps, house with room to spare | 0 | 31.40 | 7 | 105 | 131 | 76.579 | 56.3 |
| taps, house with room to spare | 1 | 29.07 | 7 | 100 | 125 | 76.189 | 56.0 |

## Windows, commit, versions

- windows: 06:00-08:30, 17:00-22:00
- harness H: 2c4d51f60e0283d16a77a14e8c31b80d39da5e40; arm T: ab7f45c2ad693af71ac60614e56cfc76a5e91581
- python 3.14.7, numpy 2.5.5

## Files

- logs/v1120-seed0.log, logs/v1120-seed1.log: the raw run output
- harness/disinfection_cycle.patched.py: the harness after the patch

Judge nothing: the numbers are given as the runs printed them.

VERDICT: PASS
