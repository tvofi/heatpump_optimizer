# RCA: recurring friction `carry-audit` (a seat-written key)

Date: 2026-12-25. Round 11 counted the key at 5 pull requests and 5 entries
(`dev/audit/rca/r11-friction-families/stats-A.txt`): #3728, #3889, #3892, #3914, #4041.

## 1. The entries, two causes

- **#3728, #3914, #4041:** `carry_audit.py`'s group pattern took upper-case ids only, so
  `Carry: R11-SEAM-learners`, a live group, read UNROUTED. `prepr.sh` listed the same ids as valid targets.
- **#3889, #3892:** a carry file is read at `origin/main` or the roster ref, so one that a pull request adds
  is not received until a roster landing. The seats proposed P-R11-CARRY-LINE-OWN-FILE for it.

## 2. Cause and state

- The pattern: **(c)**. The audit ran and gave the wrong answer, because it held its own copy of the
  group-id shape. Repaired on 2026-12-03 by `5e7288a6c1`: it now reads `roster_lib.GROUP_NAME`. At
  `771c3df737` `GROUP_TOK` matches `R11-SEAM-learners`, `R11-SEAM-actuation-writes` and
  `R11-D3-PINS-solver-p3`, and refuses `r11-seam`. #4041, merged on 2026-12-04, is the last entry to name it.
- The carry file: **(c)**, two entries, both from pull requests that land a roster. No entry of the round
  after 2026-11-25 names it.

## 3. Why the key cannot return

Since `a19c1a0304` (2026-12-18, #3766) `checkPrBody` refuses a friction id that names no policy file. The
count is of bodies merged before that.

## 4. Countermeasure

None further. The first cause is repaired at its source. The second is two entries in one day, below the bar
for a mechanism, and is recorded here rather than built.
