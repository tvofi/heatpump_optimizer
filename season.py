"""A heating season on the delivered cycle: what each learner reaches after 7, 30 and 90 days, and whether the plan asks what the house needs.
usage (cwd a tree): season.py <case,...> [days]   PYTHONPATH=<dir of r13_learn_evidence.py>:tests:tests/hastub
True house: loss 1.2 times, COP 0.85 times the settings. Below 4 C a 5-minute defrost every PERIOD minutes: heat -3 kW, draw 1 kW, told on its entity.
METRIC asked/needed: the power the learned model asks for the last week's space heating over the power that heated it."""
import sys, os, math, copy, types, asyncio
from datetime import timedelta
from dataclasses import replace
sys.path[:0] = ["tests", "custom_components", os.path.dirname(os.path.abspath(__file__))]
import r13_learn_evidence as E
from harness import FakeState
import numpy as np
from homeassistant.util import dt as dt_mod
from heatpump_optimizer import boost
from heatpump_optimizer.thermal_model import ThermalModel
E.SIGNALS["cooling"] = ("select.mode", "Cooling", "Heating")
OPTS = ["Heating", "DHW (Hot Water)", "Cooling"]
METER = {"heat_pump_supply_temp_entity": "sensor.supply", "heat_pump_thermal_power_entity": "sensor.heat"}
COUNT = {"heat_pump_heat_energy_entity": "sensor.heatkwh", "heat_pump_energy_entity": "sensor.elkwh", "heat_meter_sees_dhw": True}
CASES = {
 "power": ({}, {}), "power45": ({}, {"period": 45}), "power30": ({}, {"period": 30}), "power30-60min": ({"optimization_interval": 60.0}, {"period": 30}),
 "nofrost": ({}, {"period": 0}), "nodefrostsensor": ({"heat_pump_defrost_entity": None}, {"period": 45}),
 "nopower": ({"heat_pump_power_entity": None}, {"period": 45}), "meter": (METER, {"period": 45}), "counter": (COUNT, {"period": 45}),
 "nomode": ({"heat_pump_mode_entity": None}, {"period": 45}), "notankprobe": ({"dhw_temp_entity": None}, {"period": 45}),
 "nohotwater": (E.NO_TANK, {"period": 45}), "twozones": (E.FLOORS, {"period": 45}), "twozones-meter": ({**E.FLOORS, **METER}, {"period": 45}),
 "radiators": ({"emitter_type": "radiators"}, {"period": 45}), "valve": (E.VALVE, {"period": 45}),
 "flaps": ({}, {"period": 90, "flap": 60}), "flaps-slow": ({}, {"period": 90, "flap": 240}), "flaps-counter": (COUNT, {"period": 90, "flap": 120}),
 "stove": ({}, {"period": 90, "stove": 3}), "stove-short": ({}, {"period": 90, "stoveshort": 1}), "cooling": ({}, {"period": 90, "cool": 1}),
 "indoor": (E.HOUSES["indoor only"], {"period": 45}), "curve": ({"heat_curve_learning_enabled": True}, {"period": 45}),
}
class House(E.Rig):
    def __init__(self, period=90, flap=0, stove=0, stoveshort=0, cool=0, **cfg):
        super().__init__(-5.0, **cfg)
        self.step = int(cfg.get("optimization_interval", 30.0)); self.period, self.flap, self.stove, self.ss, self.cool = period, flap, stove, stoveshort, cool
        self.plant = ThermalModel(replace(self.truth.params, house_heat_loss_scale=1.2))
        self.hk, self.ek, self.min, self.defr, self.log, self.sh = 1000., 500., 0, None, [], 0.
        self.rng = np.random.default_rng(7); self.nextd = 20; self.fore = -1
    def put(self, at):
        super().put(at); s = self.co.hass.states
        for e, v in (("sensor.heatkwh", self.hk), ("sensor.elkwh", self.ek)):
            s.set(e, FakeState(f"{v:.2f}", last_updated=at, unit="kWh", attributes={"device_class": "energy", "state_class": "total_increasing", "unit_of_measurement": "kWh"}))
    def signal(self, name, at):
        st = super().signal(name, at)
        if name == "cooling": st.attributes = {"options": OPTS}
        return st
    def sig(self, name, word, at):
        on, off = E.SIGNALS[name][1:]
        if self.flags[name] == word: return
        E.SIGNALS[name] = (E.SIGNALS[name][0], word, off)
        try: self.flag(name, True, at)
        finally: E.SIGNALS[name] = (E.SIGNALS[name][0], on, off)
    def weather(self, t):
        d = (t - E.START).total_seconds() / 86400
        return -4 + 5 * math.sin(2 * math.pi * d / 45) + 2.5 * math.sin(2 * math.pi * (d - .4)) + 2.0 * math.sin(2 * math.pi * d / 6.3)
    def go(self, i):
        out = self.out = self.weather(self.t)
        if self.t.day != self.fore:
            self.fore = self.t.day
            self.co._weather_forecast = [{"datetime": (self.t + timedelta(hours=h)).isoformat(), "temperature": self.weather(self.t + timedelta(hours=h)), "wind_speed": 0.0, "precipitation": 0.0, "humidity": 90.0} for h in range(-1, 30)]
        self.cycle()
        cop = .85 * float(self.truth.compute_cop(out, humidity=90.0))
        ua = self.truth.effective_heat_loss_coefficient(self.truth.params.house_heat_loss_base, 0., 0.) * 1.2
        room = self.state.upper_floor_temperature if self.truth.params.two_zone_enabled else self.state.room_temperature
        n = self.step; slot = i % (24 * 60 // n)
        has_tank = self.co._ctx._config.get("dhw_enabled", True)
        charge = has_tank and slot in (4, 28 * 30 // n)
        cooling = self.cool and (i // (1440 // n)) % 4 == 3 and 24 * 30 // n <= slot < 30 * 30 // n
        kw = float(np.clip((ua * (21 - out) - self.truth.params.internal_gains + 1.5 * (21 - room)) / cop, 0., 6.))
        dhw = 2.5 if charge else 0.; kw = 0. if charge or cooling else kw
        boost.adopt_plan(self.co, {"power": kw, "dhw_power": dhw, "setpoint": 23.0, "mode": "auto", "power_normalized": (kw + dhw) / 6., "heat_pump_on": kw + dhw > 0, "displace_value": 0.0, "space_reason": "plan"})
        self.sig("cooling", OPTS[1] if charge else OPTS[2] if cooling else OPTS[0], self.t + timedelta(seconds=15))
        day, hr = i // (1440 // n), slot * n / 60
        stove = self.stove and day % 2 == 0 and 18 <= hr < 18 + self.stove
        if self.stove: self.sig("stove", "on" if stove else "off", self.t + timedelta(seconds=25))
        el = ht = sp = 0.
        for m in range(n):
            now = self.t + timedelta(minutes=m); mm = self.min; self.min += 1
            if self.period and mm >= self.nextd and out < 4 and kw > .3 and self.defr is None and m < n - 1:
                self.defr = mm; self.nextd = mm + self.period + int(self.rng.integers(-4, 5)); self.flag("defrost", True, now + timedelta(seconds=30))
            elif self.defr is not None and mm >= self.defr + 5:
                self.defr = None; self.flag("defrost", False, now + timedelta(seconds=30))
            if self.flap and mm % self.flap == 11:
                self.flag("offline", True, now + timedelta(seconds=35)); self.flag("offline", False, now + timedelta(seconds=55))
            if self.ss and hr >= 17 and hr < 22 and m in (5, 17): self.sig("stove", "on" if m == 5 else "off", now + timedelta(seconds=40))
            p, q = (1., -3.) if self.defr is not None and kw > 0 else (kw, kw * cop)
            extra = 2.0 if stove else (2.0 if self.flags["stove"] == "on" else 0.)
            self.state = self.plant.simulate_step(self.state, max(p, .0), out, wind_speed=0., dt_hours=1 / 60, humidity=90., measured_heat_kw=q + extra)
            el += p / n; sp += p / n; ht += q / n
            el += dhw / n; ht += dhw * 2.5 / n
            self.hk += (max(q, 0) + dhw * 2.5) / 60; self.ek += (p + dhw) / 60
        self.tank = min(self.tank + dhw * 2.5 * n / 60 / .2326 - .12 * n / 30, 56.) if dhw else self.tank - .12 * n / 30
        self.mean, self.heat = el, max(ht, 0.)
        if kw > 0 and not stove and not cooling: self.log.append((out, sp, kw, room))
        self.t += timedelta(minutes=n)
    def report(self, name, d):
        L, co = self.co._learned, self.co; M = co._thermal_model; P = co._ctx._thermal_params
        last = self.log[-(7 * 1400 // self.step):]
        ua = M.effective_heat_loss_coefficient(P.house_heat_loss_base, 0., 0.)
        scale = L.house_heat_loss_scale
        ask = sum(max(0., ua * (21 - o) * (1.0) - P.internal_gains) / float(M.compute_cop(o, humidity=90.)) for o, *_ in last)
        need = sum(s for _, s, _, _ in last)
        sb = co._dhw_learner.standby
        emit = getattr(P, "emitter_output", None)
        df = co._defrost
        dn = sum(sum(x.values()) if isinstance(x, dict) else 0 for x in [])
        print(f"{name:16s} d{d:3d} house {L.house_heat_loss_samples:4d} {scale:.3f} lower {next((f'{s.samples} {s.ratio:.3f}' for z, s in L.splits.items() if z == 'lower floor'), '-')} cop {L.cop_samples:4d} {L.cop_scale:.3f} "
              f"tank {sb.samples:3d} {sb.rate:.3f} derate {df.factor(2.0, 90.0) if hasattr(df, 'factor') else 0:.3f} flow {sum(v.get('n', 0) if isinstance(v, dict) else 0 for v in (L.flow_bias.as_dict().values() if hasattr(L.flow_bias, 'as_dict') else []))} "
              f"room {self.state.room_temperature:.1f} asked/needed {ask / need:.3f}", flush=True)
def run(name, days):
    cfg, kw = CASES[name]; h = House(**kw, **cfg); per = 1440 // h.step
    for i in range(days * per):
        h.go(i)
        if (i + 1) % per == 0 and (i + 1) // per in (7, 30, 90): h.report(name, (i + 1) // per)
if __name__ == "__main__":
    for c in sys.argv[1].split(","): run(c, int(sys.argv[2]))
