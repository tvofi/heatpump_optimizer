Fix review: merge 0dd25df493cfeddc77f0f9a4dae345c644d02ff3

bus-nonce: 31d009fd9d5115bc6d9dd0b0bcebcaf6

Confirms, at the same head, the merge verdict on `probe/pre-4856-0dd25df4-local`. Another reviewer wrote it. I read it, checked that the head is live and has not moved, and read GitHub's checks and the cloud test. I re-ran none of its measurements.

## GitHub at this head

Read at 2026-12-23T21:08Z: 37 check runs succeeded, `gate` and `tests / closures` among them, 18 were skipped, none failed and none is unfinished.

## The cloud test

Batch e62f56bbf76f, which contains this head (full mode, every script):

- Parts a, b, c, g and h: PASS.
- Parts e and i, run again as one joined part (e2): PASS, all 135 gated steps plus launch and unread. This replaces their two FAIL records, which came from splitting the replay.
- Part d: PASS (9146feeb).
- Part f: closures: not measured at the batch, both halves of part f running. GitHub's closures job passed at this exact head. An under-scope found for this head withdraws this verdict.

The head merges cleanly with main at 01d958b47377.

The last posted verdict blocked e5c4b6983888. All three of its findings are resolved at this head by the earlier verdict's own runs. It left `tests/entities.py` to the cloud test; part b ran it and passed.

## Notes

- Note: self-tests-outside-ci: no CI lane runs these harnesses' self-tests. Carry: dismissed: a D6 finder runs the self-test before using the harness, and a crash there is loud
