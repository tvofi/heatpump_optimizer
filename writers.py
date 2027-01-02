"""writers.py: what every writer of the step tail sends while the pump is kept in a duty its step does not ask for, the tail then
running again each minute. All five writers are configured; the disinfection is followed by production's own follower, its tank read
between the cycles as production samples it. One JSON line per cell, for two trees to be compared."""
import json, os, sys, time
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.getcwd() + "/dev/audit/rounds/round13/D16/s2"]
from rig import *  # noqa
from homeassistant.helpers import storage
DIS, VVC, PA, DH = "switch.disinfect", "switch.vvc", "partial", "dhw-only"


class R(Rig):
    sample = 1

    async def minute(self, m):
        if m % self.sample == 0:
            self.now = self.t0 + m * MIN
            dt_util.freeze(self.now)
            await self.coord._legionella.async_sample()
        await super().minute(m)


def cell(name, states, after=None, *, at=8, minutes=60, every=30, legs=None, tank=None, disinfect=0, refuse=None, sample=1):
    cfg = {**ALL, "ecl110_displace_set_topic": "ecl/displace/set", "vvc_pump_entity": VVC}
    if legs is not None:
        cfg |= {"mode_leg_heat_min_minutes": legs, "mode_leg_dhw_min_minutes": legs}
    if disinfect:
        cfg |= {"dhw_legionella_enabled": True, "dhw_legionella_temperature": 60.0, "dhw_disinfection_switch_entity": DIS, "dhw_disinfection_mode": "control"}
    r = R(states, unit="flow", tank=40, phase=at, cycle_every=every, extra=cfg)
    r.sample, c, h, old = sample, r.coord, r.hass, T0 - timedelta(hours=2)
    h.states.set(DIS, FakeState("off", last_updated=old)); h.states.set(VVC, FakeState("on", last_updated=old))

    async def mqtt(call):
        r.sent.append((r.now, "mqtt", call.data["payload"], "ok"))
    h.services.async_register("mqtt", "publish", mqtt)
    for hz in range(20, 101, 2):
        for _ in range(40):
            c._learned.observe_frequency(float(hz), hz / 20.0, 20.0, 100.0)
    minute = lambda: int((r.now - T0).total_seconds() // 60)
    tails, cpu, on = [], [], []

    def ordered(real):
        def over(*a):
            real(*a)
            if minute() < disinfect:
                c._current_action = {**(c._current_action or {}), "dhw_reason": "legionella", "cycle_shown": True, "plan_start": T0}
        return over
    c._cut_action, c._overlay_boost = ordered(c._cut_action), ordered(c._overlay_boost)
    tail = c._async_step_tail

    async def counted(*a, **k):
        t = time.thread_time(); out = await tail(*a, **k); cpu.append((time.thread_time() - t) * 1e3); tails.append((minute(), bool(out)))
        return out
    c._async_step_tail = counted
    if refuse:
        r.refuse = lambda e: e == refuse[0] and refuse[1] <= minute() < refuse[2] and (r.sent.append((r.now, e, "refused", "")) or True)

    def hook(rig, m, when):
        if when == "before":
            if after is not None and m == at:
                rig.set_plan(plan(after, T0))
            if tank is not None:
                h.states.set("sensor.tank", FakeState(str(round(tank(m), 1)), unit="°C"))
        else:
            on.append(c._legionella.boost_active)
    def shown(p):  # the plan shows the tank at the temperature from the first step's end on, so the boost is one that holds
        p.dhw_temp_trajectory = [45.0] + [62.0] * len(p.power_schedule)
        return p
    if disinfect:
        shown(c._optimization_result)
    before = dict(storage.SAVE_COUNTS)
    r.run(minutes, after=hook)
    saves = {k.split("_", 3)[-1]: v - before.get(k, 0) for k, v in storage.SAVE_COUNTS.items() if v != before.get(k, 0)}
    by = {}
    for t, e, v, _ in r.sent:
        by.setdefault(e, []).append([int((t - T0).total_seconds() // 60), str(v)])
    print(json.dumps({"name": name, "writes": by, "saves": saves, "tails": len(tails), "owed": sum(o for _, o in tails), "cpu_ms": round(sum(cpu), 1),
                      "held": sum(on[disinfect:]) if disinfect else None, "boost": [m for m in range(1, len(on)) if on[m] != on[m - 1]] + [int(on[-1])], "issues": sorted(str(k[1]) for k in getattr(h, "issues", {}) or {})}), flush=True)


hold = lambda rate, start: lambda m: min(start + rate * m / 60.0, 62.0)
only = sys.argv[1] if len(sys.argv) > 1 else ""
for name, a, k in (
    ("a charge kept 15 min", ([PA] * 8, [DH] + [PA] * 7), dict(legs=15)),
    ("heating kept 15 min over hot water", ([DH] * 8, [PA, DH, DH, DH, PA, PA, PA, PA]), dict(legs=15, at=3)),
    ("a disinfection, 8 K an hour", ([DH] + [PA] * 31,), dict(minutes=300, disinfect=15, tank=hold(8.0, 45.0))),
    ("a disinfection, 2 K an hour", ([DH] + [PA] * 31,), dict(minutes=330, disinfect=15, tank=hold(2.0, 53.0))),
    ("a disinfection, 1.3 K an hour", ([DH] + [PA] * 31,), dict(minutes=330, disinfect=15, tank=hold(1.3, 55.5))),
    ("the same, sampled each 5 min", ([DH] + [PA] * 31,), dict(minutes=330, disinfect=15, tank=hold(1.3, 55.5), sample=5)),
    ("a disinfection that stops climbing", ([DH] + [PA] * 31,), dict(minutes=300, disinfect=15, tank=lambda m: min(45.0 + 0.1 * m, 52.0))),
    ("a disinfection whose tank sensor dies at minute 60", ([DH] + [PA] * 31,), dict(minutes=300, disinfect=15, tank=lambda m: 45.0 + 0.1 * min(m, 60))),
):
    cell(name, *a, **k)
