Fix review: merge ae0c5f19093cd65c19e4887262a3099140c87f99

pending-ci: gate

Batch B, read as a delta: everything from 4623d0edbece451292d3d31bd79af3880a78a15b, which holds my earlier merge verdict, to this head. Nothing blocks on code, tests or harness.

## What the delta holds

- Four merges of batch A's line. None has a hand resolution.
- `series_error` in `price_model.py` takes an owner and passes it on; `price_entity_error` and `validate_entity_selection` pass `hass`. No caller is left without it, and no test calls `series_error` on its own.
- Five closure entries, all additions.
- `enumerate.py` reads an `endswith` that takes a tuple, with a self-test arm of its own.
- Twelve kill pins. Each equals the entry in the mutation record of a0fcecb3, shards 3 and 4, in anchor, killing script, old line and reason: 12 of 12.

## The shared latch

The form and the coordinator do not share a latch. Every coordinator read passes the config entry as owner, so its latch is per entry. The latch on `hass` is used by the form checks alone. A clean series read in a form therefore cannot clear or silence a warning of the running plan. What the forms do share is one key for all entities and both forms: a second faulty entity tried while the first one's warning is held is refused in the form as before, and only its log line is left out. That is acceptable, because the form itself shows the error.

## Not run here

The gate, `tests/entities.py`, `structure.py`, `closure.py check`, the class ratchet and the mutants.

## Notes

- Note: the hand-over text says the form shares the latch with the coordinator's readers. The code does not do that; the text should not go into a pull request body as it stands. Carry: dismissed: told to the author
