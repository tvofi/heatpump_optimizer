A zone made on the zone pages is never read from its room thermometers

In v12.0.0 a zone after the first that was made on the zone pages (setup or options) is never read from the room thermometers chosen for it. The plan starts that zone at the indoor reading, and after that carries its own estimate.

**Who is affected.** Every home with zone groups made on the zone pages, two zones or more, since v12.0.0, the first release with those pages. One-zone homes and two-floor homes without zone groups are not.

**What it does.** With the thermometer of zone two at 18.0 degC and the house at 21.0, the plan holds zone two at 21.0 and then at 20.6 to 21.5. It buys 3 to 9 kWh of electricity a day too little (direct emitters and slab, two and three zones, -5 and +5 degC outdoors, made-up prices). Whether the thermometer reads 18.0 or 21.0 changes no figure of the plan.

**Cause.** `read_groups` in `inputs.py` reads `sensor_entity` only. The pages store a zone's `rooms` and have no field for `sensor_entity`, so every zone but the first answers that nothing reads it, and the zone keeps the temperature carried from before.

**Expected.** The plan starts a zone at the temperature its own room thermometers show, and falls back to its own estimate when they cannot be read.

**Not part of this issue.** The zones' learned heat loss also asks for `sensor_entity` and says `no_sensor` for such a zone. That waits for its own measurement.
