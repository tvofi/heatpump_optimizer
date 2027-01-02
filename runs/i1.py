"""The note's table after the live review, as literally as it reads, on the prototype's own module: what each home is told."""
import sys
from heatpump_optimizer import const as c, input_rank as R
from heatpump_optimizer.thermal_model import learner_unmetered, probe_install
I, H = R.Input, R.House
FREQ = c.CONF_COMPRESSOR_FREQ_SENSOR
unm = lambda h: learner_unmetered(h.config) is not None
rows = [r for r in R.INPUTS if r.key != c.CONF_HOUSE_POWER_ENTITY]
at = next(i for i, r in enumerate(rows) if r.key == c.CONF_POWER_ENTITY)
rows.insert(at + 1, I(FREQ, "most", "measured", "heat loss not learned (either one is enough)", unm))
rows[:0] = [I(c.CONF_HOUSE_POWER_ENTITY, "needed", "estimated", "what the rest of the house draws", lambda h: bool(h.config.get(c.CONF_PEAK_TARIFF_ENABLED) or h.config.get(c.CONF_FUSE_GUARD_ENABLED))),
            I(c.CONF_BUFFER_TANK_TEMP_ENTITY, "needed", "estimated", "a fire earns no credit", lambda h: bool(h.config.get(c.CONF_WOOD_FURNACE_ENABLED)))]
R.INPUTS = tuple(rows)
base = {c.CONF_INDOOR_TEMP_ENTITY: "sensor.i", c.CONF_OUTDOOR_TEMP_ENTITY: "sensor.o"}
sw = {**base, c.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.p", c.CONF_SPACE_SETPOINT_ENTITY: "number.s"}
homes = {
 "first setup, nothing": {}, "switch+setpoint": sw, "switch+setpoint, freq sensor": {**sw, FREQ: "sensor.f"}, "switch+setpoint, meter": {**sw, c.CONF_POWER_ENTITY: "sensor.p"},
 "declared on/off": {**base, c.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.p", c.CONF_COMPRESSOR_MODULATION: c.COMPRESSOR_MODULATION_ON_OFF},
 "declared on/off, freq sensor": {**base, c.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.p", c.CONF_COMPRESSOR_MODULATION: c.COMPRESSOR_MODULATION_ON_OFF, FREQ: "sensor.f"},
 "switch, COP sensor": {**base, c.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.p", c.CONF_COP_ENTITY: "sensor.cop"},
 "switch, heat+electric counters": {**base, c.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.p", c.CONF_HEAT_ENERGY_ENTITY: "sensor.h", c.CONF_ENERGY_ENTITY: "sensor.e"},
 "switch, COP sensor that is the maker's estimate": {**base, c.CONF_HEAT_PUMP_SWITCH_ENTITY: "switch.p", c.CONF_COP_ENTITY: "sensor.cop", c.CONF_COP_SOURCE: c.METER_SOURCE_ESTIMATE},
 "wood, no store": {**base, c.CONF_WOOD_FURNACE_ENABLED: True}, 
 "wood + buffer as a store": {**base, c.CONF_WOOD_FURNACE_ENABLED: True, c.CONF_MIXING_VALVE_MODE: "smart_write", c.CONF_MIXING_VALVE_WRITE_ENTITY: "number.v", c.CONF_BUFFER_TANK_VOLUME: 750.0},
 "fuse guard": {**base, c.CONF_FUSE_GUARD_ENABLED: True},
}
if __name__ == "__main__":
    for name, cfg in homes.items():
        m = R.missing(cfg); keys = [r.key for r in m]
        twice = {k for k in keys if keys.count(k) > 1}
        print(f"{name:48} cop_measured {probe_install(cfg).cop_measured(False)!s:5} unmetered {learner_unmetered(cfg)} {'TWICE '+str(twice) if twice else ''}")
        for r in m: print("     ", r.gain, r.key, "|", r.loses)
