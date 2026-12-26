# RCA: recurring friction `features-freeze` (a seat-written key)

Date: 2026-12-25. Round 11 counted the key at 3 pull requests and 3 entries
(`dev/audit/rca/r11-friction-families/stats-A.txt`): #4126, #4216, #4221.

## 1. The entries, three causes

- **#4126:** a brief asked for pins in `tests/features.py`, which the freeze forbids to grow. `prepr.sh` read
  the head clean, and `tests/entities.py` refused it about 15 minutes into its run.
- **#4216:** `features_freeze.py --record` would have dropped a stale span id from the manifest, which is a
  raise, so the diff edited `lines` alone.
- **#4221:** a null control in `tests/entities.py` assumed the live file sits within one line of its cap.

#4359 met the first cause again and filed it under `gate-scoping.md`.

## 2. Cause and state

The first is state **(c)**: the check exists and refuses correctly, in the slowest place that could. The other
two are properties of one manifest and one control, met once each.

## 3. Cost test

- The defect: 2 pull requests, 15 min by #4126's account and about 45 min by #4359's.
- Running `features_freeze.tree_refusals()` in `prepr.sh` took 33.6 s of CPU here
  (`time python3 -I -c '... print(features_freeze.tree_refusals())'`, 67 s of wall on a loaded host). Two
  bodies call it under a second; that did not reproduce. At one run per reviewer dispatch, 28.7 a release cycle
  (`R11-FRICTION-RED-AT-REVIEW.md`), it is 16 min a cycle, against 60 min over the 54 cycles of round 11.

It fails.

## 4. Countermeasure

**Recorded refusal**, on those numbers. A run limited to diffs that touch `tests/features.py` was not measured.
The key cannot return: since `a19c1a0304` (2026-12-18, #3766) `checkPrBody` refuses a friction id that names no
policy file.
