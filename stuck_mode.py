"""stuck_mode.py: a house with a writable mode ``select`` whose pump does not take the mode it is sent, or takes it late.

The select shows the mode the pump is in. ``raises``: the service call fails. ``ignores``: the call is accepted and nothing changes. ``late``: the
pump and the select change that many minutes after the call. Counted against the mode the pump is in: the frequency writes for a duty it is not
in, the minutes they stand, and the minutes the step's own duty runs at another frequency than the plan books.

Run in a tree that holds the finder's rig: PYTHONPATH=tests/hastub python3 stuck_mode.py
"""
import os, sys
sys.path[:0] = [os.getcwd() + "/dev/audit/rounds/round13/D16/s2"]
from rig import *  # noqa: F401,F403
PA, DH, BO, ID = "partial", "dhw-only", "both", "idle"


class K(Rig):
    def __init__(self, *a, how="takes", late=0, since=0, until=10**6, start="Heating", **k):
        self.how, self.late, self.since, self.until, self.queue = how, late, since, until, []
        super().__init__(*a, extra={"compressor_freq_entity": FREQ, "freq_control_mode": "control"}, **k)
        s = self.hass.states.get(MODE)
        self.hass.states.set(MODE, FakeState(start, last_updated=self.now - timedelta(hours=2), attributes=s.attributes))
        for hz in range(20, 101, 2):
            for _ in range(40):
                self.coord._learned.observe_frequency(float(hz), hz / 20.0, 20.0, 100.0)
        self.refuse = lambda e: e == MODE and self.how == "raises" and self.within()

    def within(self):
        return self.since <= (self.now - T0).total_seconds() / 60 < self.until

    def put(self, e, val):
        if e == MODE and self.how == "ignores" and self.within():
            return
        if e == MODE and self.how == "late" and self.within() and self.late:
            self.queue = [(self.now + self.late * MIN, val)]
            return
        super().put(e, val)

    async def minute(self, m):
        self.now = self.t0 + m * MIN; dt_util.freeze(self.now)
        for when, val in [q for q in self.queue if q[0] <= self.now]:
            self.queue = []; super().put(MODE, val); await arb.apply(self.coord)
        await super().minute(m)


def cell(name, states, *, every=30, phase=8, tank=40.0, **k):
    r = K(states, tank=tank, cycle_every=every, phase=phase, **k)
    acts, views = [], []

    def hook(rig, m, when):
        if when == "after":
            a = r.coord._current_action or {}
            acts.append((a.get("power") or 0.0, a.get("dhw_power") or 0.0)); views.append(r.coord._freq_view()["recommended_hz"])
    r.run(15 * len(states), after=hook)
    w = {int((t - r.t0).total_seconds() // 60): float(v) for t, e, v, _ in r.sent if e == FREQ}
    hz, modes = [float(s[FREQ]) for _, s in r.log], [s[MODE] for _, s in r.log]
    duty = lambda a: "DHW" if a[1] > 0 >= a[0] else "Heating" if a[0] > 0 >= a[1] else None
    other = [m for m, a in enumerate(acts) if duty(a) and duty(a) != modes[m]]
    wrong = [m for m in other if m in w and abs(w[m] - 20 * sum(acts[m])) < 1]
    stands = sum(abs(hz[m] - 20 * sum(acts[m])) < 1 for m in other)
    lack = sum(duty(a) == modes[m] and abs(hz[m] - 20 * sum(a)) >= 1 for m, a in enumerate(acts))
    view = sum(views[m] is not None and abs(views[m] - 20 * sum(acts[m])) < 1 for m in other)
    print(f"{name}: wrong writes {len(wrong)}, stand {stands} min of {len(other)}, shown {view} min, own duty at another Hz {lack}")
    if os.environ.get("ALL"):
        print("     Hz", sorted(w.items()), "modes", [(m, x) for m, x in enumerate(modes) if not m or modes[m - 1] != x])


DAY = [PA, DH, PA, DH, DH, PA]
cell("takes it at once (null)", DAY)
for start in ("Heating", "DHW"):
    cell(f"the call fails for good, pump in {start}", DAY, how="raises", start=start)
    cell(f"the call is ignored for good, pump in {start}", DAY, how="ignores", start=start)
cell("the call fails from minute 20 to 50", DAY, how="raises", since=20, until=50)
cell("the call is ignored from minute 20 to 50", DAY, how="ignores", since=20, until=50)
for late in (1, 3, 6, 10):
    cell(f"{late} min late", DAY, how="late", late=late)
cell("ignored for good, a cycle every 10 min", DAY, how="ignores", every=10)
cell("3 min late, a cycle every 10 min", DAY, how="late", late=3, every=10)
