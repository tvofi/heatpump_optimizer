"""rand_leg.py <first seed> <count>: random plans, minimum legs, cycles, boosts, sweeps, disinfections and duty readings on the finder's
rig; one JSON line per seed with what the production coordinator wrote, for rand_cmp.py to compare between two trees.

Run in a tree that holds the finder's rig: PYTHONPATH=tests/hastub python3 rand_leg.py 0 200 > out.jsonl
"""
import json, os, random, sys
from dataclasses import replace
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.getcwd() + "/dev/audit/rounds/round13/D16/s2")
from kept_leg import *  # noqa: F401,F403
import kept_leg as k

STATES = ["partial"] * 3 + ["dhw-only"] * 3 + ["both"] * 2 + ["idle", "full", "min-cold-tank"]


class R(Rig):
    """The rig with a cycle at chosen minutes too: a press starts one in production."""
    pressed, first = (), False

    def put(self, e, val):  # production's state listener hears the mode, the set-points and the switch, no other entity
        woke = getattr(self, "woke", False)
        super().put(e, val)
        self.woke = self.woke if e in (SUP, MODE, DHW, SPACE) else woke

    async def minute(self, m):
        held = arb.state_for(self.coord)
        if self.first and held.wiring is not None:  # the step tick ahead of the arbiter's: production orders the two by chance
            self.now = self.t0 + m * MIN + timedelta(seconds=self.offset)
            dt_util.freeze(self.now)
            await arb.supply_tick(held, held.wiring)
        kept, self.phase = self.phase, m if m in self.pressed else self.phase
        try:
            await super().minute(m)
        finally:
            self.phase = kept


def draw(seed):
    g = random.Random(seed)
    p = {"seed": seed, "before": g.choices(STATES, k=4), "at": g.randrange(1, 40), "every": g.choice([1, 2, 5, 10, 15, 30, 60]),
         "phase": g.randrange(0, 15), "moving": g.random() < 0.5, "tank": g.choice([40, 40, 40, 48]), "minutes": 58}
    p["after"] = g.choices(STATES, k=4) if g.random() < 0.7 else p["before"]
    p["legs"] = None if g.random() < 0.4 else [g.choice([0, 5, 10, 15]), g.choice([0, 5, 10, 15])]
    p["seen"] = g.choice([1, 4]) if g.random() < 0.2 else None
    kind = g.random()
    a, n = g.randrange(2, 40), g.randrange(5, 25)
    p["cycle_duty"] = [a, a + n] if kind < 0.12 else None
    p["sweep"] = [a, a + n] if 0.12 <= kind < 0.24 else None
    p["boost"] = [g.choice(["dhw", "space"]), a, n] if 0.24 <= kind < 0.36 else None
    p["first"] = g.random() < 0.5
    return p


def trial(p):
    extra = {"compressor_freq_entity": FREQ, "freq_control_mode": "control"}
    if p["seen"] is not None:
        extra["heat_pump_duty_entity"] = "sensor.duty"
    if p["legs"] is not None:
        extra |= {"mode_leg_heat_min_minutes": p["legs"][0], "mode_leg_dhw_min_minutes": p["legs"][1]}
    k.clock(p["moving"])
    r = R(p["before"], unit="flow", tank=p["tank"], phase=p["phase"], cycle_every=p["every"], extra=extra)
    c, r.first = r.coord, p["first"]
    word = [None]

    def see():
        now = {"DHW": "dhw", "Heating": "heating"}.get(r.hass.states.get(MODE).state, "idle")
        old, new = r.hass.states.get("sensor.duty"), FakeState(now, last_reported=datetime.now(timezone.utc))
        new.last_changed = r.now - p["seen"] * MIN if word[0] is None else r.now if now != word[0] else old.last_changed
        word[0] = now
        r.hass.states.set("sensor.duty", new)
    if p["seen"] is not None:
        r.put(MODE, "DHW" if p["seed"] % 2 else "Heating")
        see()
    for hz in range(20, 101, 2):
        for _ in range(40):
            c._learned.observe_frequency(float(hz), hz / 20.0, 20.0, 100.0)
    minute = lambda: int((r.now - T0).total_seconds() // 60)
    inside = lambda span, m: span is not None and span[0] <= m < span[1]
    if p["cycle_duty"]:
        real = c.arbiter_inputs
        c.arbiter_inputs = lambda: replace(real(), cycle_duty="dhw", disinfecting=True) if inside(p["cycle_duty"], minute()) else real()
    if p["sweep"]:
        def swept(real):
            def over(*a):
                real(*a)
                if inside(p["sweep"], minute()):
                    c._current_action = {**(c._current_action or {}), "mode": "system_identification", "kind": "power_sweep", "power": 3.0,
                                         "dhw_power": 0.0, "heat_pump_on": True}
            return over
        c._cut_action, c._overlay_boost = swept(c._cut_action), swept(c._overlay_boost)
    r.pressed = (p["at"], *((p["boost"][1],) if p["boost"] else ()))  # a new plan and a press come with a cycle
    views, steps = [], []

    def hook(rig, m, when):
        if when == "before" and m == p["at"]:
            rig.set_plan(plan(p["after"], T0))
        if when == "before" and p["boost"] and m == p["boost"][1]:
            boost.held_for(c).set(p["boost"][0], True, T0 + m * MIN, duration=p["boost"][2] * MIN)
        if when == "after":
            if p["seen"] is not None:
                see()
            views.append(c._freq_view()["recommended_hz"])
            a = c._current_action or {}
            steps.append([a.get("power"), a.get("dhw_power"), (p["before"] if m < p["at"] else p["after"])[m // 15]])
    try:
        r.run(p["minutes"], after=hook)
    finally:
        k.clock(False)
    writes = [[int((t - T0).total_seconds() // 60), float(v)] for t, e, v, _ in r.sent if e == FREQ]
    others = [[int((t - T0).total_seconds() // 60), e, str(v)] for t, e, v, _ in r.sent if e != FREQ]
    return {"p": p, "writes": writes, "others": others, "mode": [s[MODE] for _, s in r.log], "sup": [s[SUP] for _, s in r.log], "freq": [float(s[FREQ]) for _, s in r.log],
            "view": views, "steps": steps}


if __name__ == "__main__":
    for s in range(int(sys.argv[1]), int(sys.argv[1]) + int(sys.argv[2])):
        print(json.dumps(trial(draw(s))), flush=True)
