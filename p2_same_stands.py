"""C1: the first write equals the value to go back to, a later one does not, Home Assistant restarts, then the exit.
C2: a later write that equals the value to go back to fails at the device, then the exit.
Options of the select: full (all three), nospace (no heating-only, so the tank set-point is the gate)."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rig import *
from p1_restart_written import SLOTS, disk, restart, leave


def seed(hass, options):
    st = hass.states.get("select.pump_mode")
    if options == "nospace":
        attrs = dict(st.attributes)
        attrs["options"] = [o for o in attrs.get("options", []) if o not in ("Heating",)]
        hass.states.set("select.pump_mode", FakeState(st.state, attributes=attrs))


def rows(entry):
    d = disk(entry, "off_restore") or {}
    d = d.get("data", d)
    return {k.replace("pump_arbiter_", ""): (v.get("value"), v.get("written")) if isinstance(v, dict) else v for k, v in (d.get("armed") or {}).items()}


async def c1(night, options, first, then, exit_, talk=False):
    hass, entry = plant(night)
    seed(hass, options)
    base = read(hass, SLOTS)
    c = await start(hass, entry, first * 8, first != "-", minute=2)
    r0 = rows(entry)
    await run_pass(c, then * 8, 17, then != "-")
    P._r11ar_settle(hass)
    r1 = rows(entry)
    hass, entry, _ = await restart(hass, entry)
    c = entry.runtime_data
    dt_util.freeze(T0 + timedelta(minutes=17))
    await run_pass(c, then * 8, 18, then != "-")
    P._r11ar_settle(hass)
    before = read(hass, SLOTS)
    await leave(hass, entry, exit_)
    after = read(hass, SLOTS)
    if talk:
        print("   disk first", r0)
        print("   disk then ", r1)
        print("   before exit", before)
        print("   after exit ", after)
    return [(e, "person", base[e], "before exit", before[e], "after", after[e]) for e in SLOTS if norm(after[e]) != norm(base[e])]


async def c2(night, options, first, back, victim, exit_, again):
    hass, entry = plant(night)
    seed(hass, options)
    base = read(hass, SLOTS)
    c = await start(hass, entry, first * 8, first != "-", minute=2)
    real = hass.services.async_call

    async def broken(domain, service, data=None, **kw):
        ids = (data or {}).get("entity_id")
        if victim in (ids if isinstance(ids, list) else [ids]):
            raise RuntimeError("timeout")
        return await real(domain, service, data, **kw)
    hass.services.async_call = broken
    await run_pass(c, back * 8, 17, back != "-")
    P._r11ar_settle(hass)
    if again:
        hass.services.async_call = real
    before = read(hass, SLOTS)
    await leave(hass, entry, exit_)
    if not again:      # the device answers again a cycle later
        hass.services.async_call = real
        if exit_ == "off":
            await P._r11ar_cycle(c, 47, post=True)
            P._r11ar_settle(hass)
    after = read(hass, SLOTS)
    return [(e, "person", base[e], "before exit", before[e], "after", after[e]) for e in SLOTS if norm(after[e]) != norm(base[e])]


def tell(tag, coro):
    try:
        left = run(coro)
    except Exception as e:  # noqa: BLE001
        left = [("EXC", repr(e)[:300])]
    if left:
        print(" ", tag, left)
    return len(left)

if __name__ == "__main__":
    print("tree", os.path.basename(os.getcwd()))
    n1 = n2 = 0
    print("one in full: x then d, restart, off")
    run(c1(None, "full", "x", "d", "off", talk=True))
    print("one in full: x then s on a select without heating-only, silent rows")
    run(c1("switch", "nospace", "x", "s", "off", talk=True))
    for night in (None, "switch", "modbus"):
        for options in ("full", "nospace"):
            for first, then in (("x", "d"), ("x", "s"), ("x", "x"), ("d", "x")):
                for ex in ("off", "disable", "remove"):
                    n1 += tell(f"C1 {night} {options} {first}->{then} {ex}", c1(night, options, first, then, ex))
    for options in ("full", "nospace"):
        for first, back in (("d", "x"), ("s", "x"), ("s", "b")):
            for victim in ("select.pump_mode", "number.dhw_set"):
                for ex in ("off", "disable", "remove"):
                    for again in (True, False):
                        n2 += tell(f"C2 {options} {first}->{back} {victim} {ex} answers {'before' if again else 'after'}", c2(None, options, first, back, victim, ex, again))
    print("RESULT c1_left", n1, "c2_left", n2)
