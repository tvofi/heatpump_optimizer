"""D6 strings_00 F3: does pump duty Off write the pump's operating mode? Key: select_option calls sent."""
import asyncio, sys, types
sys.path[:0] = ["tests/hastub", "."]
from custom_components.heatpump_optimizer import supply_hold, pump_arbiter, const
from custom_components.heatpump_optimizer.arbiter_record import ArbiterState
NO_COOLING = sys.argv[1] if len(sys.argv) > 1 else "1"
DUTY = sys.argv[2] if len(sys.argv) > 2 else "off"
class St:
    def __init__(s, state, attrs): s.state, s.attributes = state, attrs
calls = []
class Services:
    async def async_call(self, domain, service, data=None, **kw): calls.append((domain, service, data))
class Hass:
    def __init__(s):
        s.services = Services()
        s._st = {"select.hp_mode": St("Cooling", {"options": ["Cooling", "Heating", "Heating + DHW", "DHW"]})}
        s.states = types.SimpleNamespace(get=lambda e: s._st.get(e))
cfg = {const.CONF_HEAT_PUMP_MODE_ENTITY: "select.hp_mode", const.CONF_PUMP_DUTY_MODE: DUTY,
       const.CONF_NO_COOLING_CIRCUIT: NO_COOLING == "1"}
inp = types.SimpleNamespace(hass=Hass(), config=cfg, mode=const.MODE_AUTO, entry_released=False)
class Entry:
    entry_id = "x"
entry = Entry()
held = ArbiterState()
asyncio.run(supply_hold.return_heating(entry, held, inp))
print("PUMP_DUTY_MODE=%s NO_COOLING=%s" % (DUTY, NO_COOLING))
print("MODE_WRITES=%d" % len(calls), calls)
