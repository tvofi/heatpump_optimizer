Fix review: merge 9cd84063b9e1374a75d9b33ff33722224c736f11
pending-ci: gate

The change from 7c9b851d (signed: `probe/rev-4924-bb0112c4`): one commit, `tests/closure.py` and `tests/closures.json`. The earlier verdicts stand for the rest. The head merges with main without a conflict.

## The block at b1e996e6: resolved

`probe/pre-4924-b1e996e6-local` blocked the first form of this commit. The two files are now out of `inert_reads["tests/entities.py"]`. `closure.affected` reads "skip" again for both calls the two checks of tests/entities.py make (gate-scoping.md, SECURITY.md and NOTICE; decision 0011 and a handoff note).

## What the commit does

- Four reads that the closures job recorded join the closures: `bugclasses.json`, `policy_known_bad.json` and `claims.py` for tests/entities.py, `plan_rows.py` for tests/features_cycle.py.
- The two config files leave `INERT` through `INERT_EXCEPT`, the existing route. The name added to `INERT` at 7c9b851d is gone. No file is both INERT and in a closure.
- `closure.select` over 444 files differs from 7c9b851d in those two files only: a change to one now selects tests/entities.py, where it selected nothing before.
- `closure.affected` over 107 files gives the same case and the same scripts as 7c9b851d for every file.
- A made-up recording in which another script reads `policy_known_bad.json` unlisted is still refused.

## Findings

None.

## Not run

tests/entities.py, `closure.py`'s self-test and its check against the recordings; the author reports the last two green.

## Still owed before the merge

- `tests / closures`, tests/entities.py and `governance / instrument-self-tests` green at this head.
  Carry: R12-CLASS-CLOSE-GOV
- `r12_refusal_reach.py` once more as root on Linux, with `tools/audit/seat/ci_priority.py`. It does not hold the merge.
  Carry: R12-CLASS-CLOSE-GOV
- The owner's approving review at this head for the policy and code-owned files.
  Carry: dismissed: a condition of the merge, not of the code
