The published plan as a calendar entity, off by default, and the group's small repairs (ADR-R13-011). Closes #5502.

- **Calendar.** `calendar.py`: one event per planned space-heating or hot-water slot, named in Home Assistant's language. It writes nothing and solves nothing. A slot over the autumn night's repeated hour runs on to the start's own clock time the second time round, because Home Assistant compares a calendar event's stamps by wall clock and refused such a slot.
- **Fuse advisor.** A slow machine's paced turn deep-copies what it pins; the what-if snapshot held live `State` objects, whose cached `orjson.Fragment` cannot be copied. Reproduced with real Home Assistant 2026.12.4. The snapshot is now plain data, which also heals the price tiles. A failed fuse what-if is warned once per spell; one cut short by Home Assistant's stop is not.
- **Forecast row.** A row that is no mapping raised where units are converted; it is dropped.
- **Plan sensor size.** The setup drawing and the sensor ranking are published on the space plan only, where the card reads them; the hot-water plan's copy is gone.
- **D9-s2-71.** `savings_months` is no longer recorded.

Release note: a new calendar entity, off by default. Home Assistant adds its Calendar page to the sidebar once the integration provides a calendar, even while the entity is off.

Changes to instruments: `tests/structure.py` learns `async_get_events` and `event` as `CalendarEntity` methods Home Assistant calls by convention; `tests/structure_budgets.json` is re-recorded lower; `tests/ha_floor_names.json` is re-recorded from the 2025.6.0 release wheel (this seat cannot read upstream with `gh`), and every earlier row reproduced; `dev/audit/rounds/round4/D6/claims.py` expects twenty-one disabled entities.

Goldens: the six `coord_*` captures lose `setup_topology` and `sensor_advisor` on the hot-water plan sensor. The two keys were deleted by hand, no other leaf touched, and the six are claimed.

The finder's `h_payload.py` (at 765b151430, `--mode full --months 24 --rooms 32 --stale-inputs`): recorded attribute bytes 33723 -> 25211 a cycle, largest recorded entity 8613 -> 4039, hot-water plan sensor with unrecorded attributes 36092 -> 21842. The space plan sensor is unchanged at 37117 (928 recorded): its bulk is the forecast rows and the setup drawing, which the card reads from it.

The night findings in the group's roster carry (probe/pre-t-par-c-calendar-and-small@23fa75c0174):

- Daylight-saving turn: fixed. With exactly an hour left at 02:30 before the turn the entity still reads off; dismissed: Home Assistant itself compares these stamps by wall clock, and showing "on" would take an invented duration.
- The calendar does not ask whether the plan is in force: not fixed here. The gate (`PLAN_IN_FORCE`) is R13-SEAM-ENTITIES' and is not on main; the plan sensors on main read the same way. Carried to that group.
- Plan sensor size: closed for the hot-water plan only. The space plan needs a card change; carried to R13-NZONE-PUBLISH, as the plan's survey provides. Size and state-write time on a real home are unmeasured.
- Calendar sidebar page: the release note above, and a sentence in the README row.
- Warning at Home Assistant's stop: fixed.

## Head

6eecee9d5dbf6e187b9b0e4cbd754324f9ff81ea (origin/main 463533c559 merged in; no rebase)

## Mutation proof

Before each fix these were red: `tests/features_plan.py` (the paced turn's copy raised `cannot pickle 'orjson.Fragment' object`; the forecast row raised; a failed fuse what-if logged nothing; the stop case), `tests/features_surface.py` (the drawing on both plan sensors; `savings_months` recorded; the slot over the repeated hour raised). `mutation_table.py --scope changed --pin-killed`, then `--max 0`: every new site is pinned and `--max 0` passes.

## Null control

`env_drift.py --all` against the merge base: no unclaimed drift and no stale fixture; only the six claimed captures move, and only by the two attributes, so no solve, plan or price leaf moves for any house, zone, tank, valve or hot-water scenario there. With the calendar entity off nothing is written.

## Figures

- `python3 tools/audit/archscore/score.py --diff 463533c559 HEAD` prints the score line below.
- `PYTHONPATH=tests/hastub python3 tests/env_drift.py --all 463533c559` prints the scenario count and the claimed movers.
- `python3 tests/structure.py` prints the structure metrics against their budgets.

## Architecture score

Architecture score: dS +0.0000 NULL

## Red checks

none

## Forward-carry

- The calendar takes the `PLAN_IN_FORCE` gate when both are on main: `dev/programme/rosters/wave-r13-groups.json`, R13-SEAM-ENTITIES. Carry: R13-SEAM-ENTITIES
- The space plan sensor's size needs a card change: `dev/programme/rosters/wave-r13-groups.json`, R13-NZONE-PUBLISH. Carry: R13-NZONE-PUBLISH

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.

Third-party: `none`
