# R11-OWNER-BOOST-DURATION: design note (architect note, extended)

Owner item, tvofi 2026-11-30: "design customizable DHW and space boost durations in the card in a sleek and
intuitive way, [...] Investigate what is most intuitive and professional looking". No finder harness: owner
report. Code read at origin/main `f8e5c2f459` (no predecessor); roster at handoff/audit-r11-roster `2a84c9c0a4`.

**Today.** `custom_components/heatpump_optimizer/boost.py` holds both channels at a fixed `BOOST_HOURS = 2`;
`BoostState.until` is the one expiry, persisted (`_store_payload`, `restore`). The switches in
`custom_components/heatpump_optimizer/switch.py` (`TimedDutySwitch`) publish no expiry: `BoostState.as_dict`
is read only by tests. The card has **no boost control**; its one action row is the away strip
(`PlanSource.awayStripHtml`, dialog plan page only).

## 1. Recommendation and owning seam

**Duration pills that become a live countdown row.** Off: `[2 h] [4 h] [6 h] [8 h]`; one tap starts the
boost. Running: the pills give way to "1 h 42 min left · until 16:30", a thin depleting bar, `+1 h` and
`Stop`. It beats the owner's examples on the code and the criteria, not taste (section 4).

Owner: `boost.py` (duration state, bounds, persistence). Callers only: `services.py` (the write),
`switch.py` (the published expiry), the card (reads the attribute, calls the service). No coordinator method
changes, so `tests/seam_map.json` is untouched. Blocks keep their fixed two hours (not named by the item).

## 2. Backend contract

- `boost.py`: `BOOST_HOURS` stays 2 (the switch's `turn_on` default, so automations and the README's switch
  rows keep their meaning). New bounds `BOOST_MIN = 15 min`, `BOOST_MAX = 8 h`. `BoostState` gains
  `length: dict[str, timedelta]`; `set(..., duration=None)` stores `until = now + duration` and the length,
  refusing outside the bounds (`ValueError`). A press while running replaces the end from now (the existing
  "later press wins").
- `_MAX_LEAD` becomes `max(BOOST_MAX, BLOCK)`: the store's look-ahead. The clock-step clamp in `expire` holds
  each channel to `now + length[channel]` (default two hours), not to `_MAX_LEAD`.
- `interval_boosted` takes the window start from `space_since`, else `end - length`; never `end - _MAX_LEAD`,
  which would tag eight hours back.
- Settling tail unchanged: `settle_tail` already prices any boosted sum of two hours or more at the full
  `SPACE_SETTLE_TAIL` (multi-boost sums reach it today). See the learner note in section 7.
- Persistence: the channel record gains `hours` (real 0.25..8), written **only when not 2**, so a two-hour
  boost stores what it always did. Declared in `store.py`'s `"boost"` admission table. Restore: absent or
  refused `hours` reads 2; an `until` past `now + length` is clamped by `expire` as today. An expiry passed
  while Home Assistant was down drops the boost (space owes its tail, unchanged).
- Write: domain service `heatpump_optimizer.set_boost`, the `set_away` pattern (all loaded coordinators,
  registered in `async_register_services`): `channel` (`dhw` | `space`, required, translated selector
  labels), `duration` (minutes, int, 15..480, default 120), `active` (bool, default true; false cancels).
  Out of range raises `ServiceValidationError` key `boost_invalid_duration` naming the field and range (D4
  F3, every `translations/*.json`); `dhw` with no loaded coordinator holding hot water raises
  `boost_no_hot_water`. `icons.json` gains its service icon; `services.yaml` and `strings.json` its fields.
- Read: the two boost switches' `extra_state_attributes`, while on, carry `finishes_at` (ISO, UTC) and
  `duration` (`H:MM:SS`), the names of HA's `timer` entity. Off: none, as today. Single source of truth:
  `BoostState.until`; the attribute derives from it, the card derives the remaining time from the attribute.
  Attributes change only on a press; no recorder churn.

```
card pill -> set_boost(channel, duration) -> boost.set_channel -> BoostState.until/length -> persist
          <- switch state + finishes_at <- async_write_ha_state; overlay applied by async_apply_held
```

## 3. Card UI spec

A collaborator class beside `PlanSource` (`BoostStrip`: resolve, html, bind, ticker), never more methods on
`PlanSource`. Rendered on the card face between the tiles and the chart, and on the dialog plan page after
the away strip. One row per channel whose boost switch exists and is available: no hot water, no DHW row;
neither switch, no strip, so every existing `card_drift` state renders unchanged. Config `show_boost`
(default true) in the editor. Row = icon + label ("Hot water boost", "Heating boost") + controls; flex-wrap
so labels such as German ones drop the controls to a second line at 375 px.

| state | shows | entered by |
|---|---|---|
| off | four pills `2 h 4 h 6 h 8 h` in one segmented group | switch off, no pending press |
| starting | pressed pill busy, others disabled, "Starting..." | a tap; optimistic until the switch reads on (the away strip's pattern), dropped after 15 s |
| running | "1 h 42 min left · until 16:30", depleting bar (`elapsed / duration`), `+1 h`, `Stop` | switch on with `finishes_at` |
| expiring | "Ending...", bar empty, `+1 h` and `Stop` kept | switch on, `finishes_at` passed (the boost ends at the next cycle) |

- `+1 h` calls `set_boost` with remaining + 60 min, capped at 480; disabled above seven hours left. `Stop`
  calls `set_boost` with `active: false`.
- Countdown in minutes. One 30 s interval while a boost runs patches only `[data-boost-left]` text and the
  bar width; no full render, cleared on disconnect and when nothing runs. The render signature takes the
  switches' state and `finishes_at`, never the clock. The remaining time uses the card's clock, as every
  other "now" in the card does.
- Native `<button>`s styled after HA's segmented control (`--hpo-radius-pill`, `--hpo-accent` for the
  selected and running ink, existing light and dark tokens), joined to the card's target-floor rule (24 px,
  44 px coarse). Group `role="group"` with the label; pills' `aria-label` "Boost hot water for 4 hours"; the
  countdown `role="timer"` (silent live region); reduced motion: no bar transition. Tab order: pills, then
  `+1 h`, `Stop`. A tap never bubbles into the card's open-on-click handler.
- Card words in en, sv, de beside the existing keys (`boost.*`): row labels, `{h} h`, `{t} left`,
  `until {time}`, Starting, Ending, `+1 h`, Stop, and the aria strings.

## 4. Alternatives (each lost on the code or the criteria)

- **Toggle that reveals a slider**: two controls and two service calls for one intent; a mid-run slider move
  has no clear meaning (restart or adjust?); a slider at 375 px cannot hit 2/4/6/8 h reliably under touch.
- **Self-counting slider**: input and output in one control; the thumb moves under the finger; its changing
  `aria-valuenow` is announced on every tick; needs a render per tick.
- **Pills alone**: no remaining time, which only a published expiry can give.
- **Slider plus countdown**: the slider's cost above, with the countdown this design keeps.
- **Entity service on the switch** (`timer.start` shape): HA-idiomatic, but the stub in `tests/hastub` has no
  entity-service registration or `cv.time_period`, and every service here is a domain service.
- **A duration `number` entity per channel**: two writes per start, racing; a third persisted state.

## 5. Sibling sites

`grep -n "_MAX_LEAD\|BOOST_HOURS\|_BOOST_WINDOW" custom_components/heatpump_optimizer/boost.py`: ten
lines, each covered above (clamp, store lead, `interval_boosted`, settle window). Text naming "two hours":
`grep -rln -i "two hours\|two-hour" README.md docs custom_components/heatpump_optimizer/strings.json
custom_components/heatpump_optimizer/translations`; the boost lines of `README.md`, `docs/dashboard-card.md`,
`docs/how-it-works.md`, `docs/configuration.md` and `docs/architecture.md` move; block lines stay. Out of
scope: block durations, the global boost mode (`set_mode`).

## 6. Evidence plan, by file

- Failing first, in a new script beside `tests/block_duty.py` (named boost_duration.py, classified by
  `./tests/derive_closures.sh --single`): a four-hour press sets `until = now + 4 h`; 10 and 500 minutes are
  refused; a clock step back holds a four-hour boost to four hours, not eight, nor two; `interval_boosted`
  untagged five hours before a two-hour boost's end; store round trip keeps `hours: 4` and a two-hour boost's
  payload is byte-identical to base; a payload without `hours` restores two; `finishes_at` and `duration`
  on, absent off; `set_boost` refusals carry their translation keys.
- `tests/block_duty.py`: the "boost lead stays two hours" pin moves to the new bound, reason in the commit.
- `tests/card.mjs`: rows absent without switches; four pills; pill calls `set_boost` with 240; running text,
  `+1 h` cap, `Stop`; no DHW row without its switch; keys present in en, sv, de.
- `tests/card_drift.mjs`: new states `boost_off`, `boost_running`, `boost_expiring`, `boost_no_dhw`,
  `boost_running_sv`, plus `editor_schema` moving; claimed in `tests/golden/card_claimed_drift.txt`.
- `tests/card_browser.mjs` lane over the new states: D4 P1, P2, F1, F2 at 375 and 1280, light and dark,
  coarse pointer.
- Mutation targets: the bound comparisons in `set`, the clamp's length lookup, `interval_boosted`'s start,
  the `hours != 2` write guard. Null control: the same checks at base fail on the missing `duration`.
- Harness: `dev/audit/harnesses/boost_press_tail_walk.py` re-run with an eight-hour press, reported, no gate.

## 7. Hot files, order, size

Hot, under `custom_components/heatpump_optimizer/`: `boost.py`, `switch.py`, `services.py`, `services.yaml`,
`const.py`, `store.py`, `strings.json`, `translations/en.json`, `translations/sv.json`, `translations/de.json`,
`icons.json`, `www/heatpump-optimizer-card.js`; and `README.md`, `docs/dashboard-card.md`. No open PR touches the card, `boost.py` or `switch.py` at this base; #3984, #3933
and #3872 touch the translation files only. No `after` edge. R11-SEAM-product-text (not started) and
R11-OWNER-LANGUAGES (after it) share the card and translation files and verify user-facing text, so they
should land after this group. **Size L.** `BoostState` sits under the 300-line class limit with room;
keep new helpers at module level.

## Notes for the fixer

- `_findPinnedEntity`'s fallback reads `attributes.unique_id`, which HA states do not carry; resolve the boost switches by pinned id first, and through `hass.entities` (platform and translation key) as the fallback. Carry: R11-OWNER-BOOST-DURATION
- An eight-hour space boost leaves the learners' tail at the two-hour full tail, so up to four times one window's divergence enters at e^-2; record the walk's number from section 6 for the learners seam rather than changing `settle_tail` here. Carry: R11-OWNER-BOOST-DURATION

## Decisions routed

- decision: orchestrator. Add this group to R11-SEAM-product-text's `after` (text verification follows behaviour).
