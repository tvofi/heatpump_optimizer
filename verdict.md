Fix review: merge aae53e532b582dd033d663b92481ad5bc50d204c

pending-ci: gate

Read as a delta from 3d236d71863c (`probe/pre-4915-3d236d71-local`). It is one line in `tests/closures.json`: the closure of `tests/features_model.py` gains `strings.json`. The entry is true: that script opens the file at line 9241. No other file changes, so the verdicts at a0fcecb38675, 484125722f45 and 3d236d71863c stand for the rest of the batch.

## Notes

- Note: no mutation pin is in this head. Carry: dismissed: owed by the mutation lane
- Note: not run by me: the whole suites, the mutation sites and the gate. Carry: dismissed: owed by the cloud test, see `pending-ci`
