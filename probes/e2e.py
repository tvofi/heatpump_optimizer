"""The delivered cycle over a house with a heat counter that covers hot water and a mode select.

cwd: a tree. argv: days pattern [cadence min] [flags]. Pattern letters: S heats, D charges, R rests (the select stays on the last
duty unless flag restheat), one letter per interval. Flags: late=<min> the counter reports that late; duty an actual-duty sensor;
nopower no power reading; trace; out=<C>; blip=<min> the online flag
drops for 20 s in one interval of every <min>. Prints what the spans gave the house learner against what the pump gave the house.
"""
import asyncio
import os
import sys
from datetime import timedelta

sys.path[:0] = ["tests", "custom_components", os.path.dirname(os.path.abspath(__file__))]
import numpy as np  # noqa: E402

import fixer_harness as fh  # noqa: E402
from harness import FakeState  # noqa: E402
from homeassistant.util import dt as dt_mod  # noqa: E402

from heatpump_optimizer import boost, heat_energy  # noqa: E402

DAYS, PATTERN = float(sys.argv[1]), sys.argv[2]
CAD = float(sys.argv[3]) if len(sys.argv) > 3 else 30.0
FLAGS = dict((f.split("=") + ["1"])[:2] for f in sys.argv[4:])
LATE, TRACE, BLIP = float(FLAGS.get("late", 0)), "trace" in FLAGS, float(FLAGS.get("blip", 0))
OPTS = ["Heating", "DHW (Hot Water)", "Cooling"]
fh.SIGNALS["cooling"] = ("select.mode", "Cooling", "Heating")


class House(fh.Rig):
    def __init__(self, out=-1.0, **cfg):
        extra = {"heat_pump_heat_energy_entity": "sensor.heatkwh", "heat_meter_sees_dhw": True, "optimization_interval": CAD}
        if "duty" in FLAGS:
            extra["heat_pump_duty_entity"] = "sensor.duty"
        if "nopower" in FLAGS:
            extra["heat_pump_power_entity"] = None
        super().__init__(out, **{**extra, **cfg})
        self.kwh, self.true_space, self.hist, self.duty, self.duty_at = 1000.0, 0.0, [(self.t, 1000.0)], "idle", self.t - timedelta(hours=3)

    def counter(self, at):
        when = at - timedelta(minutes=LATE)
        value = self.hist[0][1]
        for t, v in self.hist:
            if t <= when:
                value = v
        return value

    def put(self, at):
        super().put(at)
        set_ = self.co.hass.states.set
        set_("sensor.heatkwh", FakeState(f"{int(self.counter(at) / 0.1 + 1e-6) * 0.1:.1f}", last_updated=at, unit="kWh",
                                         attributes={"state_class": "total_increasing", "device_class": "energy"}))
        if "duty" in FLAGS:
            state = FakeState(self.duty, last_updated=at)
            state.last_changed = self.duty_at
            set_("sensor.duty", state)

    def signal(self, name, at):
        state = super().signal(name, at)
        if name == "cooling":
            state.attributes = {"options": OPTS}
        return state

    def mode(self, word):
        if self.flags["cooling"] != word:
            self.flags["cooling"], self.changed["cooling"] = word, self.t + timedelta(seconds=20)

    def step(self, what, space_share):
        ua = self.truth.effective_heat_loss_coefficient(self.truth.params.house_heat_loss_base, 0.0, 0.0)
        cop = float(self.truth.compute_cop(self.out, humidity=90.0))
        need = ua * (21.0 - self.out) - self.truth.params.internal_gains + 1.0 * (21.0 - self.state.room_temperature)
        power = dhw = 0.0
        if what == "S":
            power = float(np.clip(need / cop / space_share, 0.5, 5.0))
        elif what == "D":
            dhw = 2.0
        if what != "R" or "restheat" in FLAGS:
            self.mode(OPTS[1] if what == "D" else OPTS[0])
        serves = {"S": "heating", "D": "hot_water", "R": "idle"}[what]
        if serves != self.duty:
            self.duty, self.duty_at = serves, self.t + timedelta(seconds=20)
        boost.adopt_plan(self.co, {"power": power, "dhw_power": dhw, "setpoint": 23.0, "mode": "auto",
                                   "power_normalized": (power + dhw) / 6.0, "heat_pump_on": power + dhw > 0.0,
                                   "displace_value": 0.0, "space_reason": "plan"})
        heat, n = power * cop + dhw * 2.5, int(CAD)
        for m in range(n):
            self.state = self.truth.simulate_step(self.state, power, self.out, wind_speed=0.0, dt_hours=1 / 60, humidity=90.0,
                                                  measured_heat_kw=power * cop)
            self.kwh += heat / 60.0
            self.hist.append((self.t + timedelta(minutes=m + 1), self.kwh))
        self.hist = self.hist[-400:]
        self.true_space += power * cop * CAD / 60.0
        self.tank = min(self.tank + (dhw * 2.5 * CAD / 60.0) / 0.2326 - 0.52 * CAD / 30.0, 58.0)
        self.mean, self.heat, self.t = power + dhw, heat, self.t + timedelta(minutes=CAD)


h, seen = House(float(FLAGS.get("out", -1.0))), []
_old = heat_energy.close_span


def spy(*a, **k):
    m, clean, plan = a[0], a[1], a[2]
    close = _old(*a, **k)
    if TRACE:
        c = m.closed
        print(h.t.strftime("%d %H:%M"), "clean", clean["house"], "plan", [round(x, 2) for x in plan], "dwell", m.dwell.shares(*m.cycle),
              "closed", c and (round(c.hours, 2), round(c.heat_kwh, 2), c.dhw_kwh and round(c.dhw_kwh, 2), c.dhw_seen, c.unseen), m.refusal,
              "->", close.space_kw and round(close.space_kw, 2), close.refusal, "house", close.house, h.co._learned.freezes_note if hasattr(h.co._learned, "freezes_note") else "")
    if close.interval is not None:
        seen.append((close.interval.end, close.interval.dt_h, close.space_kw * close.interval.dt_h, close.house))
    return close


heat_energy.close_span = spy
share = PATTERN.count("S") / len(PATTERN)
truth, rows = {}, []
for i in range(int(DAYS * 24 * 60 / CAD)):
    truth[h.t] = h.true_space
    h.cycle()
    while seen:
        end, hours, read, folds = seen.pop()
        rows.append((read, truth[end] - truth[end - timedelta(minutes=round(hours * 60))], folds))
    if BLIP and i and (i * CAD) % BLIP < 1e-9:  # the online flag drops for 20 s between two reads
        h.flag("offline", True, h.t + timedelta(minutes=4))
        h.flag("offline", False, h.t + timedelta(minutes=4, seconds=20))
    h.step(PATTERN[i % len(PATTERN)], share)
h.cycle()
L = h.co._learned
fold = [r for r in rows if r[2]]
bad = [r for r in fold if abs(r[0] - r[1]) > 0.3]
print(f"{PATTERN} every {CAD:g} min x{DAYS:g} days {' '.join(sys.argv[4:])}: spans with space heat {len(rows)}, folding {len(fold)}, "
      f"off by >0.3 kWh {len(bad)}, read {sum(r[0] for r in fold):.1f} true {sum(r[1] for r in fold):.1f} kWh; "
      f"house samples {L.house_heat_loss_samples} scale {L.house_heat_loss_scale:.4f} cop samples {L.cop_samples}; room {h.state.room_temperature:.2f}")
