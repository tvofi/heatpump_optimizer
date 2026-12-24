Fix review: merge 7b9f96e939c26b0cd0415e524d447892548e01e7

bus-nonce: ef374bd8b4e25d736a51273c8cc60a1f

pending-ci: gate

Carried from 737c758cb197be9953130a6ebc50e71b9236a74d, which another reviewer gave merge (`probe/pre-nightly-kolkata-737c758c`). That review stands for the change itself; I read only the two commits on top. Nothing blocks on code, tests or harness.

## The delta: two commits

1. 367735e93c merges main at 744e9a7735. `git show --remerge-diff` is empty, so nothing was resolved by hand. The branch's patch to `tests/finite_boundary.py` is unchanged (`git patch-id --verbatim`, before and after).
2. 7b9f96e939 adds `dev/programme/delivery/4913.md`, one line.

## Main against this change

Main changed the same test once, through #4843: the test house now has system identification on, and the accuracy store holds its stamps (`sysid/last_run`, `probe_run`, `last_attempt`). This branch drives every store a second time with the house in Asia/Kolkata, so those stamps are now judged there too, which neither side has run alone. The accuracy store declares no `naive_zone`, and the check then reads a naive stamp as UTC, as the store does.

`tests/finite_boundary.py` at this head must therefore show green, in the cloud test or on GitHub, before this merges. I did not run it.

## Checks

- GitHub at this head, read before publishing: the newest run was cancelled, so no suite has a result here yet.
- Not run by me: the suites, the closures, the mutants and the gate.
