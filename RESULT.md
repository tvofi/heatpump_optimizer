INCOMPLETE
# R13-PRICE-SOURCES: how to start it, and whether its place in the plan stands
"Measured" ran in the scripts beside this file; "read" is from source only. Nothing ran on a real Home Assistant. An "asked source" is one whose prices come only by calling an action.
Heads: feed branch `handoff-wip/r13-seam-feeds-wip` at 12ca8d0271 (parts 0 to 8 of the shape trial gave the same output at 9e7bf466d9) and settings table `handoff-wip/r13-settings-table-wip` at 4fe52c8cbc. Home Assistant 2025.6.0 (oldest supported) with pynordpool 0.3.0, and 2026.12.4 (newest) with 0.4.0; 2027.1.0b0 differs from it only in Nord Pool's texts. Main was read at 33fe6194ce.
## Answers
1. **The place in the plan stands, after both R13-SEAM-FEEDS and R13-SETTINGS-TABLE** (read from the two branches). The asking half can be built and tested as soon as the feed lands, but no new home reaches it until the form accepts the sensor, and the settings table rewrites that form and its seven text files (about 405 changed lines in each). The group's file list misses `price_feed.py`, `coordinator.py`, `debugger.py`, `manifest.json`, `translations/` and `README.md`. Wrong later if the settings table lands without its changes to `config_flow.py`.
2. **The feed and its reader need no change to carry a source that must be asked; the form, the notices and the debug bundle do.** Measured: the answer recorded in Home Assistant's own test (SE3, 1 and 2 October 2025, 96 quarters a day), written as the attributes the reader already knows (`raw_today`, `raw_tomorrow`, `unit_of_measurement` SEK/MWh), goes through `pull_prices` and `PriceFeed` as they stand and gives all 136 quarters from 14:05 to the end of tomorrow. Control: the HACS Nord Pool sensor filled with the same days gives the same prices. Wrong later if `pull_prices` no longer reads a state it is handed.
   - Smallest change: one new object that keeps the raw answer for each Oslo day, asks for the days it lacks, and is handed to `pull_prices` as if it were the price sensor's state, where `_fetch_tibber_prices` passes `_price_entity_state` today. The class `Asked` in `trial_state.py` is a trial of that object.
   - Measured over one day of 30-minute cycles with a stand-in for the action: 2 calls, and tomorrow in the plan at 13:05 when published at 12:57. With the service down from 13:00 to 14:20, 3 calls fail, tomorrow is in at 14:35 and the rest of today stays known. Started with nothing held while the service is down from 00:00 to 02:20, there are no prices until 02:35.
   - Keep the raw answers, not the feed's rows, which already carry VAT and surcharge. Measured: VAT taken off at 15:00 is out of the prices at 15:05 without a new call.
   - Do not show today alone once tomorrow is known. `take` replaces everything held, and the plan falls from 134 known quarters to 38 (measured). A sensor that loses `raw_tomorrow` for a while has that effect now, on the feed branch (measured) and on main (read).
3. **Ask in the cycle, only for a delivery day not yet held, and for tomorrow from 12:45 Oslo time.** Tomorrow then arrives as early as with Tibber. Measured on a model of each release's store, written from its source, over the offsets of cycle and poll, with prices out at 12:57 and a 30-minute cycle:

   | Rule | Minutes from publication to plan, mean / max | Most requests to Nord Pool a day |
   |---|---|---|
   | Tibber asked every cycle (control) | 13.5 / 27 | 0 |
   | Only what the integration's own hourly poll holds | 16.5 / 30 on 2025.6.0, 45.5 / 87 on 2026.12.4 | 0 extra |
   | The action for both days, every cycle | 13.5 / 27 | 96 on 2025.6.0, 28 on 2026.12.4 |
   | The action only for a day not held | 13.5 / 27 | 2 |

   With prices out at 13:42 the delay is the same and at most 3 requests are made. Both publication times are assumed. Wrong later if prices come out before 12:45 or the cycle length changes.
4. **Six HACS integrations are refused only for what they call their attributes.** Measured: setup's check, `price_entity_error`, answers `price_entity_no_series` for all six, as it does for Home Assistant's own Nord Pool sensor. With the names below as a table in the row rule (`price_rows` and `entity_rows`, trial only), all six give 136 of 136 quarters and the right prices, and the HACS Nord Pool sensor reads as before. The sensors were built from each integration's source and filled with the recorded prices, not taken from running homes.

   | Integration | Installs | Lists | Start and price |
   |---|---|---|---|
   | EPEX Spot | 4,321 | `data` | `start_time`, `price_per_kwh` |
   | Energi Data Service | 3,003 | `raw_today`, `raw_tomorrow` | `hour`, `price` |
   | ENTSO-E | 1,439 | `prices_today`, `prices_tomorrow` | `time`, `price` |
   | Frank Energie | 1,139 | `prices` | `from`, `price` |
   | Strømligning | 788 | `prices` | `start`, `price` |
   | GE-Spot | 93 | `today_interval_prices`, `tomorrow_interval_prices` | `time`, `value` |

   That is 10,783 installs, against 8,236 for Home Assistant's own Nord Pool and 8,428 for the HACS one (public analytics, 623,100 homes reporting; a home can have several, and how many run this integration is not known). `README.md` line 289 and the docstring at `price_model.py` line 851 name ENTSO-E as exposing `raw_today` and `raw_tomorrow`; its source at cbdf67ac0e73 does not. It also publishes the same hours again as `prices`, so use the first list that reads, never all. Wrong later if an integration renames its attributes.
5. **Three more of Home Assistant's own integrations give tomorrow only through an action** (read): EnergyZero (2,983 installs, `get_energy_prices`), easyEnergy (406, `get_energy_usage_prices`) and OMIE (158, `get_prices_for_date`, not in 2025.6.0). OMIE's action has the same name and rows as Nord Pool's but answers per kWh. Measured with 25 % VAT and a surcharge of 0.1: read with Nord Pool's unit, its first price is 0.1008 instead of 0.8779 and nothing complains, so each source must state its own unit. The other two call the start `timestamp`, which the reader does not know (measured: no rows).
6. **A missing unit cannot be told from the size, and nothing says so today.** Measured on one day's prices from a sensor with no unit, which setup accepts each time: SEK per kWh gives a median of 0.84 per kWh, which is right; öre per kWh gives 84.18; SEK per MWh gives 660.68 and loses 33 of 96 rows to the plausibility bound; EUR per MWh gives 76.53 and loses none. Control: öre with the unit `öre/kWh` gives 0.84. The question belongs in `price_entity_error`, which has the sensor's state and only async callers. The export price and the grid fee go through the same check, `_audit_price_units` (read). A unit it cannot read raises a notice, but the raw number is still used (read); of 21 unit texts tried only `Kč/kWh` is not read.
## The action, `nordpool.get_prices_for_date` (read in both releases unless marked)
- It needs `config_entry` and `date`; `areas` and `currency` default to the entry's own. One area as text works on both releases; 2025.6.0 refuses a list. Leave `currency` out: our figures already take the sensor's currency (`figure_currency`), and 2026.12.4 answers from its own store only in the entry's currency. The unit is then the entry's `currency` and `/MWh`.
- It answers `{area: [{start, end, price}]}` in UTC, per MWh without saying so, in the market's own steps: 96 quarters a day now, 24 hours in the 2025.6.0 recording.
- Before tomorrow is out it answers `{area: []}`, not an error. That must not count as an outage.
- The date is the delivery day in Oslo. Measured: a home in Helsinki that restarts at 00:30 and asks by its own date gets no price for now, and by Oslo's date it does; in Stockholm both work. Days of 92 and 100 quarters read correctly (measured).
- A home has at most one entry, holding all its areas. The sensor the person picks leads to the entry (`config_entry_id` in the entity registry) and to the area (its device's identifier `("nordpool", area)`), so no new field is needed.
- A dead service, measured on both library versions with a stand-in session: HTTP 500 or 401 costs 4 requests and 21 s, or 53 s when each reply is slow; a time-out costs 8 s; no connection fails at once. Control: an empty answer costs 1 request and no wait. The cycle waits for the ask, so the ask needs its own time limit.
## Traps
- `aiohttp.ClientError` leaves the action unwrapped on both releases, and `TimeoutError` on 2025.6.0 (read). The cycle's `fetch_error` turns both into a notice that says Tibber could not be reached (measured), so the asked source must make its own failure. With nothing held, the empty lists fail as a price entity that publishes no today/tomorrow series (measured), which is wrong here too.
- The HACS Nord Pool uses the same domain, `nordpool`, but has no such action (read), so `has_service` tells the two apart.
- With two areas the integration removes both areas' devices as the first step of its setup and makes them again in the last, so a look-up in between finds nothing: treat that as a failed call and look again. `after_dependencies` in our manifest lacks `nordpool` (read).
- The debug bundle's replay takes prices from a Tibber sensor's recorded states, or from the picked sensor's recorded `raw_today` and `raw_tomorrow`. An asked source has neither, so its replay would have no prices until the picked sensor counts as the price series (read: `debugger.py` line 636, `replay_doc.py` line 80).
## First failing tests (with a short fixture of your own: the recorded days are Home Assistant's, Apache-2.0)
1. Setup accepts Home Assistant's own Nord Pool sensor when the action exists and refuses it when it does not.
2. An answer per MWh gives the same plan prices as the HACS sensor, and a home in Helsinki at 00:30 asks for Oslo's date.
3. Tomorrow's call fails while today is held: no known quarter is lost.
4. One day makes one call for today, none for tomorrow before 12:45 Oslo time, and none once tomorrow is held; an empty answer raises no notice.
5. After a time-out, a lost connection or an entry that is not loaded, the cycle runs on the held prices and no notice names Tibber.
6. Setup asks once about a sensor without a unit and keeps the answer; it never asks about a unit it can read.
7. Each sensor in answer 4 reads, and the HACS Nord Pool sensor reads as before.
8. The debug bundle of a home with an asked source carries its prices.
## To decide
Should the table of names in answer 4 go into this group (suggested: yes, it is the same row rule)? Should the unit question cover the export price and the grid fee (suggested: yes)? Should EnergyZero, easyEnergy and OMIE follow later as further asked sources (suggested: yes, not in this group)?

Left: try on a running Home Assistant how the entry and area are found from the picked sensor, the set-up order and the action itself; run the debug bundle's replay for such a home; check the shapes in answer 4 against sensors from running homes.
