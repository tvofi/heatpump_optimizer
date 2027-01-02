"""The newest rule of whose change a value is, where the change was the optimizer's own.
1 swing: the plan asks 24, one quarter of 26, then 24 again; the call for 26 raises each time and arrives.
2 late:  24 is asked, then 26; the write of 24 is on its way for 20 minutes and lands after that of 26.
3 pump swing / pump late: the same for the circulation pump (the plan heats, pauses a quarter or more, heats).
4 stop:  the circulation pump was told to stand still while the tank keeps the heat; that call raised and arrived; Home Assistant stops.
5 flap:  a knob turned at minute 65, the entity away from 67 to 68, each hour once.
Printed: what each device holds over time, and its calls."""
from lib import *
import os, sys
from homeassistant.core import Context


def runs(trace):
    out, last = [], object()
    for m, v in enumerate(trace):
        if v != last:
            out.append((m, v)); last = v
    return out


async def one(name, entity, config, rows, valve=None, behave=None, each=None, hours=5, **kw):
    n = hours*4 + 12
    rows, valve = (rows + [rows[-1]]*n)[:n], ((valve or [24.0]) + [(valve or [24.0])[-1]]*n)[:n]
    late, trace = [], []
    h = House(config, rows, valve=valve, **kw)
    h.late = late
    h.behave = (lambda m, target, domain, service, data: behave(h, m, target, service, data)) if behave else h.behave

    def tick(m, hs):
        for p in [p for p in late if p[0] <= m]:
            late.remove(p); hs.set(p[1], p[2])
        if each:
            each(m, hs)
        trace.append(hs.hass.states.get(entity).state)
    await h.run(hours*60, tick)
    print(f"{WHICH} {name:12s} holds {runs(trace)}\n      calls {[(c[0], c[1], c[4]) for c in h.to(entity)][:12]}", flush=True)
    return h

VALVE = {"mixing_valve_mode": "smart_write", "mixing_valve_write_entity": "number.valve", "mixing_valve_target": 24.0}
KNOB = {**VALVE, "mixing_valve_write_entity": "climate.valve"}
CIRC = {"space_circulation_pump_entity": "switch.circ"}


CLIMATE = {"climate.valve": FakeState("heat", last_updated=datetime(2026, 1, 14, 10, 0, tzinfo=timezone.utc),
           attributes={"min_temp": 15, "max_temp": 45, "target_temp_step": 0.5, "temperature": 21.0, "current_temperature": 20.0})}


class Knob(House):
    """The valve as a thermostat: its target is an attribute."""
    def set(self, entity, text):
        if not entity.startswith("climate."):
            return super().set(entity, text)
        old = self.hass.states.get(entity)
        attrs = dict(old.attributes)
        if text != "unavailable":
            attrs["temperature"] = float(text)
        fresh = FakeState("unavailable" if text == "unavailable" else "heat", last_updated=dt_util.utcnow(), attributes=attrs)
        fresh.last_changed = dt_util.utcnow()
        self.hass.states.set(entity, fresh)


async def outage(entity, script):
    """``script``: minute -> what the device itself does then ('away', or a value). Written first at 0, the steps are quarters."""
    cfg = {"climate.valve": KNOB, "number.valve": VALVE, "switch.circ": CIRC}[entity]
    h = Knob(cfg, [(2.0, 0.0)]*40, valve=[24.0]*40, extra_states=dict(CLIMATE) if entity.startswith("climate") else None)
    def shows(hs):
        st = hs.hass.states.get(entity)
        return "away" if st.state == "unavailable" else st.attributes["temperature"] if entity.startswith("climate") else st.state
    trace = []
    def each(m, hs):
        if m in script:
            hs.set(entity, "unavailable" if script[m] == "away" else script[m])
        trace.append(shows(hs))
    await h.run(200, each)
    return runs(trace)[1:], len(h.to(entity))


def outages():
    for entity, ours, old, other in (("climate.valve", "24", "21", "30"), ("number.valve", "24", "21", "30"), ("switch.circ", "on", "off", "off")):
        for name, script, left in (
                ("by hand, then away", {65: other, 67: "away", 68: other}, True),
                ("away, back with ours, by hand", {50: "away", 51: ours, 55: other}, True),
                ("away, back with the old, by hand", {50: "away", 51: old, 55: other}, entity != "switch.circ"),
                ("away over a step, by hand before it", {50: other, 52: "away", 70: other}, True),
                ("away, back with the old", {50: "away", 53: old}, False),
                ("away twice, back with the old", {50: "away", 53: ours, 54: "away", 56: old}, False),
                ("by hand, then away, back with the old", {50: other, 52: "away", 53: old}, None)):
            sys.stdout.flush()
            child = os.fork()  # each scene in a process of its own: the stub's stored baselines outlive a house
            if child:
                os.waitpid(child, 0)
                continue
            got, calls = asyncio.run(outage(entity, script))
            last = str(got[-1][1]).replace(".0", "")
            kept = last == other if left else last == ours
            print(f"{WHICH} {entity:13s} {name:38s} {'-' if left is None else 'right' if kept else 'WRONG':5s} calls {calls} {got}", flush=True)
            os._exit(0)


async def main():
    def swing(h, m, target, service, data):
        return "raise+arrive" if target == "number.valve" and 60 <= m < 75 else "take"
    await one("valve swing", "number.valve", VALVE, [(2.0, 0.0)], valve=[24.0]*4 + [26.0] + [24.0]*40, behave=swing)

    def late(h, m, target, service, data):
        if target == "number.valve" and 45 <= m < 60:
            h.late.append((m + 20, target, str(data["value"]))); return "lose"
        return "take"
    await one("valve late", "number.valve", VALVE, [(2.0, 0.0)], valve=[22.0]*3 + [24.0] + [26.0]*40, behave=late)

    def pswing(h, m, target, service, data):
        return "raise+arrive" if target == "switch.circ" and 60 <= m < 75 else "take"
    await one("pump swing", "switch.circ", CIRC, [(2.0, 0.0)]*4 + [(0.0, 0.0)] + [(2.0, 0.0)]*40, behave=pswing)

    def plate(h, m, target, service, data):
        if target == "switch.circ" and 45 <= m < 60:
            h.late.append((m + 20, target, {"turn_on": "on", "turn_off": "off"}[service])); return "lose"
        return "take"
    await one("pump late", "switch.circ", CIRC, [(0.0, 0.0)]*3 + [(2.0, 0.0)] + [(0.0, 0.0)]*40, behave=plate)

    def flap(m, hs):
        st = hs.hass.states.get("number.valve").state
        if m == 65:
            hs.set("number.valve", "30")
        if m % 60 == 7 and m > 60:
            hs.keep = st; hs.set("number.valve", "unavailable")
        if m % 60 == 8 and m > 60:
            hs.set("number.valve", hs.keep)
    await one("knob, flaps", "number.valve", VALVE, [(2.0, 0.0)], valve=[24.0]*60, each=flap, hours=8)

    # 4: the stop
    from heatpump_optimizer import circulation, off_restore
    from heatpump_optimizer.entry_config import EntryConfig
    for how in ("raise+arrive", "take"):
        for shown in (None, 20):
            h = House(CIRC, [(2.0, 0.0)]*60)
            cfg = h.coord.effective_config
            await h.run(40)
            h.behave = lambda m, target, domain, service, data: how if service == "turn_off" else "take"
            held = circulation._standing(h.entry)
            for minute in range(shown or 1):
                dt_util.freeze(h.t0 + (41 + minute)*MIN)
                held.alone = True
                await circulation.command(h.hass, h.entry, cfg, circulation.SPACE, False, "the rooms are warm; the heat stays in the tank")
            off = h.hass.states.get("switch.circ").state
            held.alone = True
            await off_restore.async_let_go(h.hass, h.entry, cfg, "stop")
            print(f"{WHICH} stop, the off {how:12s} told for {shown or 1:2d} min: pump {off} before the stop, {h.hass.states.get('switch.circ').state} after it;",
                  "calls", [(c[1], c[4]) for c in h.to("switch.circ")][-4:], flush=True)

outages() if len(sys.argv) > 1 else asyncio.run(main())
