"""Attack 3, the fault hold and the block behind a hung cycle; attack 4, unload and stop while it hangs."""
import asyncio

from rig import OR, P
from s1 import show
from s2 import ALWAYS, FAULT, st
from heatpump_optimizer import boost

BARE = {"heat_curve_displace_entity": None, "ecl110_displace_set_topic": "", "ecl110_command_topic": "",
        "compressor_freq_entity": None, "mixing_valve_write_entity": None, "mixing_valve_mode": "none",
        "heat_pump_mode_entity": None, "dhw_setpoint_entity": None, "space_setpoint_entity": None,
        "dhw_disinfection_switch_entity": None, "vvc_pump_entity": None, "pump_duty_mode": "off"}
K = {"cfg": {**BARE, **FAULT["cfg"]}, "states": FAULT["states"]}


def F(on, off=None):
    a = {on: [st("binary_sensor.fault", "on")]}
    if off:
        a[off] = [st("binary_sensor.fault", "off")]
    return a


def block(c, _h, _p):
    return boost.set_block(c, "all", 8 * 60)


async def unload(c, hass, entry, go, put):
    """A reload's unload while the cycle hangs."""
    async def restore():
        await OR.async_unload(hass, entry, c.effective_config, final=False)
    loop = asyncio.get_running_loop()
    t0, t = loop.time(), go(c.async_shutdown(restore))
    await asyncio.wait({t}, timeout=12)
    return ("unload", round(loop.time() - t0, 1), t.done(), hass.states.get("switch.hp").state, OR.diagnostics(entry)["armed"])


async def stop(c, hass, entry, go, put):
    loop = asyncio.get_running_loop()
    t0, t = loop.time(), go(OR.async_let_go(hass, entry, c.effective_config, "stop"))
    await asyncio.wait({t}, timeout=15)
    return ("stop", round(loop.time() - t0, 1), t.done(), hass.states.get("switch.hp").state)


if __name__ == "__main__":
    for d, extra in (("switch only", K), ("all outputs, duty off", FAULT)):
        show(f"{d}: fault from 80, hang 61", actions=F(80), hang="weather", **extra)
        show(f"{d}: fault 32-170, hang 91", actions=F(32, 170), hang="weather", at=91, **extra)
        show(f"{d}: fault 32-170, solves fail from 91", actions=F(32, 170), fail_solves=set(range(4, 99)), **extra)
        show(f"{d}: fault 32-100, hang 91", actions=F(32, 100), hang="weather", at=91, **extra)
        show(f"{d}: fault from 32, hang 91", actions=F(32), hang="weather", at=91, **extra)
    show("full block at 45, hang", actions={45: [block]}, hang="weather")
    show("full block at 45, solves fail", actions={45: [block]}, fail_solves=ALWAYS)
    for h in ("weather", "mqtt", "switch.hp", "number.valve"):
        for hrs in (0.5, 3):
            for what in (unload, stop):
                r = show(f"{h} hangs, {what.__name__} at {hrs} h", hang=h, at=31 if h == "switch.hp" else 61, hours=hrs, after=what)
                print("    ", r and r["after"])
