"""Attacks 2-5: two writers, who must stay off, restart and clock, every kind of power control."""
import asyncio
import sys
from datetime import timedelta

from rig import OR, P, FakeState, dt
from s1 import show
from heatpump_optimizer import boost
from heatpump_optimizer.const import MODE_OFF

ON = "s" * 44
ALWAYS = set(range(2, 99))
H = {"hang": "weather"}
FAULT = {"cfg": {"heat_pump_fault_entity": "binary_sensor.fault"}, "states": {"binary_sensor.fault": "off"}}


def st(e, v, user=None):
    return lambda _c, _h, put: put(e, v, user)


def off(c, _h, _p):
    return c.async_set_mode(MODE_OFF)


def block(c, _h, _p):
    return c.async_set_boost(boost.CHANNEL_ALL if hasattr(boost, "CHANNEL_ALL") else "all", 8 * 60, block=True)


async def crashed(c, hass):
    (await OR._armed_record(hass, c.entry)).armed["pump_arbiter_supply"] = None
    hass.states.set("switch.hp", FakeState("off"))


def pair(name, **k):
    """The hang beside the same house whose every solve after the first fails at once (the cycle's own rule)."""
    show(name + " | hang", **{**k, **H})
    show(name + " | solves fail", **k, fail_solves=ALWAYS)


GROUPS = {
    "writers": lambda: (
        show("solve 30 min, all well", solve_min=30),
        show("solve 30 min, accuracy save well", solve_min=30, interval=30, duty="control"),
        show("solve 30 min, the 2nd times out", solve_min=30, fail_solves={2}),
        show("solve 5 min, 2nd and 3rd fail", solve_min=5, fail_solves={2, 3}),
        show("solve 5 min from the 4th; 2nd, 3rd fail at once", solve_min=lambda n: 5 if n >= 4 else 0, fail_solves={2, 3}),
        show("solve 65 min once", solve_min=lambda n: 65 if n == 3 else 0),
        show("off step 2 min before stale, hang", duties="s" * 8 + "-" * 40, hours=3, **H),
        *[show(f"{h} returns at 200, {d}", hang=h, until=200, duty=d) for h in ("weather", "solve", "mqtt", "mode", "number.valve", "save", "switch.hp")
          for d in ("off", "control")],
        show("weather returns 123, switch takes 3 min", hang="weather", until=123, slow={"switch.hp": 3}),
        show("weather returns 122, switch takes 3 min", hang="weather", until=122, slow={"switch.hp": 3}),
    ),
    "stayoff": lambda: (
        *[show(f"fault from 80, {d} | hang", duty=d, actions={80: [st("binary_sensor.fault", "on")]}, **FAULT, **H) for d in ("off", "control")],
        show("fault from 80, off | solves fail", actions={80: [st("binary_sensor.fault", "on")]}, fail_solves=ALWAYS, **FAULT),
        show("fault from 80, off, switch only | hang", actions={80: [st("binary_sensor.fault", "on")]}, hang="weather",
             cfg={**FAULT["cfg"], "heat_curve_displace_entity": None, "ecl110_displace_set_topic": "", "ecl110_command_topic": "",
                  "compressor_freq_entity": None, "mixing_valve_write_entity": None, "mixing_valve_mode": "none"}, states=FAULT["states"]),
        *[show(f"fault 32 to 80, {d} | hang", duty=d, actions={32: [st("binary_sensor.fault", "on")], 80: [st("binary_sensor.fault", "off")]},
               **FAULT, **H) for d in ("off", "control")],
        show("fault 32 to 80, off | solves fail", actions={32: [st("binary_sensor.fault", "on")], 80: [st("binary_sensor.fault", "off")]},
             fail_solves=ALWAYS, **FAULT),
        pair("a person's off at 70", duties=ON, actions={70: [st("switch.hp", "off", "u1")]}),
        pair("an automation's off at 70", duties=ON, actions={70: [st("switch.hp", "off")]}),
        pair("plan off, a person on at 70, off at 75", actions={70: [st("switch.hp", "on", "u1")], 75: [st("switch.hp", "off", "u1")]}),
        pair("plan off, automation on 70, off 75", actions={70: [st("switch.hp", "on")], 75: [st("switch.hp", "off")]}),
        pair("Off at 70", actions={70: [off]}),
        pair("Off at 70, a person's switch off at 130", actions={70: [off], 130: [st("switch.hp", "off", "u1")]}),
        pair("cooling mode at 70", actions={70: [st("select.pump_mode", "Cooling", "u1")]}),
        pair("full block at 45", actions={45: [block]}),
        pair("disinfection switch on at 70", actions={70: [st("switch.dis", "on", "u1")]}),
    ),
    "start": lambda: (
        show("first cycle hangs, pump on", hang="weather", at=1),
        show("crash left it off, first cycle hangs", hang="weather", at=1, tune=crashed),
        show("crash left it off, solves fail", tune=crashed, fail_solves=set(range(1, 99))),
        show("clock back 1 h at 70, hang", skew=(70, -60), **H),
        show("clock on 1 h at 70, hang", skew=(70, 60), **H),
        show("clock back 1 h at 70, no hang", skew=(70, -60)),
        show("clock on 1 h at 70, no hang", skew=(70, 60)),
        show("clock on 1 h at 62, solve 5 min", skew=(62, 60), solve_min=5),
    ),
    "kinds": lambda: (
        *[show(f"{k} {h}", kind=k, hang="weather", arm=h) for k in ("climate.hp", "input_boolean.hp", None) for h in ("hang", "fail")],
        *[show(f"no switch, {h} hangs, {d}", kind=None, hang=h, duty=d) for h in ("mqtt", "solve", "number.freq") for d in ("off", "control")],
        *[show(f"two zones, {k}", hang="weather", arm=a, cfg={"two_zone_enabled": True}) for k, a in (("hang", "hang"), ("fail", "fail"))],
    ),
}

if __name__ == "__main__":
    for g in sys.argv[1:] or GROUPS:
        print("##", g)
        GROUPS[g]()
