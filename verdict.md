Fix review: merge 7c9b851d86a3c764b2b44f85272e6134d5fb1b69
pending-ci: gate

The change from 33c99700 (signed verdict: `probe/rev-4924-fdf90a29`) to this head: one commit, three added lines in `tests/closure.py`, one of them code. It names `dev/governance/config/policy_known_bad.json` in `INERT`. The earlier verdicts stand for the rest. The head merges with main without a conflict.

## Why it is needed

My verdict at 33c99700 read the three new `inert_reads` entries as data and did not ask what they select. The entry for this file made its whole directory and `dev/governance/` select `tests/entities.py` in the closures job, so two checks of `tests/entities.py` went red.

`closure.affected`, run at three heads:

| changed files | e29a4143 | 33c99700 | this head |
|---|---|---|---|
| gate-scoping.md, SECURITY.md, NOTICE (first check) | skip | scoped | skip |
| decision 0011, a handoff note (second check) | skip | scoped | skip |
| policy_known_bad.json itself | skip | scoped, entities.py | scoped, entities.py |

Over 107 files (every file in `dev/governance/config/`, else one per directory of `dev/` and `docs/`), the only difference between e29a4143 and this head is the last row.

## The two questions

- Does the exact name hide another reader? No. The file was already INERT through `dev/governance/`, so its class does not change. `tests/entities.py` is the only script recorded as reading it. I gave the check a made-up recording in which `tests/layout.py` reads it without being listed: it is still refused by name, as at 33c99700. No file is both INERT and in a closure. `closure.select` gives the same answer at both heads for 444 files in `dev/governance/`, `dev/audit/config/` and `dev/audit/rca/`.
- Are the two checks unchanged? Yes. `tests/entities.py` is byte for byte the same as at 33c99700 and at e29a4143.

## Findings

None.

## Not run

`tests/entities.py`, `prepr.sh --self-test` and the closures check at this head. I ran the calls the two checks make, not the script.

## Still owed before the merge

- `tests / closures`, `tests/entities.py` and `governance / instrument-self-tests` (with `prepr.sh --self-test`) green at this head. The self-tests cover the steps in `ev/owed-steps.txt`; closures also settles the 11092 inert reads from 99585f95.
  Carry: R12-CLASS-CLOSE-GOV
- `r12_refusal_reach.py` in full as root on Linux.

## Owner approval

The three policy changes the body lists, and the code-owned workflow and `tools/ci/` files, need the owner's approving review at this head.
Carry: dismissed: a condition of the merge, not of the code
