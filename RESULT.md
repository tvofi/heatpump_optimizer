Fix review: changes needed f7d6eeece8bff8b983dfed4678d42699336c720b

Base a5b4956115a9a399e00bf0a157b2f22779569653. Repairs (54.2) and (51.2) do what they claim. (33) leaves its fault in the path a metered house uses, (39) writes a higher hot-water set-point on some combi stores, and the head turns three required scripts red. All have small repairs.

**The branch moved during this review** to 65093fe1b9a0b1dabfd2a862e85faad79f1d7961. That commit respells the four live reads of finding 3 and rewrites the c33 test; no other product line changes. The verdict is for f7d6eeec. Findings 1, 2, 4 and 5 were run again on 65093fe1 with identical output, and `pump_arbiter.py` is unchanged there, so finding 3b stands too. `features_inputs.py` was run on it and is still red at the same check: a line ending in `r.ok_value` is no inline read of a named key either.

## Findings, worst first

1. **A combi store is still heated past its limit through the power-feedback loop (33).** `custom_components/heatpump_optimizer/pump_arbiter.py`, `_feedback_bounds`: `highs = [_heat_ceiling_c(inp.config)]` does not read `_combi_heat_stop_c`.
   - House: combi store on Control with a water set-point and a power meter. The option `space_setpoint_power_feedback` is on by default.
   - See it: `repro/r33.py`, limit 45 °C. The open-loop target is now 45.0, but the loop writes 46, 48, 50, 53 and 55 °C at supply readings of 45, 47, 49, 52 and 54.5. Base and head write the same. Through the coordinator (`repro/write.py`, stop 51 °C) a supply of 52 gives 55 °C on both trees.
   - Smallest repair: cap that first entry with the combi stop: `min(_heat_ceiling_c(inp.config), stop_c)` where `stop_c` is not None. Tried: all five writes become 45.0, and the case at 52 becomes 51. The new pins stay green. Add a pin on the loop.
   - Carry: R12-CLASS-CLOSE-PRODUCT

2. **On a combi store with two probes, the arbiter now writes a higher hot-water set-point than before (39).** `custom_components/heatpump_optimizer/coordinator.py:3231-3235`, `arbiter_inputs`. The cycle gives a combi store one level for both fields (`tank_memory.tank_levels`: the buffer probe, else the hot-water probe). The new line overwrites each field from its own sensor.
   - House: combi store with a hot-water probe and a buffer probe, and a hot-water set-point entity. A new fault, not on the base.
   - See it: `repro/write.py`, probes 48.5 and 22, a heating step: the set-point meant to ask for no charge is 22.0 on the base and 30.0 here. If the pump reads the cold part of the store, 30 can start the hot-water charge this set-point is there to hold off. Whether it starts depends on the pump's own probe, which was not modelled. With no sensor moved, the arbiter's state already differs from the cycle's (41.0 against 48.5, `repro/r39.py`).
   - The old fault also remains one step on: with only a buffer probe, a store that falls from 41 to 25 still shows 41 as hot water.
   - Smallest repair: where `combi_tank_active`, take one level (buffer, else hot water) and set both fields. Tried: 22.0 again, both cases above right, pins green.
   - Carry: R12-CLASS-CLOSE-PRODUCT

3a. **`tests/features_inputs.py` is red at this head and green on the base.** 1 of 405 checks fails: "census precondition: every coordinator ok_value line is ... an inline read of a census key". The new comprehension reads `rdr.read(k).ok_value`, a form the census cannot tie to a key and its age limit.
   - Smallest repair: write the four reads inline with their `CONF_` names, in a form and with keys the census covers. Do not loosen the census.
   - Carry: R12-CLASS-CLOSE-PRODUCT

3b. **`tests/features.py` stops with a traceback at this head** (return code 1) in the repair's own function: line 77479 calls `_flow_target` with a stand-in that has no `params`, and `pump_arbiter.py:811` reads `inp.params`. `_combi_heat_stop_c` does not exist on the base, so the repair causes it. Every check after that line did not run here, so their result is unknown.
   - Smallest repair: give that stand-in a `params`; then run the script to its end.
   - Carry: R12-CLASS-CLOSE-PRODUCT

3c. **`tests/entities.py` is red at this head**, 3 of 3497 checks. All three name lines of this diff or follow from one that does; the script was not run on the base.
   - "P2 owners: elapsed_seconds_owner": `wood_fuel.py:404` in `wood_slots_to_kw` takes elapsed seconds itself (repair 54.2). The null-control check beside it fails with it. `wood_fuel.py` is unchanged on 65093fe1, so this stands there. Smallest repair: take the overlap through the owner, `utc_elapsed_seconds`, which the same file already uses.
   - "every InputReader key is an options-flow entity field": `coordinator.py:3234` reads by the variable `k`. 65093fe1 names the keys there; `entities.py` was not run on it.
   - Carry: R12-CLASS-CLOSE-PRODUCT

4. **A restore cut off between two keys writes the first original twice (51.2).** `custom_components/heatpump_optimizer/off_restore.py`, `async_restore` saves once, after the last key.
   - House: any with two or more armed entities, when the process dies while a later entity has not answered. Same on the base, so not a regression.
   - See it: `repro/r51.py`, "cancelled": A is handed back at 35, B hangs, the process ends. A person sets A to 50. The next restore writes A to 35 again.
   - Smallest repair: save after each key that changed the armed set. Tried: A stays at 50, B is restored once.
   - Carry: R12-CLASS-CLOSE-PRODUCT

5. **The price bound drops true prices in currencies with small units (60 d).** `custom_components/heatpump_optimizer/scenario_offer.py`, `_MAX_LTS_PRICE = 1000.0`, per kWh in any currency.
   - House: tariffs around 1445 IDR/kWh or 2500 VND/kWh lose every back-filled hour. 1600 HUF/kWh, an extreme hour, is lost too. SEK, EUR, KRW 180, COP 900 and prices per MWh pass. (The tariff figures are the reviewer's examples, not looked up.) It affects the savings history only, never a write to the pump.
   - Smallest repair: a bound of 100000 still refuses the 1e6 spike the pin uses.
   - Carry: R12-CLASS-CLOSE-PRODUCT

6. **Three mutants survive the five new pins.** The return-water offset dropped in `_combi_heat_stop_c`, the outdoor sensor dropped from the live reads, and `.ok_value` replaced by `.value` (a stale reading would be used). Judged by the new pins only, so another script may kill them.
   - Smallest repair: one assertion each: a return target gives 40, outdoor moves, a stale tank reading keeps the cycle's value.
   - Carry: R12-CLASS-CLOSE-PRODUCT

7. Note: 120 kWh in one hour, a meter that rests at -0.01 kW and an outdoor -71.2 °C are dropped as well. The first concerns only very large plants; the last is outside the range the live reader accepts too.
   - Carry: dismissed: no supported house loses more than single hours of history

8. Note: on a disinfection step that also books space heat, the space set-point falls from a configured 65 to 45 °C. A held cycle runs as duty `dhw`, where the space set-point is the gate on both trees, so the cycle's heat does not depend on it.
   - Carry: dismissed: the cycle heats through hot water

## The questions asked

**Can (33) write higher or start a held pump?** No. 5760 combinations of duty, boost, unit, limit, weather, supply and ceiling were compared with and without the stop: none is higher. Idle stays at the gate (25 °C).

**Can (39)?** Yes, finding 2. Otherwise no wrong write was found: a stale, unavailable, absurd or NaN sensor falls back to the cycle's value, and one zone, two floors and Fahrenheit give the cycle's own state when nothing moved. The frost hold takes its outdoor reading from a separate path this diff does not touch. The cold-weather hand-back now follows a live colder room or outdoor reading and can act up to one cycle sooner, which is the purpose. External control and pause were read, not run.

**Can (51.2) lose the original over two restarts?** Not in the cases run. With B unavailable for two starts, its original stayed on disk and was written once on the third. **Can it write it twice?** Yes, finding 4. The race it targets is repaired: the base leaves the entry on disk and overwrites a person's 50 with 40 after a restart; here nothing is written.

**Do the bounds in (60 d) lose true values?** W against kW: no, Home Assistant hands these rows over already converted. Other currencies: yes, finding 5. Cold places: -52 °C passes; the limit is -70.

**54 item 12, off_restore scenarios 8 and 9, "not reproducible": disagree.** With their own tool (`tools/eff_switch.py` on `audit/r12-special-cases-a6`) both reproduce, alike on base and head: a person turned the switch off, and it ends on. Scenarios 2, 5 and 12 end the same way. The ruling that the power switch is on at stop may make that the wanted end, and it errs towards heat; then the reason to record is that ruling, not "not reproducible". Carry: R12-SIMPLIFY-P12

**4, the disinfection's retry in a cold spell, "by design": agree**, from reading only. With a probe a failed cycle is tried again after 24 h; one stopped by the pump's outlet limit waits a whole interval (`legionella._retry_hours`, `running_cycle.judge`). No cold-weather rule exists. The original report text was not found. Carry: dismissed: works as documented

## The combined tree

The big batch (820242c65b) removes `pump_heat_stop_c`, `combi_store_limited` and `dhw_everyday_max_c`. `pump_arbiter.py` merges without a conflict (only `tests/guard_pins.py` conflicts), and repair (33) then switches itself off in silence: it asks `getattr(inp.params, "combi_store_limited", False)`, the name is gone, and the stop is None where this head gives 45.0 (`repro/rcomb.py`). So the combined tree must state the stop in the batch's own terms: for `one_store`, one function on the parameters that says how hot space heat may charge the store, from the user's hot-water limit or the water the emitters need where that is higher, capped by the pump's outlet. The batch's `_one_store_limit` is not that function, as it caps only at the store's rating and the pump's outlet. The arbiter must read it as a plain attribute, not through `getattr` with a default, in the level map, the hold and the feedback loop. The c33 pin must be kept when the conflict is resolved and rewritten for `one_store`. If the batch means to let such a store be heated past the user's limit, that is the owner's decision and (33) must be removed openly.

## Red on the base, green here

| repair | base | head | null control |
|---|---|---|---|
| 33 | 55 (boost 65) at a limit of 45 | 45 | separate tank 55 and limit 60 gives 55, both trees |
| 39 | sensor moves are not seen | seen | nothing moved: same state, except finding 2 |
| 54.2 | 1.25, 3.0 and 2.0 times the wood's heat | 1.0; error 0 over 400 random slots | aligned hour 1.0, both trees |
| 51.2 | person's 50 overwritten with 40 | stays 50 | second restore writes nothing |
| 60 d | 50000 kWh, 999 °C and 1e6 kept | dropped | 3.5 kWh and 1.2 SEK kept, both trees |

Mutants: 12 run, 9 turn a new pin red, 3 survive (finding 6); the unmutated copy is green.

## Commands (PYTHONPATH=tests/hastub, one worktree per tree)

| command | return code |
|---|---|
| `python3 tests/guard_pins.py` | 0 |
| `python3 tests/features_actuation.py` | 0 |
| `python3 tests/features_dhw.py` | 0 |
| `python3 tests/features_inputs.py`, f7d6eeec; base; 65093fe1 | 1; 0; 1 |
| `python3 tests/features.py` | 1 (traceback) |
| `python3 tests/entities.py` | 1 (3 of 3497) |
| `python3 <repro>/r33.py`, `r39.py`, `r39b.py`, `write.py`, `r51.py`, `r5460.py` | 0 on base and head |
| `python3 <repro>/rcomb.py`, head and combined tree | 0, 0 |
| `python3 <repro>/mut.py` | 0 |
| `python3 <a6>/tools/eff_switch.py`, base and head | 0, 0, same output |
| `git merge-tree --write-tree f7d6eeec 820242c65b` | 1, `tests/guard_pins.py` |
| `git merge-tree --write-tree origin/main f7d6eeec`, main at 5f85c2f174 | 0 |

The scripts in `repro/` are the reviewer's own. `mut.py` expects the head's worktree beside it as `head`.

## Not covered

- `tests/features.py` after line 77479, on this head and on 65093fe1.
- The base was run only for `features_inputs.py`, not for the other five scripts.
- No plant simulation, so no measured store temperature, cost or comfort. Whether a low limit leaves a house cold that needs warmer water than the weather curve says was not tested.
- The smallest repairs were tried on a copy with the reproductions and the five pins, not with the whole suites.
- The combined tree was only probed for the stop; its suites were not run.
- `env_drift.py`, the structure ratchet and the red history of the branch's checks were not run or read here. VERSION, manifest, notes and golden files are untouched by the diff.
- The full D12 matrix of installs was not run.
