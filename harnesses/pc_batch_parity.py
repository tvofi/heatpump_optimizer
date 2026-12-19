"""pc_batch_parity -- D2 M1 batch-parity, one RESULT per input class.

Metric: over a sweep of random power matrices and operating points per input
class, the count of (row, field, step) cells where
ThermalModel.simulate_trajectory_batch differs from simulate_trajectory AND
from scalar ThermalModel.simulate_step chained by hand (bitwise: any
difference counts; tolerance 0). Also the max |diff| in K. Fields: room,
slab, upper, lower, buffer, wood, refused. Plus production calls: every
simulate_trajectory_batch call the optimizer makes while solving the golden
scenarios of the class (first 3 calls per scenario) re-checked row by row.

Command (repo root):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D2/s1/pc_batch_parity.py [--perturb]
Expected: RESULT mismatches_<class>=0 for every class (tolerance 0 cells).
--perturb swaps _valve_two_zone_batch / _batch_cop for in-memory one-ulp
variants (scale q_rad by (1+2**-52); multiply COP by (1+2**-52)); the
mismatch counts on the classes that reach them must become > 0.
Baseline sha: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Machine: audit sandbox (linux).
"""
import os
for _t in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_t, "1")
import sys
import time
from dataclasses import replace
from unittest import mock

sys.path.insert(0, "tests")
sys.path.insert(0, "custom_components")
import numpy as np  # noqa: E402

from profiles import house  # noqa: E402
import heatpump_optimizer.thermal_model as tm  # noqa: E402
from heatpump_optimizer.thermal_model import (  # noqa: E402
    ThermalModel, ThermalParameters, ThermalState, WeatherSeries,
)

PERTURB = "--perturb" in sys.argv
FAST = "--fast" in sys.argv
_t0p, _t0t = time.process_time(), time.thread_time()

FIELDS = ("room", "slab", "upper", "lower", "buffer", "wood", "refused")


def params_for(cfg_over, *, two_zone, dhw=True, param_over=None):
    cfg = house(two_zone=two_zone, dhw=dhw)
    cfg.update(cfg_over)
    p = ThermalParameters.from_config(cfg)
    p.dhw_enabled = dhw
    for k, v in (param_over or {}).items():
        setattr(p, k, v)
    return p


VALVE = {"mixing_valve_mode": "manual", "buffer_tank_volume": 750.0, "buffer_max_temperature": 70.0}
WOOD = dict(VALVE, wood_tank_top_entity="sensor.wood_top", wood_tank_volume=500.0)


def scalar_chain(model, st, power, w, dt, vts, hours):
    n = len(power)
    out = {f: np.zeros(n + 1) for f in FIELDS}
    out["refused"] = np.zeros(n)
    out["room"][0], out["slab"][0] = st.room_temperature, st.slab_temperature
    out["upper"][0], out["lower"][0] = st.upper_floor_temperature, st.lower_floor_temperature
    out["buffer"][0] = st.buffer_tank_temperature
    out["wood"][0] = np.nan if st.wood_tank_temperature is None else st.wood_tank_temperature
    wind, rain, sol = tm.weather_or_calm(n, w.wind_speeds, w.precipitation, w.solar_radiation)
    lift, _ = tm.source_steps(w.second_source, n)
    s = st
    for i in range(n):
        s = model.simulate_step(
            s, power[i], w.outdoor_temps[i], wind_speed=wind[i], precipitation=rain[i],
            solar_radiation=sol[i], dt_hours=dt,
            external_heat_kw=0.0 if w.external_heat_kw is None else float(w.external_heat_kw[i]),
            valve_target=None if vts is None else float(vts[i]),
            humidity=None if w.humidity is None else float(w.humidity[i]),
            hour_of_day=(float(hours[i]) % 24.0) if (hours is not None and model.params.internal_gains_profile is not None) else None,
            buffer_exo_kw=0.0 if w.buffer_exo_kw is None else float(w.buffer_exo_kw[i]),
            source=lift[i],
            room_heat_kw=None if w.room_heat_kw is None else (float(w.room_heat_kw[i, 0]), float(w.room_heat_kw[i, 1])),
        )
        out["room"][i + 1], out["slab"][i + 1] = s.room_temperature, s.slab_temperature
        out["upper"][i + 1], out["lower"][i + 1] = s.upper_floor_temperature, s.lower_floor_temperature
        out["buffer"][i + 1] = s.buffer_tank_temperature
        out["wood"][i + 1] = np.nan if s.wood_tank_temperature is None else s.wood_tank_temperature
        out["refused"][i] = model._step_buffer_refused
    return out


def compare(model, st, P, w, dt=0.25, vts=None, hours=None):
    """(mismatch cells batch-vs-trajectory, batch-vs-scalar-chain, max |diff|, rows)."""
    b = model.simulate_trajectory_batch(st, P, w, dt_hours=dt, valve_targets=vts, step_hours=hours)
    mm_t = mm_s = 0
    worst = 0.0
    for r in range(P.shape[0]):
        tr = model.simulate_trajectory(st, P[r], w, dt_hours=dt, valve_targets=vts, step_hours=hours)
        td = dict(zip(("room", "slab", "upper", "lower", "buffer", "refused", "wood"), tr[:7]))
        sc = scalar_chain(model, st, P[r], w, dt, vts, hours)
        for f in FIELDS:
            bv = b[f]
            if bv is None:
                continue
            bv = bv[r]
            tv = td[f]
            sv = sc[f]
            if tv is not None:
                d = bv != tv
                mm_t += int(np.count_nonzero(d))
                if d.any():
                    worst = max(worst, float(np.nanmax(np.abs(bv - tv))))
            d2 = (bv != sv) & ~(np.isnan(bv) & np.isnan(sv))
            mm_s += int(np.count_nonzero(d2))
            if d2.any():
                worst = max(worst, float(np.nanmax(np.abs(bv - sv))))
    return mm_t, mm_s, worst, P.shape[0]


rng = np.random.default_rng(12)


def power_matrices(p, n, B):
    pmax = p.max_electrical_power
    pmin = getattr(p, "min_electrical_power", 0.0) or 0.0
    mats = []
    mats.append(rng.uniform(0.0, pmax, size=(B, n)))
    onoff = (rng.uniform(size=(B, n)) < 0.4) * rng.uniform(pmin, pmax, size=(B, n))
    mats.append(onoff)
    ext = np.zeros((4, n)); ext[1] = pmax; ext[2, ::3] = pmax; ext[3] = pmin
    mats.append(ext)
    return mats


def weathers(n, *, ext=False, exo=False, sunny=False):
    out = []
    for t_mean in ((-20.0, -5.0, 3.0, 12.0) if not FAST else (-5.0,)):
        h = np.arange(n) * 0.25
        outdoor = t_mean + 4.0 * np.sin(h / 24 * 2 * np.pi)
        wind = rng.uniform(0, 12, n)
        rain = (rng.uniform(size=n) < 0.3) * rng.uniform(0, 4, n)
        sol = np.clip(800 * np.sin((h - 6) / 12 * np.pi), 0, None) * (1.0 if sunny else 0.3)
        hum = rng.uniform(60, 99, n)
        e = None
        if ext:
            e = np.zeros(n); k = min(n, 8); e[:k] = 8.0 * (1 - np.arange(k) / k)
            e[n // 2:n // 2 + 4] = rng.uniform(0, 12, min(4, n - n // 2))
        x = rng.uniform(-6.0, 8.0, n) if exo else None
        out.append(WeatherSeries(outdoor_temps=outdoor, wind_speeds=wind, precipitation=rain,
                                 solar_radiation=sol, humidity=hum, external_heat_kw=e, buffer_exo_kw=x))
    return out


def states(two_zone, wood=False):
    base = ThermalState(room_temperature=21.0, slab_temperature=22.0, outdoor_temperature=-5.0,
                        upper_floor_temperature=21.5, lower_floor_temperature=20.5,
                        dhw_temperature=50.0, buffer_tank_temperature=40.0,
                        wood_tank_temperature=55.0 if wood else None)
    out = [base]
    for buf in ((25.0, 68.0, 78.0) if not FAST else (78.0,)):
        out.append(replace(base, buffer_tank_temperature=buf, slab_temperature=26.0 if buf > 60 else 20.0,
                           wood_tank_temperature=(88.0 if buf > 70 else 30.0) if wood else None))
    return out


class _Derate:
    """A defrost derate stand-in: nonlinear in outdoor and humidity, in (0, 1]."""
    def factor(self, t, h):
        h = 80.0 if h is None else h
        return float(1.0 - 0.25 * np.exp(-((t - 1.0) / 4.0) ** 2) * (h / 100.0))


DER = {"defrost_derate": _Derate(), "internal_gains_profile": [0.2 + 0.05 * (i % 7) for i in range(24)]}
MAP = {"heat_pump_cop_map": "-7 2 7\n35 2.0 3.0 4.0\n55 1.5 2.2 3.0\n"}

# --- input classes: list of (label, params) -------------------------------
CLASSES = {
    "space_only": [
        ("1z_novalve", params_for({}, two_zone=False, dhw=False)),
        ("2z_novalve", params_for({}, two_zone=True, dhw=False)),
        ("1z_defrost_flowcurve", params_for({"flow_curve_cop_enabled": True, "heat_pump_max_power": 3.0},
                                             two_zone=False, dhw=False)),
        ("2z_lightmass_substeps", params_for({"upper_floor_thermal_mass": 0.05, "lower_floor_thermal_mass": 0.05},
                                              two_zone=True, dhw=False)),
        ("1z_lightmass_substeps", params_for({"house_thermal_mass": 0.05}, two_zone=False, dhw=False)),
        ("1z_defrost_gainsprofile", params_for({}, two_zone=False, dhw=False, param_over=DER)),
        ("2z_copmap_defrost", params_for(MAP, two_zone=True, dhw=False, param_over=DER)),
    ],
    "dhw": [
        ("2z_combi_valve", params_for(dict(VALVE, dhw_combi_tank_enabled=True), two_zone=True)),
        ("1z_combi_valve", params_for(dict(VALVE, dhw_combi_tank_enabled=True), two_zone=False)),
        ("2z_combi_direct_slab", params_for(dict(VALVE, dhw_combi_tank_enabled=True,
                                                  topology_layout="valve_upper_direct_slab"), two_zone=True)),
        ("2z_dhw_novalve", params_for({}, two_zone=True, dhw=True)),
    ],
    "valve": [
        ("1z_valve", params_for(VALVE, two_zone=False, dhw=False)),
        ("2z_valve", params_for(VALVE, two_zone=True, dhw=False)),
        ("2z_valve_small_tank_substeps", params_for(dict(VALVE, buffer_tank_volume=35.0), two_zone=True, dhw=False)),
        ("1z_valve_small_tank_substeps", params_for(dict(VALVE, buffer_tank_volume=35.0), two_zone=False, dhw=False)),
        ("2z_direct_slab", params_for(dict(VALVE, topology_layout="valve_upper_direct_slab"), two_zone=True, dhw=False)),
        ("2z_smart_write", params_for(dict(VALVE, mixing_valve_mode="smart_write"), two_zone=True, dhw=False)),
        ("1z_smart_write", params_for(dict(VALVE, mixing_valve_mode="smart_write"), two_zone=False, dhw=False)),
        ("2z_valve_copmap_defrost", params_for(dict(VALVE, **MAP), two_zone=True, dhw=False, param_over=DER)),
        ("1z_valve_copmap_defrost", params_for(dict(VALVE, **MAP), two_zone=False, dhw=False, param_over=DER)),
        ("1z_valve_defrost_gains", params_for(VALVE, two_zone=False, dhw=False, param_over=DER)),
    ],
    "wood": [
        ("2z_two_tank", params_for(WOOD, two_zone=True, dhw=False)),
        ("2z_two_tank_smart_write", params_for(dict(WOOD, mixing_valve_mode="smart_write"), two_zone=True, dhw=False)),
        ("2z_two_tank_defrost_map", params_for(dict(WOOD, **MAP), two_zone=True, dhw=False, param_over=DER)),
        ("2z_two_tank_small", params_for(dict(WOOD, buffer_tank_volume=35.0, wood_tank_volume=40.0), two_zone=True, dhw=False)),
    ],
    "coil": [
        ("2z_two_tank_coil", params_for(dict(WOOD, dhw_wood_coil_enabled=True), two_zone=True, dhw=True)),
    ],
    "external_heat": [
        ("1z_novalve_ext", params_for({}, two_zone=False, dhw=False)),
        ("2z_novalve_ext", params_for({}, two_zone=True, dhw=False)),
        ("1z_valve_ext", params_for(VALVE, two_zone=False, dhw=False)),
        ("2z_valve_ext", params_for(VALVE, two_zone=True, dhw=False)),
        ("2z_two_tank_ext", params_for(WOOD, two_zone=True, dhw=False)),
    ],
    "pv": [
        ("1z_sunny", params_for({}, two_zone=False, dhw=True)),
        ("2z_sunny", params_for({}, two_zone=True, dhw=True)),
        ("2z_valve_sunny", params_for(VALVE, two_zone=True, dhw=False)),
    ],
}

GOLDEN = {
    "space_only": ["winter_single_no_dhw", "winter_two_zone_no_dhw"],
    "dhw": ["winter_single_dhw", "winter_two_zone_dhw", "legionella_due"],
    "valve": ["valve_storage", "valve_storage_smart_write", "valve_storage_small_tank", "valve_upper_direct_slab"],
    "wood": ["wood_two_tank", "wood_two_tank_smart_write"],
    "coil": ["wood_coil"],
    "external_heat": ["external_heat_active", "wood_two_tank"],
    "pv": ["shoulder", "summer_dhw_only"],
}


def golden_calls(names, per=3):
    """Run the scenarios' solves, recording each simulate_trajectory_batch call."""
    import golden
    recorded = []
    real = ThermalModel.simulate_trajectory_batch

    def rec(self, initial_state, power_matrix, weather, *, dt_hours=0.25, valve_targets=None, step_hours=None):
        key = id(self)
        cnt = sum(1 for r in recorded if r[0] == key)
        if cnt < per:
            recorded.append((key, self, replace(initial_state), np.array(power_matrix, dtype=float),
                             weather, dt_hours, None if valve_targets is None else np.array(valve_targets),
                             None if step_hours is None else np.array(step_hours)))
        return real(self, initial_state, power_matrix, weather, dt_hours=dt_hours,
                    valve_targets=valve_targets, step_hours=step_hours)

    with mock.patch.object(ThermalModel, "simulate_trajectory_batch", rec):
        for nm in names:
            try:
                golden.capture(nm, golden.SCENARIOS[nm])
            except Exception as err:  # noqa: BLE001
                print(f"# golden {nm} failed: {err!r}")
    return recorded


def perturbed():
    if not PERTURB:
        return []
    ulp = 1.0 + 2.0 ** -52
    real_vb = tm._valve_two_zone_batch
    real_bc = ThermalModel._batch_cop

    def vb(*a, **k):
        q_rad, q_floor, wd, wl = real_vb(*a, **k)
        return q_rad * ulp, q_floor, wd, wl

    def bc(self, *a, **k):
        return real_bc(self, *a, **k) * ulp
    return [mock.patch.object(tm, "_valve_two_zone_batch", vb),
            mock.patch.object(ThermalModel, "_batch_cop", bc)]


patches = perturbed()
for pt in patches:
    pt.start()

n = 24 if FAST else 48
B = 6 if FAST else 16
total = {}
for cls, plist in CLASSES.items():
    mt = ms = rows = 0
    worst = 0.0
    for label, p in plist:
        model = ThermalModel(p)
        wood = p.two_tank_modelled
        for st in states(p.two_zone_enabled, wood=wood):
            for w in weathers(n, ext=(cls in ("external_heat", "wood", "coil")),
                              exo=(cls == "dhw" and p.combi_tank_active), sunny=(cls == "pv")):
                vts = None
                if p.mixing_valve_mode == "smart_write":
                    vts = rng.uniform(18.0, 24.0, n)
                for P in power_matrices(p, n, B):
                    a, b2, wv, r = compare(model, st, P, w, vts=vts, hours=np.arange(n) * 0.25)
                    mt += a; ms += b2; rows += r; worst = max(worst, wv)
        print(f"# {cls}/{label}: layout={p.topology_layout} combi={p.combi_tank_active} two_tank={p.two_tank_modelled} cum_mm_traj={mt} cum_mm_scalar={ms}")
    # dt = 1.0 h arm (more sub-steps)
    p = plist[0][1]
    model = ThermalModel(p)
    for st in states(p.two_zone_enabled, wood=p.two_tank_modelled)[:2]:
        w = weathers(12, ext=(cls in ("external_heat", "wood", "coil")), exo=(cls == "dhw" and p.combi_tank_active),
                     sunny=(cls == "pv"))[0]
        for P in power_matrices(p, 12, 8):
            a, b2, wv, r = compare(model, st, P, w, dt=1.0)
            mt += a; ms += b2; rows += r; worst = max(worst, wv)
    # production calls
    gm = gr = 0
    if not FAST:
        for (_k, model, st, P, w, dt, vts, hrs) in golden_calls(GOLDEN[cls]):
            a, b2, wv, r = compare(model, st, P[: min(P.shape[0], 12)], w, dt=dt, vts=vts, hours=hrs)
            gm += a + b2; gr += r; worst = max(worst, wv)
    print(f"RESULT mismatches_{cls}={mt + ms + gm} cells")
    print(f"RESULT rows_{cls}={rows + gr} rows (synthetic {rows}, golden-call {gr})")
    print(f"RESULT maxdiff_{cls}={worst:.3e} K")
    total[cls] = mt + ms + gm

for pt in patches:
    pt.stop()
pc, tc = time.process_time() - _t0p, time.thread_time() - _t0t
print(f"RESULT thread_factor={pc / max(tc, 1e-9):.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
try:
    sw = [l for l in open("/proc/vmstat") if l.startswith("pswpin")][0].split()[1]
except Exception:  # noqa: BLE001
    sw = "na"
print(f"RESULT swapins={sw}")
