"""The pass at a supply switch-on while the space set-point entity reads `unknown` (available, no number yet)."""
import asyncio, os, sys
sys.path[:0] = [os.path.join(os.getcwd(), "custom_components")]
from datetime import timedelta
from harness import FakeState
from plants import _PA_T0, _PA_TUYA, _PaCoord
from heatpump_optimizer import pump_arbiter as pa
from heatpump_optimizer.entry_config import EntryConfig
coord = _PaCoord(_PA_TUYA, duties="s" * 16, flow=True)
coord._config = EntryConfig.from_mapping({**coord._config, "heat_pump_switch_entity": "switch.hp"})
water = "number.water_set"
def passed(minute, reading, on, since):
    coord.device(water, reading)
    coord.hass.states.set("switch.hp", FakeState(on, last_updated=_PA_T0 + timedelta(minutes=since)))
    n = len(coord.hass.services.calls)
    try:
        asyncio.run(pa.apply(coord, _PA_T0 + timedelta(minutes=minute)))
        said = "ok"
    except Exception as err:
        said = f"RAISED {type(err).__name__}: {err}"
    writes = [(c[1], c[2].get("entity_id"), c[2].get("value", c[2].get("option"))) for c in coord.hass.services.calls[n:]]
    print(f"minute {minute:g} switch={on} set-point reads {reading}: {said}; writes {writes}; held {sorted(pa.state_for(coord).written)}")
passed(5, "25", "off", 0)          # pump off: it shows its own 25 degC
passed(6.05, "unknown", "on", 6)   # switched on 3 s ago, the entity has no number yet
passed(8, "45", "on", 6)           # settled
