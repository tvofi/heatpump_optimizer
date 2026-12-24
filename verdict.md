Fix review: merge e7e0fafda0edc98507a7be725b9cda82787774cb

pending-ci: gate

One commit on batch B (f452357c7f3f), in `dev/audit/config/scopes.json` only. It lands after batch B. It merges with main 2b1b3b2912 without a conflict.

D5's seat s4 gives `r*.py` of the package to s5 and `l*.py` to s9.

- **Each file keeps exactly one seat.** The moved files are the 13 modules whose names begin with r or l. s5 names `r*.py`. s9 takes everything no other seat names, and no other seat names `l*.py`. Both seats run the steps s4 runs, M1 to M4.
- **No cap changes.** `check_scopes.py`, run by me at this head: passed.

| seat | batch B | here | room under 4500 |
|---|---|---|---|
| s4 | 4486 | 4041 | 459 |
| s5 | 3925 | 4153 | 347 |
| s9 | 3981 | 4198 | 302 |

  Every other D5 seat reads the same as at batch B.
- **It meets what follows.** money-settlement, nzone-solver and modes-F do not touch this file. Most of the text they add is in modules of s4 and, for `ledger.py`, of s9.

## Notes, not blocking

- s7 stays at 4472 with 28 units left. It holds `tests/features.py` alone, so moving whole files cannot help it, as the body says. A change that rewords comments there can still meet the cap.
  Carry: dismissed: the file is frozen in lines and the check refuses an overrun by name

## Not run by me

The self-test of the scope check, `tests/entities.py` and the gate.
