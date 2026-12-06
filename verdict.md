Design review: revise ab54bcc5cfacba8c7e17cd202cd1f7747bc71ba8 harness

Reviewed design.md at ab54bcc5cfacba8c7e17cd202cd1f7747bc71ba8 against base 8a9c9a5e54b9a42fcc70d0baab4f765bfbeaee3a, detached worktree, nothing rerun.

## Revise point (1)

1. harness: design.md:48, site coordinator.py:9584 GUARD_OFF (`_entity_state`, `if not entity_id: return None, {}`) is ruled **E** using the test fake (`tests/harness.py:119` `FakeStates.get`, which returns None for any key), not Home Assistant. HA's `StateMachine.get` is `self._states_data.get(entity_id) or self._states_data.get(entity_id.lower())` (homeassistant 2025.6.0 `homeassistant/core.py:2150`, read from the wheel). So under the mutant, `hass.states.get(None)` raises `AttributeError: 'NoneType' object has no attribute 'lower'`. The one caller, `coordinator.py:9610` `_resolve_away`, passes `config.presence_entity`, which defaults to None (`away.py:70`, `entry_config.py:135` `away_presence_entity`). That means every install without a presence sensor raises out of `_resolve_away` on every cycle under the mutant. Observable behaviour separates the two, so the `equivalent` verdict is false. Fix wanted: reclassify 9584 GUARD_OFF as **K**. The killing check in `tests/guard_pins.py` drives `_entity_state(None)` (or `_resolve_away` with no presence entity) on a states stub that keeps HA's `get` contract (calls `.lower()` on its argument, or records and refuses a falsy id). It asserts `(None, {})` and no state-machine lookup. Add the D12 row "presence sensor absent" to design.md section 6 for this site. Then update section 4's projection to 43 killed / 53 in scope, 10 equivalent, 0 gap (52 sites, 9 equivalent after the 10187 edit). The fixer still reports measured figures.

## Checked and held

- Step 1, seam: one production line (`coordinator.py:10187` `_contract_comparison`). `costs` is seeded with `hourly_spot` only, and both other entries are added under `kwh > 0`. So `len(costs) > 1` implies `kwh > 0`, and deleting the conjunct changes no behaviour. No new write path. Tests go to `tests/guard_pins.py`, the existing survivor-pin driver.
- Step 2, shape: every changed line comes from the brief's site list. The 10187 edit is argued and is behaviour-identical.
- Step 3, class: the section 1 enumerator covers all 53 sites. Equivalences spot-checked at base and held: 2497, 7232 (every padded series is sliced `[:n_steps]`, including `humidity` in `ForecastArrays`), 8771, 8897 (damp is a multiple of 2^-53 near 1e-9), 9666 (`_weather_forecast` is only ever assigned a list, `coordinator.py:3697/6835/6862`), 9931 (`dhw_temp_trajectory` is always a list, `optimizer.py:2681/4082`), 9966. 5119 and 8914 were read and are plausible; the fixer re-proves them site by site.
- Step 5, siblings: design/R11-OWNER-EXTHEAT-OVERRIDE leaves `_external_heat_override` unchanged (its design.md:57). No in-flight design claims `_contract_comparison` or `_entity_state`.
- Step 6, cost: tests plus one line fit one PR.

## Notes for the fixer (carries)

- design.md:50, 9931 reason text: the loop's bound is `0 < idx < len(trajectory)` (`coordinator.py:9935`), not "idx < 0". The verdict holds because `len([]) == 0` makes the range empty. Correct the reason in the survivor_triage row. Carry: R11-MUTPIN-coordinator (item 9931-reason)
- Equivalence reasons must be argued against Home Assistant's real `hass.states`/reader contracts, not `tests/harness.py` fakes. Re-check 8914's falsy-id path the same way: `inputs.py:1115` falls back to `config.get(key)` when `entity_id is None`. Carry: R11-MUTPIN-coordinator (item fake-vs-ha)

Carry: none outside scope (D12: no gap found beyond the presence-sensor-absent row above).
