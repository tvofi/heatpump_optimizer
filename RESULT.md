INCOMPLETE
# Second reader, from the side of the home: R13-SEAM-FEEDS at 12ca8d0271 (base c30f79a4c5)

RUN: seen in a probe of the real coordinator on both trees, weather and clock played in, no solve. PATH: read line by line. No mutant was tried. No proven blocking fault.

## Findings by weight
1. RUN, same numbers on the base. In the last day before a held forecast ends, the plan past its end is flat at the last row. Who: a house whose weather provider is down for more than a day. A 48-hour forecast fetched at 14:00, nights at -9, days at -1: at hour 30 of the outage 7 of the 24 hours ahead are flat, at hour 40 17 hours, at hour 47 all 24 at -1.14, which is 7.9 degrees too warm for the coming night. One hour later, when the forecast has ended before the plan starts, read_instants repeats the last day and the night is back at -9 (#4742). Where the last row is a cold hour, the day ahead is planned too cold instead. Should: the steps past the end read the last day in both cases. weather_feed.py:423 and plan_step.py:112 (ended is asked for the start of the plan only). The cost in heat is not measured.
2. PATH, on the base too. D1-s3-02 is closed for half of what it names. Who: a house whose stored hot-water windows cannot be read. thermal_model.py:1183 (the schedule) and dhw_schedule.py:818 (one weekday) are still plain warnings without a latch. These are the two places the finding names for the solve worker, which parses the settings each cycle; the change touches neither file. The finder counted 6 lines in 6 cycles, I did not count. The new check asks only the pump command and the grid-fee rules, so it passes with this half open.
3. RUN, new with this change. The weather notice disappears for six hours at every restart and every saved option while the feed is still dead. Up at hour 44 (43 h stale); after a restart at hour 45 gone, and the stale hours read 0.0; back at hour 52; gone again after a restart at hour 53. FeedOutage keeps its start in memory only, and issues.release takes the notice down with the entry, so its sentence that a standing cause raises it again does not hold here. Should: the start of the outage survives a restart. Keeping it belongs to ADR-R13-011; that group needs to know.
4. RUN, on the base too. Once a forecast has ended, the wind and rain of now read 0.0 and 0.0, while the weather entity itself shows 10 miles an hour. The temperature has a live look at the entity since this change, the wind has not, and the plan goes on with the wind of the last day. Read at coordinator.py:715, 2375 and 6983 (the planned wind of an interval); what they make of it is not followed.
5. PATH. A weather entity with daily forecasts only: the feed asks for hourly ones alone, and no line of the setup form asks whether the entity has them. From six hours after the update such a house has a standing notice, The weather forecast has stopped, which says it clears itself when a forecast arrives. None will, and the text does not name the way out, another entity. Low.
6. RUN, on the base too. Sibling of D2-s3-71 in the same file: plan_step.py:112 still gives the last row the distance to the row before as its width, zero where the last stamp is there twice. A day of 24 rows with the last one doubled then holds its last temperature instead of repeating the day. Low: no provider known to do so.
7. RUN, intervals booked by hand as the cycle books them. The week after which a stored outdoor temperature is no longer used renews itself: each interval of a silent spell is stored with the held temperature and the time of now (coordinator.py:6495), and accuracy.last_outdoor looks at the age of the newest only. After ten silent days a restart stood on the ten days old -7.83. Low: the alternative is the 5 degree default.
8. PATH. The notice says the last day of an ended forecast is repeated; for one shorter than 24 hours the last row is held. Low, text only.
9. PATH. circulation.command returns early where the pump already has the wanted state on record, before the latch is cleared. A pump that failed once, and whose command the plan withdrew, is not named at its next outage if the error text is the same. Low.

## The two findings of the first reviewer, asked again at this head: both closed, RUN
- No thermometer, entity at -5 and then -7.83: the first state of a start is -5.0 and -7.83 (base 5.0 and 5.0).
- A restart with the entity silent: state and plan -7.83 (base 5.0); log and notice say the last known outdoor temperature, no longer the last forecast.

## Each roster finding: closed by what, and does its check (tests/features_cycle.py, from line 2160) fail without it
- D1-s2-01: closed by WeatherFeed.look, coordinator._outdoor_level, accuracy.last_outdoor: yes, and RUN above.
- D1-s3-01: closed by forecast_reply_problem and _with_temperatures: yes.
- D1-s3-02: half, see 2.
- D1-s3-71 and carry (b): closed by prices_from_tibber_payload; 54 odd shapes, a good reply as control: yes.
- D1-s3-72 and carry (a): closed in the code, check_token wants a viewer. The carry names three answers; the check has the empty answer and the empty data, not the empty error list, so that one could come back unseen.
- D1-s3-78: closed, asked each cycle, named once: yes. That every cycle asks is checked by a text search of the source only.
- D1-s3-79: closed, one latch per source, six arms: yes.
- D10-s1-02: closed by tibber.reply_failure; four refusals, five other failures as control: yes.
- D10-s1-74: closed, account compared at reauthentication, no fallback among several entries: yes.
- D14-s1-02: closed for the Tibber address, the scenario prefix and the two channels. Still written in two modules each, as on the base, and not named by the check: PRICE_SOURCE_ENTITY (const.py:39, replay_doc.py:231), KEEP_MONTHS (ledger.py:48, wear.py:33), MODE_NONE (grid_fee.py:98, mixing_valve.py:36), _SLACK (approach.py:47, runs.py:61), _TALLY_MAX (dhw_approach.py:43, duty_switch.py:104). Whether they were judged to be separate facts is not settled.
- D2-s3-71: closed in covering_index: yes, and RUN on days of 23, 24 and 25 hours in quarters, listed once and twice: every quarter right, nothing past the end; sibling in 6.
- D2-s3-72: closed, sigma takes the size of the level: yes.
- D2-s3-78: closed: yes, and RUN: 15 in cents reads 0.15 (base 15.0), 15 in dollars 15.0 on both.
- D9-s1-75: closed by bisection; 2400 random spans equal to the full scan: yes.

## Suspicions, not settled
- Both Tibber price queries now also ask for userId, and there is no query without it: were the field ever refused, every Tibber home would lose its prices. The builder notes that a known client library asks for it. One live query before the release settles it.
- After Reconfigure to another Tibber account the old one stays noted until the first good price reply; a token refused in between would make the right new token read as the wrong account.
- Intervals of a silent weather entity are stored with the held outdoor temperature as if measured, and learning_freeze.py has no line on it. What the learner takes from them is not followed.

## Followed and found right
- RUN: thermometer and healthy hourly weather over a day: state and plan identical on both trees, five of five. Fahrenheit and miles: identical until the forecast ends, then the last day at the level the entity shows. Warnings once per outage in every walk.
- PATH: open_meteo.py (both searches, equal stamps, one or both sources silent); first day after v12.0.0 (the account is written once, before the update listener exists, no reload); two entries (the notice of one stays when the other unloads); wind, rain, humidity, snow, heater, power cut and known prices for a healthy feed.

Left: the homes with an ECL110 controller, pumps, power cut, snow and two Tibber entries hour by hour; negative levels in extend_price_series; the ledger month in which the cent repair lands; the documentation page on a missing forecast; the suspicions above.
