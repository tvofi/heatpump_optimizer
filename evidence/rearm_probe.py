"""Reviewer-built probe (not the finder's): an ON write after the pump entity changed, old entity's restore raising."""
import asyncio
from harness import FakeEntry, FakeHass, FakeState
from heatpump_optimizer import circulation as circ, off_restore as orr
async def main():
    hass = FakeHass({"switch.a": FakeState("off"), "switch.b": FakeState("off")})
    entry = FakeEntry(data={}, entry_id="probe_rearm")
    cfg_a = {"space_circulation_pump_entity": "switch.a"}
    await circ.command(hass, entry, cfg_a, circ.SPACE, False, "t")
    print("armed after A:", await orr.async_armed_entry(hass, entry, circ.SPACE))
    fail = {"on": True}
    async def h(call):
        if fail["on"] and call.data["entity_id"] == "switch.a":
            raise RuntimeError("gone")
    hass.services.async_register("homeassistant", "turn_off", h)
    hass.services.async_register("homeassistant", "turn_on", h)
    cfg_b = {"space_circulation_pump_entity": "switch.b"}
    n0 = len(hass.services.calls)
    await circ.command(hass, entry, cfg_b, circ.SPACE, True, "t")
    print("calls with A failing:", [(s, d["entity_id"]) for _, s, d in hass.services.calls[n0:]])
    fail["on"] = False
    n0 = len(hass.services.calls)
    await circ.command(hass, entry, cfg_b, circ.SPACE, True, "t")
    print("next cycle, A answers:", [(s, d["entity_id"]) for _, s, d in hass.services.calls[n0:]])
    print("armed now:", await orr.async_armed_entry(hass, entry, circ.SPACE))
asyncio.run(main())
