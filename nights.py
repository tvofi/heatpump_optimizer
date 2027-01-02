"""One experiment's night on a simulated house, run through the delivered step() at base and head in one process.

The house (truth) is the head tree's ThermalModel at 1-minute steps in the real weather; the experiment is told
what the coordinator would tell it. HEAD_TREE and BASE_TREE name the two checkouts.
"""
import importlib.util, logging, os, sys
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")
from dataclasses import replace
from datetime import datetime, timedelta, timezone
import numpy as np
HEAD, BASE = os.environ["HEAD_TREE"], os.environ["BASE_TREE"]
sys.path[:0] = [f"{HEAD}/tests/hastub", f"{HEAD}/tests"]


def load(name, tree):
    root = f"{tree}/custom_components/heatpump_optimizer"
    spec = importlib.util.spec_from_file_location(name, f"{root}/__init__.py", submodule_search_locations=[root])
    mod = importlib.util.module_from_spec(spec)
    sys.modules[name] = mod
    spec.loader.exec_module(mod)
    return {m: importlib.import_module(f"{name}.{m}") for m in ("sysid", "thermal_model", "presets", "const", "emitters", "zone_groups")}


H, B = load("hpo_head", HEAD), load("hpo_base", BASE)
logging.disable(logging.CRITICAL)
T0 = datetime(2026, 2, 1, 0, 0, tzinfo=timezone.utc)


def plant(tree, **kw):
    groups = kw.pop("groups", None)
    if groups is not None:
        kw["zone_groups"] = tuple(tree["zone_groups"].ZoneGroupSpec(**g) for g in groups)
    return tree["thermal_model"].ThermalParameters(**kw)


def steady(model, room, out, sky):
    return H["sysid"]._held_equilibrium(model, room, out, sky)


def night(tree, told_kw, truth_kw=None, sky=lambda h: (0.0, 0.0), told_sky=None, before=None, out=lambda h: 0.0, room=21.0, noise=0.0, seed=0,
          sun=None, interval=None, quantum=0.0, start=T0, pass_weather=True, extra_heat=None, vent=None):
    """Run one night. ``sky(h)`` is the real (wind, rain) h hours after the start, ``before`` the sky the house was held in."""
    S, TM = tree["sysid"], tree["thermal_model"]
    told = plant(tree, **dict(told_kw))
    truth_p = plant(H, **dict(told_kw if truth_kw is None else truth_kw))
    told_sky = told_sky or sky
    before = before or sky(0.0)
    model = H["thermal_model"].ThermalModel(truth_p)
    state, hold = steady(model, room, out(0.0), before)
    _, hold_now = steady(model, room, out(0.0), sky(0.0))
    house, state = H["emitters"].opened_house(truth_p, state)
    true_ua = H["sysid"].HousePlant.of_params(truth_p).ua
    valved = H["sysid"].is_throttling(truth_p.mixing_valve_mode)
    ident = S.SystemIdentification(S.SysIdConfig())
    if not ident.arm(start, plant=told):
        return {"end": "not armed", "reason": str(ident.result.reason)}
    tm = TM.ThermalModel(told)
    rng = np.random.default_rng(seed)
    now, h = start, 0.0
    peak, peak_room, powers, base_t = 0.0, None, [], None
    for _ in range(80):
        phase = ident.phase if ident.phase != S.PHASE_ARMED else S.PHASE_SETTLING
        dt_min = S.experiment_interval(interval or tree["const"].DEFAULT_OPTIMIZATION_INTERVAL, phase)
        o = out(h)
        cop = float(tm.compute_cop(o))
        weather = told_sky(h)
        hp = S.HousePlant.of_params(told, weather) if (tree is H and pass_weather) else S.HousePlant.of_params(told)
        plan = hp.power_for_heat(max(cop, .1), max(hold_now, 0.0))
        t_room = float(state.upper_floor_temperature)
        if base_t is None:
            base_t = t_room
        peak = max(peak, abs(t_room - base_t))
        read = t_room + (rng.normal(0.0, noise) if noise else 0.0)
        if quantum:
            read = round(read / quantum) * quantum
        cmd = ident.step(now=now, room_temp=read, outdoor_temp=o, price=0.5, price_horizon=np.linspace(0.5, 2.0, 96),
                         learner_samples=0, max_power_kw=told.max_electrical_power, cop=cop, plan_power_kw=plan, house=hp)
        powers.append((round(h, 2), ident.phase, None if cmd is None else round(cmd, 3)))
        if not ident.active:
            break
        q = hp.delivered_heat(cop, plan if cmd is None else cmd)
        n = int(dt_min)
        for i in range(n):
            hh = h + i / 60.0
            w, r = sky(hh)
            extra = {} if sun is None else {"solar_radiation": sun(hh)}
            if valved:
                state = model.simulate_step(state, plan if cmd is None else cmd, out(hh), wind_speed=w, precipitation=r, dt_hours=1 / 60, house=house, **extra)
                continue
            state = model.simulate_step(state, 0.0, out(hh), wind_speed=w, precipitation=r, dt_hours=1 / 60,
                                        external_heat_kw=q + (extra_heat(hh) if extra_heat else 0.0), house=house, **extra)
        now += timedelta(minutes=dt_min)
        h += dt_min / 60.0
    r = ident.result
    res = {"end": ident.phase, "reason": str(r.reason), "peak": round(peak, 3), "step_kw": round(ident._step_power, 3), "hold_th": round(hold, 3),
           "step_th": None, "true_ua": round(true_ua, 4)}
    res["step_th"] = round(hp.delivered_heat(cop, ident._step_power), 3)
    if r.completed:
        d = S.adoption_decision(r, told)
        res.update(bias=round(r.heat_loss_kw_per_c / true_ua - 1, 4), admit=d.admit, weight=round(d.weight, 3), scale=round(d.scale, 4), why=str(d.reason)[:90],
                   gains=round(r.internal_gains_kw, 3),
                   hw=[None if x is None else round(float(x), 4) for x in (r.ua_profile_halfwidth, r.ua_prior_halfwidth, r.ua_told_halfwidth, r.ua_noise_halfwidth)])
    return res


def both(**kw):
    return {"base": night(B, **kw), "head": night(H, **kw)}


def line(tag, r):
    if "bias" in r:
        return f"{tag:5s} bias {r['bias']*100:+6.1f} % admit {str(r['admit']):5s} w {r['weight']:.2f} peak {r['peak']:.2f} step {r['step_th']:.2f} kW (hold {r['hold_th']:.2f}) G {r['gains']} hw {r['hw']} {'' if r['admit'] else r['why']}"
    return f"{tag:5s} {r['end']}: {r['reason'][:110]} peak {r.get('peak')} step {r.get('step_th')} hold {r.get('hold_th')}"


RAD = "radiators"
E = H["const"]
KINDS = {
    "1z radiators": dict(lower_floor_emitter=E.EMITTER_RADIATORS),
    "1z slab (default 5.0/0.8)": dict(),
    "2z slabs both": None,
}


def house_night(tree_told, told, truth, **kw):
    """:func:`night` on ready-made parameters, one set per tree."""
    global plant
    real = plant
    plant = lambda tree, **k: k["_ready"]
    try:
        return night(tree_told, told_kw={"_ready": told}, truth_kw={"_ready": truth}, **kw)
    finally:
        plant = real
