Fix review: request-changes eae08981da66b897a69132b48eed30cd6302ea13

One block (item 1). All 14 findings are closed in code, none by text alone. Judged as the delta over c30f79a4c5.
Docs: what stands in once the forecast has ended and the entity is silent; two notices; the other-account refusal; the entity's own temperature | frost hold, outdoor reading, forecast, Reconfigure, Tibber, 5 °C | `docs/how-it-works.md` "Frost hold" ("or while the outdoor reading is stale or missing; with no outdoor sensor the weather forecast's value for now is the reading") and the `frost_hold` option text in the strings: false with item 1, true again once it is repaired.

1. BLOCK, frost protection (`weather_feed.py` `outdoor_now` -> `_repeated_row`; `coordinator.py` `arbiter_inputs` and `_space_facts`). A house without an outdoor sensor, 48 h of forecast at 6 °C, then provider and weather entity both silent. From +49 h, v12.0.0 and the base read None: the frost hold keeps the pump on and the tank stop may not stand. This head reads the last day's 6.0 °C, still at +144 h, so an idle step switches the pump off however cold it has become. The plan may stand on a repeated day; a protection may not. `frost_hold.py` says so itself: no back-filled or prior value is a reading.
   Repair tried on a copy: these two readers ask for the row that covers now, else what the entity shows, else None. Both then answer as the base does, and features_inputs.py stays green with and without it, so no check asks: the repair owes one for each reader.
   Carry: #5090
2. Same cause, on the screen: the Outdoor Temperature sensor shows that repeated value as `weather_forecast` without an end; the base showed unknown. Settle it with item 1 (`outdoor_forecast_temperature` in `_grid_view`).
   Carry: #5090
3. Note: `_outdoor_level` counts a repeated row as known, so it is stored as a fresh sample and the seven days of `_STORED_LEVEL_MAX_AGE` begin again at each one.
   Carry: #5090
4. Note: a house whose supply was held all the time (no power meter) stores no sample, so after a restart in silence it stands on the model's 5 °C again, as the base does. The frost hold reads None there and is safe.
   Carry: R13-SEAM-NOTICES
5. Note: `userId` is a nullable String on `Viewer` in Tibber's public schema (reference page and introspection, read today without a token), so not tied to an account type. An answer without it notes no account, and reauthentication then accepts any token, as before. Were the field withdrawn, both price queries would fail, since neither is asked without it.
   Carry: dismissed: published schema field

Readers when the outdoor temperature is unknown: state and plan take the last known level, then the default, and the log says which; frost hold and tank stop read None (safe) except in item 1; the space pump's 0 °C rail reads the state, as before.

Finder's harnesses, base -> head (moved names ported; I read the ports' diffs, they are renames): 5090 empty reply 20.0 -> 0.0 K and 7.66 -> 46.09 kWh, ended 16.0 -> 0.0 K; 5262 17.01/17.30 -> 0.00 K, marked stale; 5180 12 and 7 warnings -> 2 and 1; 5185 15.0 -> 0.15; 5189 1 and 4 steps -> 0; 5219 1 -> 0; 5220 2 -> 0; 5248 2 -> 0; 5258 -0.834 -> 0.233; 5263 3 -> 0; 5264 3 -> 0; 5272 wrong entry 1 -> 0, other account flat at 1 by design (it stubs the token check), the repository's own check covers it; 5395 9 -> 5, the five left are separate rules or pinned equal; 5436 158.8 -> 1.0 ms.
Null control at this head, sixteen houses: thermometer 0 moved, forecast only 16 moved and all explained by #5090, silent weather 16 moved and none colder.
Attacked, no fault found: prices hourly, 15-minute and mixed, on a normal day and both clock changes, every stamp twice, a gap, one row, negative; weather of 12, 24 and 48 h, held past its end, an entity without hourly data, silent from birth, 6.5 h stale, a restart, a forecast over both clock changes; no power meter: no false immersion event.
Mutants: eight hand breaks (entity rank, repeated day, too few temperatures, token refusal, account, twice-stamp, spread, silent source) all turn features_inputs.py red; the clean head is green. The mutation table was not run again.
stress `summer/1z/space/valve`, 20 paired solves by turns: median CPU 125.9 ms at the base, 127.4 ms here; no solver file in the diff. Not a regression.
doc_claims.py and structure.py: whole at this exact head, green. entities.py: whole at this exact head, all 3533 checks green.
Not run here: the whole gate, prepr, a live price query with a token.

The join must keep:
- R13-SEAM-READINGS: conflicts in coordinator.py. Its `_current_humidity` (rows with a humidity, covering now) belongs in `WeatherFeed.humidity`; `record_secondary` has no `live_fee` there: drop the argument.
- R13-DAY-RECORD: conflicts in coordinator.py and docs/architecture.md; an added line reads `_immersion_active`, now `_immersion.active`.
- R13-SEAM-NOTICES: conflicts in coordinator.py and pump_signals.py. Its `record_immersion` and `_weather_stale_since` rules live in `event_watch.py` now; the start of an outage has to survive a reload.
- R13-SOLVE-INPUTS: conflicts in tests/features.py alone; its coordinator.py merges as text, so search it for the old names.
