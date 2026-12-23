Fix review: merge 906abf5d391d4b96ff899309f6d0cc76fe320d39

bus-nonce: 3fb4027cd269bcb2b768fee6ed33c54d

Confirms, at the same head, the merge verdict on `probe/pre-4873-906abf5d-local`. Another reviewer wrote it. I read it, checked that the head is live and has not moved, and read GitHub's checks and the cloud test. I re-ran none of its measurements.

## GitHub at this head

Read at 2026-12-23T22:00Z: 36 check runs succeeded, `gate` and `tests / closures` among them, 18 were skipped, none failed and none is unfinished.

## The cloud test

Batch 988c80f81bb7, which contains this head (full mode, every script):

- Parts b, c, d, f (closures), g and h: PASS.
- Part a: its record reads FAIL. The one red is `tests/stress.py`, one CPU budget in one scenario (410x against 387x). Run again alone it passed 136 of 136 checks, at 0.9390x of its same-host baseline. This pull request changes no `custom_components/` file.
- Part e: no result yet.

## Against main

The head merges cleanly with main at b91f022aa323, and with #4830 at fc812189c61a. Both ledgers it edits, `bugclasses.json` and `class_ratchet.json`, are valid JSON in both merged trees, and with #4830 no class is left without `reads`.

## Notes

- Note: protocol-residue: two shapes are lost, a store into a `__dict__` that a property returns, and a class with `__getattr__` whose attribute is assigned only outside `__init__`. The earlier verdict reads both as inside the residue the docstring names. Carry: #3764
- Note: the earlier verdict's note that this branch lacks main's repair of the `N-swallowed-failure` record is settled: `gate` is green at this head. Carry: dismissed: settled by the green gate
- Note: the stale-body note is settled too: the body now names this head and the 96 shapes. Carry: dismissed: corrected in the body
