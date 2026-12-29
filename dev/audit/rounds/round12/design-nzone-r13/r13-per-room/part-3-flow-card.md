# Part 3: R13-PER-ROOM-FLOW-CARD

Contract: `design.md`, C1, C2, C9, C10, E8. Verdict read at `4a44a6f34277cbe03b5208247b718418bf136c6e` (Batch D, not an ancestor of `origin/main`); `origin/main` is `d8f38327b87267b91f14ac81d5583ce166e986e0` (v11.3.1, where `68cabfb91f` removed idle `ZoneActuationSlot`). Reconciled (2026-12-27) onto `origin/main` `5058e9d1086f91df5e33afec140ce3120f1197e2` (source `design/r13-per-room-r5` `50a19362678f029a540afa6ae3e907241fd0f29c`, approved at `6cd95123469435842bf22e665a377206f8b98ac2`). Round 5 aligns E8 with `zone_physics.py:299` `throttled = mixing_valve.is_throttling` `throttled = mixing_valve.is_throttling` per verdict `ef8b1df72d8145cf4c05e05b785ee9712996b95a`. After part 2. This part makes control selectable, so it merges last.

## Owning seam

The group editor of R12-NZONE-CONFIG-FLOW (unmerged `3c0fa55666`, adding zone_flow.py and zone_answers.py — which preserves any stored actuation slot on save via `replace` and restores `ZoneActuationSlot` with `min_flow_share` bounded 0 to 1) owns the form; `payload.py` ZoneView (unbuilt R12-NZONE-CYCLE-SURFACE part 3) owns what is shown; the card draws it (R12-NZONE-CARD-DOCS `c530e75d38`, unmerged, uses health.zone_why_* keys; note `68cabfb91f` on `origin/main` removed neighbour_unread and collinear_pairs from `zone_learning.py`). None is on `origin/main` `5058e9d1086f`: this note is read again against all three once merged.

## Shape

1. **Form**, on the page of a group with one room only:
   - thermostat: one climate entity. If the room's listed entity is itself a climate it is the default;
   - control: "Show only" (stored as "monitor", default) or "Let the optimizer set this thermostat" (stored as "climate"). A stored "valve" is shown as "Show only" and kept as stored;
   - share of the pump's minimum flow, in percent, asked only where C9 needs it, with a sentence that says without it the room is not controlled.
   A group with several rooms shows one line: split it to control its rooms. Splitting keeps the first group's id, so its history stays.
   The refusals of part 2 are errors on the field they concern.
2. **`ZoneView`** gains `control`: absent for a group without a "climate" slot. Fields: `state` (watching, planned, person, paused), `reason` (C10's code, or `cooling`; `off` or `silent` when paused), wanted_c, `ceiling_c`, command_c, person_until, and for watching `days` of E7. No new entity and no new device: the attributes sit on the group's temperature sensor.
3. **Card**, beside the learner rows (Health tab at this base), one row per selected room: name, temperature, wanted temperature, and one sentence for the state. In the plan chart the ceiling is a thin stepped line on that room's series, shown when the room is picked.

   | state | sentence |
   |---|---|
   | watching | "Measuring. Not controlled yet: " and the reason |
   | planned | "Takes heat up to 21.5 °C" |
   | person | "Set in the room to 22 °C, until 22:00" |
   | paused | "Paused: " and the reason |

   Six languages. Each reason code has one string, and a check compares the set of codes in room_actuation with the strings, so a new code without words fails.
4. **No repair notice.** Off, silence and a person's change end by themselves or by the person, and the row says which. Room names are redacted in diagnostics as the group labels are.
5. **Docs**: `docs/configuration.md`, `docs/how-it-works.md`, `docs/dashboard-card.md`, `ROADMAP.md`. They say plainly that rooms that behave alike gain nothing, and that without a tank the shares are needed.

## Invariants

The card holds no rule: state, reason and figures come from the payload. A house without selected rooms has the same card, payload and form pages as before.

## Alternatives that lost

- **A switch entity per room.** It would be a second writer of the choice beside the options, and up to 32 more entities.
- **Hide the reason and show only "on" or "off".** Most houses will stay in watching for ten days or more; without the reason that reads as broken.
- **Ask for the share always.** With a store tank it is not used.
- **Set the wanted temperature on the card.** The thermostat in the room does it already (C6), and the group page holds the lasting one.

## Sibling sites

`git grep -ln "zone_groups" -- custom_components/heatpump_optimizer`, plus `assistant.py` and `assistant_flow.py`: the suggested setup may propose a thermostat, never the "climate" mode. `services.py` gains nothing.

## Evidence

- Failing first: `tests/entities.py` or the flow's own script, the one-room page has no thermostat field today; and `tests/card.mjs`, a payload with `control` draws no row today.
- Form round trip: a stored slot, "valve" included, survives a save of any other page, byte for byte.
- Null control: `tests/golden/config_flow.json` moves only on the one-room group page, declared in the claim file (the umbrella's one exception); card golden files of houses without rooms unchanged.
- Strings: six languages, the code set check above; mutation: drop one string.
- **Mock renders, on this ref** (`mock/`, made by mock/render.js (on `design/r13-per-room-r5` `50a19362678f`) from mock/mock.html (on `design/r13-per-room-r5` `50a19362678f`)): light and dark, desktop and phone, with the four states, a row for each reason in the table below, the stepped line in the plan chart and the form page. They are drawings with the card's tokens, not the card: `ZoneView` and the group editor are not in the base.
- Screens of the real card at the head, the same set, with one and 32 rooms, compared with the mocks.
- D12: the form offers control only where the umbrella's row says R; one check per T row that the reason shown is the row's.

## What each setup shows

The row depends on state and reason alone, so every row of the umbrella's matrix is one of these pictures.

| matrix rows | shown |
|---|---|
| no groups; groups of several rooms; "Show only" | no control row (null control). The form page of a group with several rooms has the line "split it" |
| every R row, before evidence | watching: too little history; not separable; follows another room; no gain yet, with the days |
| every R row, controlled | planned; person |
| `no_valve`, `not mixing_valve.is_throttling(p.mixing_valve_mode)` (`mixing_valve.py:77-79`, treats `None` as "none") (any buffer volume, absent/small/pass-through), without shares | watching: minimum flow; and the form's share field |
| `mixing_valve.is_throttling(p.mixing_valve_mode)` (any buffer volume, including small `< 100.0` L / default `35.0` L) | watching: `throttled_valve` (E8: `not mixing_valve.is_throttling(p.mixing_valve_mode)`, matching `zone_physics.py:299` `throttled = mixing_valve.is_throttling`; stays as today until `R13-VALVE-UA-LEARN` commits its harness and clears all 5 round-3 cells across the full weather set) |
| duty mode observe or off; a space setpoint on a room | watching: the plan does not steer the pump |
| cooling | watching: cooling |
| no suitable thermostat | watching: unsuitable |
| wireless loss; thermostat off | paused: silent; off |

## Order and hot files

Hot: `config_flow.py`, zone_flow.py and zone_answers.py (once R12-NZONE-CONFIG-FLOW merges), `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`, `strings.json` and the six translations. No coordinator slot. `card_clone_copies` and `card_rule_copies` must not rise: the row reuses the learner-health row of R12-NZONE-CARD-DOCS.
