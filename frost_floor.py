"""Reviewer's harness, R13-SEAM-LEARN-EVIDENCE delta. Run from a tree's root, PYTHONPATH=tests:tests/hastub.
frost_floor.py floor  : hours from the first read under the comfort floor until the learned lowering (-2 K) is given up, and the share of a
                        person's set-point changes heard (one asked after every read), by defrost period, length and step; phases swept evenly.
frost_floor.py null   : no defrost: digest of everything the learners store, per house, after 8 days of a moving house.
frost_floor.py charge : _interval_space_power on an unplanned tank charge, with and without `or m.unplanned_charge(split)`."""
import os, sys, asyncio, math, json, hashlib, types, logging, inspect, textwrap
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"): os.environ.setdefault(v, "1")
sys.path[:0] = ["tests", "custom_components"]
from datetime import timedelta
from harness import FakeEntry, FakeHass, FakeState
from homeassistant.util import dt as dtu
from heatpump_optimizer import boost, coordinator as cm, heat_energy as he
logging.disable(logging.CRITICAL)
T0 = dtu.parse_datetime("2026-02-02T00:00:00+00:00")
BASE = {"tibber_token": "x", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.room", "outdoor_temp_entity": "sensor.out",
        "heat_pump_power_entity": "sensor.kw", "heat_pump_defrost_entity": "binary_sensor.defrost", "curve_learning_enabled": True,
        "comfort_learning_enabled": True, "ecl110_displace_set_topic": "ecl/set", "dhw_temp_entity": "sensor.tank", "dhw_tank_volume": 200.0}
class Home:
    def __init__(self, step, **cfg):
        self.co = cm.HeatPumpOptimizerCoordinator(FakeHass(), FakeEntry(data={**BASE, "optimization_interval": float(step), **cfg}))
        self.t, self.room, self.out, self.tank, self.kw, self.on, self.since = T0, 21.0, -2.0, 50.0, 1.5, False, T0 - timedelta(days=1)
        self.floor = min(float(self.co._ctx._opt_config.get_temp_bounds(h, when=T0)[0]) for h in range(24))
        self.co._weather_forecast = [{"datetime": (T0 + timedelta(hours=h)).isoformat(), "temperature": -2.0, "wind_speed": 0.0,
                                      "precipitation": 0.0, "humidity": 85.0} for h in range(-1, 24 * 30)]
    def flag(self, at):
        s = FakeState("on" if self.on else "off", last_updated=at); s.last_changed = self.since; return s
    def put(self, at):
        st = self.co.hass.states
        for n, v, u in (("room", self.room, "°C"), ("out", self.out, "°C"), ("kw", self.kw, "kW"), ("tank", self.tank, "°C")):
            st.set(f"sensor.{n}", FakeState(f"{v:.3f}", last_updated=at, unit=u))
        st.set("weather.home", FakeState("cloudy", attributes={"temperature": self.out, "wind_speed": 0.0, "humidity": 85.0, "wind_speed_unit": "m/s"}, last_updated=at))
        if self.co._ctx._config.get("heat_pump_defrost_entity"): st.set("binary_sensor.defrost", self.flag(at))
    def defrost(self, on, at):
        was = self.flag(at); self.on, self.since = on, at
        dtu.freeze(at); self.put(at)
        ev = types.SimpleNamespace(data={"entity_id": "binary_sensor.defrost", "old_state": was, "new_state": self.flag(at)})
        old = getattr(self.co, "_on_defrost_event", None)
        for ents, act in ([(["binary_sensor.defrost"], old)] if old else list(self.co.hass.state_listeners)):
            if "binary_sensor.defrost" in ents: act(ev)
    def read(self):
        dtu.freeze(self.t); self.put(self.t)
        async def go():
            await self.co._resolve_away(); await self.co._update_current_state(); self.co._record_accuracy()
        asyncio.run(go())
        boost.adopt_plan(self.co, {"power": self.kw, "setpoint": 21.0, "mode": "auto", "power_normalized": self.kw / 6, "heat_pump_on": True,
                                   "displace_value": 0.0, "space_reason": "plan"})
def heard(h):
    L = h.co._comfort_learner; n = L.overrides; h.co.record_setpoint_override(23.0); return int(L.overrides > n)
def floor_one(job):
    step, period, length, phase = job
    h = Home(step); h.out = 1.0; cl = h.co._learned.curve_learner
    for _ in range(2): h.read(); h.t += timedelta(minutes=step)
    h.co._learned.curve_learner.bias = -2.0
    minute, gave, said, asked = 0, None, 0, 0; begin = phase if period else 10**9
    for i in range(24 * 60 // step):  # one day of frost
        for m in range(step):
            at = h.t + timedelta(minutes=m, seconds=20)
            if period and minute >= phase and (minute - phase) % period == 0: h.defrost(True, at)
            if period and minute >= phase + length and (minute - phase) % period == length: h.defrost(False, at)
            minute += 1
        h.t += timedelta(minutes=step); h.room = h.floor - 0.3; h.read()
        asked += 1; said += heard(h)
        if gave is None and h.co._learned.curve_learner.bias == 0.0: gave = (i + 1) * step / 60
    return gave if gave is not None else math.inf, said / asked
def floor():
    from multiprocessing import Pool
    cells = [(s, p, l) for s in (15, 30, 60) for p in (0, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55, 60) for l in ((6,) if p < 30 else (3, 10))]
    with Pool(int(os.environ.get("JOBS", "4"))) as pool:
        for s, p, l in cells:
            ph = [round(k * max(p, 1) / 8) for k in range(8)] if p else [0]
            r = pool.map(floor_one, [(s, p, l, x) for x in ph])
            g = sorted(a for a, _ in r)
            print(f"step {s} every {p:2d} for {l:2d}: given up after {' '.join('never' if a == math.inf else f'{a:g}' for a in g)} h; set point heard {sum(b for _, b in r)/len(r):.2f}", flush=True)
HOUSES = {"flag present": {}, "no flag": {"heat_pump_defrost_entity": None}, "no meter": {"heat_pump_power_entity": None}, "no tank": {"dhw_enabled": False, "dhw_temp_entity": None},
          "two zones": {"two_zone_mode": "on", "upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 8.0, "upper_floor_heat_loss": .08, "lower_floor_heat_loss": .07},
          "15 min": {"optimization_interval": 15.0}, "60 min": {"optimization_interval": 60.0}, "radiators": {"emitter_type": "radiators"}, "steady warm": {}}
def null_one(n):
    if os.environ.get("CAPOFF"):
        from heatpump_optimizer import fabric_learning as fl; fl.LOSS_TRUST_PER_H = 1e9
    step = int(HOUSES[n].get("optimization_interval", 30)); h = Home(step, **{k: v for k, v in HOUSES[n].items() if k != "optimization_interval"})
    for i in range((8 if n != "steady warm" else 24) * 1440 // step):
        d = i * step / 1440
        h.out = -2 + 4 * math.sin(2 * math.pi * d); h.kw = max(0.0, 1.6 - 0.12 * (h.out + 2)); h.room = 21.2 + 0.35 * math.sin(2 * math.pi * (d - .3)) + (-3.0 if 6.0 < d < 6.1 else 0); h.tank -= .2 * step / 30
        if n == "steady warm": h.room = 22.5 + 0.2 * math.sin(2 * math.pi * d)
        if h.tank < 45: h.tank = 52.0
        h.read()
        if i % 37 == 5: h.co.record_setpoint_override(21.5)
        h.t += timedelta(minutes=step)
    L = h.co._learned
    def plain(x, seen=()):
        if isinstance(x, (int, str, bool, type(None))): return x
        if isinstance(x, float): return repr(x)
        if isinstance(x, dict): return {str(k): plain(v) for k, v in x.items()}
        if isinstance(x, (list, tuple)): return [plain(v) for v in x]
        if hasattr(x, "as_dict"): return plain(x.as_dict())
        return None
    d = plain({k: v for k, v in vars(L).items() if not k.startswith("_")}); d["comfort"] = plain(h.co._comfort_learner)
    return n, d, (L.house_heat_loss_samples, L.house_heat_loss_scale, L.cop_samples, L.cop_scale, L.curve_learner.bias, L.curve_learner.resets, h.co._comfort_learner.overrides)
def null():
    from multiprocessing import Pool
    with Pool(int(os.environ.get("JOBS", "4"))) as pool:
        out = {}
        for n, d, s in pool.imap(null_one, list(HOUSES)):
            out[n] = d; print(f"{n:13s} {hashlib.sha256(json.dumps(d, sort_keys=True).encode()).hexdigest()[:16]} {s}", flush=True)
    json.dump(out, open(os.environ["OUT"], "w"), sort_keys=True)
def charge():
    src = textwrap.dedent(inspect.getsource(cm.HeatPumpOptimizerCoordinator._interval_space_power))
    cut = src.replace(" or m.unplanned_charge(split)", ""); assert cut != src
    ns = {}; exec(compile(cut, "cut", "exec"), vars(cm), ns); without = ns["_interval_space_power"]
    for name, meter in (("power meter", "sensor.kw"), ("no power meter", None)):
        for rise in (0.0, 4.0):
            for kw in (1.5, 3.0):
                h = Home(30, heat_pump_power_entity=meter); h.kw = kw
                for i in range(4): h.read(); h.t += timedelta(minutes=30)
                h.tank += rise; h.read(); a = he.meter_of(h.co).attribution((kw, 0.0)); h.co._current_action.update(power=kw, dhw_power=0.0)
                print(f"{name}, asked {kw} kW space, tank +{rise:g} K: by={a.by} observed={a.observed} ran_hot_water={he.ran_hot_water(a)} | as shipped {h.co._interval_space_power()} | condition removed {without(h.co)}")
if __name__ == "__main__": {"floor": floor, "null": null, "charge": charge}[sys.argv[1]]()
