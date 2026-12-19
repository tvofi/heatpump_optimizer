"""D2 M1 energy-conservation harness (seat tag ec), round 12.

Metric: per published-trajectory step, residual_kWh = sum_stores C_i*(T_i[k+1]-T_i[k])
  - (Q_hp + Q_ext + Q_exo + Q_solar + Q_internal + Q_room + Q_source
     - Q_loss_envelope - Q_loss_buffer - Q_loss_wood - Q_loss_dhw - Q_draw
     - Q_refused_booked + Q_injected_booked) * dt, summed over the Euler
  sub-steps of the step; |residual| max per scenario and where it is worst.
  Capacities are the model's own (params.room/slab/upper/lower_floor_thermal_mass,
  valve_store.buffer_capacity, params.wood_tank_thermal_mass, params.dhw_store
  .capacity_kwh_per_c). Every heat term is recomputed by this harness from the
  model's own term functions (compute_cop, compute_cop_dhw, heat_per_cop_kw,
  effective_heat_loss_coefficient/_zone_loss, compute_solar_gain/
  solar_gain_per_zone, internal_gains_at, dhw_draw_scale) at the sub-step's
  input state; only the booked ledgers (_step_buffer_refused, _step_wood_refused,
  _step_source_kw, _step_dhw_refused, _step_dhw_floor_injected) are read from the
  model. Count key: the store temperatures the production step returns.

Hooked symbols: thermal_model.ThermalModel._simulate_step_single,
  ._simulate_step_two_zone, .simulate_step, .simulate_dhw_step, .apply_dhw_coil,
  thermal_model.combi_dhw_net_kw; the published walk is the last
  ThermalModel.simulate_trajectory_with_dhw / simulate_trajectory call whose
  room trajectory equals OptimizationResult.room_temp_trajectory bit for bit,
  replayed under the hooks (replay bit-parity is asserted and printed).

Command (from the repository root):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D2/s1/ec_energy.py [--only NAME] [--sweep] [--perturb capacity|refused|dhw_capacity] [--coil-probe] [--coil-config]
Expected (baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, linux x86_64 4 cpu):
  every golden scenario RESULT ec_max_residual_<name> <= 1e-9 kWh (held), except
  where a finding is reported; --perturb capacity moves valved/two-zone
  scenarios to >1e-3 kWh (sensitivity control).
Tolerance: 1e-9 kWh per step (identity register, M1 energy-conservation).
"""
import os

for _threads in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
                 "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_threads, "1")

import argparse
import copy
import inspect
import resource
import sys
import time
from collections import deque
from unittest import mock

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")

import numpy as np  # noqa: E402

import golden  # noqa: E402
from heatpump_optimizer import thermal_model as tm  # noqa: E402
from heatpump_optimizer import valve_store as vs  # noqa: E402
from heatpump_optimizer import mixing_valve  # noqa: E402
from heatpump_optimizer import optimizer as optmod  # noqa: E402
from heatpump_optimizer.const import WOOD_TANK_MAX_TEMP  # noqa: E402

TOL = 1e-9
_LAST_STEPS = []
TM = tm.ThermalModel

_ORIG = {
    "single": TM._simulate_step_single,
    "two": TM._simulate_step_two_zone,
    "step": TM.simulate_step,
    "dhw": TM.simulate_dhw_step,
    "coil": TM.apply_dhw_coil,
    "combi": tm.combi_dhw_net_kw,
    "traj": TM.simulate_trajectory,
    "trajd": TM.simulate_trajectory_with_dhw,
}
_SIG = {k: inspect.signature(v) for k, v in _ORIG.items()}


def _bind(key, *a, **kw):
    b = _SIG[key].bind(*a, **kw)
    b.apply_defaults()
    return b.arguments


def _snap(state):
    return dict(
        room=float(state.room_temperature), slab=float(state.slab_temperature),
        upper=float(state.upper_floor_temperature), lower=float(state.lower_floor_temperature),
        buf=float(state.buffer_tank_temperature),
        wood=None if state.wood_tank_temperature is None else float(state.wood_tank_temperature),
        dhw=float(state.dhw_temperature),
    )


class Recorder:
    """Per outer step: list of sub-step records, plus DHW/coil/combi records."""

    def __init__(self):
        self.steps = []
        self.pending_combi = None

    def new_step(self, args):
        self.steps.append(dict(args=args, subs=[], dhw=None, coil=None, combi=self.pending_combi))
        self.pending_combi = None


REC = None


def w_step(self, *a, **kw):
    if REC is not None:
        REC.new_step(_bind("step", self, *a, **kw))
    return _ORIG["step"](self, *a, **kw)


def _w_sub(kind):
    def wrapper(self, *a, **kw):
        args = _bind(kind, self, *a, **kw)
        before = _snap(args["state"])
        out = _ORIG[kind](self, *a, **kw)
        if REC is not None and REC.steps:
            REC.steps[-1]["subs"].append(dict(
                kind=kind, args=args, before=before, after=_snap(out),
                refused=float(self._step_buffer_refused),
                wood_refused=float(self._step_wood_refused) if kind == "two" else 0.0,
                source=float(self._step_source_kw)))
        return out
    return wrapper


def w_dhw(self, *a, **kw):
    args = _bind("dhw", self, *a, **kw)
    out = _ORIG["dhw"](self, *a, **kw)
    if REC is not None and REC.steps:
        REC.steps[-1]["dhw"] = dict(args=args, new=float(out), refused=float(self._step_dhw_refused),
                                    injected=float(self._step_dhw_floor_injected),
                                    draw=float(self._step_dhw_draw_kw))
    return out


def w_coil(self, *a, **kw):
    args = _bind("coil", self, *a, **kw)
    wood0 = args["state"].wood_tank_temperature
    out = _ORIG["coil"](self, *a, **kw)
    if REC is not None and REC.steps:
        REC.steps[-1]["coil"] = dict(draw_in=float(args["draw_kw"]), draw_out=float(out),
                                     dhw_temp=float(args["dhw_temp"]), dt=float(args["dt_hours"]),
                                     wood0=None if wood0 is None else float(wood0),
                                     wood1=None if args["state"].wood_tank_temperature is None
                                     else float(args["state"].wood_tank_temperature))
    return out


def w_combi(*a, **kw):
    args = _bind("combi", *a, **kw)
    out = _ORIG["combi"](*a, **kw)
    if REC is not None:
        REC.pending_combi = dict(args=args, value=float(out))
    return out


# ---------------------------------------------------------------- the balance

def _sub_balance(model, s):
    """(residual kWh, dH kWh, terms dict) of one Euler sub-step, recomputed."""
    p = model.params
    a, b0, b1 = s["args"], s["before"], s["after"]
    dt = float(a["dt_hours"])
    throttled = mixing_valve.is_throttling(p.mixing_valve_mode)
    out = float(a["outdoor_temp"])
    hum = a["humidity"]
    hour = a["hour_of_day"]
    hpc = float(tm.heat_per_cop_kw(p, float(a["electrical_power"])))
    cop = float(model.compute_cop(out, humidity=hum, flow_temp=b0["buf"] if throttled else None))
    q_hp = cop * hpc if a["measured_heat_kw"] is None else float(a["measured_heat_kw"])
    q_ext = max(0.0, float(a["external_heat_kw"]))
    q_exo = float(a["buffer_exo_kw"]) if throttled else 0.0
    q_int = model.internal_gains_at(hour) if hour is not None else p.internal_gains
    rk = a["room_heat_kw"]
    q_room = 0.0 if rk is None else float(rk[0]) + float(rk[1])
    c_buf = vs.buffer_capacity(p)
    t = {}
    if s["kind"] == "single":
        u = model.effective_heat_loss_coefficient(p.heat_loss_coefficient, a["wind_speed"], a["precipitation"])
        q_sol = model.compute_solar_gain(a["solar_radiation"])
        q_loss = u * (b0["room"] - out)
        q_bl = p.buffer_tank_heat_loss_coefficient * (b0["buf"] - p.buffer_room_temp) if throttled else 0.0
        dH = {"room": p.room_thermal_mass * (b1["room"] - b0["room"]),
              "slab": p.slab_thermal_mass * (b1["slab"] - b0["slab"]),
              "buf": c_buf * (b1["buf"] - b0["buf"]) if throttled else 0.0}
        q_wl = 0.0
        if not throttled and b1["buf"] != b0["buf"]:
            dH["buf_unvalved_drift"] = c_buf * (b1["buf"] - b0["buf"])
    else:
        u_up, u_lo = model._zone_loss(a["wind_speed"], a["precipitation"])
        su, sl = model.solar_gain_per_zone(a["solar_radiation"])
        q_sol = float(su) + float(sl)
        q_loss = u_up * (b0["upper"] - out) + u_lo * (b0["lower"] - out)
        q_bl = p.buffer_tank_heat_loss_coefficient * (b0["buf"] - p.buffer_room_temp)
        two_tank = throttled and vs.two_tank_active(p, _StateView(b0))
        dH = {"upper": p.upper_floor_thermal_mass * (b1["upper"] - b0["upper"]),
              "lower": p.lower_floor_thermal_mass * (b1["lower"] - b0["lower"]),
              "slab": p.slab_thermal_mass * (b1["slab"] - b0["slab"]),
              "buf": c_buf * (b1["buf"] - b0["buf"])}
        q_wl = 0.0
        if two_tank and b0["wood"] is not None:
            q_wl = p.wood_tank_heat_loss_coefficient * (b0["wood"] - p.tank_room_temp)
            dH["wood"] = p.wood_tank_thermal_mass * (b1["wood"] - b0["wood"])
        elif b0["wood"] is not None and b1["wood"] != b0["wood"]:
            dH["wood_untracked"] = p.wood_tank_thermal_mass * (b1["wood"] - b0["wood"])
    net = (q_hp + q_ext + q_exo + q_sol + q_int + q_room + s["source"]
           - q_loss - q_bl - q_wl - s["refused"] - s["wood_refused"])
    t.update(q_hp=q_hp, q_ext=q_ext, q_exo=q_exo, q_sol=q_sol, q_int=q_int, q_room=q_room,
             q_source=s["source"], q_loss=q_loss, q_buf_loss=q_bl, q_wood_loss=q_wl,
             refused=s["refused"], wood_refused=s["wood_refused"])
    total = sum(dH.values())
    return total - net * dt, total, t, dH


class _StateView:
    def __init__(self, snap):
        self.wood_tank_temperature = snap["wood"]
        self.buffer_tank_temperature = snap["buf"]


def step_balance(model, k, step, ctx):
    """Residual of outer step k: sub-steps + DHW store + coil + combi flux."""
    p = model.params
    res = 0.0
    parts = {}
    worst_sub = None
    for s in step["subs"]:
        r, _, terms, dH = _sub_balance(model, s)
        res += r
        if worst_sub is None or abs(r) > abs(worst_sub[0]):
            worst_sub = (r, terms, dH)
    parts["space"] = res
    if step["combi"] is not None and step["subs"]:
        # Independent recomputation of the combi flux at the step's start tank.
        c = step["combi"]["args"]
        store = p.dhw_store
        T0 = step["subs"][0]["before"]["buf"]
        q_ch = float(model.compute_cop_dhw(c["outdoor_temp"], T0, humidity=c["humidity"])
                     * tm.heat_per_cop_kw(p, float(c["dhw_power_kw"])))
        q_dr = float(c["draw_nominal_kw"]) * tm.dhw_draw_scale(store.tap_temp_for_store(T0), store.inlet_c)
        # The space residual booked the passed exo as input; correct by the
        # gap between the passed value and the recomputed charge-minus-draw.
        gap = (step["combi"]["value"] - (q_ch - q_dr)) * float(step["args"]["dt_hours"])
        parts["combi_flux_gap"] = gap
        res += gap
    if step["dhw"] is not None:
        d = step["dhw"]
        a = d["args"]
        store = p.dhw_store
        T0, T1, dt = float(a["dhw_temp"]), d["new"], float(a["dt_hours"])
        P = float(ctx["dhw_power"][k])
        hum = None if ctx["humidity"] is None else float(ctx["humidity"][k])
        q_ch = float(model.compute_cop_dhw(float(ctx["outdoor"][k]), T0, humidity=hum)
                     * tm.heat_per_cop_kw(p, P))
        draw_nom = float(ctx["draws"][k])
        scale = tm.dhw_draw_scale(store.tap_temp_for_store(T0), store.inlet_c)
        q_dr = draw_nom * scale
        q_l = store.ua_kw_per_c * (T0 - store.ambient_c)
        dH = store.capacity_kwh_per_c * (T1 - T0)
        r = dH - (q_ch - q_dr - q_l - d["refused"] + d["injected"]) * dt
        # the coil's wood debit belongs to the same balance (refill preheat)
        if step["coil"] is not None and step["coil"]["wood0"] is not None:
            cl = step["coil"]
            r += p.wood_tank_thermal_mass * (cl["wood1"] - cl["wood0"])
        parts["dhw"] = r
        parts["dhw_terms"] = dict(q_ch=q_ch, q_draw=q_dr, q_loss=q_l, refused=d["refused"],
                                  injected=d["injected"], dH=dH)
        res += r
    return res, parts, worst_sub


# ----------------------------------------------------------- capture + replay

def run_scenario(name, spec, perturb=None):
    global REC
    calls = deque(maxlen=12)
    results = []

    def rec_traj(key):
        def wrapper(self, *a, **kw):
            args = _bind(key, self, *a, **kw)
            frozen = copy.deepcopy({k: v for k, v in args.items() if k not in ("self", "end_state", "coil_wood_read")})
            out = _ORIG[key](self, *a, **kw)
            calls.append((key, self, frozen, np.array(out[0], copy=True)))
            return out
        return wrapper

    orig_opt = optmod.HeatPumpOptimizer.optimize

    def keep(self, *a, **kw):
        res = orig_opt(self, *a, **kw)
        results.append((self, res))
        return res

    with mock.patch.object(TM, "simulate_trajectory", rec_traj("traj")), \
            mock.patch.object(TM, "simulate_trajectory_with_dhw", rec_traj("trajd")), \
            mock.patch.object(optmod.HeatPumpOptimizer, "optimize", keep):
        golden.capture(name, spec)
    opt, res = results[-1]
    target = np.asarray(res.room_temp_trajectory, dtype=float)
    match = None
    for want in ("trajd", "traj"):  # the DHW walk carries every store; prefer it
        for c in reversed(calls):
            if c[0] == want and c[3].shape == target.shape and np.array_equal(c[3], target):
                match = c
                break
        if match is not None:
            break
    if match is None:
        return dict(name=name, error="no published-walk call matched room_temp_trajectory")
    key, model, frozen, _ = match
    return replay(name, model, key, frozen, res, perturb)


def replay(name, model, key, frozen, res=None, perturb=None):
    global REC
    REC = Recorder()
    args = copy.deepcopy(frozen)
    patches = [
        mock.patch.object(TM, "simulate_step", w_step),
        mock.patch.object(TM, "_simulate_step_single", _w_sub("single")),
        mock.patch.object(TM, "_simulate_step_two_zone", _w_sub("two")),
        mock.patch.object(TM, "simulate_dhw_step", w_dhw),
        mock.patch.object(TM, "apply_dhw_coil", w_coil),
        mock.patch.object(tm, "combi_dhw_net_kw", w_combi),
    ]
    if perturb == "capacity":
        # one-line production change: the step integrates the buffer with 5 % more mass
        patches.append(mock.patch.object(tm, "buffer_capacity", lambda p: 1.05 * vs.buffer_capacity(p)))
    if perturb == "refused":
        # one-line production change: the buffer cap clamps without booking the refused heat
        orig_two = _ORIG["two"]

        def two_unbooked(self, *a, **kw):
            out = orig_two(self, *a, **kw)
            self._step_buffer_refused = 0.0
            return out
        patches[2] = mock.patch.object(TM, "_simulate_step_two_zone", _w_sub_with(two_unbooked, "two"))
    if perturb == "dhw_capacity":
        # one-line production change: the DHW store integrates with 5 % more mass
        import dataclasses
        orig_ss = tm.store_step
        patches.append(mock.patch.object(tm, "store_step", lambda store, *a: orig_ss(
            dataclasses.replace(store, capacity_kwh_per_c=1.05 * store.capacity_kwh_per_c), *a)))
    for pt in patches:
        pt.start()
    try:
        fn = _ORIG[key]
        call = dict(args)
        if key == "trajd":
            call["end_state"] = []
        out = fn(model, **call)
    finally:
        for pt in patches:
            pt.stop()
    rec, REC = REC, None
    global _LAST_STEPS
    _LAST_STEPS = rec.steps
    parity = None
    if res is not None:
        parity = bool(np.array_equal(np.asarray(out[0]), np.asarray(res.room_temp_trajectory)))
        if key == "trajd" and res.dhw_temp_trajectory is not None:
            parity = parity and bool(np.array_equal(np.asarray(out[4]), np.asarray(res.dhw_temp_trajectory)))
        if res.buffer_temp_trajectory is not None and len(res.buffer_temp_trajectory):  # unvalved: not published
            ob = np.asarray(out[5] if key == "trajd" else out[4])
            parity = parity and bool(np.array_equal(ob, np.asarray(res.buffer_temp_trajectory)))
    n = len(rec.steps)
    w = args["weather"]
    if key == "trajd":
        dt = args["dt_hours"]
        hours = (np.arange(n) * dt if args["step_hours"] is None else np.asarray(args["step_hours"], float)) % 24.0
        draws = args["dhw_draw_rates"]
        if draws is None:
            draws = model.dhw_draw_rates(hours)
        ctx = dict(dhw_power=np.asarray(args["dhw_power_schedule"], float), outdoor=w.outdoor_temps,
                   humidity=w.humidity, draws=np.asarray(draws, float))
    else:
        ctx = dict(dhw_power=np.zeros(n), outdoor=w.outdoor_temps, humidity=w.humidity, draws=np.zeros(n))
    worst = (0.0, -1, None, None)
    per_step = []
    nsub = 0
    for k, st in enumerate(rec.steps):
        r, parts, ws = step_balance(model, k, st, ctx)
        nsub += len(st["subs"])
        per_step.append(r)
        if abs(r) >= abs(worst[0]):
            worst = (r, k, parts, ws)
    p = model.params
    cov = dict(
        multi_sub=sum(len(st["subs"]) > 1 for st in rec.steps),
        buf_refused=sum(any(s["refused"] > 0 for s in st["subs"]) for st in rec.steps),
        wood_refused=sum(any(s["wood_refused"] > 0 for s in st["subs"]) for st in rec.steps),
        source=sum(any(s["source"] != 0 for s in st["subs"]) for st in rec.steps),
        dhw_refused=sum(bool(st["dhw"] and st["dhw"]["refused"] > 0) for st in rec.steps),
        dhw_injected=sum(bool(st["dhw"] and st["dhw"]["injected"] > 0) for st in rec.steps),
        dhw_steps=sum(st["dhw"] is not None for st in rec.steps),
        coil_active=sum(bool(st["coil"] and st["coil"]["wood0"] is not None
                             and st["coil"]["wood1"] != st["coil"]["wood0"]) for st in rec.steps),
        combi=sum(st["combi"] is not None for st in rec.steps),
        ext=sum(any(s["args"]["external_heat_kw"] > 0 for s in st["subs"]) for st in rec.steps),
    )
    return dict(name=name, key=key, steps=n, substeps=nsub, parity=parity, cov=cov, _model=model, _frozen=frozen,
                max_abs=max((abs(x) for x in per_step), default=0.0),
                sum_abs=float(np.sum(np.abs(per_step))), worst=worst, per_step=per_step,
                topo=dict(two_zone=bool(p.two_zone_enabled), valve=p.mixing_valve_mode,
                          dhw=bool(p.dhw_enabled), combi=bool(p.combi_tank_active),
                          coil=bool(p.dhw_coil_active),
                          wood=args["initial_state"].wood_tank_temperature is not None))


def _w_sub_with(fn, kind):
    def wrapper(self, *a, **kw):
        args = _bind(kind, self, *a, **kw)
        before = _snap(args["state"])
        out = fn(self, *a, **kw)
        if REC is not None and REC.steps:
            REC.steps[-1]["subs"].append(dict(
                kind=kind, args=args, before=before, after=_snap(out),
                refused=float(self._step_buffer_refused),
                wood_refused=float(self._step_wood_refused) if kind == "two" else 0.0,
                source=float(self._step_source_kw)))
        return out
    return wrapper


def _fmt_worst(wv):
    r, k, parts, ws = wv
    if parts is None:
        return "n/a"
    bits = [f"step={k}", "parts=" + ",".join(f"{a}:{b:.3e}" for a, b in parts.items() if isinstance(b, float))]
    if ws is not None:
        bits.append("dH=" + ",".join(f"{a}:{b:.4f}" for a, b in ws[2].items()))
    return " ".join(bits)


# ------------------------------------------------------------------ the sweep

def sweep_cases():
    """Operating points beyond the golden plans: topology x initial state x power x dt."""
    base_specs = {
        "single_unvalved": dict(),
        "two_zone_unvalved": dict(two_zone=True),
        "single_valve": golden.SCENARIOS["valve_storage"] | {"two_zone": False},
        "two_zone_valve": golden.SCENARIOS["valve_storage"],
        "small_tank": golden.SCENARIOS["valve_storage_small_tank"],
        "wood_two_tank": golden.SCENARIOS["wood_two_tank"],
        "wood_coil": golden.SCENARIOS["wood_coil"],
        "direct_slab": golden.SCENARIOS["valve_upper_direct_slab"],
        "two_zone_valve_dhw": golden.SCENARIOS["valve_storage"] | {"dhw": True},
        "combi": golden.SCENARIOS["valve_storage"] | {"dhw": True,
            "config_overrides": dict(golden.SCENARIOS["valve_storage"].get("config_overrides", {}),
                                     dhw_combi_tank_enabled=True)},
        "combi_single": golden.SCENARIOS["valve_storage"] | {"two_zone": False, "dhw": True, "config_overrides": dict(
            golden.SCENARIOS["valve_storage"].get("config_overrides", {}), dhw_combi_tank_enabled=True)},
    }
    states = {
        "nominal": {},
        "buf_over_cap": {"buffer_tank_temperature": 78.0},
        "cold_store": {"buffer_tank_temperature": 15.0, "dhw_temperature": 11.0, "slab_temperature": 17.0,
                       "room_temperature": 16.0, "upper_floor_temperature": 16.0, "lower_floor_temperature": 16.0},
        "wood_hot": {"wood_tank_temperature": 94.5},
        "wood_cold": {"wood_tank_temperature": 12.0, "dhw_temperature": 12.5},
        # a store read below its floor (stale probe): exercises store_step's booked floor injection
        "below_floor": {"dhw_temperature": 3.0, "buffer_tank_temperature": 6.0},
    }
    return base_specs, states


def run_sweep(perturb=None):
    base_specs, states = sweep_cases()
    rng = np.random.default_rng(20261219)
    rows = []
    for bname, spec in base_specs.items():
        for sname, so in states.items():
            if sname.startswith("wood") and "wood" not in bname:
                continue
            for level in ("zero", "max", "random"):
                for dt in (0.25, 1.0):
                    s2 = dict(spec)
                    s2["state_overrides"] = dict(spec.get("state_overrides", {}), **so)
                    s2["hours"] = 12
                    built = golden.make(**s2)
                    opt = built["optimizer"]
                    model = opt.model
                    p = model.params
                    n = int(12 / dt)
                    pmax = p.max_electrical_power
                    space = {"zero": np.zeros(n), "max": np.full(n, pmax),
                             "random": rng.uniform(0, pmax, n)}[level]
                    dhwp = {"zero": np.zeros(n), "max": np.full(n, pmax),
                            "random": rng.uniform(0, pmax, n) * (rng.random(n) < 0.3)}[level]
                    idx = np.arange(n) * int(round(dt / 0.25))
                    idx = np.minimum(idx, len(built["outdoor"]) - 1)
                    ext = golden.external_heat_for(n) * (3.0 if sname == "wood_hot" else 1.0) \
                        if "wood" in bname else None
                    weather = tm.WeatherSeries(
                        outdoor_temps=np.asarray(built["outdoor"])[idx], wind_speeds=np.asarray(built["wind"])[idx],
                        precipitation=np.asarray(built["rain"])[idx], solar_radiation=np.asarray(built["solar"])[idx],
                        humidity=None, external_heat_kw=ext)
                    draws = np.full(n, 3.0) if sname in ("cold_store", "wood_cold") else None
                    frozen = dict(initial_state=built["state"], space_power_schedule=space,
                                  dhw_power_schedule=dhwp if p.dhw_enabled else np.zeros(n),
                                  weather=weather, step_hours=np.arange(n) * dt, dt_hours=dt,
                                  dhw_draw_rates=draws, valve_targets=None, coil_wood_read=None)
                    r = replay(f"{bname}/{sname}/{level}/dt{dt}", model, "trajd", frozen, None, perturb)
                    rows.append(r)
    return rows


def _coil_unclamped(self, state, draw_kw, dhw_temp, dt_hours):
    """apply_dhw_coil with its one floor clamp removed (the perturbation)."""
    wood = state.wood_tank_temperature
    if wood is None:
        return draw_kw
    p = self.params
    inlet = p.dhw_inlet_reference
    draw_kw, q_coil = tm.dhw_coil_draw_reduction(draw_kw, wood, p.dhw_setpoint, inlet_temp=inlet)
    if q_coil > 0.0:
        q_coil *= tm.dhw_draw_scale(dhw_temp, inlet)
        state.wood_tank_temperature = wood - q_coil * dt_hours / p.wood_tank_thermal_mass  # was max(inlet, ...)
    return draw_kw


def _coil_capped(self, state, draw_kw, dhw_temp, dt_hours):
    """The proposed fix: the coil gives at most the heat the wood tank holds above
    the inlet; the rest stays on the electric side's draw."""
    wood = state.wood_tank_temperature
    if wood is None:
        return draw_kw
    p = self.params
    inlet = p.dhw_inlet_reference
    draw_kw, q_coil = tm.dhw_coil_draw_reduction(draw_kw, wood, p.dhw_setpoint, inlet_temp=inlet)
    if q_coil > 0.0:
        scale = tm.dhw_draw_scale(dhw_temp, inlet)
        held = max(0.0, wood - inlet) * p.wood_tank_thermal_mass / dt_hours
        if q_coil * scale > held:
            draw_kw += q_coil - held / scale
            q_coil = held / scale
        state.wood_tank_temperature = wood - q_coil * scale * dt_hours / p.wood_tank_thermal_mass
    return draw_kw


def coil_probe():
    """Wood-coil refill: wood tank volume x dt x draw, baseline and with the floor clamp removed."""
    rows = []
    for vol in (500.0, 50.0):
        for dt in (0.25, 1.0):
            for draw in (3.0, 6.0, 25.0):
                for arm in ("baseline", "unclamped"):
                    spec = dict(golden.SCENARIOS["wood_coil"])
                    spec["hours"] = 12
                    spec["config_overrides"] = dict(spec["config_overrides"], wood_tank_volume=vol)
                    spec["state_overrides"] = dict(spec["state_overrides"], wood_tank_temperature=30.0,
                                                   dhw_temperature=45.0)
                    b = golden.make(**spec)
                    m = b["optimizer"].model
                    n = int(12 / dt)
                    idx = np.minimum(np.arange(n) * int(round(dt / 0.25)), len(b["outdoor"]) - 1)
                    w = tm.WeatherSeries(outdoor_temps=np.asarray(b["outdoor"])[idx])
                    frozen = dict(initial_state=b["state"], space_power_schedule=np.zeros(n),
                                  dhw_power_schedule=np.zeros(n), weather=w, step_hours=np.arange(n) * dt,
                                  dt_hours=dt, dhw_draw_rates=np.full(n, draw), valve_targets=None,
                                  coil_wood_read=None)
                    if arm == "unclamped":
                        _ORIG["coil"], keep = _coil_unclamped, _ORIG["coil"]
                    try:
                        r = replay(f"coil/V{vol:g}/dt{dt}/draw{draw:g}/{arm}", m, "trajd", frozen)
                    finally:
                        if arm == "unclamped":
                            _ORIG["coil"] = keep
                    min_wood = min(st["coil"]["wood1"] for st in _LAST_STEPS if st["coil"])
                    rows.append((r, min_wood, m.params.dhw_inlet_reference))
    return rows


def coil_config_probe():
    """The published plan at a configuration the config flow accepts (wood tank at its
    50 L minimum, a 30-minute demand window, 400 L/day), 15-minute steps, through the
    golden pipeline; the same published walk replayed with the clamp removed; and
    the 500 L null arm."""
    rows = []
    for vol in (50.0, 500.0):
        for litres, window in ((200.0, "06:00-08:30, 17:00-22:00"), (500.0, "06:00-06:30"), (1000.0, "06:00-07:00")):
            spec = dict(golden.SCENARIOS["wood_coil"])
            spec["config_overrides"] = dict(spec["config_overrides"], wood_tank_volume=vol,
                                            dhw_daily_consumption=litres, dhw_windows=window)
            name = f"coilcfg/V{vol:g}/L{litres:g}/{window.replace(' ', '')}"
            r = run_scenario(name, spec)
            if "error" in r:
                rows.append((name, r, None))
                continue
            keep = _ORIG["coil"]
            _ORIG["coil"] = _coil_unclamped
            try:
                ru = replay(name + "/unclamped", r["_model"], r["key"], r["_frozen"])
            finally:
                _ORIG["coil"] = keep
            _ORIG["coil"] = _coil_capped
            try:
                rc = replay(name + "/capped", r["_model"], r["key"], r["_frozen"])
                fz = dict(r["_frozen"], end_state=[])
                with mock.patch.object(TM, "apply_dhw_coil", _coil_capped):
                    out_c = _ORIG["trajd"](r["_model"], **fz)
            finally:
                _ORIG["coil"] = keep
            out_b = _ORIG["trajd"](r["_model"], **dict(r["_frozen"], end_state=[]))
            ru["capped_max"] = rc["max_abs"]
            ru["dhw_dk"] = float(np.max(np.asarray(out_b[4]) - np.asarray(out_c[4])))
            rows.append((name, r, ru))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only")
    ap.add_argument("--sweep", action="store_true")
    ap.add_argument("--no-golden", action="store_true")
    ap.add_argument("--perturb", choices=["capacity", "refused", "dhw_capacity"])
    ap.add_argument("--detail", action="store_true")
    ap.add_argument("--coil-probe", action="store_true")
    ap.add_argument("--coil-config", action="store_true")
    args = ap.parse_args()
    t0p, t0t = time.process_time(), time.thread_time()
    held = viol = err = 0
    if not args.no_golden:
        names = [args.only] if args.only else list(golden.SCENARIOS)
        for name in names:
            r = run_scenario(name, golden.SCENARIOS[name], args.perturb)
            if "error" in r:
                err += 1
                print(f"ERROR {name}: {r['error']}")
                print(f"RESULT ec_max_residual_{name}=nan kWh")
                continue
            ok = r["max_abs"] <= TOL
            held += ok
            viol += not ok
            print(f"CELL M1 energy-conservation | golden={name} verdict={'held' if ok else 'VIOLATED'} "
                  f"walk={r['key']} steps={r['steps']} substeps={r['substeps']} replay_parity={r['parity']} "
                  f"topo={r['topo']} cov={r['cov']} worst[{_fmt_worst(r['worst'])}]")
            print(f"RESULT ec_max_residual_{name}={r['max_abs']:.3e} kWh")
            print(f"RESULT ec_sum_abs_residual_{name}={r['sum_abs']:.3e} kWh")
            if args.detail:
                print("  per_step", " ".join(f"{x:.2e}" for x in r["per_step"]))
        print(f"RESULT ec_golden_held={held} count")
        print(f"RESULT ec_golden_violated={viol} count")
        print(f"RESULT ec_golden_error={err} count")
    if args.sweep:
        rows = run_sweep(args.perturb)
        sv = 0
        for r in rows:
            ok = r["max_abs"] <= TOL
            sv += not ok
            print(f"SWEEP {r['name']} verdict={'held' if ok else 'VIOLATED'} max={r['max_abs']:.3e} "
                  f"sum={r['sum_abs']:.3e} substeps={r['substeps']} topo={r['topo']} cov={r['cov']} worst[{_fmt_worst(r['worst'])}]")
        print(f"RESULT ec_sweep_points={len(rows)} count")
        print(f"RESULT ec_sweep_violated={sv} count")
        print(f"RESULT ec_sweep_max_residual={max(r['max_abs'] for r in rows):.3e} kWh")
    if args.coil_probe:
        for r, mw, inlet in coil_probe():
            tag = r["name"].replace("/", "_").replace(".", "p")
            print(f"COIL {r['name']} max={r['max_abs']:.3e} min_wood={mw:.3f} inlet={inlet} "
                  f"worst[{_fmt_worst(r['worst'])}]")
            print(f"RESULT ec_{tag}={r['max_abs']:.3e} kWh")
    if args.coil_config:
        for name, r, ru in coil_config_probe():
            tag = name.replace("/", "_").replace(".", "p").replace(":", "").replace(",", "_").replace("-", "_")
            if "error" in r:
                print(f"COILCFG {name} ERROR {r['error']}")
                continue
            print(f"COILCFG {name} parity={r['parity']} max={r['max_abs']:.3e} sum={r['sum_abs']:.3e} "
                  f"cov={r['cov']} worst[{_fmt_worst(r['worst'])}]")
            print(f"COILCFG {name}/unclamped max={ru['max_abs']:.3e} sum={ru['sum_abs']:.3e}")
            print(f"COILCFG {name}/capped(fix) max={ru['capped_max']:.3e} published_dhw_minus_fixed_max={ru['dhw_dk']:.4f} K")
            print(f"RESULT ec_{tag}_fix_dhw_overstatement={ru['dhw_dk']:.4f} K")
            print(f"RESULT ec_{tag}={r['max_abs']:.3e} kWh")
            print(f"RESULT ec_{tag}_sum={r['sum_abs']:.3e} kWh")
            print(f"RESULT ec_{tag}_unclamped={ru['max_abs']:.3e} kWh")
    pc, tc = time.process_time() - t0p, time.thread_time() - t0t
    print(f"RESULT thread_factor={pc / max(tc, 1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print(f"RESULT swapins={resource.getrusage(resource.RUSAGE_SELF).ru_majflt}")


if __name__ == "__main__":
    main()
