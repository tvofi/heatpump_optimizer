"""D7.M3 -- which learner folds an interval that a freeze signal falsified, by when in the interval the signal stood.

METRIC (matrix): learner state groups of a real coordinator that move over one 30-min cycle, per freeze signal and timing:
  'level' = the signal stands from minute 20 through the cycle instant; 'mid' = it stands minutes 10-20 and has ended.
METRIC (loop): the learned house heat-loss scale after N cycles in frost weather, on a house whose true scale is 1.
  KEY: the learners' delivered state, never a sensor attribute.
COMMAND (export root):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D7/s2/m3_learner_freeze.py matrix | loop | wind | list
EXPECT: see REPORT.md. BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86_64, 4 vCPU.
HOOKS: coordinator:HeatPumpOptimizerCoordinator.{_update_current_state,_record_accuracy,_learning_frozen,_on_defrost_event}
PERTURBATION: --interval-defrost makes _freeze_facts read the open DefrostWindow (any defrost since the last cycle): the
  defrost/mid folds of the space-heat learners must go to zero.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import sys, time, logging, asyncio, enum, types, copy
sys.path[:0] = ["tests", "custom_components"]
from dataclasses import replace, is_dataclass
from datetime import timedelta, datetime
import numpy as np
from homeassistant.util import dt as dt_mod
from harness import FakeEntry, FakeHass, FakeState
from heatpump_optimizer import coordinator as C, boost as B
from heatpump_optimizer.thermal_model import ThermalModel, ThermalState
logging.disable(logging.CRITICAL)
START = dt_mod.parse_datetime("2026-01-05T00:00:00+00:00")
CFG = {"tibber_token": "x", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor",
       "heat_pump_power_entity": "sensor.hp_power", "solar_radiation_entity": "sensor.solar", "optimization_interval": 30.0,
       "heat_pump_defrost_entity": "binary_sensor.defrost", "heat_pump_online_entity": "binary_sensor.online", "heat_pump_fault_entity": "binary_sensor.fault",
       "heat_pump_mode_entity": "select.mode", "external_heat_detection_enabled": True, "external_heat_entity": "binary_sensor.stove",
       "away_enabled": True, "away_presence_entity": "person.a", "comfort_learning_enabled": True, "curve_learning_enabled": True,
       "internal_gains_learning_enabled": True, "solar_aperture_learning_enabled": True, "cop_learning_enabled": True,
       "dhw_temp_entity": "sensor.tank", "dhw_tank_volume": 200.0, "buffer_tank_temp_entity": "sensor.buffer"}
SIGNALS = {"none": None, "defrost": ("binary_sensor.defrost", "on", "off"), "offline": ("binary_sensor.online", "off", "on"),
           "fault": ("binary_sensor.fault", "on", "off"), "cooling": ("select.mode", "Cool", "Heat"),
           "external_heat": ("binary_sensor.stove", "on", "off"), "away": ("person.a", "not_home", "home"),
           "indoor_unread": ("sensor.indoor", "unavailable", None), "window": None, "boost": None}


class Rig:
    def __init__(self, seed=0, out=-1.0, hum=90.0, wind=0.0, **cfg):
        self.co = C.HeatPumpOptimizerCoordinator(FakeHass(), FakeEntry(data={**CFG, **cfg}))
        self.co._snapshots_loaded = True
        self.truth = ThermalModel(copy.deepcopy(self.co._ctx._thermal_params))
        self.state = ThermalState(room_temperature=21.0, slab_temperature=23.0, outdoor_temperature=out, upper_floor_temperature=21.0, lower_floor_temperature=21.0)
        self.tank, self.i, self.out, self.hum, self.wind, self.mean = 52.0, 0, out, hum, wind, 0.0
        self.flags = {k: v[2] for k, v in SIGNALS.items() if v and v[2]}
        self.co._weather_forecast = [{"datetime": (START + timedelta(hours=h)).isoformat(), "temperature": out, "wind_speed": wind, "precipitation": 0.0, "humidity": hum} for h in range(-1, 400)]
        self.t = START; self.sun = 0.0; self.heat = 0.0

    def put(self, t):
        s = self.co.hass.states; n = lambda v, u: FakeState(f"{v:.3f}", last_updated=t, unit=u)
        if self.flags.get("indoor_unread") == "unavailable": s.set("sensor.indoor", FakeState("unavailable", last_updated=t))
        else: s.set("sensor.indoor", n(self.state.upper_floor_temperature if self.truth.params.two_zone_enabled else self.state.room_temperature, "°C"))
        s.set("sensor.outdoor", n(self.out, "°C")); s.set("sensor.hp_power", n(self.mean, "kW")); s.set("sensor.solar", n(self.sun, "W/m²")); s.set("sensor.lower", n(self.state.lower_floor_temperature, "°C")); s.set("sensor.supply", n(33.0 + 2.0 * self.mean, "°C")); s.set("sensor.heat", n(self.heat, "kW"))
        s.set("sensor.tank", n(self.tank, "°C")); s.set("sensor.buffer", n(self.state.buffer_tank_temperature, "°C"))
        s.set("weather.home", FakeState("cloudy", attributes={"temperature": self.out, "wind_speed": self.wind, "humidity": self.hum, "wind_speed_unit": "m/s"}, last_updated=t))
        for k, sig in SIGNALS.items():
            if sig and sig[2]: s.set(sig[0], FakeState(self.flags[k], last_updated=t, attributes={"options": ["Heat", "Cool"]} if k == "cooling" else {}))

    def flag(self, name, on, t):
        sig = SIGNALS[name]; dt_mod.freeze(t)
        if name == "indoor_unread": self.flags[name] = "unavailable" if on else None
        else: self.flags[name] = sig[1] if on else sig[2]
        self.put(t)
        if name == "defrost":  # what the registered state listener does on this transition
            self.co._on_defrost_event(types.SimpleNamespace(data={"new_state": self.co.hass.states.get(sig[0])}))

    def cycle(self):
        dt_mod.freeze(self.t); self.put(self.t); co = self.co
        async def go():
            await co._resolve_away(); await co._update_current_state(); co._record_accuracy()
        asyncio.run(go())

    def interval(self, power, events=(), heat=None):
        """Thirty minutes of the true house; ``events`` = (signal, first minute, last minute)."""
        B.adopt_plan(self.co, {"power": power, "setpoint": 23.0, "mode": "auto", "power_normalized": power / 6.0, "heat_pump_on": power > .05, "displace_value": 0.0, "space_reason": "plan"})
        cop = float(self.truth.compute_cop(self.out, humidity=self.hum)); drawn = warmed = 0.0
        for m in range(30):
            t = self.t + timedelta(minutes=m)
            for name, a, b in events:
                if SIGNALS[name] and m in (a, b): self.flag(name, m == a, t)
            on = {n for n, a, b in events if a <= m < b}
            q = power * cop * (1.0 if heat is None else heat(on)); p, ext = power, 0.0
            if "defrost" in on and heat is None: q = -0.5 * power * cop
            if on & {"offline", "fault"}: q = p = 0.0
            if "cooling" in on: q = -power * 2.0
            if "external_heat" in on: ext = 3.0
            wind = self.wind + (25.0 if "window" in on else 0.0); drawn += p / 30; warmed += max(q, 0.0) / 30
            self.state = self.truth.simulate_step(self.state, p, self.out, wind_speed=wind, dt_hours=1 / 60, external_heat_kw=ext, solar_radiation=self.sun, humidity=self.hum, measured_heat_kw=max(q, 0.0))
            if q < 0: self.state = replace(self.state, slab_temperature=self.state.slab_temperature + q / 60 / self.truth.params.slab_thermal_mass)
        self.tank -= 0.12; self.mean, self.heat = drawn, warmed; self.t += timedelta(minutes=30); self.i += 1

    def hold(self):
        ua = self.truth.effective_heat_loss_coefficient(self.truth.params.house_heat_loss_base, self.wind, 0.0)
        need = ua * (21.0 - self.out) - self.truth.params.internal_gains + 1.0 * (21.0 - self.state.room_temperature)
        return float(np.clip(need / self.truth.compute_cop(self.out, humidity=self.hum), 0.9, 5.0))


SKIP = {"_ports", "_store", "hass", "_hass", "_lock", "_LOGGER"}


def flat(o, at, out, seen, depth=0):
    if depth > 7 or callable(o) and not is_dataclass(o): return
    if o is None or isinstance(o, (bool, int, float, str)): out[at] = o; return
    if isinstance(o, (datetime, timedelta)): return
    if isinstance(o, enum.Enum): out[at] = o.name; return
    if isinstance(o, np.ndarray): out[at] = o.tobytes(); return
    if id(o) in seen: return
    seen = seen | {id(o)}
    if isinstance(o, dict): items = [(str(k), v) for k, v in o.items()]
    elif isinstance(o, (list, tuple, set)) or type(o).__name__ == "deque": out[at + "#"] = len(o); items = list(enumerate(o))
    elif type(o).__module__.startswith(("heatpump_optimizer", "custom_components")):
        items = [(k, v) for k, v in vars(o).items() if k not in SKIP] if hasattr(o, "__dict__") else [(k, getattr(o, k, None)) for k in getattr(o, "__slots__", ())]
    else: return
    for k, v in items: flat(v, f"{at}.{k}" if at.count(".") < 1 else f"{at}|{k}", out, seen, depth + 1)


def learners(co):
    out = {}
    for n in ("_learned", "_accuracy", "_dhw_accuracy", "_dhw_learner", "_defrost", "_comfort_learner", "_price_learner", "_external_heat"):
        if hasattr(co, n): flat(getattr(co, n), n, out, frozenset())
    return out


def groups(a, b):
    # What a cycle merely reads or notes is no learned state: the reading fields and the refusal tallies.
    skip = ("time", "_prev", "tank_c", "_plan", "refusal", "seen_s", "rise_c_per_h", "heat_output_kw", "supply_c", "_last", "when", "last_", "_at", "stamp", "prev", "opened", "since")
    return {k.split("|")[0].rstrip("#") for k in a.keys() | b.keys() if a.get(k) != b.get(k) and not any(s in k for s in skip)}


#: house variants, each to make further learners fold a clean cycle: (config, sun W/m2, pump idle)
VARIANTS = {"plain": ({}, 0.0, False), "sunny": ({}, 300.0, False), "idle": ({}, 0.0, True),
            "two_zone": ({"two_zone_mode": "on", "upper_floor_thermal_mass": 3.0, "lower_floor_thermal_mass": 8.0, "upper_floor_heat_loss": .08, "lower_floor_heat_loss": .07, "lower_floor_temp_entity": "sensor.lower"}, 0.0, False),
            "supply": ({"heat_pump_supply_temp_entity": "sensor.supply", "heat_pump_thermal_power_entity": "sensor.heat"}, 0.0, False)}


def one(signal, timing, warm=6, variant="plain"):
    cfg, sun, idle = VARIANTS[variant]
    r = Rig(**cfg); r.sun = sun
    if idle: r.hold = lambda: 0.0
    for _ in range(warm): r.cycle(); r.interval(r.hold())
    r.cycle(); before = learners(r.co)
    ev = [] if signal == "none" else [(signal, 20, 30) if timing == "level" else (signal, 10, 20)]
    p = r.hold()
    if signal == "boost":
        dt_mod.freeze(r.t); asyncio.run(B.set_channel(r.co, B.CHANNEL_SPACE, True, refresh=False, duration=timedelta(hours=2)))
    r.interval(p, ev)
    if signal == "boost" and timing == "mid": dt_mod.freeze(r.t - timedelta(minutes=5)); asyncio.run(B.set_channel(r.co, B.CHANNEL_SPACE, False, refresh=False))
    r.cycle(); after = learners(r.co)
    L = r.co._learned
    return groups(before, after), {"scale": L.house_heat_loss_scale, "samples": L.house_heat_loss_samples, "asked": ASKS[-14:]}


ASKS = []


def watch():
    real = C.HeatPumpOptimizerCoordinator._learning_frozen
    def spy(self, *k, **a):
        why = real(self, *k, **a); ASKS.append((sys._getframe(1).f_code.co_name, getattr(a.get("sample"), "value", "room_air"), why)); return why
    C.HeatPumpOptimizerCoordinator._learning_frozen = spy


def interval_defrost():
    real = C._freeze_facts
    def facts(co, since=None):
        f = real(co, since); w = co._defrost_window.peek(dt_mod.now())
        return replace(f, defrosting=f.defrosting or bool(w.observed and w.any_defrost))
    C._freeze_facts = facts


def cells():
    """Every (variant, learner group, signal, timing) whose group folds a clean cycle in that house."""
    seen = set()
    for v in VARIANTS:
        ASKS.clear(); clean, info = one("none", "level", variant=v); clean = {g for g in clean if g not in seen}; seen |= clean
        yield v, sorted(clean), info


def matrix():
    tot = {}
    for v, clean, base in cells():
        print(f"RESULT {v}_new_groups={len(clean)} count"); print("  ", clean)
        for s in SIGNALS:
            if s == "none": continue
            got = {}
            for timing in ("level", "mid"):
                ASKS.clear(); g, inf = one(s, timing, variant=v); got[timing] = g & set(clean)
                asks = {}
                for who, kind, why in inf["asked"]: asks.setdefault(str(why), set()).add(kind)
                if v == "plain": print(f"   {s}/{timing} scale {inf['scale']:.5f} folds {inf['samples'] - base['samples'] + 1} asks", {k: sorted(x) for k, x in asks.items()})
            for g in clean:
                a, b = g in got["level"], g in got["mid"]
                tot.setdefault(s, []).append((g, a, b)); print(f"CELL {v}:{g}:{s} level={'folds' if a else 'frozen'} mid={'folds' if b else 'frozen'}")
    for s, r in tot.items():
        print(f"RESULT {s}_groups={len(r)} count"); print(f"RESULT {s}_folded_at_instant={sum(a for _, a, _ in r)} count"); print(f"RESULT {s}_folded_mid_only={sum(b and not a for _, a, b in r)} count")


def loop(n, plan, share=.5, seed=0, out=-1.0, wind=0.0, tail=100):
    """The house scale after n cycles; a share of the intervals holds one 8-min defrost, at a phase plan picks."""
    rng = np.random.default_rng(seed); r = Rig(out=out, wind=wind); xs = []; folds0 = 0
    # Heat-neutral on average: what a defrost takes, the clean minutes of the whole run give back, so the house's
    # mean delivered heat is the model's own and a learner folding every interval alike is unbiased.
    d = 8.0 / 30.0; lost = 1.5 * d * share; up = 1.0 + lost / (1.0 - d * share) if plan else 1.0
    held = 0
    for i in range(n):
        ASKS.clear(); r.cycle(); held += r.co._pump_signals.defrosting is True
        if i >= n - tail: xs.append(r.co._learned.house_heat_loss_scale)
        ev = []
        if plan and rng.random() < share:
            a = {"mid": 10, "instant": 22}.get(plan, int(rng.integers(0, 30)))
            ev = [("defrost", a, min(a + 8, 30))]
            if a + 8 > 30:  # it runs on over the cycle instant
                ev = [("defrost", a, 30)]
        pend = r.flags["defrost"] == "on"
        if pend: ev = [("defrost", 0, 4)] + [e for e in ev if e[1] > 5]
        r.interval(r.hold(), ev, heat=(lambda on: -0.5 if "defrost" in on else up) if plan else None)
    return float(np.mean(xs)), held, r.co._learned.house_heat_loss_samples


def run_loops():
    for name, plan in (("no_defrost", None), ("mid_only", "mid"), ("any_phase", "any"), ("at_instant", "instant")):
        got = [loop(600, plan, seed=s) for s in range(3 if plan else 1)]
        print(f"RESULT loop_{name}_scale={np.mean([g[0] for g in got]):.4f} ratio"); print(f"  seeds {[round(g[0], 4) for g in got]} refused-at-instant {[g[1] for g in got]} folds {[g[2] for g in got]}")


def run_derate():
    """What the model prices a defrosting interval at, before and after it learned the duty."""
    r = Rig(); m = r.co._thermal_model
    print("RESULT model_cop_dry=%.3f cop" % m.compute_cop(-1.0, humidity=20.0)); print("RESULT model_cop_frost_start=%.3f cop" % m.compute_cop(-1.0, humidity=90.0))
    for i in range(200):
        r.cycle(); r.interval(r.hold(), [("defrost", 10, 18)] if i % 2 else [])
    print("RESULT model_cop_frost_learned=%.3f cop" % r.co._thermal_model.compute_cop(-1.0, humidity=90.0)); print("  cop_scale", r.co._learned.cop_scale)


def run_window():
    """A window opened for three hours on a house whose heat varies as plans do: folds before the detector trips, and what they moved."""
    for gust in (10.0, 25.0, 60.0):
        got = []
        for seed in range(4):
            rng = np.random.default_rng(seed); r = Rig(); heat = lambda: float(np.clip(r.hold() * rng.uniform(.4, 1.6), .9, 5.0))
            for _ in range(150): r.cycle(); r.interval(heat())
            r.cycle(); L = r.co._learned; s0, n0, k = L.house_heat_loss_scale, L.house_heat_loss_samples, None
            for i in range(6):
                w, r.wind = r.wind, gust; r.interval(heat()); r.wind = w; r.cycle()
                if k is None and r.co._learned.vent_cusum.tripped: k = i + 1
            got.append((k, L.house_heat_loss_samples - n0, L.house_heat_loss_scale - s0))
        x = f"{1 + .03 * gust:.2f}"
        print(f"RESULT window_loss_x{x}_nights_detected={sum(g[0] is not None for g in got)} of 4"); print(f"RESULT window_loss_x{x}_folds_mean={np.mean([g[1] for g in got]):.2f} of 6"); print(f"RESULT window_loss_x{x}_scale_moved_max={max(abs(g[2]) for g in got):.4f} ratio"); print("  ", got)


def run_wind():
    for w in (0.0, 5.0, 10.0):
        s = loop(400, None, wind=w); print(f"RESULT passive_scale_wind{w:.0f}={s[0]:.4f} ratio"); print("  folds", s[2])


def main():
    t0, c0 = time.process_time(), time.thread_time(); watch()
    if "--interval-defrost" in sys.argv: interval_defrost()
    cmd = sys.argv[1]
    if cmd == "list":
        for v, clean, _ in cells():
            for g in clean:
                for s in SIGNALS:
                    if s != "none": print(f"{v}:{g}:{s}:level"); print(f"{v}:{g}:{s}:mid")
        return
    if cmd == "matrix": matrix()
    if cmd == "loop": run_loops()
    if cmd == "derate": run_derate()
    if cmd == "window": run_window()
    if cmd == "wind": run_wind()
    print(f"RESULT thread_factor={(time.process_time()-t0)/max(time.thread_time()-c0,1e-9):.3f}"); print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=%s" % next((l.split()[1] for l in open("/proc/vmstat") if l.startswith("pswpin")), "?"))


if __name__ == "__main__":
    main()
