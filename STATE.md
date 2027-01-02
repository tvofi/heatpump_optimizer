# State of R13-SEAM-HOLD-LEDGER
Base: handoff-wip/r13-write-door-wip, last merged at 8f403f0679. Code: handoff-wip/r13-hold-ledger-wip.

## Shapes the groups after this one may rely on
- `off_restore.HOLDS`: the one table. Key -> name and the exits that give it back (`mode_off`, `unload` or `grace`, `plan_stale`, `cooling`, `stop`, `remove`).
- `off_restore.Hold(entity_id, before, fixed, written, owed_since)`: one per held entity. The arbiter's row is one hold per slot (`pump_arbiter.HOLD_KEYS[slot]`); there is no release function and no `night_before`.
- `off_restore.async_arm(hass, entry, config, key, before=None)` before a write, `await off_restore.landed(entry, key, value)` after one that landed.
- `off_restore.register_consumer(key, factory)`: `factory(config)` answers a `Restorer` with `entity_id` ("" unconfigured) and `ours` (this configuration commands the entity). A hold that is not ours is given back at setup and on every cycle until it lands.
- A hold whose slot names another entity moves to the slot that names its own, or waits in `left`.
- Unchanged: `ArbiterState.written`, `dropped`, `retry`, `misses`; `writing`, `in_flight`, `guarded`, `may_write`.

## Done
All nine findings. The live review's F1 to F11, the home reader's rename finding and the six carries of the roster are in or answered, each with a check that fails before it. The finders' harnesses, the null control and the class counts were rerun after the last merge of the base.
## Next
The pins, the scoped gate, the last two commits (everything, then coordinator.py alone), the handoff.
## Ruled out
- The config entry's or the store's own version step for the migration: it needs the entry's options and the arbiter's store.
- Refusing the write to a new entity until the old one took its value back: a device deleted for good would block it for ever.
- A last value written for a migrated hold: v12.0.0's record may be older than the pump.
