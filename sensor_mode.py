"""sensor_mode.py: a house whose operating mode is a read-only enum ``sensor`` (it lists its options), under Control with frequency control.

The arbiter cannot write the mode there; it steers by the two set-points. The pump modelled here decides its own duty each minute from what it
was sent: a space set-point at its gate asks for no heat, a tank above its set-point less the hysteresis for no hot water, and where both are
asked for hot water goes first. ``late`` is how many minutes the pump takes to follow; ``own`` is a pump that stays in one mode whatever it is
sent. Counted against the pump's own mode, nothing of the arbiter's: the frequency writes for a duty the pump is not in, and the minutes the step's
own duty runs at another frequency than the plan books.

Run in a tree that holds the finder's rig: PYTHONPATH=tests/hastub python3 sensor_mode.py
"""
import os, sys
sys.path[:0] = [os.path.dirname(os.path.abspath(__file__)), os.getcwd() + "/dev/audit/rounds/round13/D16/s2"]
from rig import *  # noqa: F401,F403
SENSOR, ENUM = "sensor.mode", {"device_class": "enum", "options": list(OPTS["fork"])}
PA, DH, BO, ID = "partial", "dhw-only", "both", "idle"


class S(Rig):
    def __init__(self, *a, late=0, own=None, duty_sensor=False, start="Heating", **k):
        extra = {"compressor_freq_entity": FREQ, "freq_control_mode": "control", "heat_pump_mode_entity": SENSOR, **k.pop("extra", {})}
        if duty_sensor:
            extra["heat_pump_duty_entity"] = "sensor.duty"
        super().__init__(*a, extra=extra, **k)
        self.late, self.own, self.wish, self.modes, self.start = late, own, [], [], start
        self.hass.states.set(SENSOR, FakeState(own or start, last_updated=self.now, last_reported=self.now, attributes=ENUM))
        self.duty_sensor = duty_sensor
        self.show(own or start, self.now - timedelta(hours=2))
        for hz in range(20, 101, 2):
            for _ in range(40):
                self.coord._learned.observe_frequency(float(hz), hz / 20.0, 20.0, 100.0)

    def show(self, mode, when):
        if self.duty_sensor:
            new = FakeState({"DHW": "dhw", "Heating": "heating"}[mode], last_reported=datetime.now(timezone.utc))
            new.last_changed = when
            self.hass.states.set("sensor.duty", new)

    def asks(self):
        space = float(self.hass.states.get(SPACE).state) > 26.0
        tank, top = float(self.hass.states.get("sensor.tank").state), float(self.hass.states.get(DHW).state)
        if tank < top - 5.0:
            return "DHW"
        return "Heating" if space else self.hass.states.get(SENSOR).state

    async def minute(self, m):
        old = self.hass.states.get(SENSOR)  # a polled sensor reports each minute
        new = FakeState(old.state, last_updated=self.t0 + m * MIN, last_reported=self.t0 + m * MIN, attributes=ENUM)
        new.last_changed = old.last_changed
        self.hass.states.set(SENSOR, new)
        await super().minute(m)
        self.wish.append(self.asks())
        want = self.own or self.wish[max(0, len(self.wish) - 1 - self.late)]
        old = self.hass.states.get(SENSOR)
        if old.state != want:
            new = FakeState(want, last_updated=self.now, last_reported=self.now, attributes=ENUM); new.last_changed = self.now
            self.hass.states.set(SENSOR, new); self.show(want, self.now)
            await arb.apply(self.coord)
        self.modes.append(want)


def cell(name, states, *, at=8, every=30, phase=8, tank=40.0, minutes=None, **k):
    r = S(states, tank=tank, cycle_every=every, phase=phase, **k)
    views, acts, read = [], [], []

    def hook(rig, m, when):
        if when == "after":
            a = r.coord._current_action or {}
            g = r.coord._pump_signals; read.append((g.mode.key if g.mode_observed else None, g.mode_owned))
            views.append(r.coord._freq_view()["recommended_hz"]); acts.append((a.get("power") or 0.0, a.get("dhw_power") or 0.0))
    r.run(minutes or 15 * len(states), after=hook)
    start = r.t0
    w = {int((t - start).total_seconds() // 60): float(v) for t, e, v, _ in r.sent if e == FREQ}
    hz = [float(s[FREQ]) for _, s in r.log]
    duty = lambda a: "DHW" if a[1] > 0 >= a[0] else "Heating" if a[0] > 0 >= a[1] else None
    # the mode the pump is in when the minute's write lands: the one it ended the minute before in
    was = [r.start if not r.own else r.own] + r.modes[:-1]
    wrong = [(m, w[m], r.modes[m], a) for m, a in enumerate(acts) if m in w and duty(a) and duty(a) != r.modes[m]]
    stands = sum(duty(a) is not None and duty(a) != r.modes[m] and abs(hz[m] - 20 * sum(a)) < 1 for m, a in enumerate(acts))
    lack = sum(duty(a) == r.modes[m] and abs(hz[m] - 20 * sum(a)) >= 1 for m, a in enumerate(acts))
    runs = []
    for m, x in enumerate(r.modes):
        if not runs or runs[-1][1] != x:
            runs.append((m, x))
    print(f"{name}: writes for the other duty {len(wrong)}, minutes they stand {stands}, minutes of the step's own duty at another Hz {lack}")
    print("     mode read at minutes 10, 20, 40, 50:", [read[m] for m in (10, 20, 40, 50)])
    print("     Hz writes", sorted(w.items()), "| pump", runs, "| view", [v for v in views[::5]])
    if os.environ.get("ALL"):
        print("     all", [(int((t - start).total_seconds() // 60), e, v) for t, e, v, _ in r.sent if e != FREQ][:24])


DAY = [PA, DH, PA, DH, DH, PA]
for late in (0, 1, 3, 10):
    cell(f"follows its set-points, {late} min late", DAY, late=late)
cell("follows at once, a cycle every 10 min", DAY, every=10)
cell("follows 3 min late, duty sensor configured", DAY, late=3, duty_sensor=True)
cell("follows at once, duty sensor configured", DAY, duty_sensor=True)
cell("stays in heating whatever it is sent", DAY, own="Heating")
cell("stays in hot water whatever it is sent", DAY, own="DHW")
cell("a full tank", DAY, tank=49.0)
cell("shared steps, follows at once", [PA, BO, BO, DH, PA, BO])
cell("idle steps between", [PA, ID, DH, ID, PA, DH])
