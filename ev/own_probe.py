"""Own probe: four circulation findings, driven through off_restore alone. Run from a tree root."""
import asyncio, json, os, sys, types
sys.path[:0] = [os.getcwd()]
from custom_components.heatpump_optimizer import off_restore as o, circulation as c, const
class State:
    def __init__(s, v): s.state, s.attributes = v, {}
class Disk:
    def __init__(s, doc=None): s.doc = doc
    async def async_load(s): return s.doc
    async def async_save(s, d): s.doc = json.loads(json.dumps(d))
def world(**st):
    calls = []
    states = {"switch." + k: State(v) for k, v in st.items()}
    class Svc:
        async def async_call(self, dom, svc, data=None, *a, **k):
            e = (data or {}).get("entity_id"); calls.append((svc, e)); states[e] = State("on" if svc.endswith("on") else "off")
        def has_service(self, *a): return True
    return types.SimpleNamespace(services=Svc(), states=states, data={}), calls
class Entry:
    def __init__(s): s.entry_id, s.data, s.options, s.runtime_data = "e", {}, {}, None
disk = None
o._store = lambda hass, eid: disk
K = c.SPACE
cfg = lambda e: {os.environ["CKEY"]: e} if e else {}
async def main():
    global disk
    disk = Disk({"armed": {K: {"entity_id": "switch.a", "value": "junk"}}})
    h, calls = world(a="off"); await o.async_restore(h, Entry(), cfg("switch.a"), "off"); print("1 unusable baseline, pump off: calls", calls)
    disk = Disk(); h, calls = world(a="off"); e = Entry()
    ok = await o.async_arm(h, e, cfg("switch.a"), K); h.states["switch.a"] = State("on")
    await o.async_restore(h, e, cfg(None), "off"); print("2 armed", ok, "off, cleared from settings: calls", calls, "left", disk.doc["armed"])
    disk = Disk(); h, calls = world(a="off", b="unavailable"); e = Entry()
    await o.async_arm(h, e, cfg("switch.a"), K); h.states["switch.a"] = State("on")
    ok = await o.async_arm(h, e, cfg("switch.b"), K); n = len(calls)
    h.states["switch.a"], h.states["switch.b"] = State("on"), State("off")
    await o.async_restore(h, Entry(), cfg("switch.b"), "off"); print("3 moved", ok, ": at the move", calls[:n], "after a restart", calls[n:])
    disk = Disk(); h, calls = world(a="unknown"); e = Entry()
    ok = await o.async_arm(h, e, cfg("switch.a"), K); h.states["switch.a"] = State("off")
    await o.async_restore(h, e, cfg("switch.a"), "off"); print("4 unread at the first command, armed", ok, ": calls", calls)
    disk = Disk(); h, calls = world(a="on"); e = Entry(); await o.async_arm(h, e, cfg("switch.a"), K); h.states["switch.a"] = State("off")
    await o.async_restore(h, e, cfg("switch.a"), "off"); print("control, pump was on: calls", calls)
asyncio.run(main())
