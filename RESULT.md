INCOMPLETE
# Second reader, from the side of the home: R13-SEAM-FEEDS at 12ca8d0271 (base c30f79a4c5)

All of this is by reading the code and the checks. No probe of mine gave a result, so nothing here is proven by a run, and no mutant was tried. No proven blocking fault.

## Findings by weight
1. D1-s3-02 is closed for half of what it names. Who: a house with a stored per-day hot-water window that cannot be read. dhw_schedule.py:818 (parse_day_overrides) is still a plain warning without a latch, and so is thermal_model.py:1183 (ThermalParameters.from_config). These are the two places the finding names for the solve worker, which parses the settings again each cycle; the change touches neither file. What happens: the same line every cycle (the finder counted 6 in 6, I did not count). Should: once while it holds. The new check asks only the pump command and the grid-fee rules, so it passes with this half open. By path.
2. The new weather notice disappears for six hours at every restart and every saved option while the feed is still dead. issues.release takes a notice that is not persistent down with the entry. FeedOutage holds its start in memory only, so stale_hours begins at zero again, and WeatherFeed.async_refresh raises the notice only from NOTICE_AFTER_H (6 h) on. The published stale hours start over too. The sentence in issues.release, that a cause that stands raises it again, does not hold here. Should: the start of the outage survives a restart. ADR-R13-011 is where keeping it belongs; that group needs to know. By path. The notice is new, so the base does not have this.
3. Sibling of D2-s3-71, in the same file: plan_step.py:112 (read_instants) still takes the width of the last row as its distance to the row before, which is zero where the last stamp is there twice. An ended forecast of one day then counts as 23 hours, and the plan holds its last temperature flat instead of repeating the day. Low: I know of no weather provider that sends a stamp twice. By path. On the base too.
4. The week after which a stored outdoor temperature is no longer used renews itself. Without a thermometer and with a silent weather entity, each settled interval is stored with the held temperature and the time of now (coordinator.py:6495); accuracy.last_outdoor (accuracy.py:210) looks only at the age of the newest interval. After ten silent days a restart takes the ten days old value as fresh. Low: the alternative is the 5 degree default. By path, not run.
5. A weather entity that has daily forecasts only: the feed asks for hourly ones only, so from six hours after the update such a house has a standing notice, The weather forecast has stopped, which says it clears itself when a forecast arrives. None will, and the text does not say that an entity with an hourly forecast is needed. Low. The request and the text are read; whether the setup form already refuses such an entity is not checked.
6. The notice weather_feed_stale says the last day of an ended forecast is repeated. For a forecast shorter than 24 hours read_instants holds its last row instead. Low, text only. By path.
7. circulation.command returns early when the pump already has the wanted state on record, before the latch is cleared. A pump that failed once, and whose command the plan then withdrew, is not named at its next outage if the error text is the same. Low. By path.

## Each roster finding: closed by what, and does its check (tests/features_cycle.py, from line 2160) fail without it
- D1-s2-01: closed by WeatherFeed.look, coordinator._outdoor_level and accuracy.last_outdoor. The checks want -15 where the default is 5: yes.
- D1-s3-01: closed by forecast_reply_problem and _with_temperatures: yes.
- D1-s3-02: half, see 1.
- D1-s3-71 and carry (b): closed by prices_from_tibber_payload; 54 odd shapes and a good reply as control: yes.
- D1-s3-72 and carry (a): closed in the code, check_token wants a viewer. The carry names three answers; the check has the empty answer and the empty data, not the empty error list, so that one could come back unseen.
- D1-s3-78: closed, asked again each cycle and named once: yes. That every cycle asks is checked by a text search of the source only.
- D1-s3-79: closed, one latch per source, six arms with a healthy one: yes.
- D10-s1-02: closed by tibber.reply_failure; four refusals, five other failures as control: yes.
- D10-s1-74: closed, the account is compared at reauthentication and several entries never fall back to the first: yes.
- D14-s1-02: closed for the Tibber address, the scenario prefix and the two channels. Still written in two modules each, as on the base, and not named by the check: PRICE_SOURCE_ENTITY (const.py:39, replay_doc.py:231), KEEP_MONTHS (ledger.py:48, wear.py:33), MODE_NONE (grid_fee.py:98, mixing_valve.py:36), _SLACK (approach.py:47, runs.py:61), _TALLY_MAX (dhw_approach.py:43, duty_switch.py:104). Whether these were judged to be separate facts is not settled.
- D2-s3-71: closed in covering_index: yes; sibling in 3.
- D2-s3-72: closed, sigma takes the size of the level: yes.
- D2-s3-78: closed, the cent sign is a minor unit in the one rule that price_model, scenario_offer and the unit notice share: yes.
- D9-s1-75: closed by bisection; 2400 random spans equal to the full scan, under 40 reads: yes.

## Suspicions, not settled
- Both Tibber price queries now also ask for userId. Were that field ever refused, every Tibber home would lose its prices, since there is no query without it. The builder notes that a known client library asks for the same field. One live query before the release settles it.
- After Reconfigure to another Tibber account the old account stays noted until the first good price reply; a token refused in between would make the right new token read as the wrong account.
- Intervals of a silent weather entity are stored with the held outdoor temperature as if it were measured, and learning_freeze.py has no line on the outdoor temperature. What the learner takes from them is not followed.

## Followed and found right, by reading
- open_meteo.py: the bounds of both searches, equal stamps, one source silent, both silent, a house the satellites do not see.
- An ended forecast with a thermometer: the whole horizon moves by the difference measured now, by the same rule as on the base.
- First day after the update from v12.0.0: noting the account writes the entry once, before the update listener exists, and reloads nothing.
- Two entries: the notice of one stays up when the other clears or unloads.
- Wind, rain, humidity, snow, heater, power cut and known prices: the same as the base for a healthy feed.

Left: the eight homes hour by hour (a probe for three of them is written, no result seen); the two findings of the first reviewer at the newest head; price rows on a day of 23 and of 25 hours; negative levels in extend_price_series; the ledger month in which the cent repair lands; the documentation page on a missing forecast; the suspicions above.
