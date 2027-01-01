"""Log and error strings of the seat's Python files, driven through the function that emits them."""
import asyncio
from probelib import check
from harness import FakeHass
from custom_components.heatpump_optimizer import const, coordinator, setup_slots


def valve_message():
    """smart_write's refusal names exactly the domains the valve slot takes, and each of them is written."""
    class S:  # a state with a target and a range for every domain
        state = "40"; attributes = {"temperature": 40, "min_temp": 5, "max_temp": 70, "min": 5, "max": 70, "step": 1, "unit_of_measurement": "°C"}
        last_reported = last_updated = last_changed = None
    def answer(domain):
        hass = FakeHass({}); hass.states.get = lambda _e: S()
        hass.calls = []
        async def call(d, s, data=None, **k): hass.calls.append((d, s))
        hass.services.async_call = call
        why = asyncio.run(coordinator._valve_write_problem(hass, f"{domain}.x", 40.0)); return why, hass.calls
    refusal = answer("sensor")[0]
    written = {d for d in ("number", "input_number", "climate", "water_heater", "select", "switch") if answer(d)[0] is None and answer(d)[1]}
    # print("valve domains written:", sorted(written), "| refusal:", refusal)
    takes = set(setup_slots.ASSIGNABLE_KEYS[const.CONF_MIXING_VALVE_WRITE_ENTITY])
    named = {d for d in ("number", "input_number", "climate", "water_heater", "select", "switch") if d in refusal.split("can command")[1].replace(",", " ").split()}
    return named == takes and takes <= written


check("coordinator.py#smart_write can command", "the refusal names exactly the domains the slot takes, all written", valve_message)
