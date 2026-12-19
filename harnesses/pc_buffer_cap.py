"""pc_buffer_cap -- D2 M1 buffer-cap-rate, one RESULT block per topology layout.

Metric (per layout, over a sweep of opening tank temperatures below / at /
above buffer_max_temp, power 0..nameplate, outdoor -20..12 C, external heat,
combi exo flux, wind, dt 0.25/1.0 h, with and without a metered house heat):
  snap_count  = steps where the opening tank T0 > cap and the capped step's
                new tank < min(free new tank, T0) - 1e-9 K  (a state pulled down)
  rate_viol   = steps where |capped new tank - min(free new tank, max(T0, cap))| > 1e-9 K
  where "free" is the same step on a copy with buffer_max_temp = 1e9 (the cap
  removed). A stability-subdivided step (n_sub > 1) is judged per Euler
  sub-step (substep_* RESULTs: each sub-step of the capped model replayed on
  the free twin from the same opening state), since over a whole subdivided
  step the refused heat of an early sub-step legitimately lowers later ones. Hooked: ThermalModel.simulate_step (scalar),
  ThermalModel.simulate_trajectory_batch (batch, one-step and 16-step rows
  checked against the scalar), store_step for the combi store.
Expected: RESULT snap_count_<layout>=0 and rate_viol_<layout>=0 (tolerance 1e-9 K).
--perturb rewrites, in memory, the rate clamp into a state clamp (the
`max(0.0, cap - T)` headroom in _simulate_step_two_zone, single_valve_rates,
simulate_trajectory_batch and store_step loses its max(0, .)); snap_count on
every valved layout must become > 0.

Command (repo root):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D2/s1/pc_buffer_cap.py [--perturb]
Baseline sha: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Machine: audit sandbox (linux).
"""
import os
for _t in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_t, "1")
import copy
import inspect
import sys
import textwrap
import time
from dataclasses import replace

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")
import numpy as np  # noqa: E402

from profiles import house  # noqa: E402
import heatpump_optimizer.thermal_model as tm  # noqa: E402
import heatpump_optimizer.valve_store as vs  # noqa: E402
from heatpump_optimizer.thermal_model import (  # noqa: E402
    ThermalModel, ThermalParameters, ThermalState, WeatherSeries,
)

PERTURB = "--perturb" in sys.argv
VERBOSE = "-v" in sys.argv
_t0p, _t0t = time.process_time(), time.thread_time()
TOL = 1e-9
CAP = 60.0


def _rewrite(obj, owner, name, old, new):
    src = textwrap.dedent(inspect.getsource(obj))
    assert old in src, (name, old)
    src = src.replace(old, new)
    ns = {}
    exec(compile(src, f"<perturbed {name}>", "exec"), vars(inspect.getmodule(obj)), ns)
    setattr(owner, name, ns[name])


if PERTURB:
    _rewrite(ThermalModel._simulate_step_two_zone, ThermalModel, "_simulate_step_two_zone",
             "dT_cap = max(0.0, p.buffer_max_temp - T_buf) / max(dt_hours, 1e-6)",
             "dT_cap = (p.buffer_max_temp - T_buf) / max(dt_hours, 1e-6)")
    _rewrite(ThermalModel.simulate_trajectory_batch, ThermalModel, "simulate_trajectory_batch",
             "dT_cap = np.maximum(0.0, p.buffer_max_temp - T_buf) / max(dt, 1e-6)",
             "dT_cap = (p.buffer_max_temp - T_buf) / max(dt, 1e-6)")
    _rewrite(vs.single_valve_rates, vs, "single_valve_rates",
             "headroom_k = np.maximum(0.0, p.buffer_max_temp - T_buf)",
             "headroom_k = (p.buffer_max_temp - T_buf)")
    _rewrite(tm.store_step, tm, "store_step",
             "cap = max(0.0, store.rating_max_temp - temp) / max(dt_hours, 1e-6)",
             "cap = (store.rating_max_temp - temp) / max(dt_hours, 1e-6)")
    # the importing module binds single_valve_rates by name
    tm.single_valve_rates = vs.single_valve_rates


VALVE = {"mixing_valve_mode": "manual", "buffer_tank_volume": 750.0, "buffer_max_temperature": CAP}
LAYOUTS = {
    "no_valve": [({"buffer_max_temperature": CAP}, False), ({"buffer_max_temperature": CAP}, True)],
    "single_tank_valve": [(VALVE, False), (VALVE, True), (dict(VALVE, buffer_tank_volume=35.0), True),
                          (dict(VALVE, mixing_valve_mode="smart_write"), False),
                          (dict(VALVE, dhw_combi_tank_enabled=True), True)],
    "slab_shunt": [(dict(VALVE, topology_layout="slab_shunt"), True),
                   (dict(VALVE, topology_layout="slab_shunt"), False)],
    "two_tank_4way": [(dict(VALVE, wood_tank_top_entity="sensor.wood_top", wood_tank_volume=500.0), True),
                      (dict(VALVE, wood_tank_top_entity="sensor.wood_top", wood_tank_volume=500.0,
                            buffer_tank_volume=35.0), True)],
    "valve_upper_direct_slab": [(dict(VALVE, topology_layout="valve_upper_direct_slab"), True),
                                (dict(VALVE, topology_layout="valve_upper_direct_slab",
                                      dhw_combi_tank_enabled=True), True)],
}


def build(cfg_over, two_zone):
    cfg = house(two_zone=two_zone, dhw=bool(cfg_over.get("dhw_combi_tank_enabled")))
    cfg.update(cfg_over)
    p = ThermalParameters.from_config(cfg)
    free = copy.copy(p)
    free.buffer_max_temp = 1e9
    free._layout_cache = None
    return p, free


# Sub-step hook: every Euler sub-step the capped model takes is replayed on its
# free twin from the same opening state and sub-step length, so a sub-stepped
# step (n_sub > 1) is judged per sub-step, where the clamp acts.
TWIN = {}
SUB = {"snap": 0, "viol": 0, "n": 0, "worst": 0.0, "log": []}
_real_two, _real_single = ThermalModel._simulate_step_two_zone, ThermalModel._simulate_step_single


def _hooked(real):
    def run(self, state, *a, **k):
        out = real(self, state, *a, **k)
        twin = TWIN.get(id(self))
        if twin is not None:
            twin._emitter_factor = self._emitter_factor
            try:
                free = real(twin, state, *a, **k)
            finally:
                twin._emitter_factor = 1.0
            T, cap = state.buffer_tank_temperature, self.params.buffer_max_temp
            x, y = out.buffer_tank_temperature, free.buffer_tank_temperature
            SUB["n"] += 1
            if T > cap and x < min(y, T) - TOL:
                SUB["snap"] += 1
                SUB["worst"] = max(SUB["worst"], min(y, T) - x)
            if abs(x - min(y, max(T, cap))) > TOL:
                SUB["viol"] += 1
                if len(SUB["log"]) < 5:
                    SUB["log"].append((T, x, y))
        return out
    return run


ThermalModel._simulate_step_two_zone = _hooked(_real_two)
ThermalModel._simulate_step_single = _hooked(_real_single)

rng = np.random.default_rng(7)
T0S = (30.0, 55.0, 59.99, 60.0, 60.01, 62.0, 70.0, 85.0)
results = {}
for layout, cfgs in LAYOUTS.items():
    snap = viol = steps = 0
    worst_snap = 0.0
    held_above = cooled_above = 0
    resolved = set()
    batch_mm = 0
    for cfg, tz in cfgs:
        p, free = build(cfg, tz)
        resolved.add(f"{p.topology_layout}{'+combi' if p.combi_tank_active else ''}{'/2z' if tz else '/1z'}")
        mc, mf = ThermalModel(p), ThermalModel(free)
        TWIN[id(mc)] = mf
        for T0 in T0S:
            for out in (-20.0, -5.0, 3.0, 12.0):
                for pw in (0.0, 1.0, 3.0, p.max_electrical_power):
                    for ext in (0.0, 9.0):
                        for exo in ((0.0, -4.0, 6.0) if p.combi_tank_active else (0.0,)):
                            for dt in (0.25, 1.0):
                                for house_kw in (None, 1.5):
                                    st = ThermalState(room_temperature=20.5, slab_temperature=24.0,
                                                      outdoor_temperature=out, upper_floor_temperature=21.0,
                                                      lower_floor_temperature=20.0, dhw_temperature=50.0,
                                                      buffer_tank_temperature=T0,
                                                      wood_tank_temperature=50.0 if p.two_tank_modelled else None)
                                    kw = dict(wind_speed=4.0, precipitation=0.5, solar_radiation=100.0,
                                              dt_hours=dt, external_heat_kw=ext, buffer_exo_kw=exo,
                                              humidity=85.0, house_heat_kw=house_kw)
                                    a = mc.simulate_step(st, pw, out, **kw).buffer_tank_temperature
                                    b = mf.simulate_step(st, pw, out, **kw).buffer_tank_temperature
                                    steps += 1
                                    if mc._substeps_and_loss(4.0, 0.5, dt)[0] > 1:
                                        continue  # judged per sub-step by the hook above
                                    if T0 > CAP and a < min(b, T0) - TOL:
                                        if VERBOSE:
                                            print(f"#  snap {layout} cfg={sorted(cfg.items())[:2]} 2z={tz} T0={T0} out={out} pw={pw} ext={ext} exo={exo} dt={dt} house={house_kw} nsub={mc._substeps_and_loss(4.0, 0.5, dt)[0]} capped={a:.6f} free={b:.6f}")
                                        snap += 1
                                        worst_snap = max(worst_snap, min(b, T0) - a)
                                    if T0 > CAP and b < T0 and abs(a - b) <= TOL:
                                        cooled_above += 1
                                    if T0 > CAP and b >= T0 and a == T0:
                                        held_above += 1
                                    if house_kw is None and abs(a - min(b, max(T0, CAP))) > TOL:
                                        # metered steps re-run with a factor: identity is the snap one only
                                        viol += 1
        # batch: 16-step trajectories from above-cap starts, row vs scalar and vs free
        n = 16
        w = WeatherSeries(outdoor_temps=np.linspace(-10, 8, n), wind_speeds=np.full(n, 3.0),
                          precipitation=np.zeros(n), solar_radiation=np.zeros(n), humidity=np.full(n, 85.0),
                          external_heat_kw=np.r_[np.full(4, 9.0), np.zeros(n - 4)],
                          buffer_exo_kw=rng.uniform(-4, 6, n) if p.combi_tank_active else None)
        P = np.vstack([np.zeros(n), np.full(n, p.max_electrical_power), rng.uniform(0, p.max_electrical_power, (6, n))])
        for T0 in (62.0, 75.0, 90.0):
            st = ThermalState(room_temperature=20.5, slab_temperature=24.0, outdoor_temperature=-10.0,
                              upper_floor_temperature=21.0, lower_floor_temperature=20.0,
                              buffer_tank_temperature=T0,
                              wood_tank_temperature=50.0 if p.two_tank_modelled else None)
            bc = mc.simulate_trajectory_batch(st, P, w)["buffer"]
            for r in range(P.shape[0]):
                tr = mc.simulate_trajectory(st, P[r], w)[4]
                batch_mm += int(np.count_nonzero(tr != bc[r]))
                # step-by-step: each step from the capped trajectory's own state, capped vs free
                s = st
                for i in range(n):
                    kw = dict(wind_speed=3.0, precipitation=0.0, solar_radiation=0.0, humidity=85.0,
                              external_heat_kw=float(w.external_heat_kw[i]),
                              buffer_exo_kw=0.0 if w.buffer_exo_kw is None else float(w.buffer_exo_kw[i]))
                    sf = mf.simulate_step(s, P[r, i], w.outdoor_temps[i], **kw)
                    s2 = mc.simulate_step(s, P[r, i], w.outdoor_temps[i], **kw)
                    T = s.buffer_tank_temperature
                    steps += 1
                    if mc._substeps_and_loss(3.0, 0.0, 0.25)[0] == 1 and T > CAP and s2.buffer_tank_temperature < min(sf.buffer_tank_temperature, T) - TOL:
                        snap += 1
                        worst_snap = max(worst_snap, min(sf.buffer_tank_temperature, T) - s2.buffer_tank_temperature)
                    s = s2
    # combi store_step: the DHW recursion's store, above its rating
    if layout in ("single_tank_valve", "valve_upper_direct_slab"):
        p, _ = build(dict(VALVE, dhw_combi_tank_enabled=True), True)
        store = p.dhw_store
        assert store.combi
        for T0 in (store.rating_max_temp + d for d in (-5.0, 0.0, 0.5, 5.0, 15.0)):
            for heat_in in (0.0, 2.0, 8.0, -3.0):
                for draw in (0.0, 1.0, 4.0):
                    for dt in (0.25, 1.0):
                        a = tm.store_step(store, T0, heat_in, draw, 18.0, dt)[0]
                        fs = replace(store, rating_max_temp=1e9)
                        b = tm.store_step(fs, T0, heat_in, draw, 18.0, dt)[0]
                        steps += 1
                        if T0 > store.rating_max_temp and a < min(b, T0) - TOL:
                            snap += 1
                            worst_snap = max(worst_snap, min(b, T0) - a)
                        if abs(a - min(b, max(T0, store.rating_max_temp))) > TOL:
                            viol += 1
    print(f"# {layout}: resolved={sorted(resolved)}")
    print(f"RESULT substep_snap_count_{layout}={SUB['snap']} substeps")
    print(f"RESULT substep_max_snap_{layout}={SUB['worst']:.6g} K")
    print(f"RESULT substep_rate_viol_{layout}={SUB['viol']} substeps (of {SUB['n']}) sample={SUB['log'][:3]}")
    SUB.update(snap=0, viol=0, n=0, worst=0.0, log=[])
    print(f"RESULT snap_count_{layout}={snap} steps")
    print(f"RESULT max_snap_{layout}={worst_snap:.6g} K")
    print(f"RESULT rate_viol_{layout}={viol} steps")
    print(f"RESULT batch_vs_scalar_mm_{layout}={batch_mm} cells")
    print(f"RESULT above_cap_cooled_freely_{layout}={cooled_above} steps; held_not_snapped={held_above}")
    print(f"RESULT steps_{layout}={steps}")

pc, tc = time.process_time() - _t0p, time.thread_time() - _t0t
print(f"RESULT thread_factor={pc / max(tc, 1e-9):.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
try:
    sw = [l for l in open("/proc/vmstat") if l.startswith("pswpin")][0].split()[1]
except Exception:  # noqa: BLE001
    sw = "na"
print(f"RESULT swapins={sw}")
