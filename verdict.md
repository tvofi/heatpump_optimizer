Fix review: blocked b1e996e644d5d25321f39feda83bfb86065e6ae1 test-regression: a policy or notice change selects tests/entities.py again in the closures job, so the two checks 7c9b851d repaired go red

The change from 7c9b851d (signed: `probe/rev-4924-bb0112c4`): one commit, `tests/closure.py` and `tests/closures.json`.

## The block

`closure.affected`, the calls the two checks of tests/entities.py make:

| changed files | 7c9b851d | b1e996e6 | b1e996e6 with the cure |
|---|---|---|---|
| gate-scoping.md, SECURITY.md, NOTICE | skip | scoped | skip |
| decision 0011, a handoff note | skip | scoped | skip |

Both checks want "skip". It is the fault of 33c99700 again. The two files left `INERT` and joined the closure of tests/entities.py, but they are still in that script's `inert_reads`. An `inert_reads` entry that is not itself named in `INERT` counts for its whole directory, so 7 more of the 107 sampled files, among them a new file in `dev/governance/config/`, select tests/entities.py.

Cure, measured: remove `dev/audit/config/bugclasses.json` and `dev/governance/config/policy_known_bad.json` from `inert_reads["tests/entities.py"]`. Then the only differences from 7c9b851d over the 107 files are the two files themselves, which is the intent.
Carry: R12-CLASS-CLOSE-GOV

## The rest is right

- The four closure entries stand, and no file is both INERT and in a closure.
- `closure.select` over 444 files differs from 7c9b851d in the two files only: each now selects tests/entities.py, where before a change to it selected nothing.
- The head merges with main without a conflict.

## Not run

tests/entities.py, `closure.py --self-test` and the closures job at this head.
