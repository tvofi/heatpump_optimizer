# R11-OWNER-BOOST-DURATION: design note (architect note, extended), re-cut

Re-cut of `b450141311` after `Design review: revise b450141311 architecture-unsound`
(design-verdict/R11-OWNER-BOOST-DURATION `2ce5035b`). Owner item, tvofi 2026-11-30: "design customizable DHW
and space boost durations in the card in a sleek and intuitive way, [...] Investigate what is most intuitive
and professional looking". No finder harness: owner report. Code re-read at origin/main `f2d001c5ba` (no
predecessor); since `f8e5c2f459` only store.py's `pump_duty` rows, pump_arbiter.py and tests/block_duty.py
moved among the cited files, and the line pins below are at `f2d001c5ba`. Roster at handoff/audit-r11-roster
`2a84c9c0a4`. Re-measure every figure at your own merge base.

| revise point | answered in |
|---|---|
| 1, scope to the card's entry | 2 Write, 3 Resolution, 6 |
| 2, server-side extension, one start | 2 Duration and start, 3 |
| 3, the learner tail of a long boost | 2 Settling tail, 6 Harness, Decisions routed |
| 4, sibling sites | 5 |
| 5, hot files and const.py | 7 |

**Today.** `custom_components/heatpump_optimizer/boost.py` fixes both channels at `BOOST_HOURS = 2`;
`BoostState.until` is the one expiry, persisted. The switches in
`custom_components/heatpump_optimizer/switch.py` publish no expiry, and the card has no boost control.

## 1. Recommendation and owning seam

**Duration pills that become a live countdown row.** Off: `[2 h] [4 h] [6 h] [8 h]`; one tap starts the
boost. Running: "1 h 42 min left · until 16:30", a depleting bar, `+1 h`, `Stop`. Owner: `boost.py`
(duration, start, extension, bounds, persistence, tail). Callers only: `services.py` (the write), `switch.py`
(the read), the card. No coordinator method changes (`tests/seam_map.json` untouched). Blocks keep their
fixed two hours.

## 2. Backend contract

- **Bounds**, in `boost.py`: `BOOST_MIN` 15 min; `BOOST_MAX` from `const.BOOST_MAX_HOURS` (8), which
  `store.py` also needs (section 7). `BOOST_HOURS` stays 2: the switch's `turn_on` default.
- **Duration and start.** `BoostState` gains `length: dict[str, timedelta]`. Invariant: a running boost's
  start is `until - length`, fixed from its first press. `start(channel, now, duration)` sets
  `until = now + duration`, `length = duration` (a press while running restarts: later press wins).
  `extend(channel, now, delta)` sets `until = max(until, now) + delta`, capped at `start + BOOST_MAX`, and
  `length = until - start`, so the start and the bar stay continuous; on an off channel it starts a boost of
  `delta`. One shared helper (`boost.press`) makes the transaction a switch press makes today: set, persist,
  publish, `coord.async_apply_held()`; the switch and the service both call it (item 1).
- **Clock step.** `expire` holds each boost to `now + length[channel]` (default two hours), never
  `_MAX_LEAD`. `_MAX_LEAD = max(BOOST_MAX, _BLOCK_LEAD)` is now only the store's look-ahead; a restored
  `block_*/until` is held to `_BLOCK_LEAD` at restore, not at the first cycle (item 5).
- **`interval_boosted`** takes the window start from `space_since`, else `until - length`.
- **Settling tail (primary remedy, owner may overrule).** `settle_tail` continues its own formula past the
  window: `SPACE_SETTLE_TAIL + tau * ln(boosted / window)` for every boosted sum, floored at
  `_SETTLE_FLOOR` and capped at its value at `BOOST_MAX` (12 + 6 ln 4, about 20.3 h). A sum of any length up
  to eight hours therefore ends its tail at the same e^-2 (about 0.135) of its divergence that the two-hour
  tail was sized for. `freeze_end`'s projection becomes `end + settle_tail(boosted + live length)`. Sums of
  separate presses past two hours, full-tailed at 12 h today, get longer tails too: a stated behaviour
  change. `store.py`'s `space_settle/until` `ahead_h` widens to `const.BOOST_SPACE_SETTLE_TAIL_MAX_HOURS`.
- **Fallback remedy** (if the owner rules it, or the walk cannot meet BOUND). Keep `settle_tail` as it is
  and cap the space channel at the longest length whose walk meets BOUND, two hours unless 240 min passes:
  the space row shows only the pills at or under that cap, `set_boost` refuses a longer space `duration`
  or an `extend` past it with `boost_space_cap`, and DHW keeps 2/4/6/8 h. `const.py` then gains no tail
  constant and `store.py`'s `ahead_h` row stays.
- **Persistence.** Each channel record gains `hours` (the length, 0.25..8), written only when not 2, so a
  two-hour boost stores what it stores today. `dhw/hours` and `space/hours` join `store.py`'s `"boost"`
  table. An absent or refused `hours` restores as 2.
- **Write.** Domain service `heatpump_optimizer.set_boost`: `entry_id` (optional, resolved by
  `_loaded_coordinators(hass, entry)` like the per-entry services at `services.py:206`, `:235`, `:275`),
  `channel` (`dhw` | `space`, required), exactly one of `duration` (min, 15..480, default 120) or `extend`
  (min, 15..480), and `active` (default true; false cancels). Refusals, translated in every
  `translations/*.json` with the field and range (D4 F3): `boost_invalid_duration`, and
  `boost_no_hot_water` judged per targeted entry.
- **Read.** The boost switches' `extra_state_attributes`, while on: `finishes_at` (ISO UTC, `until`),
  `started_at` (`until - length`) and `duration` (`H:MM:SS`, `length`); off, none. `BoostState` is the
  single source; the attributes change only on a press or an extension.

```
card pill  -> set_boost(entry_id, channel, duration | extend) -> boost.press -> BoostState -> persist
switch on  -> boost.press(channel, duration=BOOST_HOURS)          (same helper)
card       <- switch state + started_at/finishes_at/duration   <- async_write_ha_state; async_apply_held
```

## 3. Card UI spec

A collaborator class beside `PlanSource` (`BoostStrip`: resolve, html, bind, ticker), not more methods on
`PlanSource`. On the card face between the tiles and the chart, and on the dialog plan page after the away
strip. **Resolution, entry-scoped**: each switch is the twin of the card's resolved plan sensor,
`planBinaryTwin` generalised to take a domain (`switch`, suffixes `_dhw_boost` and `_boost_space`); failing
that, the `hass.entities` entry on the plan sensor's `device_id` with the switch's translation key. Never a
domain-wide scan. Every call sends `entry_id` from `configEntryId`. No switch, no row; neither, no strip, so
every existing `card_drift` state renders unchanged. Config `show_boost` (default true) in the editor.

| state | shows | entered by |
|---|---|---|
| off | four pills `2 h 4 h 6 h 8 h`, one segmented group | switch off, nothing pending |
| starting | pressed pill busy, others disabled, "Starting..." | a tap; optimistic until the switch reads on, dropped at once on a refused call (`serviceFailureText`, item 2), else after 15 s |
| running | "1 h 42 min left · until 16:30", bar `(now - started_at) / duration`, `+1 h`, `Stop` | switch on |
| expiring | "Ending...", bar empty, `Stop` kept | `finishes_at` passed, switch still on until the next cycle |

- `+1 h` sends `extend: 60`; disabled when `duration` is within an hour of `BOOST_MAX`. `Stop` sends
  `active: false`. Neither computes an instant from the card's clock; only the displayed remaining time
  does, as every other "now" in the card.
- A block on the channel or the live global boost mode shows as a line in the row (item 3).
- Minute resolution; one 30 s interval while a boost runs patches `[data-boost-left]` and the bar width,
  cleared on disconnect. The render signature takes the switches' state and attributes, never the clock.
- Native `<button>`s styled as HA's segmented control (`--hpo-radius-pill`, `--hpo-accent`, existing light
  and dark tokens), in the card's target-floor rule (24 px, 44 px coarse), visible focus ring (item 4).
  `role="group"` labelled by the row; pill `aria-label` "Boost hot water for 4 hours"; countdown
  `role="timer"`; no bar transition under reduced motion; a tap never opens the dialog. Words in en, sv, de.

## 4. Alternatives (each lost on the code or the criteria)

- **Toggle revealing a slider**: two controls and calls for one intent; a mid-run move is ambiguous; 2/4/6/8 h
  is not reliably hit on a 375 px slider under touch.
- **Self-counting slider**: input and output in one control; its `aria-valuenow` announces every tick.
- **Pills alone**: no remaining time. **Slider plus countdown**: the slider's cost, with this countdown.
- **`+1 h` as a fresh absolute press from the card**: takes on the browser's clock skew and resets the bar.
- **Entity service on the switch**: `tests/hastub` has no entity-service registration; every service here is
  a domain service with `entry_id`.
- **A duration `number` entity per channel**: two racing writes, a third persisted state.

## 5. Sibling sites, each with its disposition

`grep -rn "_MAX_LEAD\|BOOST_HOURS\|_BOOST_WINDOW\|BOOST_SPACE_SETTLE_TAIL_HOURS" custom_components tests/*.py dev/audit/harnesses`
and `grep -rn -i "two hours\|two-hour" custom_components/heatpump_optimizer/*.py README.md docs`:

- `boost.py`: the clamp in `expire`, `_MAX_LEAD`, `interval_boosted`, `settle_tail`, `freeze_end`,
  `_store`'s lead: rewritten above. Docstrings at lines 3, 61, 243, 258: rewritten; 47 (blocks) stays.
- `switch.py:14` and `:154`, `pump_arbiter.py:1338` ("the boost's two hours"): reworded to "the boost's
  window".
- `tests/features.py:89595-89606`: the store bound built on `_MAX_LEAD`, whose null control says "the store's
  two-hour lead"; `:89417`, the `ahead_h` pin on `BOOST_SPACE_SETTLE_TAIL_HOURS`. Both re-stated against
  the new constants, comment rewritten (in place, no growth: the features freeze).
- `tests/block_duty.py:99`: "the boost lead stays two hours" moves to the new bound, reason in the commit.
- `tests/boost_drift_replay.py:87` (`FROZEN_SPAN` on `BOOST_HOURS`), `:197`, `:387`: unchanged, since its
  presses stay two-hour; the docstring at `:74` says so.
- `dev/audit/harnesses/boost_press_tail_walk.py:58-59`: section 6.
- Mutation ledger: `tests/mutation_ledger/killed_by/boost.py/BoostState.expire.GUARD_OFF.733ed875.json`,
  `.../interval_boosted.CMP_BOUND.a7932f63.json` and the five `settle_tail.*` records sit on rewritten
  lines: re-driven by the mutation lane at the head (`ci-autofix.md`). The survivor
  `tests/mutation_ledger/survivor_triage/boost.py/@module.CLAMP_DROP.9443f0ad.json` and
  `.../BoostState.freeze_end.CMP_BOUND.f5217c8f.json`: re-triaged by hand by the fixer; the CLAMP_DROP
  equivalence now holds because `BOOST_MAX >= BLOCK_HOURS`, not because both are 2.
- Text: `README.md` (switch rows and the boost paragraph), `docs/dashboard-card.md` (new row; the learner
  tail sentence), `docs/how-it-works.md`, `docs/configuration.md`, `docs/architecture.md`; block sentences
  stay. Out of scope: block durations, `set_mode boost`.

## 6. Evidence plan, by file

- **Failing first**, a new script beside `tests/block_duty.py` (boost_duration.py, classified by
  `./tests/derive_closures.sh --single`): 240-min press sets `until`; 10 and 500 refused; `extend` keeps
  `started_at`, caps at `start + BOOST_MAX`, starts an off channel; a clock step holds a four-hour boost to
  four hours; `interval_boosted` across a re-press; store round trip with `hours: 4`, a two-hour payload
  byte-identical to base, absent `hours` restores 2; a restored block held to two hours before any cycle;
  attributes on and off; two entries, `entry_id` boosts one, and `boost_no_hot_water` per entry; the switch
  and the service reach `boost.press` (one helper). Null control: each fails at base on the missing field.
- **Tail**: `settle_tail(480 min)` about 20.3 h, `settle_tail(120 min)` unchanged, sums past `BOOST_MAX` hold
  the cap; `freeze_end` projection for a live 4 h boost.
- **Harness**: `dev/audit/harnesses/boost_press_tail_walk.py` gains `(240, 1)` and `(480, 1)` pressed through
  `duration`; `BOUND` (|worst| no larger than `press_120x1_full`'s) becomes an exit, not a print. It gates the
  pull request: the fixer's handoff and the fix review run it at the head, and a fail is not handed off. Its
  `--flat` null control keeps running.
- `tests/card.mjs`: rows absent without switches; resolution by twin and by `device_id`, never another
  entry's; pill sends `duration: 240` with `entry_id`; `+1 h` sends `extend: 60`; refused call clears
  "starting"; block and mode lines; keys in en, sv, de.
- `tests/card_drift.mjs`: new states `boost_off`, `boost_running`, `boost_expiring`, `boost_no_dhw`,
  `boost_running_sv`, plus `editor_schema` moving, claimed in `tests/golden/card_claimed_drift.txt`.
  `tests/card_browser.mjs` lane over them: D4 P1, P2 (selected and running ink), F1, F2.
- Mutation targets: bound comparisons in `start`/`extend`, the cap, the clamp's length lookup,
  `interval_boosted`'s start, the `hours != 2` guard, `settle_tail`'s cap.

## 7. Hot files, const.py, order, size

Under `custom_components/heatpump_optimizer/`: `boost.py`, `switch.py`, `services.py`, `services.yaml`,
`const.py`, `store.py`, `pump_arbiter.py` (docstring), `strings.json`, `translations/en.json`,
`translations/sv.json`, `translations/de.json`, `icons.json`, `www/heatpump-optimizer-card.js`. Docs:
`README.md`, `docs/dashboard-card.md`, `docs/how-it-works.md`, `docs/configuration.md`,
`docs/architecture.md`. Tests and harness: `tests/block_duty.py`, `tests/features.py` (in place),
`tests/boost_drift_replay.py` (docstring), `tests/card.mjs`, `tests/card_drift.mjs`,
`tests/golden/card_claimed_drift.txt`, `dev/audit/harnesses/boost_press_tail_walk.py`, the new script and
`tests/closures.json`.

**`const.py`** is 1980 of `MODULE_LOC_LIMIT` 2000 at `f2d001c5ba`. It gains three symbols, at most six lines
with comments: `SERVICE_SET_BOOST`, `BOOST_MAX_HOURS` and `BOOST_SPACE_SETTLE_TAIL_MAX_HOURS` (derived with
`math.log` from the two tail constants, never a literal). These stay in `const.py` because `store.py` reads
them and `boost.py` imports `store.py`. `BOOST_MIN` and the rest stay in `boost.py`. Under the fallback,
only `SERVICE_SET_BOOST`.

No open PR touches the card, `boost.py` or `switch.py`; #3984, #3933 and #3872 touch only the translation
files. No `after` edge. **Size L.** `BoostState` stays under the 300-line class limit; keep helpers at
module level.

## Notes for the fixer

- `boost.press` is the one transaction (set, persist, publish, `async_apply_held`), with `refresh=False`, shared by the switch and the service. Carry: R11-OWNER-BOOST-DURATION (item 1)
- A refused call clears the card's "starting" state at once through `serviceFailureText`. Carry: R11-OWNER-BOOST-DURATION (item 2)
- The strip shows a live block or the global boost mode on its channel; a pill press clears a block (later press wins). Carry: R11-OWNER-BOOST-DURATION (item 3)
- Focus ring on pills, `+1 h` and `Stop`, and P2 contrast of the selected and running ink in light and dark, in the card_browser lane. Carry: R11-OWNER-BOOST-DURATION (item 4)
- `dhw/hours` and `space/hours` go in store.py's `"boost"` table; pin a block's `is_on` between restore and the first cycle under the eight-hour lead. Carry: R11-OWNER-BOOST-DURATION (item 5)
- `_findPinnedEntity`'s fallback reads `attributes.unique_id`, which HA states do not carry; the boost strip does not use it. Carry: R11-OWNER-BOOST-DURATION (item 6)

## Decisions routed

- decision: owner. The learner-tail remedy: extend `settle_tail` past the window (primary, section 2), or cap the space duration (fallback). The orchestrator recommends the extension.
- decision: orchestrator. Roster the group (size L, hot files above) and add it to R11-SEAM-product-text's `after`.
