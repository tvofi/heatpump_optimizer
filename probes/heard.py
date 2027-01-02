"""A word of the pump's duty slot that comes and goes between two reads, in a house with a heat counter that sees the hot water.

cwd: a tree. 4 days of half hours in which the plan asks space heat alone. In every fourth one the slot leaves "heating" from minute 5 to 25 and,
where the arm charges, the pump gives the tank 6 kW for those 20 minutes: nobody planned it. The event is delivered to whoever listens.
METRIC: the spans that fold the house loss, the space heat they read against what the house got, the learned scale.
NULL CONTROL: no excursion. usage: heard.py [tank] [both] [nopower] [every=<half hours>] [days=<n>] [only=<words of the arm>]   (nopower: no electricity meter; tank: the house has a hot-water thermometer; both: the pump heats the house through the charge)
"""
import asyncio
import os
import sys
import types
from datetime import timedelta

sys.path[:0] = ["tests", "custom_components", os.path.dirname(os.path.abspath(__file__))]
import numpy as np  # noqa: E402

import fixer_harness as fh  # noqa: E402
from harness import FakeState  # noqa: E402
from homeassistant.util import dt as dt_mod  # noqa: E402

from heatpump_optimizer import boost, heat_energy  # noqa: E402

TANK, BOTH = "tank" in sys.argv, "both" in sys.argv
ARGS = dict(a.split("=") for a in sys.argv[1:] if "=" in a)
EVERY, DAYS, ONLY = int(ARGS.get("every", 4)), int(ARGS.get("days", 4)), ARGS.get("only")
OPTS = ["Heating", "DHW (Hot Water)", "Cooling", "Heating + DHW", "Auto"]
fh.SIGNALS["cooling"] = ("select.mode", "Cooling", "Heating")
KWH = {"state_class": "total_increasing", "device_class": "energy"}


class House(fh.Rig):
    def __init__(self, duty):
        extra = {"heat_pump_heat_energy_entity": "sensor.heatkwh", "heat_meter_sees_dhw": True, "optimization_interval": 30.0}
        if duty:
            extra["heat_pump_duty_entity"] = "sensor.duty"
        if not TANK:
            extra["dhw_temp_entity"] = None
        if "nopower" in sys.argv:
            extra["heat_pump_power_entity"] = None
        self.kwh, self.space, self.duty, self.duty_at = 1000.0, 0.0, "heating", fh.START - timedelta(hours=3)
        super().__init__(-1.0, **extra)

    def put(self, at):
        super().put(at)
        put = self.co.hass.states.set
        put("sensor.heatkwh", FakeState(f"{self.kwh:.1f}", last_updated=at, unit="kWh", attributes=KWH))
        state = FakeState(self.duty, last_updated=at)
        state.last_changed = self.duty_at
        put("sensor.duty", state)

    def signal(self, name, at):
        state = super().signal(name, at)
        if name == "cooling":
            state.attributes = {"options": OPTS}
        return state

    def word(self, slot, text, at):
        """The slot says ``text`` from ``at`` on, and its listener hears it."""
        entity = {"select": "select.mode", "duty": "sensor.duty"}[slot]
        was = self.co.hass.states.get(entity)
        if slot in ("select",):
            self.flags["cooling"], self.changed["cooling"] = text, at
        else:
            self.duty, self.duty_at = text, at
        dt_mod.freeze(at)
        self.put(at)
        event = types.SimpleNamespace(data={"entity_id": entity, "old_state": was, "new_state": self.co.hass.states.get(entity)})
        for entities, action in list(getattr(self.co.hass, "state_listeners", ())):
            if entity in entities:
                action(event)

    def half_hour(self, slot, text, charge):
        ua = self.truth.effective_heat_loss_coefficient(self.truth.params.house_heat_loss_base, 0.0, 0.0)
        cop = float(self.truth.compute_cop(self.out, humidity=90.0))
        need = ua * (21.0 - self.out) - self.truth.params.internal_gains + 21.0 - self.state.room_temperature
        drew, power, extra, home = 0.0, float(np.clip(need / cop, 0.5, 5.0)), 0.0, {"select": "Heating", "duty": "heating"}.get(slot)
        boost.adopt_plan(self.co, {"power": power, "dhw_power": 0.0, "setpoint": 23.0, "mode": "auto", "power_normalized": power / 6.0,
                                   "heat_pump_on": True, "displace_value": 0.0, "space_reason": "plan"})
        for m in range(30):
            if text and m in (5,):
                self.word(slot, text, self.t + timedelta(minutes=m))
            if text and m in (25,):
                self.word(slot, home, self.t + timedelta(minutes=m))
            away = bool(text) and 5 <= m < 25
            dhw = 6.0 if charge and away else 0.0
            space = 0.0 if away and not BOTH and (charge or text in ("idle", "defrost")) else power
            self.state = self.truth.simulate_step(self.state, space, self.out, wind_speed=0.0, dt_hours=1 / 60, humidity=90.0, measured_heat_kw=space * cop)
            self.kwh += (space * cop + dhw) / 60.0
            self.space += space * cop / 60.0
            extra += dhw / 60.0
            drew += (space + dhw / 2.5) / 30.0
        self.tank = self.tank - 0.5 + extra / 0.2326
        self.tank = min(self.tank, 58.0) if extra else max(self.tank, 40.0)
        self.mean, self.heat, self.t = drew, drew * cop, self.t + timedelta(minutes=30)


def run(slot, text, charge):
    h, seen, rows, truth = House(slot in ("duty",)), [], [], {}
    old = heat_energy.close_span

    def spy(*a, **k):
        close = old(*a, **k)
        if close.interval is not None:
            seen.append((close.interval.end, close.interval.dt_h, close.space_kw * close.interval.dt_h, close.house and not close.unplanned_charge))
        return close

    heat_energy.close_span = spy
    try:
        for i in range(DAYS * 48):
            truth[h.t] = h.space
            h.cycle()
            while seen:
                end, hours, read, folds = seen.pop()
                if folds:
                    rows.append((read, truth[end] - truth[end - timedelta(minutes=round(hours * 60))]))
            h.half_hour(slot, text if i % EVERY in (1,) else None, charge)
    finally:
        heat_energy.close_span = old
    L = h.co._learned
    return (f"spans folding {len(rows):2d}, read {sum(r[0] for r in rows):6.1f} true {sum(r[1] for r in rows):6.1f} kWh; "
            f"house samples {L.house_heat_loss_samples:3d} scale {L.house_heat_loss_scale:.4f}")


if __name__ == "__main__":
    asyncio.set_event_loop_policy(None)
    for name, *arm in (("no excursion", "select", None, False), ("select: Heating + DHW, charging", "select", "Heating + DHW", True),
                       ("select: DHW, charging", "select", "DHW (Hot Water)", True), ("select: Auto, charging", "select", "Auto", True),
                       ("select: unavailable, nothing else", "select", "unavailable", False),
                       ("duty: hot_water, charging", "duty", "hot_water", True), ("duty: tap water, charging", "duty", "tap water", True),
                       ("duty: legionella, charging", "duty", "legionella", True), ("duty: idle, resting", "duty", "idle", False),
                       ("duty: unavailable, nothing else", "duty", "unavailable", False)):
        if ONLY is None or name in ("no excursion",) or any(w in name for w in ONLY.split(",")):
            print(f"{name:34}: {run(*arm)}", flush=True)
