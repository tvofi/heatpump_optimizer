# State of R13-SEAM-HOLD-LEDGER
Base: handoff-wip/r13-write-door-wip at 9ee7ed67e6. Code: handoff-wip/r13-hold-ledger-wip.

## Shapes the groups after this one may rely on
- `off_restore.HOLDS`: the one table. Key -> name and the exits that give it back (`mode_off`, `unload` or `grace`, `plan_stale`, `cooling`, `stop`, `remove`).
- `off_restore.Hold(entity_id, before, written, ...)`: one per held entity. The arbiter's row is one hold per slot (`pump_arbiter.HOLD_KEYS[slot]`); there is no release function and no `night_before`.
- `off_restore.async_arm(hass, entry, config, key, value, before=None)`: `value` is what the write sends.
- `off_restore.register_consumer(key, factory)`: `factory(config)` answers a `Restorer` with `entity_id` ("" unconfigured) and `ours` (this configuration commands the entity). A hold that is not ours is given back at setup and on every cycle until it lands.
- Unchanged: `ArbiterState.written`, `dropped`, `retry`, `misses`; `writing`, `in_flight`, `guarded`, `may_write`.

## Done
Finders' harnesses at the base reproduce: left_live 8, left_gone 14, sibling_left 27, retry_left 2, stranded_cycles 24, stranded_off_cycles 24, f71 2 and 2, f74 1, f76 0 of 1.
## Next
The ledger, the migration from v12.0.0, the tests.
## Ruled out
- The config entry's or the store's own version step for the migration: it needs the entry's options and the arbiter's store.
- Refusing the write to a new entity until the old one took its value back: a device deleted for good would block it for ever.
