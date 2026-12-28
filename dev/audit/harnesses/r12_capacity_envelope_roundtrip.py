#!/usr/bin/env python3
"""D2 M2 capacity envelope round trip (#4653, finding D2-k2-3), ported to the fixed fold.

The finder's harness (refs/heads/r12pre/find/D2-k2:harnesses/m2_capacity_envelope.py,
sha1 180f99513214220bb92090bdddcd142e888a1cf6) with its coordinator stub ported: the
fixed ``ThermalLearning._fold_capacity`` reads the interval's flow (``buffer_tank_temperature``)
off the live state and its humidity off ``params.ambient_humidity``, where the coordinator
publishes the current humidity. The sweep, the metric and the count rule are unchanged.

Metric: over climate day x humidity {None,50,75,90,98} x tank 35..55 (valve arm) x UA
0.15..0.60 x partload {0,0.15} x p_min {1,4} x defrost {off,on}, count the steps where the
heat the plan's own step law (``compute_cop(out, hum, flow_temp=tank if throttled)`` times
``heat_per_cop_kw(cap)``) delivers at the production cap (``_capacity_caps``, the envelope
learned through the production ``_fold_capacity`` from the unit's nameplate heat)
falls below min(demand, demonstrated nameplate heat) - 0.01 kW with no capacity reason
code; plus min_ratio = min(plan heat at cap / demonstrated heat).

Command (repository root):
    PYTHONPATH=tests/hastub:. python3 dev/audit/harnesses/r12_capacity_envelope_roundtrip.py [--cell CLIMATE:MODULATION] [--perturb NAME]
Perturbations (in memory): floor100, floor30, forget1 (coordinator constants); weak90, the
null control: the unit delivers 0.9 of the model's nameplate heat, so a binding cap must
show as violations against nameplate and min_ratio 0.9;
bucketedge / tankcop are the finder's fix shapes for the pre-fix caps and are not
meaningful on the fixed tree.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import argparse
import sys
import time
from datetime import datetime
from types import SimpleNamespace
from unittest import mock

sys.path[:0] = [".", "tests/hastub", "tests"]

import numpy as np  # noqa: E402

from custom_components.heatpump_optimizer import coordinator as coord  # noqa: E402
from custom_components.heatpump_optimizer import const  # noqa: E402
from custom_components.heatpump_optimizer.payload import REASON_IDLE_FUSE  # noqa: E402
from custom_components.heatpump_optimizer.defrost import DefrostDerate, in_frost_band  # noqa: E402
from custom_components.heatpump_optimizer.optimizer import IdleContext, classify_space_steps  # noqa: E402
from custom_components.heatpump_optimizer.optimizer import OptimizationConfig  # noqa: E402
from custom_components.heatpump_optimizer.thermal_model import (  # noqa: E402
    ThermalModel, ThermalParameters, heat_per_cop_kw, levels_clamped)
import profiles  # noqa: E402
from heatpump_optimizer.thermal_learning import ThermalLearning  # noqa: E402

TOL_KW = 0.01
CLIMATES = ("shoulder", "summer_cool", "summer_warm", "winter_cold", "winter_mild")
MODULATIONS = ("auto", "modulating", "on_off")
START = datetime(2026, 1, 15, 0, 0)
HUMIDITIES = (None, 50.0, 75.0, 90.0, 98.0)
TANKS = (35.0, 40.0, 45.0, 50.0, 55.0)          # valve arm: tank = flow the plan prices
UAS = (0.15, 0.30, 0.45, 0.60)                   # kW/K, house size sweep
PARTLOADS = (0.0, 0.15)
PMINS = (1.0, 4.0)                               # 4.0 > 0.6 * 6.0: exercises the run floor
DEFROST = (False, True)

Coord = coord.HeatPumpOptimizerCoordinator
_PERTURB = None
_TANK = [None]
_EVIDENCE_SCALE = [1.0]   # --perturb weak90: the unit delivers 0.9 of the model's nameplate heat


def _derate():
    d = DefrostDerate()
    for t in (-4.0, -1.0, 1.0, 3.0, 4.5):
        for h in (50.0, 85.0):
            for _ in range(20):
                d.observe_duty(t, h, 0.12 if h > 70 else 0.04)
    return d


def _params(plant, ua, d, pmin, defrost):
    cfg = dict(profiles.house(), heat_pump_min_power=pmin,
               heat_pump_cop_partload_derate=d,
               mixing_valve_mode="manual" if plant == "valve" else "none")
    p = ThermalParameters.from_config(cfg)
    p.heat_loss_coefficient = ua
    if defrost:
        p.defrost_derate = _derate()
    return p, cfg


def _learners(s):
    """The production learners' capacity fold over the stub: its envelope, and the ports the fold reads."""
    learned = ThermalLearning.__new__(ThermalLearning)
    learned.capacity_envelope = s._capacity_envelope
    learned._ports = SimpleNamespace(
        config=lambda: s._ctx._config, params=lambda: s._ctx._thermal_params, state=lambda: s._ctx._current_state,
        measured_power=lambda: s._measured_power, commanded_power=lambda: s._commanded_power(),
        model=lambda: s._thermal_model)
    return learned


def _stub(params, cfg, tank=None):
    # Ported (#4653): the fold reads the interval's flow off the live state, a
    # ThermalState carrying buffer_tank_temperature (40 C its default), and its
    # humidity off params.ambient_humidity, where the coordinator publishes the
    # current humidity (``_publish_params(ambient_humidity=...)``).
    ctx = SimpleNamespace(
        _config=SimpleNamespace(capacity_curve_enabled=True),
        _thermal_params=params,
        _current_state=SimpleNamespace(outdoor_temperature=0.0,
                                       buffer_tank_temperature=40.0 if tank is None else tank),
    )
    s = SimpleNamespace(_ctx=ctx, _capacity_envelope={}, _measured_power=None,
                        _thermal_model=ThermalModel(params))
    s._commanded_power = lambda: params.max_electrical_power
    s._learned = _learners(s)
    return s


def _plan_cop(model, out, hum, tank):
    # simulate_step's own call (thermal_model.py simulate_step: flow_temp=tank if throttled)
    return model.compute_cop(out, humidity=hum, flow_temp=tank if model.params.cop_flow_carnot else None)


def _truth_learn_heat(model, out, hum, tank):
    """Nameplate heat the unit delivers in an interval the fold admits: in the frost band
    the fold admits only defrost-free intervals (coordinator _learn_measured_cop)."""
    p = model.params
    cop = _plan_cop(model, out, hum, tank)
    if p.defrost_derate is not None and in_frost_band(out):
        cop = cop / model._derate_factor(out, hum)
    return cop * heat_per_cop_kw(p, p.max_electrical_power)


def run_cell(climate, modulation, plant, learn):
    t_out, _w, _r, _s = profiles.weather(climate, START)
    t_out = np.asarray(t_out, dtype=float)
    # learn=same: the envelope is learned on the forecast day itself; learn=shifted: on a
    # day 1.5 K colder (half a 3 K bucket), the history a forecast day usually has.
    t_learn = t_out if learn == "same" else t_out - 1.5
    mcfg = {const.CONF_COMPRESSOR_MODULATION: modulation}
    clamp = levels_clamped(dict(profiles.house(), **mcfg))
    viol = points = reasoned = under_floor = 0
    min_ratio = np.inf
    worst = None
    tanks = TANKS if plant == "valve" else (None,)
    for ua in UAS:
        for d in PARTLOADS:
            for pmin in PMINS:
                for defrost in DEFROST:
                    params, cfg = _params(plant, ua, d, pmin, defrost)
                    ambient = params.ambient_humidity
                    for hum in HUMIDITIES:
                        params.ambient_humidity = ambient if hum is None else hum
                        model = ThermalModel(params)
                        for tank in tanks:
                            s = _stub(params, cfg, tank)
                            # learn: the unit runs the climate's day at nameplate, tank at `tank`
                            for out in t_learn:
                                s._ctx._current_state.outdoor_temperature = float(out)
                                heat = _truth_learn_heat(model, float(out), hum, tank) * _EVIDENCE_SCALE[0]
                                s._measured_power = params.max_electrical_power
                                s._learned._fold_capacity(heat / params.max_electrical_power, heat)
                            hum_arr = None if hum is None else np.full(len(t_out), hum)
                            run_floor = params.min_electrical_power if clamp else None  # coordinator._solve_record
                            _TANK[0] = tank
                            caps = Coord._capacity_caps(s, t_out, hum_arr, ThermalModel(params), run_floor)
                            if caps is None:
                                caps = np.full(len(t_out), params.max_electrical_power)
                            p_max = params.max_electrical_power
                            # a clamped (on/off) pump's cap must never sit under its run floor
                            if run_floor is not None:
                                under_floor += int(np.sum(caps < run_floor - 1e-9))
                            plan_heat = np.array([_plan_cop(model, float(o), hum, tank) * heat_per_cop_kw(params, c)
                                                  for o, c in zip(t_out, caps)])
                            truth = np.array([_plan_cop(model, float(o), hum, tank) * heat_per_cop_kw(params, p_max)
                                              for o in t_out])
                            demand = np.maximum(ua * (cfg["target_temperature"] - t_out) - params.internal_gains, 0.0)
                            need = np.minimum(demand, truth)
                            floor = np.full(len(t_out), cfg["min_temperature"])
                            reasons = classify_space_steps(
                                caps, np.ones(len(t_out)), np.concatenate([[floor[0]], floor]), floor,
                                np.ones(len(t_out)), None, len(t_out), idle=IdleContext(caps=caps))
                            bad = plan_heat < need - TOL_KW
                            has_code = np.array([r == REASON_IDLE_FUSE for r in reasons])
                            points += len(t_out)
                            reasoned += int(np.sum(bad & has_code))
                            nb = int(np.sum(bad & ~has_code))
                            viol += nb
                            r = float(np.min(plan_heat / truth))
                            if r < min_ratio:
                                min_ratio = r
                            if nb:
                                k = int(np.argmax(need - plan_heat))
                                gap = float(need[k] - plan_heat[k])
                                if worst is None or gap > worst[0]:
                                    worst = (gap, dict(out=round(float(t_out[k]), 2), hum=hum, tank=tank, ua=ua,
                                                       partload=d, pmin=pmin, defrost=defrost,
                                                       cap_kw=round(float(caps[k]), 3),
                                                       plan_heat_kw=round(float(plan_heat[k]), 3),
                                                       demand_kw=round(float(demand[k]), 3),
                                                       nameplate_heat_kw=round(float(truth[k]), 3),
                                                       reason=reasons[k]))
    return dict(viol=viol, points=points, reasoned=reasoned, min_ratio=min_ratio, worst=worst, clamp=clamp,
                under_floor=under_floor)


def _install_perturb(name):
    if name is None:
        return []
    if name == "weak90":
        # null control on the fixed tree: under-delivering evidence must cap the plan, and
        # only where demand exceeds what the unit delivered (plan heat = 0.9 demonstrated)
        _EVIDENCE_SCALE[0] = 0.9
        return []
    if name == "floor100":
        return [mock.patch.object(coord, "CAPACITY_FLOOR_FRACTION", 1.0)]
    if name == "floor30":
        return [mock.patch.object(coord, "CAPACITY_FLOOR_FRACTION", 0.3)]
    if name == "forget1":
        return [mock.patch.object(coord, "CAPACITY_FORGET", 1.0)]
    if name == "bucketedge":
        orig_e = ThermalModel.compute_cop

        def cop_e(self, outdoor_temp, humidity=None, flow_temp=None):
            # one-line fix shape: _capacity_caps prices the bucket's heat at its coldest COP
            if sys._getframe(1).f_code.co_name == "_capacity_caps":
                outdoor_temp = float(np.floor(outdoor_temp / 3.0) * 3.0)
            return orig_e(self, outdoor_temp, humidity, flow_temp)
        return [mock.patch.object(ThermalModel, "compute_cop", cop_e)]
    if name == "tankcop":
        orig = ThermalModel.compute_cop

        def cop(self, outdoor_temp, humidity=None, flow_temp=None):
            # only _capacity_caps calls without flow_temp from inside the coordinator frame
            f = sys._getframe(1)
            if f.f_code.co_name == "_capacity_caps" and flow_temp is None and _TANK[0] is not None:
                flow_temp = _TANK[0]
            return orig(self, outdoor_temp, humidity, flow_temp)
        return [mock.patch.object(ThermalModel, "compute_cop", cop)]
    raise SystemExit(f"unknown perturbation {name}")


def law_check():
    """The plan-side COP in this harness is simulate_step's own: spy the COP simulate_step
    computes for a step and compare it with _plan_cop at the same point (count of matches)."""
    from custom_components.heatpump_optimizer.thermal_model import ThermalState
    ok = n = 0
    for plant in ("direct", "valve"):
        params, _ = _params(plant, 0.3, 0.15, 1.0, True)
        model = ThermalModel(params)
        for out in (-12.0, -3.0, 1.0, 4.0, 10.0):
            for tank in (35.0, 45.0, 55.0):
                seen = []
                orig = ThermalModel.compute_cop

                def spy(self, o, humidity=None, flow_temp=None, _orig=orig):
                    c = _orig(self, o, humidity, flow_temp)
                    seen.append((flow_temp, c))
                    return c
                st = ThermalState(room_temperature=20.0, slab_temperature=24.0, buffer_tank_temperature=tank)
                with mock.patch.object(ThermalModel, "compute_cop", spy):
                    model.simulate_step(st, 3.0, out, humidity=85.0)
                n += 1
                # the step's first sub-step prices the state's tank (valve) or no flow (direct);
                # a valved step also precomputes an unused unvalved COP first
                want = tank if params.cop_flow_carnot else None
                first = next((c for ft, c in seen if ft == want), None)
                ok += int(first is not None and abs(first - _plan_cop(model, out, 85.0, tank)) < 1e-12)
    return ok, n


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cell", action="append", help="CLIMATE:MODULATION, repeatable; default all 15")
    ap.add_argument("--perturb", default=None)
    a = ap.parse_args()
    cells = [tuple(c.split(":")) for c in a.cell] if a.cell else [(c, m) for c in CLIMATES for m in MODULATIONS]
    patches = _install_perturb(a.perturb)
    for p in patches:
        p.start()
    cpu0, th0 = time.process_time(), time.thread_time()
    print(f"# perturb={a.perturb} tol_kw={TOL_KW}")
    ok, n = law_check()
    print(f"RESULT plan_cop_law_matches_simulate_step={ok} of {n}")
    for climate, mod in cells:
        for plant, learn in [(pl, le) for pl in ("direct", "valve") for le in ("same", "shifted")]:
            r = run_cell(climate, mod, plant, learn)
            tag = f"{climate}.{mod}.{plant}.{learn}"
            print(f"RESULT {tag}.violations={r['viol']} points (of {r['points']}; clamp={r['clamp']}; "
                  f"capacity-coded={r['reasoned']})")
            print(f"RESULT {tag}.min_ratio={r['min_ratio']:.4f} ratio")
            print(f"RESULT {tag}.caps_under_run_floor={r['under_floor']} steps")
            if r["worst"]:
                print(f"#   worst gap {r['worst'][0]:.3f} kW at {r['worst'][1]}")
    for p in patches:
        p.stop()
    cpu, th = time.process_time() - cpu0, time.thread_time() - th0
    print(f"RESULT thread_factor={cpu / max(th, 1e-9):.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    try:
        sw = next(int(l.split()[1]) for l in open("/proc/vmstat") if l.startswith("pswpin "))
    except Exception:
        sw = -1
    print(f"RESULT swapins={sw}")


if __name__ == "__main__":
    main()
