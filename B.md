# B: zones from the setup form and their thermometers

**True.** A zone after the first that was made with the form is never read from its thermometer.

## Which homes, since when
- Every home with zone groups made on the zone pages (setup or options), two zones or three. The zones suggested through an assistant are saved by the same `build_groups`, so they are the same (by reading).
- Only a hand-written `sensor_entity` on a stored zone is read. One-zone homes and two-floor homes without zone groups are not touched.
- Since v12.0.0, the first release with the zone pages (v11.3.5 has no page or service that writes zone groups; by grep of config_flow and assistant). main (33fe6194ce) has the same lines; run there (direct, -5 °C, two and three zones, two solves) it gives the same figures.

## Probe
`zoneprobe.py` (beside this file; run from a tree root, argument `direct` or `slab`). The zones are made by driving the real setup-flow steps; then whole coordinator cycles (`_async_update_data`), 30 min apart, indoor 21.0, thermometer of zone two held at 18.0, made-up prices. "Reads it" is the same stored zones with `sensor_entity` filled in by hand. Control: the form's home with zone two at 21.0.
`zoneprobe2.py` takes emitters, outdoor temperatures and the number of cycles.

## What temperature the plan uses for zone two
- First solve after each start: **21.0**, the indoor reading. Then the model's own estimate: 20.95, 21.35, up to 21.45 after 3.5 h. Never 18.0.
- With the thermometer at 18.0 or at 21.0 every printed figure is the same, in every run and cycle.

## How much heat the plan differs (24 h of space heating, kWh electric)
Form / reads it, first solve, then the last solve of the run.

| emitter, zones, outdoor | first | last |
|---|---|---|
| direct, 2, -5 °C (after 3.5 h) | 36.9 / 42.1 (+5.2) | 34.5 / 43.1 (+8.6) |
| direct, 2, +5 °C (after 3.5 h) | 15.7 / 19.5 (+3.8) | 14.8 / 19.8 (+5.0) |
| direct, 3, -5 °C (after 3.5 h) | 36.9 / 40.8 (+3.8) | 34.5 / 42.6 (+8.2) |
| direct, 3, +5 °C (after 3.5 h) | 15.7 / 18.3 (+2.6) | 14.7 / 18.8 (+4.2) |
| slab, 2, -5 °C (after 1 h) | 37.9 / 42.3 (+4.4) | 34.1 / 39.3 (+5.3) |
| slab, 3, -5 °C (after 1 h) | 37.8 / 40.9 (+3.1) | 34.0 / 37.6 (+3.7) |

Direct, 2 zones, -5 °C, first solve: power now 1.2 kW against 5.0 kW; the first 3 h 7.0 against 12.5 kWh. The plan that reads the thermometer starts zone two at 18.0; the form's home plans it as warm and buys little heat for it. The probe holds the reading at 18.0, so the later columns are a room that does not warm up.

A thermostat (`climate`) in zone two with "room lift" switched on (off by default) raises that zone's floor (37.7 against 36.9 kWh on the first solve, direct, 2 zones, -5 °C), and the plan still starts from 21.0.

## The lines (v12.0.0; main in brackets)
- `inputs.py` 1517-1525 [1544-1553] `read_groups`: reads `group.sensor_entity` only; without one, the indoor reading for the first group and `None` for the rest.
- `coordinator.py` 4259 [4259]: the one call. The rooms' readings are already at hand there (`rooms.readings_of(self)`).
- `zone_learning.py` 148 [148]: `None` keeps the carried temperature.
- `zone_answers.py` 137-170 [same] `build_groups`: stores `rooms`, never `sensor_entity`; the form has no field for it. Its label is "Room thermometers in this zone".

## Smallest cure I see (not built)
In `read_groups`, a group without `sensor_entity` takes the mean of its own rooms' usable readings; with none usable it falls back as today. One function and its call. The first group with rooms of its own has the same gap (the indoor reading stands for it, by reading): decide whether its rooms should win.
Left over by that cure, each asking `sensor_entity` on its own: `zone_learning.py` 293 ("no_sensor" keeps the zone's split from learning), 88, 316 and 373, and `early_cutoff.py` `_thermometer`. One shared "this zone's thermometer" owner would cover them, but it also switches learning on, which needs its own measurement.

## Not measured
Real prices and weather, a real Home Assistant, a room that warms as it is heated, other valve and tank layouts, hot water (the probe's home has none).
