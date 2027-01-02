# R13-SEAM-FEEDS: state

Work in progress: refs/heads/handoff-wip/r13-seam-feeds-wip at 2bcfd190172361d58e3da4acc3bb67cf73e7f786.
Base: handoff-wip/r13-repairs-joined at c30f79a4c5 (5a84ca0d97 plus one pin commit). It has not moved.

## Done
- event_watch.py: RoofSnow, ImmersionWatch, PowerCut, FeedOutage (prototype py-7 and the two outage instants).
- tibber.py: one client, one reading of a reply, for setup, reauthentication and the cycle.
- price_feed.py: PriceFeed, pull_prices. weather_feed.py: WeatherFeed.
- All 14 findings repaired, each with a check in tests/features_cycle.py, section "One owner per feed" (172 checks in the file, green). ev/HARNESSES.md: both ends.
- Live review F1 and F2: repaired (coordinator._outdoor_level, AccuracyTracker.last_outdoor, WeatherFeed.look), with checks; the log line and the notice have their own words where no forecast is held.
- structure.py: no budget raised, seven recorded lower. typing ruler: 0 errors. archscore: dS +0.4575 IMPROVES, measured at e560bb5d76.

## Suites read, and on which commit
- At the commit before the last edges (the closure recording's tree): features_model rc 0, dst_checks rc 0, features 4003 ok and 1 red, features_plan and entities not finished.
- The red in features ("a worker that dies mid-reply is a transport fault", message "pickle data was truncated") ran under strace with load 8; the worker is not in this diff. NOT yet run again alone: do that first.
- entities showed one real red, repaired since (the notice's key could not be read statically); the other three are the unmeasured closures of the four new files.
- Earlier commits: golden, env_drift (no drift in 57 scenarios), manual_plan, finite_boundary, edge, assistant, frontend, validate, backtest, rolling, layout, setup_outcomes, config_flow_steps, open_meteo, guard_pins, debug_collect, features_actuation, features_dhw, features_inputs, features_surface: rc 0. The review repairs came after these, so they are owed again.

## Next, in this order
1. features.py and entities.py on the head, without strace.
2. Closures: ./tests/derive_closures.sh (Linux; about an hour on 4 cores; an unfinished run here is lost with the box), or leave them to closures-autofix. Until then the gate is MODE: FULL.
3. Null control: python3 dev/audit/harnesses/r13_seam_feeds_null.py --before <tree at c30f79a4c5>. NOT run yet, only written; try --only "1 floor slab, valve none" first, it was slow beside other runs.
4. Mutation ledger: 163 rows name lines that moved, 195 sites are unpinned. ev/mutants_driver.py and ev/mut5.out are one clean run of the quick driver (see its last lines: every tree copy passes at the end). Earlier results were void, because two runs shared the copies, and are not here. config_flow_steps.py is red in a bare copy: never take a kill from it there.
5. Merge r13-repairs-joined if it moved. Then two commits on handoff-wip/r13-seam-feeds: everything, and last coordinator.py alone.
6. archscore at the head, BODY.md, the scoped gate, tests/doc_claims.py, closure.py no-copies.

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
- An ended forecast: its last day's shape at the weather entity's live level, the rule a thermometer already follows, not a constant.
- After a restart with a silent entity: the newest settled interval's outdoor temperature, at most seven days old. Only a house that never knew one has the model's default.
- The price query also asks for userId (the field pyTibber 0.41.0 asks for, read from its wheel; not tried against the live service). Only a digest is stored, in entry.data.
- Another account's token is a form error, not an abort, so the right one can be typed at once.
- The Open-Meteo sources keep their own latch: tests/open_meteo.py loads that module without log_latch.

## Ruled out
- No plan at all where nothing gives a temperature: a house that plans today would stop.

## Note
- One commit on the -wip branch was made with core.hooksPath pointing nowhere. The repository has only a pre-push hook and that one ran on the push, so nothing was skipped.
