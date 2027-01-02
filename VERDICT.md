Fix review: request-changes ab2f7f9fb7d0

Round 1 adversarial review of `R13-NZONE-BARE-VALVES` at `ab2f7f9fb7d033abf16570716f346369f947886a` (on base `R13-NZONE-ROOM-LAW` `74b85c5292a3d18e67468c6443d2d9a08a99917f`; merge-base with `origin/main` `7ed87f5640390f9d614ff794074958311dc8bd8e`).

## Checks executed

- `PYTHONPATH=tests/hastub python3 tests/features_inputs.py` — exit `0`, count line: `ALL 483 FEATURE CHECKS (inputs) PASSED` (`logs/features_inputs.log`)
- `PYTHONPATH=tests/hastub python3 tests/structure.py` — exit `0`, count line: `STRUCTURE RATCHET PASSED` (`logs/structure.log`)
- `PYTHONPATH=tests/hastub python3 tests/entities.py` — exit `-1`, timed out at 600s without finishing (`logs/entities.log`, truncated/scrubbed tail)
- `python3 probe_attacks.py` — exit `0`, adversarial domain checks for forecast window, duplicates, DST, NaN/inf/bool, `_radiators`, `Day._valves`, proof, battery, `inputs._read_valve`, clock jump, `RoomLaw.passes`, warning text (`logs/probe_attacks.log`)
- `python3 probe_attacks2.py` — exit `0`, follow-up probes with an open flow-carrying room, mixed rooms, silent-after-restart, `very_cold`, `repeat_test`, and `room_plant.stopped` steady-state verification (`logs/probe_attacks2.log`)
- `probe_attacks3` (inline python) — exit `0`, 4-room `Day._valves` stuck-shut test, 6-hourly offset sweep (`b=-5.5` vs `-5.8`), reversed duplicate timestamp test, 1-hourly offset `-0.1..167.9` test (`logs/probe_attacks3.log`)
- `python3 run_mutants.py` — exit `0`, targeted hand-mutation sweep over an isolated copy of `custom_components/heatpump_optimizer` against the `R13-NZONE-BARE-VALVES` section of `tests/features_inputs.py` (`SECTION_CHECKS=68`, up to `# --- What the plan makes of it ---`, `OPENBLAS_NUM_THREADS=1`): control green (`SECTION_FAILS=0`), 12 core limit/guard mutants killed, 1 edge mutant survived (`logs/mutants.log`)
  - Control: `CONTROL (unmutated)` — rc `0`, `SECTION_CHECKS=68 SECTION_FAILS=0`
  - Killed (rc `1`): `LOWER_FROM_C` switch `5->4`, `LOWER_FROM_C` position `2->1`, `AHEAD_HOURS` `168->167`, `VERY_COLD_C` `-5->-6`, drop `not outlook.stale`, `room_law.py` `half > every+1`, `room_law.py` `most > most+1`, `bare_valves.py` `_unproven_switch` ignore proven, `bare_valves.py` drop `OPEN.opening_pct in lowest`, `bare_valves.py` `LEAST_BATTERY_PCT` `20->19`, `bare_valves.py` `REPEAT_DAYS` `30->31`, `bare_valves.py` drop `_mixed_up`
  - Survived (rc `0`): `rooms.py` `row[0] < rows[first][0] + AHEAD_HOURS` -> `AHEAD_HOURS - 0.5` (`SECTION_CHECKS=68 SECTION_FAILS=0`)
- `git merge-tree --write-tree 5d4513b465e22e06619aaa85cc5be2b5debe917a HEAD` — exit `1` (`logs/merge_tree.log`)
- Version/claim files untouched in `74b85c5292a3..ab2f7f9fb7d0`: `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, `tests/structure_budgets.json`, `tests/mutation_budgets.json`, `tests/golden/`. `tests/closures.json` has only targeted single-line insertions (`bare_valves.py`, `runs.py`, `room_plant.py`).

## Blocking findings

1. **`custom_components/heatpump_optimizer/rooms.py:482,493` (`_covers`, `_rows_ahead`) — Forecast horizon is anchored at `rows[first][0]` (in the past) instead of `now`.**
   - `rows[first][0]` can be negative (up to `-0.99 h` for hourly rows, `-2.99 h` for 3-hourly, `-5.99 h` for 6-hourly). Because line 493 filters `row[0] < rows[first][0] + AHEAD_HOURS` and line 482 checks `rows[-1][0] + steps[-1] - rows[0][0] >= AHEAD_HOURS`, forecasts ending before `now + 168 h` pass as complete and cold rows inside `[now, now + 168 h)` are silently dropped.
   - Reproduced (`logs/probe_attacks.log`, `logs/probe_attacks3.log`):
     - Hourly `-0.5..166.5` (168 rows, ends `167.5 h` from `now`): returned `8.0` instead of `None`.
     - Hourly `-0.5..167.5` (`-20.0 C` at `+167.5 h`): returned `8.0` (`coldest_by_step`: `[8.0, 8.0]`).
     - Hourly `-0.1..167.9` (`-10.0 C` at `+167.9 h`): returned `8.0`.
     - Hourly `-0.99..167.01` (`-15.0 C` at `+167.01 h`): returned `8.0`.
     - 3-hourly `-2.5..165.5` (`-20.0 C` at `+165.5 h`): returned `8.0`.
     - 6-hourly `-5.5..156.5` (28 rows, ends `162.5 h` from `now`): returned `8.0` instead of `None`.
     - 6-hourly `-5.5..162.5` (`-20.0 C` at `+162.5 h`): returned `8.0`.
   - Test gap confirmed: `tests/features_inputs.py` tested `begin=-1` only at exact hour `_BV_HOUR` (where `covering_index` selects `0.0`), and hand mutant `AHEAD_HOURS - 0.5` survived (`SECTION_FAILS=0`).
   - Carry: fix `_rows_ahead` and `_covers` to keep all rows covering `[0.0, AHEAD_HOURS)` from `now` and require coverage through `now + AHEAD_HOURS`, with non-zero-minute hourly and 3h/6h boundary tests.

2. **`custom_components/heatpump_optimizer/rooms.py:488-490` (`_rows_ahead`) — Duplicate forecast timestamps at or covering `now` silently discard the colder or missing/NaN row.**
   - `sorted((utc_elapsed_seconds(at, now) / 3600.0, value) ...)` orders `(hour, value)` ascending, and `covering_index(hours, 0.0, 1.0)` uses `bisect_right - 1`, always selecting the last row sharing that timestamp.
   - Reproduced (`logs/probe_attacks.log`, `logs/probe_attacks2.log`, `logs/probe_attacks3.log`):
     - `t=0.0` with `(-20.0, 8.0)` returns `8.0`; reversed `(8.0, -20.0)` also returns `8.0`.
     - `t=-0.5` with `(-20.0, 8.0)` returns `8.0`; reversed `(8.0, -20.0)` also returns `8.0`.
     - `t=-0.5` with `(None, 8.0)` returns `8.0`.
     - `t=0.0` with `(nan, 8.0)` returns `8.0` (whereas `(8.0, nan)` returns `None`, depending on Timsort order with `nan`).
   - Carry: collapse duplicate timestamps conservatively (any NaN/missing poisons the timestamp, else `min`) before calling `covering_index`, or reject duplicate timestamps as invalid forecast data, with tests for both orders and `None`/`nan`.

3. **`custom_components/heatpump_optimizer/room_alloc.py:99-103` (`_radiators`) — Double-counts `climate` + `valve` in the same group and counts non-valve helper entities as radiators.**
   - Reproduced (`logs/probe_attacks.log`):
     - Group with `climate.r0` and `valve.r0`: `_radiators` returns `2` (inflates `other_radiators`, allowing extra unproven switch valves to shut).
     - `monitor` group with `input_number.f1`, `input_number.f2` in `valve_entities`: `_radiators` returns `2`. (`_judged` also routes `bare_valved` groups with `v.kind is None` into `others`, where `_radiators` counts those non-valve entities.)
   - Carry: exclude non-valve domains (matching `inputs._read_valve`'s domain rule) and avoid double-counting a thermostat group's valve entity as an extra radiator, or document/reject overlapping `climate_entities` + `valve_entities`.

4. **`custom_components/heatpump_optimizer/room_alloc.py:244-255` (`Day._valves`) — A bare-valved room whose valve reads shut while `t.answers` is `False` (e.g., stale room sensor or silent sibling valve) is omitted from `unproven`/`down` in the plan's `BareValves`.**
   - Reproduced (`logs/probe_attacks3.log`, `2f_4r`): 4-room house where `r0` is `switch, opening_pct=0.0, answers=False` (`air=20.0`), `r1` and `r2` are `switch, opening_pct=100.0, answers=True` (`air=23.0 > 21.0`), `r3` is `position, flow_share=1.0` (`air=19.0`). `Day._valves` + `RoomLaw.passes(0)` yields `[1.0, 0.0, 0.0, 1.0]` (planning both `r1` and `r2` shut while `r0` reads shut: 3 of 4 unproven switches shut), whereas `bare_valves.judge` yields `[100.0, 100.0, 0.0, 100.0]` (2 of 4).
   - Carry: pass known shut/low state from `t.bare.valves` into `Day._valves` (or count non-answering bare rooms reading shut against `half` and `most`) so the plan matches `bare_valves.judge`.

## Notes

- Note: `rooms.py:482` `max(steps) <= _ROW_HOURS` rejects IEEE-754 drift at non-binary offsets (6-hourly starting at `b=-5.8` returned `None`, whereas `b=-5.5` returned `8.0`) — fail-closed; `dismissed: safe direction (counts as cold)`.
- Note: `rooms.py:433` `very_cold(float("nan"))` returns `False` and `rooms.py:502` `coldest_by_step` accepts `reading_c=True` (bool) — unreachable via `coldest_ahead` / `finite_float`, open to direct callers; `Carry: harden direct-caller guards in R13-NZONE-BARE-VALVES`.
- Note: `rooms.py:505` `coldest_by_step` uses `until = math.inf` on the last row, so steps at `+168 h` and `+200 h` still return the last row's value (`-10.0`); `Carry: document or cap horizon in R13-NZONE-BARE-VALVES`.
- Note: `bare_valves.py:280` `opening_pct=float("nan")` yields `stands_low=False`, `bare_valves.py:98` `battery_pct=float("inf")` returns `True`, `bare_valves.py:91` `opened_pct=float("inf")` returns `True`, and `valves=()` yields `Order((), "over_ceiling", True)` on direct calls; `Carry: harden finite/non-empty checks in R13-NZONE-BARE-VALVES`.
- Note: `bare_valves.py:280` silent-after-restart with `opening_pct=None` and `is_lowered=False` sets `low=False, late=False`, letting another unproven switch valve shut in a 2-room house (`logs/probe_attacks2.log` `2e`); `Carry: R13-NZONE-ACTUATION must persist is_lowered in the hold ledger across restarts (or treat unknown-position silent valves as low)`.
- Note: `room_alloc.py:416` `_keep` retains future dates after a `+5d/-5d` clock jump (`'2027-01-17': True`); `good_days` ignores them on `2027-01-12` (`1`) but counts them once `2027-01-17` arrives (`2`); `Carry: prune future dates in R13-NZONE-BARE-VALVES`.
- Note: `room_law.py:138-141` `RoomLaw.passes` returns `0.5` at `air == setpoints` for a 1-room unproven switch that can never close, jumping to `1.0` at `air == setpoints + 0.01`; `dismissed: matches docstring and tested contract in tests/features_inputs.py`.
- Note: `inputs.py:1592` `_read_valve` returns `ValveReading("position", None)` instead of `(None, None)` for an unavailable `number` with `unit_of_measurement="°C"`; `dismissed: fail-safe (silent, not lowered)`.
- Note: `bare_valves.py:120` `FIGURES` steady-state values `(11, 7, 6)` and `(10, 6, 5)` match `room_plant.stopped()`; code enforces `AHEAD_HOURS=168` and `VERY_COLD_C=-5.0` (matching the review assignment), whereas `design/r13-nzone-bare-valves-3` (`3285ed1a4c65`, round 4) specified 24 h without `-5 C`; `Carry: confirm approved design record aligns with 168 h and -5 C`.
- Note: `git merge-tree --write-tree 5d4513b465e22e06619aaa85cc5be2b5debe917a HEAD` exits `1` with conflicts in `custom_components/heatpump_optimizer/zone_physics.py`, `tests/features_model.py`, `tests/features_surface.py`, and `tests/mutation_ledger/killed_by/zone_physics.py/_stored.GUARD_OFF.95f71bb3.json` (all outside `74b85c5292a3..ab2f7f9fb7d0`, inherited from base branch `74b85c5292a3`); `Carry: base R13-NZONE-ROOM-LAW merge resolution`.
- Note: `bare_valves.py` is listed under `SEAMS["actuation"]` in `dev/audit/harnesses/features_freeze.py`, while its tests live in `tests/features_inputs.py`; `dismissed: intentional commit e10b958691`.
- Note: `bare_valves.py:159-161` `warning()` keeps the acceptance hash on `_warning(valve.kind)` when proven, verified unchanged; `dismissed: expected behaviour`.

## NOT RUN

- Full `tests/run.sh`, `tests/replay.py`, `tests/stress.py`, `tests/golden.py`, `tests/env_drift.py`, `tests/card.mjs`, `tests/card_drift.mjs`, `tests/features_actuation.py`, `tests/features_plan.py`, `tests/features_model.py`, `tests/features_surface.py`, `tests/features_cycle.py`, `tests/features_dhw.py`, `tests/features.py`, `tests/doc_claims.py`, `tests/typing_ruler.py`, `tests/class_ratchet.py`, `tests/harness_headers.py`, `tests/finite_boundary.py`, `tests/guard_pins.py`, `tools/pr/prepr.sh`, full mutation table (`mutant_run.py`), and `tests/closure.py` re-recording (scoped review; heavy suites deferred to CI).
- `tests/entities.py` did not complete (killed at 600s timeout, exit `-1`).
- Final `# --- What the plan makes of it ---` optimizer block in `run_mutants.py` (covered by the full `tests/features_inputs.py` run above, skipped inside the 14-mutant loop).
- `FIGURES[kind][2]` (October–April 10-year Stockholm weather stop-and-turn counts `(3, 3)` and `(6, 0)`): no weather dataset committed in the tree.
- No finder's harness committed in `dev/audit/rounds/round13/` for `R13-NZONE-BARE-VALVES` (design spike `spike/count.py` at `3285ed1a4c65` is round 4 / 24 h without `-5 C`).
- Live Home Assistant runtime tests (battery drain, relay power cut, `last_changed` reset on restart, actual `weather.get_forecasts` responses).
