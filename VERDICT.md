Fix review: merge 33c99700d5764e059b58e93a7dda4eccb2647d99

bus-nonce: fdf90a29a0fd69be422c425c76fe3096
pending-ci: gate

The change from e29a4143 (signed verdict: `probe/rev-4924-09a1fe99`) to this head: one commit, three added lines in `tests/closures.json`. The earlier verdicts stand for the rest. The head merges with main 659aa761 without a conflict.

## The three entries

The closures check on Linux at e29a4143 (`ciproxy/4924-e29a4143-cl`) was red on exactly three missing `inert_reads` entries. These three were added, no more and no fewer:

- `tests/class_ratchet.py`: `dev/audit/rca/r12-friction-keys/posted_verdicts.py`
- `tests/entities.py`: `dev/audit/config/bugclasses.json`
- `tests/entities.py`: `dev/governance/config/policy_known_bad.json`

Compared as data: every other key of the file is equal, nothing was removed, both lists are still sorted and hold nothing twice, and the three files exist at this head.

## Findings

None.

## Not run

The closures check at this head. It was red at e29a4143 on these three alone, and its other step (`closure-no-copies`) passed there. No other test was run for this change.

## Still owed before the merge

- `tests / closures` green at this head. It also settles the 11092 inert reads from 99585f95.
  Carry: R12-CLASS-CLOSE-GOV
- `governance / instrument-self-tests` at this head, or its result at e29a4143. It covers the steps in `ev/owed-steps.txt`.
- `r12_refusal_reach.py` in full as root on Linux.

## Red checks, read just before signing

- `gate`: red because run 51857628833 at this head was still being judged.
- `tests / nightly-status`: red, as at e29a4143; it repeats the last scheduled run's result.
- CodeQL: green. `tests / closures`, `governance / instrument-self-tests` and nine others were still running.

## Owner approval

The three policy changes the body lists, and the code-owned workflow and `tools/ci/` files, need the owner's approving review at this head.
Carry: dismissed: a condition of the merge, not of the code
