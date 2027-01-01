"""Does the listener (pump_signals.standing) read a slot as the cycle does (pump_signals.read)? Every word, every domain, every slot.

cwd: the head's tree. Prints each (slot, domain, word) the two answer differently; the external-heat slot is judged against the
detector's own reading of a flag (a number there is a flue probe's).
"""
import sys
from datetime import datetime, timezone

sys.path[:0] = ["tests", "custom_components"]
from harness import FakeHass, FakeState  # noqa: E402
from homeassistant.util import dt as dt_mod  # noqa: E402

from heatpump_optimizer import const as c, inputs, pump_mode, pump_signals as ps  # noqa: E402

NOW = datetime.now(timezone.utc)  # the reader keeps its own clock
dt_mod.freeze(NOW)
WORDS = sorted(set(inputs.BOOL_TRUE) | set(inputs.BOOL_FALSE) | set(inputs.AMBIGUOUS_ACTIVITY_TOKENS) | set(pump_mode.cooling_spellings())
               | {"Cooling", "Heating", "Cool", "Heat", "Cooling + DHW", "Heating + DHW", "DHW (Hot Water)", "auto", "Auto", "heat_cool", "heat/cool",
                  "off", "on", "unknown", "unavailable", "", "0", "1", "2", "0.0", "1.0", "35.5", "nan", "inf", "Defrost", "defrosting", "fault", "E101",
                  "Cooling mode", "COOLDHW", "COOL", "HEATDHW", "cooling ", " ON ", "True", "False", "problem", "ok", "OK", "connected", "disconnected"})
DOMAINS = ("binary_sensor", "switch", "input_boolean", "sensor", "select", "input_select", "climate", "water_heater", "number", "input_number")
SLOTS = (c.CONF_HEAT_PUMP_DEFROST_ENTITY, c.CONF_HEAT_PUMP_ONLINE_ENTITY, c.CONF_HEAT_PUMP_FAULT_ENTITY, c.CONF_HEAT_PUMP_MODE_ENTITY)
OPTS = [None, ["Cooling", "Heating", "DHW (Hot Water)", "Cooling + DHW", "Heating + DHW"], ["cool", "heat", "auto"]]
bad, asked = [], 0
for slot in SLOTS:
    for domain in DOMAINS:
        for word in WORDS:
            for opts in (OPTS if slot == c.CONF_HEAT_PUMP_MODE_ENTITY else [None]):
                hass, entity = FakeHass(), f"{domain}.x"
                state = FakeState(word, last_updated=NOW, attributes={} if opts is None else {"options": opts})
                state.last_changed = NOW
                hass.states.set(entity, state)
                reader = inputs.InputReader(hass, {slot: entity})
                signals = ps.read(reader, None) if ps.read.__code__.co_argcount > 1 else ps.read(reader)
                cycle = ps.standing_now(signals, False)
                heard = ps.standing(slot, entity, state) if ps.standing.__code__.co_argcount == 3 else ps.standing(slot, state)
                asked += 1
                if ((heard,) if heard else ()) != tuple(cycle):
                    bad.append((slot.replace("heat_pump_", ""), domain, word, opts and len(opts), "cycle", cycle, "listener", heard))
print(f"asked {asked}, differ {len(bad)}")
for row in bad[:60]:
    print("  ", *row)
