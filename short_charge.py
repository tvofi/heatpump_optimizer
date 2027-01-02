"""A hot-water charge that starts and ends between two reads, each word of the pump's mode select delivered to the registered listener.

cwd: a tree. argv: days minutes-of-charge charges-a-day late[,late...] [cadence]. The heat counter (0.1 kWh, sees hot water) reports LATE
minutes after the heat was made. The pump heats the house at the power that holds it and leaves it for the charge (2 kW draw, 5 kW heat).
Prints what the folded spans read as space heat against what the house got, and the learned loss (the true scale is 1).
NULL CONTROL: 0 charges a day.
"""
import asyncio, os, sys, types
from datetime import timedelta
sys.path[:0] = ["tests", "custom_components", os.path.dirname(os.path.abspath(__file__))]
import numpy as np
import fixer_harness as fh
from harness import FakeState
from homeassistant.util import dt as dt_mod
from heatpump_optimizer import boost, heat_energy
DAYS, LEN, PER = float(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3])
CAD = int(sys.argv[5]) if len(sys.argv) > 5 else 30
OPTS = ["Heating", "DHW (Hot Water)", "Cooling"]
fh.SIGNALS["cooling"] = ("select.mode", "Cooling", "Heating")
EXTRA = {"heat_pump_heat_energy_entity": "sensor.heatkwh", "heat_meter_sees_dhw": True, "optimization_interval": float(CAD)}
if "HEATONLY" in os.environ: EXTRA["heat_pump_power_entity"] = None

class House(fh.Rig):
    def __init__(self, late, out=float(os.environ.get("OUT", "-1"))):
        self.late, self.kwh, self.true_space, self.hist = late, 1000.0, 0.0, []
        super().__init__(out, **EXTRA)
        self.hist = [(self.t, 1000.0)]
    def counter(self, at):
        when, value = at - timedelta(minutes=self.late), self.hist[0][1] if self.hist else 1000.0
        for t, v in self.hist:
            if t <= when: value = v
        return value
    def put(self, at):
        super().put(at)
        self.co.hass.states.set("sensor.heatkwh", FakeState(f"{int(self.counter(at) / 0.1 + 1e-6) * 0.1:.1f}", last_updated=at, unit="kWh",
            attributes={"state_class": "total_increasing", "device_class": "energy"}))
    def signal(self, name, at):
        state = super().signal(name, at)
        if name == "cooling": state.attributes = {"options": OPTS}
        return state
    def say(self, word, at):
        was = self.signal("cooling", at); self.flags["cooling"], self.changed["cooling"] = word, at
        dt_mod.freeze(at); self.put(at)
        ev = types.SimpleNamespace(data={"entity_id": "select.mode", "old_state": was, "new_state": self.signal("cooling", at)})
        for entities, action in list(getattr(self.co.hass, "state_listeners", ())):
            if "select.mode" in entities: action(ev)
    def half(self, charge):
        ua = self.truth.effective_heat_loss_coefficient(self.truth.params.house_heat_loss_base, 0.0, 0.0)
        cop = float(self.truth.compute_cop(self.out, humidity=90.0))
        need = ua * (21.0 - self.out) - self.truth.params.internal_gains + 21.0 - self.state.room_temperature
        power = float(np.clip(need / cop, 0.5, 5.0)); used = 0.0
        boost.adopt_plan(self.co, {"power": power, "dhw_power": 0.0, "setpoint": 23.0, "mode": "auto", "power_normalized": power / 6.0,
                                   "heat_pump_on": True, "displace_value": 0.0, "space_reason": "plan"})
        for m in range(CAD):
            at = self.t + timedelta(minutes=m)
            if charge and m in (5, 5 + LEN): self.say(OPTS[1] if m == 5 else OPTS[0], at)
            dhw = charge and 5 <= m < 5 + LEN
            self.state = self.truth.simulate_step(self.state, 0.0 if dhw else power, self.out, wind_speed=0.0, dt_hours=1 / 60, humidity=90.0,
                                                  measured_heat_kw=0.0 if dhw else power * cop)
            self.kwh += (5.0 if dhw else power * cop) / 60; self.true_space += 0.0 if dhw else power * cop / 60
            used += (2.0 if dhw else power) / 60
            self.hist.append((at + timedelta(minutes=1), self.kwh))
        self.hist = self.hist[-400:]
        self.tank = min(self.tank + (5.0 * LEN / 60 / 0.2326 if charge else 0.0) - 0.0052 * CAD, 58.0)
        self.mean, self.heat, self.t = used * 60 / CAD, 0.0, self.t + timedelta(minutes=CAD)

def run(late):
    seen, truth, rows = [], {}, []
    old = heat_energy.close_span
    def spy(*a, **k):
        c = old(*a, **k)
        if c.interval is not None: seen.append((c.interval.end, c.interval.dt_h, c.space_kw * c.interval.dt_h, c.house))
        return c
    heat_energy.close_span = spy
    try:
        h = House(late); n = int(DAYS * 24 * 60 / CAD); every = max(1, int(24 * 60 / CAD / PER)) if PER else 0
        for i in range(n):
            truth[h.t] = h.true_space; h.cycle()
            while seen:
                end, hours, read, folds = seen.pop(); rows.append((read, truth[end] - truth[end - timedelta(minutes=round(hours * 60))], folds))
            h.half(bool(every) and i % every == every // 2)
        h.cycle()
    finally:
        heat_energy.close_span = old
    L, fold = h.co._learned, [r for r in rows if r[2]]
    bad = [r for r in fold if abs(r[0] - r[1]) > 0.3]
    print(f"{PER} charges a day of {LEN} min, counter {late} min late, {DAYS:g} days: folds {len(fold)}, off by >0.3 kWh {len(bad)}, worst {max((r[0]-r[1] for r in fold), default=0):+.2f}, "
          f"read {sum(r[0] for r in fold):.1f} true {sum(r[1] for r in fold):.1f} kWh; loss scale {L.house_heat_loss_scale:.4f} of {L.house_heat_loss_samples}, cop {L.cop_scale:.3f} of {L.cop_samples}", flush=True)
for late in sys.argv[4].split(","): run(int(late))
