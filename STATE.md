# R13-SEAM-FEEDS: state

Head: refs/heads/handoff-wip/r13-seam-feeds at eae08981da66b897a69132b48eed30cd6302ea13, two commits on handoff-wip/r13-repairs-joined at c30f79a4c5. The last one is coordinator.py alone.
Base: it has not moved since (read again before the handoff), so no measurement is owed for a merge.
The -wip branch is the history of the work; its tip is not needed any more.

## Done
- All 14 findings, the live review's F1 to F9 and the second reader's S1 to S9 (F7 and the restart half of the notice belong to R13-SEAM-NOTICES, see BODY.md).
- The group's checks are in tests/features_inputs.py, section "One owner per feed": the home the freeze rule gives a section on weather, detectors, prices and Tibber.
- Closures recorded on Linux and merged; the gate is scoped again.

## Ran again after the last product edit (plan_step.read_instants, weather_feed._dated)
- The scoped gate, entities, features_inputs, class_ratchet, cycle_lane, golden. The sixteen-house null control and the archscore of BODY.md: the first before that edit, the second after it.

## For the join (what other branches must rename)
| was | is |
|---|---|
| coord._prices | coord._price_feed.rows |
| coord._known_prices_for(steps) | coord._price_feed.known_for(steps) |
| coord._tibber_outage_cycles, _tibber_reauth_started | coord._price_feed.outage.cycles, .reauth_asked |
| coord._weather_forecast | coord._weather.rows (the separate solar list is gone: the rows hold it) |
| coord._weather_stale_since, _weather_outage_cycles | coord._weather.outage.since, .cycles |
| coord._current_humidity() | coord._weather.humidity(now) |
| forecast_outdoor_now(rows, now) | coord._weather.outdoor_now(now) |
| coord._immersion_active, _immersion_events, _immersion_log | coord._immersion.active, .events, .log |
| pump_signals.record_immersion(events, at) | coord._immersion.record(at) |
| coord._snow_accum_cm, _snow_accum_last, _last_heavy_snow | coord._roof_snow.accum_cm, .read_at, .heavy_at |
| coord._outage_recovery_until, _outage_dhw_until | coord._power_cut.recovery_until, .dhw_until |

- COMFORT-MONEY's _async_restate_comfort reads coord._prices: no textual conflict, so it must be renamed by hand.
- NOTICES' _record_rescue: keep it, its first line becomes self._immersion.record(at), and the booster watch calls _record_rescue again. Its weather staleness rule (not ahead of the clock, unknown where it is) is already FeedOutage's.
- LEARN-EVIDENCE's _settle_defrost keeps its own signature; this group does not edit that method.
- SEAM-READINGS works out live_fee inside record_secondary: take that one and drop the argument here. It should read the cached schedule, or D1-s3-02's warning comes back every cycle.
- Humidity now: one reader, WeatherFeed.humidity. LEARN-EVIDENCE's limit of HUMIDITY_ROW_MAX_H belongs in it.

## Decided, with the reason
- Past a forecast's end the last whole day repeats also where the forecast ends inside the plan. tests/features_inputs.py had a null check that wanted the last row held there; it now wants the repeated day. Measured by the second reader: nights planned up to 7.9 K too warm.
- "#2229" wanted no outdoor temperature past a forecast's end. The plan always had one there, so the state now has the same.
- An ended forecast: its last day's shape at the weather entity's live level, the rule a thermometer already follows, not a constant.
- After a restart with a silent entity: the newest settled interval's outdoor temperature, at most seven days old. Only a house that never knew one has the model's default.
- The price query also asks for userId (the field pyTibber 0.41.0 asks for, read from its wheel; not tried against the live service). Only a digest is stored, in entry.data.
- Another account's token is a form error, not an abort, so the right one can be typed at once.
- The Open-Meteo sources keep their own latch: tests/open_meteo.py loads that module without log_latch.

## Ruled out
- No plan at all where nothing gives a temperature: a house that plans today would stop.

## Note
- One commit on the -wip branch was made with core.hooksPath pointing nowhere. The repository has only a pre-push hook and that one ran on the push, so nothing was skipped.
