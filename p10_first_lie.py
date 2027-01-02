"""The FIRST write of every slot raises though the device took it (a timeout); the plan goes on; then the exit.
  go.sh <tree> p10_first_lie.py
Prints each entity that does not stand at what it read before the optimizer."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from p9_cells import *

CURVE = {"number.offset": "22"}


async def cell(duties, kind, how, lost):
    """lost: the calls raise and nothing arrives (control), else they raise and the value arrives."""
    over = {"heat_curve_target_kind": kind}
    if kind == "persistent":
        over.update(heat_curve_persistent_min_dwell_minutes=15)
    hass, entry = plant("switch", **over)
    if kind == "persistent":
        st = hass.states.get("number.offset")
        st.state, st.attributes["min"], st.attributes["max"] = "22", 10, 40
    real, bad = hass.services.async_call, {"on": True}

    async def call(domain, service, data=None, **kw):
        if bad["on"] and lost:
            raise RuntimeError("timeout")
        out = await real(domain, service, data, **kw)
        if bad["on"]:
            raise RuntimeError("timeout")
        return out
    hass.services.async_call = call
    base = read(hass, ALL)
    c = await start(hass, entry, duties[0] * 200, True)
    first = {e: v for e, v in read(hass, ALL).items() if norm(v) != norm(base[e])}
    bad["on"] = False
    for i, d in enumerate(duties[1:]):
        await run_pass(c, d * 200, 32 + 30 * i, True)
        P._r11ar_settle(hass)
    dt_util.freeze(T0 + timedelta(minutes=200))
    if how == "off":
        await c.async_set_mode(MODE_OFF, refresh=False)
        P._r11ar_settle(hass)
        for m in (215, 230):
            await P._r11ar_cycle(c, m, post=True)
            P._r11ar_settle(hass)
    else:
        entry.disabled_by = "user"
        await ha_unload_entry(integ, hass, entry)
        P._r11ar_settle(hass)
    now = read(hass, ALL)
    return len(first), [(e, "person", base[e], "first", first.get(e), "after", now[e]) for e in ALL if norm(now[e]) != norm(base[e])]


if __name__ == "__main__":
    print("tree", os.path.basename(os.getcwd()))
    n = Counter = 0
    for lost in (False, True):
        for kind in ("offset", "persistent"):
            for duties in ("sss", "ddd", "sds", "dsd", "sdd", "s"):
                for how in ("off", "disable"):
                    moved, left = run(cell(duties, kind, how, lost))
                    n += bool(left)
                    if left:
                        print("   ", "lost" if lost else "arrived", kind, duties, how, "moved", moved, left)
    print("RESULT cells left", n, "of 48")
