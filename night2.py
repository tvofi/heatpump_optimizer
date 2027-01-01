"""A night register whose range holds no value on its step: what the slot's writer sends. usage: night2.py (cwd = tree)"""
import sys, asyncio, logging
sys.path[:0] = ["tests/hastub", "tests", "custom_components"]
import solve_state  # noqa
from types import SimpleNamespace
from harness import FakeEntry, FakeHass, FakeState
from heatpump_optimizer import pump_arbiter as a, pump_slots as s
logging.disable(logging.CRITICAL)
print("night keys", a._NIGHT_KEYS)
slot = sorted(a._NIGHT_KEYS)[0]
for lo, hi, st in ((0.5, 23.5, 1.0), (1.2, 1.8, 1.0), (21.5, 21.9, 1.0), (0, 23, 1)):
    for want in (1, 22):
        hass, sent = FakeHass({"number.n": FakeState("5", attributes={"min": lo, "max": hi, "step": st})}), []

        async def call(d, srv, data=None, blocking=False, **_k):
            sent.append(data.get("value"))
        hass.services.async_call = call
        v = a.plain_number(a.on_entity_grid(hass, "number.n", want))
        ok = asyncio.run(s.send(hass, FakeEntry(data={}), slot, "number.n", hass.states.get("number.n"), v))
        print("range", lo, hi, "step", st, "asked", want, "sent", sent, "landed", bool(ok), "" if all(lo <= x <= hi for x in sent) else "OUTSIDE THE RANGE")
