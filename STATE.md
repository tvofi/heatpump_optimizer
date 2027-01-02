# R13-SEAM-FEEDS: state

Code: refs/heads/handoff-wip/r13-seam-feeds-wip (squashed into its final commits on handoff-wip/r13-seam-feeds at the end).
Base: handoff-wip/r13-repairs-joined at c30f79a4c5 (5a84ca0d97 plus one pin commit).

## Done
- event_watch.py: RoofSnow, ImmersionWatch, PowerCut, FeedOutage (prototype py-7, with the two outage instants added).
- tibber.py: one client, one reading of a reply, for setup, reauthentication and the cycle.
- price_feed.py: PriceFeed and pull_prices. weather_feed.py: WeatherFeed.
- all 14 findings repaired, each with a check in tests/features_cycle.py (section "One owner per feed").
- tests moved to the new owners; structure: no budget raised, seven lower; mypy 0 errors.
- the finders' harnesses at both ends.

## Next
- full suites on the last commit, closures, null control, pins, final commits with coordinator.py last, body.

## Decided, with the reason
- A forecast that has ended: its last day's shape at the weather entity's live level (the rule a thermometer already follows), not a constant.
- The price query asks for userId as well (the field pyTibber 0.41.0 asks for); only a digest is stored, in entry.data.
- Another account's token is a form error, not an abort, so the right one can be typed at once.
- The Open-Meteo sources keep their own latch: tests/open_meteo.py loads that module without log_latch.

## Ruled out
- No plan at all where neither forecast, weather entity nor thermometer gives a temperature: a house without them plans today and would stop.
