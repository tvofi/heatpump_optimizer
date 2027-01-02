"""p7's random histories, with what a person does in between: a value set by hand (the change reaches the listeners), the pump
put in cooling and back, the fault alarm on and off, the curve's kind and its topic changed.

  go.sh <tree> p8_walk2.py FIRST_SEED COUNT [STEPS] [-v] [-json FILE]
Rule at the end: after the exit no entity stands at a value only the optimizer put there. Allowed are its first reading,
every value a person set on it, and what its writer goes back to by design (Heating + DHW, offset 0, tank 50, supply on).
"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import asyncio, copy
from types import SimpleNamespace
import p7_walk
from p7_walk import *

FAULT = "binary_sensor.fault"
EDITS = {"number.valve": ("27", "31"), "number.freq": ("33", "61"), "number.water_set": ("41", "47"), "number.offset": ("-1", "1"),
         "number.dhw_set": ("47", "53"), "select.pump_mode": ("Heating", "DHW (Hot Water)", "Heating + DHW")}
DESIGN = {"select.pump_mode": "Heating + DHW", "number.offset": "0", "number.dhw_set": "50", "switch.hp": "on", "switch.hp_silent": "off"}
OPTION2 = {**OPTION, "heat_curve_target_kind": ("offset", "persistent"), "ecl110_displace_set_topic": ("ecl110/displace/set", ""),
           "ecl110_command_topic": ("ecl110/command", "")}


class House2(House):
    def __init__(self, seed, verbose):
        super().__init__(seed, verbose)
        for e in ("select.pump_mode", "select.pump_mode_b"):
            o = self.hass.states.get(e).attributes
            o["options"] = list(o["options"]) + ["Cooling"]
        self.hass.states.set(FAULT, FakeState("off"))
        self.entry.data["heat_pump_fault_entity"] = FAULT
        self.last = {}
        self.hand = {e: {norm(v)} for e, v in self.base.items()}
        for e, v in DESIGN.items():
            self.hand[e].add(norm(v)), self.hand[e + "_b"].add(norm(v))

    async def put(self, e, value, person):
        """One change of a state, told to every listener, and what they start run to its end."""
        st = self.hass.states.get(e)
        old = copy.copy(st)
        st.state = value
        if person:
            self.last[e] = value
        st.context = SimpleNamespace(user_id="u" if person else None)
        st.last_changed = T0 + timedelta(minutes=self.minute)
        tasks, hass = [], self.hass
        keep = hass.__dict__.get("async_create_task")

        def create(coro, name=None, eager_start=True):
            tasks.append(asyncio.ensure_future(coro))
            return tasks[-1]
        hass.async_create_task = create
        try:
            for ids, act in list(getattr(hass, "state_listeners", None) or []):
                if e in ids:
                    act(SimpleNamespace(data={"entity_id": e, "old_state": old, "new_state": st}))
            for _ in range(3):
                if tasks:
                    await asyncio.gather(*list(tasks), return_exceptions=True)
        finally:
            if keep is None:
                del hass.async_create_task
            else:
                hass.async_create_task = keep
        P._r11ar_settle(hass)

    async def event(self):
        kind = self.r.choices(("old", "edit", "switch", "cool", "alarm", "option2"), (20, 4, 2, 2, 2, 2))[0]
        if kind == "old":
            return await super().event()
        if kind == "edit":
            e = self.r.choice(sorted(EDITS))
            value = self.r.choice(EDITS[e])
            x = e + self.r.choice(("", "", "", "_b"))
            if x in self.shown or self.hass.states.get(x).state == "Cooling":
                return
            self.hand[x].add(norm(value))
            await self.put(x, value, True)
            self.say("hand", x, value)
        elif kind == "switch":
            x = self.r.choice(("switch.vvc", SPACE_PUMP, SILENT, "switch.hp"))
            value = self.r.choice(("on", "off"))
            if x in self.shown or self.hass.states.get(x).state == value:
                return
            self.hand[x].add(value)
            await self.put(x, value, True)
            self.say("hand", x, value)
        elif kind == "cool":
            e = self.entry.data.get("heat_pump_mode_entity")
            if not e or e in self.shown:
                return
            value = "Heating + DHW" if self.hass.states.get(e).state == "Cooling" else "Cooling"
            self.hand[e].add(value)
            await self.put(e, value, True)
            self.say("hand", e, value)
        elif kind == "alarm":
            st = self.hass.states.get(FAULT)
            st.last_changed = T0 + timedelta(minutes=self.minute)
            await self.put(FAULT, "off" if st.state == "on" else "on", False)
            self.say("alarm", st.state)
        else:
            key = self.r.choice(sorted(OPTION2))
            on, no = OPTION2[key]
            self.entry.data[key] = no if self.entry.data.get(key) == on else on
            await self.reload()
            self.say("option", f"{key}={self.entry.data[key]!r}")

    async def end(self, how):
        was = self.hass.states.get(FAULT).state
        self.hass.states.get(FAULT).state = "off"
        self.hass.states.get(FAULT).last_changed = T0 + timedelta(minutes=self.minute)
        for e in ("select.pump_mode", "select.pump_mode_b"):  # the season ends: a pump in cooling is left alone by design
            if self.shown.get(e, self.hass.states.get(e).state) in ("Cooling",):
                self.shown.pop(e, None)
                await self.put(e, "Heating + DHW", True)
        self.minute += 20
        dt_util.freeze(T0 + timedelta(minutes=self.minute))
        if was not in ("off",):  # the pass that sees the alarm cleared
            await self.a_pass("d")
        await super().end(how)
        now = read(self.hass, (*self.ents, *TOPICS))
        return now, [(e, sorted(map(str, self.hand[e])), v) for e, v in now.items() if norm(v) not in self.hand[e]]


async def walk2(seed, steps, verbose=False):
    h = House2(seed, verbose)
    await h.setup()
    for _ in range(steps):
        await h.event()
    how = h.r.choice(("off", "disable", "unload", "remove"))
    now, ours = await h.end(how)
    return how, now, ours, h.log, h.last


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    out = sys.argv[sys.argv.index("-json") + 1] if "-json" in sys.argv else None
    if out:
        args.remove(out)
    first, count, steps = int(args[0]), int(args[1]), int(args[2]) if len(args) > 2 else 20
    print("tree", os.path.basename(os.getcwd()), "seeds", first, "to", first + count - 1, "steps", steps, flush=True)
    bad, which, exc, rows = 0, Counter(), 0, {}
    for seed in range(first, first + count):
        try:
            how, now, ours, log, hand = run(walk2(seed, steps, "-v" in sys.argv))
        except Exception as err:  # noqa: BLE001
            import traceback
            exc += 1
            if exc <= 4:
                print("   seed", seed, "EXC", repr(err)[:200], [ln.strip() for ln in traceback.format_exc().splitlines()[-5:-1]], flush=True)
            continue
        rows[seed] = {"how": how, "now": now, "ours": ours, "hand": hand}
        if ours:
            bad += 1
            which.update(e for e, _b, _n in ours)
            if bad <= 14:
                print("   seed", seed, how, ours, flush=True)
    if out:
        json.dump(rows, open(out, "w"))
    print("RESULT walks", count, "left at one of ours", bad, "raised", exc, dict(which.most_common()))
