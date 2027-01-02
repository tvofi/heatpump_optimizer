"""Random house histories, one rule at the end: with every device answering again, Off and two of its cycles leave each
entity at what it read before the optimizer's first write to it (the mode at Heating + DHW, the offset and the topics at 0,
the power switch on, the tank at the configured 50).

  go.sh <tree> p7_walk.py FIRST_SEED COUNT [STEPS] [-v]
Events: a pass of any duty, a device away or back, a call that fails, one that raises though it arrived, a reload, a stop
or a crash and a new process, an unload that waits (its timer run or not), a slot moved to a stand-in, two slots swapped,
a slot cleared, the controlling option of a writer off and on, Off and on again.
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import random
from collections import Counter
from rig import *
from p1_restart_written import disk

SLOT = {"mixing_valve_write_entity": "number.valve", "compressor_freq_entity": "number.freq", "space_setpoint_entity": "number.water_set",
        "heat_pump_mode_entity": "select.pump_mode", "vvc_pump_entity": "switch.vvc", "space_circulation_pump_entity": SPACE_PUMP,
        "heat_curve_displace_entity": "number.offset", "heat_pump_capacity_limited_entity": SILENT, "dhw_setpoint_entity": "number.dhw_set",
        "heat_pump_switch_entity": "switch.hp"}
OPTION = {"pump_duty_mode": ("control", "observe"), "mixing_valve_mode": ("smart_write", "manual"),
          "freq_control_mode": ("control", "observe"), "quiet_silent_windows": ("05:00-08:00", "")}
SWAPS = (("vvc_pump_entity", "space_circulation_pump_entity"), ("mixing_valve_write_entity", "space_setpoint_entity"),
         ("mixing_valve_write_entity", "compressor_freq_entity"))
TOPICS = ("mqtt:ecl110/displace/set", "mqtt:ecl110/command")


class House:
    def __init__(self, seed, verbose):
        self.r, self.verbose, self.minute, self.log = random.Random(seed), verbose, 2, []
        self.hass, self.entry = plant("switch")
        for key, e in SLOT.items():
            st = self.hass.states.get(e)
            self.hass.states.set(e + "_b", FakeState(st.state, attributes=dict(st.attributes)))
        self.ents = [x for e in SLOT.values() for x in (e, e + "_b")]
        self.base = read(self.hass, (*self.ents, *TOPICS))
        for e in ("number.valve", "number.freq", "number.water_set"):   # the swapped ones take each other's values
            for x in (e, e + "_b"):
                self.hass.states.get(x).attributes.update(min=15, max=90)
        self.shown, self.fails, self.lies, self.loaded, self.is_off = {}, set(), set(), False, False
        self.wrap()

    def wrap(self):
        real = self.hass.services.async_call

        async def call(domain, service, data=None, **kw):
            e = (data or {}).get("entity_id")
            if e in self.fails:
                raise RuntimeError("the device refused")
            out = await real(domain, service, data, **kw)
            if e in self.lies:
                raise RuntimeError("timeout")
            return out
        self.hass.services.async_call = call

    def say(self, *what):
        self.log.append(" ".join(map(str, what)))
        if self.verbose:
            P._r11ar_settle(self.hass)
            print("      ", self.minute, *what, {e: v for e, v in read(self.hass, self.ents).items() if norm(v) != norm(self.base[e])})

    async def setup(self):
        await ha_setup_entry(integ, self.hass, self.entry)
        P._r11ar_settle(self.hass)
        self.c = self.entry.runtime_data
        await self.c._legionella.async_load()
        self.c._mode = MODE_OFF if self.is_off else MODE_AUTO
        self.loaded = True
        dt_util.freeze(T0 + timedelta(minutes=self.minute))

    async def unload(self):
        await ha_unload_entry(integ, self.hass, self.entry)
        P._r11ar_settle(self.hass)
        self.loaded = False

    async def process(self, stop):
        """A new process on the same disk and the same devices."""
        if stop:
            await ha_stop_event(self.hass)
            P._r11ar_settle(self.hass)
        states = self.hass.states._states
        hass, _ = plant(None)
        for e, s in states.items():
            hass.states._states[e] = s
        self.hass, self.entry = hass, FakeEntry(data=dict(self.entry.data), entry_id=self.entry.entry_id)
        self.wrap()
        dt_util.freeze(T0 + timedelta(minutes=self.minute))
        await self.setup()

    async def a_pass(self, duty=None):
        duty = duty or self.r.choice("sdb-x")
        self.minute += self.r.choice((1, 15, 15, 30))
        if self.is_off:
            await P._r11ar_cycle(self.c, self.minute, post=True)
        else:
            await run_pass(self.c, duty * (8 if duty == "x" else 200), self.minute, duty not in "-")
        P._r11ar_settle(self.hass)
        self.say("pass", "off" if self.is_off else duty)

    async def reload(self):
        await self.unload()
        await self.setup()

    async def event(self):
        kind = self.r.choices(("pass", "away", "back", "fail", "lie", "well", "reload", "process", "wait", "move", "swap", "clear",
                               "option", "off"), (10, 4, 4, 1, 1, 2, 1, 2, 2, 2, 1, 1, 2, 2))[0]
        e = self.r.choice(self.ents)
        if kind == "pass":
            return await self.a_pass()
        if kind == "away" and e not in self.shown:
            self.shown[e] = self.hass.states.get(e).state
            self.hass.states.get(e).state = "unavailable"
        elif kind == "back" and self.shown:
            e = self.r.choice(sorted(self.shown))
            self.hass.states.get(e).state = self.shown.pop(e)
        elif kind == "fail":
            self.fails.add(e)
        elif kind == "lie":
            self.lies.add(e)
        elif kind == "well":
            self.fails.clear(), self.lies.clear()
        elif kind == "reload":
            await self.reload()
        elif kind == "process":
            stop = self.r.random() < 0.5
            await self.process(stop)
            kind = f"new process, {'stop' if stop else 'crash'}"
        elif kind == "wait":
            runs = self.r.randrange(3)
            await self.unload()
            for _ in range(runs):
                due = [t for t in self.hass.timers if t[0] == 300.0]
                if not due:
                    break
                self.hass.timers.remove(due[-1])
                self.minute += 5
                dt_util.freeze(T0 + timedelta(minutes=self.minute))
                await due[-1][1](dt_util.utcnow())
                P._r11ar_settle(self.hass)
            self.hass.timers[:] = [t for t in self.hass.timers if t[0] != 300.0]
            await self.setup()
            kind = f"unload, {runs} timer runs, setup"
        elif kind == "move":
            key = self.r.choice(sorted(SLOT))
            now = self.entry.data.get(key)
            e = SLOT[key] + "_b" if now == SLOT[key] else SLOT[key]
            if e in [self.entry.data.get(k) for k in SLOT]:
                return
            self.entry.data[key] = e
            await self.reload()
            kind = f"slot {key} to"
        elif kind == "swap":
            a, b = self.r.choice(SWAPS)
            self.entry.data[a], self.entry.data[b] = self.entry.data.get(b) or "", self.entry.data.get(a) or ""
            await self.reload()
            kind, e = "swap", f"{a} {b}"
        elif kind == "clear":
            key = self.r.choice(sorted(SLOT))
            self.entry.data[key] = ""
            await self.reload()
            kind, e = "clear", key
        elif kind == "option":
            key = self.r.choice(sorted(OPTION))
            on, no = OPTION[key]
            self.entry.data[key] = no if self.entry.data.get(key) == on else on
            await self.reload()
            kind, e = "option", f"{key}={self.entry.data[key]!r}"
        elif kind == "off":
            if self.is_off:
                self.is_off, self.c._mode = False, MODE_AUTO
                kind = "on again"
            else:
                self.is_off = True
                await self.c.async_set_mode(MODE_OFF, refresh=False)
                P._r11ar_settle(self.hass)
        else:
            if kind in ("away", "back"):
                return
        self.say(kind, e if kind in ("away", "back", "fail", "lie", "swap", "clear", "option") or kind.startswith("slot") else "")

    async def end(self, how):
        """Every device answers; then the exit."""
        for e, v in self.shown.items():
            self.hass.states.get(e).state = v
        self.shown.clear(), self.fails.clear(), self.lies.clear()
        self.say("all answer")
        if how == "off":
            if not self.is_off:
                self.is_off = True
                await self.c.async_set_mode(MODE_OFF, refresh=False)
                P._r11ar_settle(self.hass)
            for _ in range(2):
                await self.a_pass()
        else:
            if how == "disable":
                self.entry.disabled_by = "user"
            await self.unload()
            if how == "remove":
                await integ.async_remove_entry(self.hass, self.entry)
                P._r11ar_settle(self.hass)
            if how == "unload":
                for t in [t for t in self.hass.timers if t[0] == 300.0][-1:]:
                    await t[1](dt_util.utcnow())
                P._r11ar_settle(self.hass)
        now = read(self.hass, (*self.ents, *TOPICS))
        return [(e, self.base[e], now[e]) for e in now if norm(now[e]) != norm(self.base[e])]


async def walk(seed, steps, verbose=False):
    h = House(seed, verbose)
    await h.setup()
    for _ in range(steps):
        await h.event()
    how = h.r.choice(("off", "disable", "unload", "remove"))
    return how, await h.end(how), h.log


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if a != "-v"]
    first, count, steps = int(args[0]), int(args[1]), int(args[2]) if len(args) > 2 else 14
    print("tree", os.path.basename(os.getcwd()), "seeds", first, "to", first + count - 1, "steps", steps, flush=True)
    bad, which, exc = 0, Counter(), 0
    for seed in range(first, first + count):
        try:
            how, left, log = run(walk(seed, steps, "-v" in sys.argv))
        except Exception as err:  # noqa: BLE001
            import traceback
            exc += 1
            if exc <= 4:
                print("   seed", seed, "EXC", repr(err)[:200], [ln.strip() for ln in traceback.format_exc().splitlines()[-5:-1]], flush=True)
            continue
        if left:
            bad += 1
            which.update(e for e, _b, _n in left)
            if bad <= 12:
                print("   seed", seed, how, left, flush=True)
    print("RESULT walks", count, "left displaced", bad, "raised", exc, dict(which.most_common()))
