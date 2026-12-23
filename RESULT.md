# name-red-4842 measurement

Merge under test: 0cef5d1fad7bce355aee96e1306a54a9d80546cc on detached origin/main worktree (merge 0c63f79).
Command: PYTHONPATH=tests/hastub python3 tests/features.py, run alone, whole each time.

## Whole runs at the merge
### run1b
exit=1
Lines in log: 7922
FAIL lines:
2851:  FAIL the HASTUB_TZ subprocess suite passed  [eased(_kt_lease_inp, _kt_l_au, "dhw", _kt_l_au_now)

### run2
exit=1
Lines in log: 7922
FAIL lines:
2851:  FAIL the HASTUB_TZ subprocess suite passed  [eased(_kt_lease_inp, _kt_l_au, "dhw", _kt_l_au_now)

### run3
exit=1
Lines in log: 7922
FAIL lines:
2851:  FAIL the HASTUB_TZ subprocess suite passed  [eased(_kt_lease_inp, _kt_l_au, "dhw", _kt_l_au_now)

## Plain origin/main (without the #4842 merge), whole run
exit=0
Lines in log: 7938
FAIL lines:
  (none)

Note: an earlier first run was killed by a 900 s wrapper timeout (exit 124) and is not counted.
