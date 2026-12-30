Fix review: changes needed 36ae0e8c423f4a55ff16ad208d3355561f0e00c8

The verdict covers the whole head: the difference `e1c44daaab8359cb07bae88178453401a8c0e618..36ae0e8c423f4a55ff16ad208d3355561f0e00c8` was read here, the rest is approved by f72a15060f09763e6e05a1d6a39af5c99fd80abb. One finding blocks. The rest of the difference holds.

## Blocking

**1. A sensor slot stored as a list or a dict now fails every update cycle.** `arbiter_inputs` (`coordinator.py`) builds the key with `self.hass.states.get(ctx._config.get(key) or "")`. The state machine looks the argument up in a dict, so a list or a dict raises `TypeError` (unhashable). `InputReader._begin` (`inputs.py`) refuses exactly this, with the comment "A slot an earlier release stored as a list or a dict names no entity (D1-s2-05): read as unset, it no longer raises out of every cycle as a state-machine key". The new lookup runs before the reader and so goes round that guard. `stored_repairs` (`entry_config.py`) repairs choices and defaulted numbers, not entity slots, so by reading, such a value reaches the coordinator; that load path was not run here.

Measured with one stored slot set to a list, one real `_async_update_data` on the `winter/1z/dhw` scenario of `tests/cycle_lane.py`:

| slot | e1c44daaab | 36ae0e8c42 |
|---|---|---|
| none (null control) | completes | completes |
| outdoor temperature | completes | `UpdateFailed`: cannot use 'list' as a dict key |
| hot water temperature | completes | `UpdateFailed`: cannot use 'list' as a dict key |

`arbiter_inputs()` alone: list and dict raise in each of the four slots at the head (8 of 8), and none raises at e1c44daaab (0 of 8). An integer raises at neither.

Repair that was tried: look up only a string, `[self.hass.states.get(eid) if isinstance(eid := ctx._config.get(key), str) else None for key in LIVE_KEYS]`. With it all 8 pass, `tests/guard_pins.py` passes and `tests/cycle_lane.py` passes with the same call counts. `tests/structure.py` and `tests/typing_ruler.py` were not run on the repair. It owes a pin: a list in one of the four slots, then `arbiter_inputs()`; no present test covers it, which is why the suite is green at this head.
Carry: r12-m2-three-reds

## Notes, not blocking

**2. `combi` in the key has no pin.** With `combi` taken out of the key, `tests/guard_pins.py` still passes. The key part itself is right.
Carry: r12-m2-three-reds

**3. A stale sensor that reports the same value again is seen up to one minute later.** Home Assistant then edits `last_reported` on the same state object, which the key cannot see. Measured (hot water, stale then reported): e1c44daaab reads it at once; the head reads it when the minute turns.
Carry: dismissed: bounded by one minute, falls back to the cycle's own state meanwhile, and the docstring says age is judged by the minute

## What was tried

1. **Changes the key could miss.** Options (another entity, the watchdog's switch or scale) reload the entry and so give a new coordinator with an empty `LiveRead`; by reading. Home Assistant's `State` has no `__eq__`, so the key compares sensor states by identity and every new state object moves it. A sensor going stale with no new object is caught when the minute turns (pinned). A clock step of one hour backwards rebuilds the reading, equal to e1c44daaab. The cycle's state edited in place moves the key (pinned).
2. **Callers editing the state.** The state is now shared between calls, and is always a copy, never the cycle's own object. A search of the package found no caller that writes to `ArbiterInputs.state`, and none that compares it by identity.
3. **Lifetime.** `LiveRead` sits in `ArbiterState`, held in a `WeakKeyDictionary` by coordinator, so it goes with the coordinator. By reading; no unload was run.
4. **`live_state` against the code it replaces.** Equal in every field for all 2592 mixes of good, stale, unavailable, non-numeric, fault-code and missing readings over the four sensors, combi and separate. Control: with the combi rule off in `live_state` the comparison differs.
5. **Runs at the head.**

| run | result |
|---|---|
| `tests/cycle_lane.py` | 30 of 30 pass; `loop_calls` 11607 to 12203 |
| `tests/cycle_lane.py` at e1c44daaab | fails `loop_calls` in all five scenarios, 13311 to 13871 |
| `tests/guard_pins.py` | 1092 of 1092 pass |
| `tests/features_actuation.py` | 739 of 739 pass |
| `tests/typing_ruler.py --mypy` | 9 of 9 pass, mypy 2.4.1 |

A first typing run, in an environment without the pinned mypy, refused to measure; the row above is the run with the pins.

Guard taken out, `tests/guard_pins.py` each time:

| change | pins |
|---|---|
| always rebuild | fail (1) |
| never rebuild | fail (1) |
| minute out of the key | fail (1) |
| cycle state's values out of the key | fail (1) |
| sensor states out of the key | fail (1) |
| `combi` out of the key | pass, see note 2 |
