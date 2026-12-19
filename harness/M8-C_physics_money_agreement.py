# Metric: per rule written more than once in custom_components/heatpump_optimizer (physics and money
#   formulas), the number of probe inputs on which the rule's implementations disagree beyond the stated
#   tolerance (the owner implementation is the reference). Count key: the value each production symbol returns.
# Command: PYTHONPATH=tests/hastub python3 /home/user/out/harness/M8-C_physics_money_agreement.py [--repo .] [--list]
# Expected (baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, Linux sandbox), +-0 (counts):
#   RESULT heat_power_disagreements=25 probes   (derate 0.2 arm; null arm derate 0.0 -> 0)
#   RESULT savings_pct_disagreements=22 probes  (null 0)
#   RESULT source_label_disagreements=3 probes  (null 0)
#   RESULT plan_cost_disagreements=8 probes     (null 0)
#   RESULT cop_law_disagreements=0, house_ua_disagreements=0 (agreeing duplicates: non-findings)
#   RESULT disagreements=58 probes  (sum over the four disagreeing rules)
# Machine: shared CI-class Linux box; counts only, contention-immune.
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS",
           "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import argparse
import ast
import dataclasses
import re
import sys
import time
from pathlib import Path
from types import SimpleNamespace

ap = argparse.ArgumentParser()
ap.add_argument("--repo", default=".")
ap.add_argument("--list", action="store_true", help="print every enumerated seam")
args = ap.parse_args()
REPO = Path(args.repo).resolve()
sys.path.insert(0, str(REPO))
sys.path.insert(0, str(REPO / "tests" / "hastub"))
PKG = REPO / "custom_components" / "heatpump_optimizer"

_cpu0, _thr0 = time.process_time(), time.thread_time()

import numpy as np  # noqa: E402

# ---------------------------------------------------------------------------
# 1. Seam rules written as code: an AST enumerator per rule family over every module.
# ---------------------------------------------------------------------------
COP_NAME = re.compile(r"(^|_)cop(_[a-z0-9]+)?$|^cop[a-z_]*$|compute_cop")
POWER_NAME = re.compile(r"power|_kw$|^kw|kwh|demand|heat|^q(_|$)|elec|draw|thermal", re.I)
PRICE_NAME = re.compile(r"price|^p$|sek", re.I)
OWNERS_HEAT_POWER = {"heat_per_cop_kw", "power_for_heat_per_cop_kw", "delivered_heat_kw",
                     "added_power_for_heat_per_cop_kw", "refill_power_kwh", "partload_factor"}
OWNER_CALLS = OWNERS_HEAT_POWER | {"_bought_back", "refill", "law", "_refill_law"}


WRAPPERS = {"max", "min", "float", "abs", "finite_float", "maximum", "minimum", "fmax", "asarray"}


def _ident(node):
    if isinstance(node, ast.Name):
        return node.id
    if isinstance(node, ast.Attribute):
        return node.attr
    if isinstance(node, ast.Call):
        f = _ident(node.func)
        if f in WRAPPERS:  # max(cop, 1.0), float(price): the wrapped operand names the value
            for a in node.args:
                if not isinstance(a, ast.Constant):
                    return _ident(a)
        return f
    if isinstance(node, ast.BoolOp):
        return _ident(node.values[0])
    if isinstance(node, ast.Subscript):
        return _ident(node.value)
    if isinstance(node, ast.BinOp):
        return _ident(node.left) or _ident(node.right)
    return ""


def _parents(tree):
    for n in ast.walk(tree):
        for c in ast.iter_child_nodes(n):
            c._parent = n  # type: ignore[attr-defined]


def _enclosing_fn(n):
    while n is not None:
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            return n.name
        n = getattr(n, "_parent", None)
    return "<module>"


def _inside_owner_call(n):
    p = getattr(n, "_parent", None)
    while p is not None and not isinstance(p, ast.stmt):
        if isinstance(p, ast.Call) and _ident(p.func) in OWNER_CALLS:
            return True
        p = getattr(p, "_parent", None)
    return False


def enumerate_seams():
    seams = {"cop_law": [], "heat_power": [], "house_ua": [], "savings_pct": [], "heat_price": []}
    mods = sorted(PKG.glob("*.py"))
    for path in mods:
        tree = ast.parse(path.read_text(), str(path))
        _parents(tree)
        mod = path.stem
        for n in ast.walk(tree):
            # cop_law: a function holding the nameplate slope 0.025 against cop_reference_temp
            if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
                consts = {c.value for c in ast.walk(n) if isinstance(c, ast.Constant)}
                attrs = {a.attr for a in ast.walk(n) if isinstance(a, ast.Attribute)}
                if 0.025 in consts and "cop_reference_temp" in attrs:
                    seams["cop_law"].append(f"{mod}:{n.name}:{n.lineno}")
            if not isinstance(n, ast.BinOp):
                continue
            li, ri = _ident(n.left), _ident(n.right)
            fn = _enclosing_fn(n)
            # house_ua: upper_floor_heat_loss + lower_floor_heat_loss_learned
            if isinstance(n.op, ast.Add) and {li, ri} == {"upper_floor_heat_loss", "lower_floor_heat_loss_learned"}:
                seams["house_ua"].append(f"{mod}:{fn}:{n.lineno}")
            # savings_pct: <saving> / <baseline> * 100
            if isinstance(n.op, ast.Mult) and isinstance(n.left, ast.BinOp) and isinstance(n.left.op, ast.Div) \
                    and isinstance(n.right, ast.Constant) and n.right.value in (100, 100.0) \
                    and "saving" in _ident(n.left.left).lower():
                seams["savings_pct"].append(f"{mod}:{fn}:{n.lineno}")
            # heat_price: <price> / <cop>
            if isinstance(n.op, ast.Div) and COP_NAME.search(ri) and PRICE_NAME.search(li) and "kw" not in li.lower():
                seams["heat_price"].append(f"{mod}:{fn}:{n.lineno}")
            # heat_power: <power> * <cop> or <heat> / <cop>, outside the owners and not fed to them
            if mod == "thermal_model" and fn in OWNERS_HEAT_POWER:
                continue
            if mod == "cop_law":
                continue
            if isinstance(n.op, ast.Mult) and ((COP_NAME.search(li) and POWER_NAME.search(ri) and not COP_NAME.search(ri))
                                               or (COP_NAME.search(ri) and POWER_NAME.search(li) and not COP_NAME.search(li))):
                if not _inside_owner_call(n) and "nominal" not in (li + ri):
                    seams["heat_power"].append(f"{mod}:{fn}:{n.lineno}")
            if isinstance(n.op, ast.Div) and COP_NAME.search(ri) and POWER_NAME.search(li) and not PRICE_NAME.search(li):
                if not _inside_owner_call(n):
                    seams["heat_power"].append(f"{mod}:{fn}:{n.lineno}")
    return len(mods), seams


n_mods, SEAMS = enumerate_seams()
print(f"RESULT modules_scanned={n_mods} modules")
for k, v in SEAMS.items():
    print(f"RESULT seams_{k}={len(v)} sites")
    if args.list:
        for s in v:
            print(f"  SEAM {k} {s}")

# ---------------------------------------------------------------------------
# 2. Agreement tests: every implementation driven with the same probes.
# ---------------------------------------------------------------------------
from custom_components.heatpump_optimizer import (  # noqa: E402
    battery, cop_law, coordinator, hybrid_source, ledger, optimizer, scenario_savings, sysid, thermal_model as tm,
)
from custom_components.heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState  # noqa: E402

OUTDOORS = [-20.0, -10.0, -5.0, 0.0, 5.0, 10.0]
REL = 1e-9


def _differs(a, b, rel=REL):
    if a is None or b is None:
        return (a is None) != (b is None)
    return abs(float(a) - float(b)) > rel * max(1.0, abs(float(a)), abs(float(b)))


# --- rule A: heat <-> electrical power at a COP (part-load law) ---------------------------------
def heat_power_arm(derate, per):
    p = ThermalParameters(min_electrical_power=1.0, max_electrical_power=4.0, cop_partload_derate=derate)
    assert p.cop_partload_derate == derate, (p.cop_partload_derate, derate)
    model = ThermalModel(p)
    disagree = 0
    # (i) coordinator._max_pump_rise: the pump's top thermal kW into a tank
    for out in OUTDOORS:
        fake = SimpleNamespace(_thermal_model=model, _thermal_params=p,
                               _current_state=ThermalState(room_temperature=21.0, outdoor_temperature=out))
        got = coordinator.HeatPumpOptimizerCoordinator._max_pump_rise(fake, "buffer")
        cop = max(model.compute_cop(out), 1.0)
        want = tm.delivered_heat_kw(p, cop, p.max_electrical_power) / p.buffer_tank_thermal_mass
        d = _differs(got, want)
        disagree += d
        per["coordinator:_max_pump_rise"] = per.get("coordinator:_max_pump_rise", 0) + d
    # (ii) scenario_savings._thermostat_weight: the thermostat's electrical draw for the hour's demand
    from datetime import datetime, timezone
    u_calm = float(model.effective_heat_loss_coefficient(p.house_heat_loss_base))
    for target in (19.0, 21.0, 23.0):
        opt = SimpleNamespace(get_comfort_temp=lambda _h, t=target: t)
        for out in OUTDOORS:
            got = scenario_savings._thermostat_weight(opt, model, out, datetime(2026, 1, 5, 3, tzinfo=timezone.utc), u_calm)
            cop = max(float(model.compute_cop(out)), 1e-3)
            demand = max(0.0, u_calm * (target - out) - p.internal_gains)
            want = min(p.max_electrical_power, max(0.0, tm.power_for_heat_per_cop_kw(p, demand / cop)))
            d = _differs(got, want)
            disagree += d
            per["scenario_savings:_thermostat_weight"] = per.get("scenario_savings:_thermostat_weight", 0) + d
    # (iii) sysid.SystemIdentification.step: the heat a settling interval books for the fit, fed the
    #       coordinator's own arguments (coordinator.py:10783 passes cop=compute_cop(outdoor), no meter)
    now = datetime(2026, 1, 5, 3, tzinfo=timezone.utc)
    for out in OUTDOORS:
        for plan_kw in (0.8, 2.5, 4.0):
            exp = sysid.SystemIdentification()
            exp.phase, exp.phase_started, exp._baseline_temp = sysid.PHASE_SETTLING, now, 21.0
            cop = model.compute_cop(out)
            exp.step(now=now, room_temp=21.0, outdoor_temp=out, price=None, price_horizon=np.zeros(8),
                     learner_samples=0, max_power_kw=p.max_electrical_power, cop=cop, plan_power_kw=plan_kw)
            got = exp.samples[-1].power_kw
            want = tm.delivered_heat_kw(p, max(cop, 0.1), plan_kw)
            d = _differs(got, want)
            disagree += d
            per["sysid:SystemIdentification.step"] = per.get("sysid:SystemIdentification.step", 0) + d
    return disagree


hp_null = heat_power_arm(0.0, {})
per_hp: dict = {}
hp = heat_power_arm(0.2, per_hp)
for k, v in per_hp.items():
    print(f"RESULT heat_power_disagreements[{k}]={v} probes")
print(f"RESULT heat_power_disagreements_null_derate0={hp_null} probes")
print(f"RESULT heat_power_disagreements={hp} probes")

# --- rule B: savings percentage of a baseline -------------------------------------------------
sp = 0
sp_probes = 0
for base in (0.0, 0.005, 0.02, 1.0, 10.0):
    for sav in (-30.0, -1.0, 0.0, 0.5, 5.0, 30.0):
        sp_probes += 1
        a = optimizer._savings_percentage(sav, base)
        b = ledger.savings_pct(base, sav)
        sp += _differs(a, b)
# null control: ordinary rows, |saving| < baseline, baseline well above the 0.01 guard
sp_null = sum(_differs(optimizer._savings_percentage(s, b), ledger.savings_pct(b, s))
              for b in (1.0, 10.0, 100.0) for s in (-0.5, 0.0, 0.3, 0.9))
print(f"RESULT savings_pct_probes={sp_probes} probes")
print(f"RESULT savings_pct_disagreements_null={sp_null} probes")
print(f"RESULT savings_pct_disagreements={sp} probes")

# --- rule C: is the source cheaper than pump heat on this step (one published payload) --------
src_cost = 0.1234
cops = [3.0] * 7
heat_costs = [0.12335, 0.12345, 0.12349, 0.1236, 0.10, 0.15, 0.12341]
prices = [h * 3.0 for h in heat_costs]
res = SimpleNamespace(prices=prices, heat_pump_on_schedule=[True] * 7, source_kw_schedule=[0.0] * 7,
                      power_schedule=[2.0] * 7, space_cop=cops, source_fuel_cost=None)
p0 = ThermalParameters()
m = hybrid_source._plan_metrics(src_cost, res, p0, cooling=False, partload_at=None, dt_hours=0.25, avail_reason=None)
lab = 0
for flag, label in zip(m["cheaper_steps"], m["step_cheaper"], strict=True):
    lab += bool(flag) != (label == "source")
# null control: heat costs far from the source cost, where rounding cannot flip the comparison
res_n = SimpleNamespace(**{**vars(res), "prices": [h * 3.0 for h in (0.05, 0.08, 0.2, 0.3, 0.09, 0.15, 0.11)]})
mn = hybrid_source._plan_metrics(src_cost, res_n, p0, cooling=False, partload_at=None, dt_hours=0.25, avail_reason=None)
lab_null = sum(bool(f) != (l == "source") for f, l in zip(mn["cheaper_steps"], mn["step_cheaper"], strict=True))
print(f"RESULT source_label_disagreements_null={lab_null} probes")
print(f"RESULT source_label_disagreements={lab} probes")

# --- rule D (agreeing): the nameplate/map COP law, scalar vs batch twin ------------------------
cmap = cop_law.parse_map("-15 -7 2 7\n35 2.2 2.8 3.6 4.4\n45 1.8 2.3 2.9 3.5\n55 1.5 1.9 2.4 2.8")
tanks = np.array([25.0, 35.0, 40.0, 50.0, 60.0])
cl = 0
for cfg in ({}, {"cop_flow_carnot": True}, {"flow_curve_cop": True}, {"cop_map": cmap},
            {"cop_map": cmap, "cop_flow_carnot": True}, {"cop_scale": 0.8}):
    mm = ThermalModel(ThermalParameters(**cfg))
    carnot = bool(cfg.get("cop_flow_carnot"))
    for out in OUTDOORS + [12.0, 20.0]:
        batch = mm._batch_cop(out, None, tanks, carnot)
        for k, t in enumerate(tanks):
            scalar = mm.compute_cop(out, flow_temp=float(t)) if carnot else mm.compute_cop(out)
            cl += _differs(scalar, np.broadcast_to(batch, tanks.shape)[k], 0.0)
print(f"RESULT cop_law_disagreements={cl} probes")

# --- rule E (agreeing): whole-house loss coefficient ------------------------------------------
hu = 0
for two in (False, True):
    for scale in (0.6, 1.0, 1.37):
        prm = ThermalParameters(two_zone_enabled=two, house_heat_loss_scale=scale)
        mdl = ThermalModel(prm)
        ref = prm.house_heat_loss_base * scale
        st = ThermalState(room_temperature=21.0, outdoor_temperature=1.0)
        fake = SimpleNamespace(_thermal_params=prm, _current_state=st)
        vals = [
            optimizer._house_ua_kw_per_c(prm, scale),
            coordinator.HeatPumpOptimizerCoordinator._space_demand_kw(fake) / 20.0,
            coordinator._effective_house_heat_loss(prm, scale),
            float(mdl.effective_heat_loss_coefficient(prm.house_heat_loss_base)),
        ]
        bv = battery.build(prm, st, comfort_min=19.0, comfort_max=23.0, dhw_min=40.0, dhw_max=55.0, cop=3.0)
        vals.append(sum(c.loss_kw_per_c for c in bv.components if c.name in ("house", "upper_floor", "lower_floor")))
        hu += sum(_differs(v, ref, 1e-3) for v in vals)
print(f"RESULT house_ua_disagreements={hu} probes")

# --- rule F: the money a planned schedule spends (sum of kW x price x dt) ----------------------
sys.path.insert(0, str(REPO / "tests"))
from datetime import datetime as _dt, timedelta as _td, timezone as _tz  # noqa: E402
from harness import FakeEntry, FakeHass  # noqa: E402
from custom_components.heatpump_optimizer import narrative  # noqa: E402

_coord = coordinator.HeatPumpOptimizerCoordinator(
    FakeHass({"sensor.indoor": "21", "sensor.outdoor": "0"}),
    FakeEntry(data={"tibber_token": "x", "weather_entity": "weather.home",
                    "indoor_temp_entity": "sensor.indoor", "outdoor_temp_entity": "sensor.outdoor"}))


def _plan_cost_probe(seed, lo, hi, decimals):
    """Space+hot-water spend of one 48 h plan, as each implementation states it."""
    rng = np.random.default_rng(seed)
    n, dt = 192, 0.25
    prices = [float(x) for x in np.round(rng.uniform(lo, hi, n), decimals)]
    sp = [float(x) for x in np.round(rng.uniform(0.0, 4.0, n), decimals)]
    dh = [float(x) if x > 2.0 else 0.0 for x in np.round(rng.uniform(0.0, 3.0, n), decimals)]
    t0 = _dt(2026, 1, 5, tzinfo=_tz.utc)
    res = SimpleNamespace(
        timestamps=[t0 + _td(minutes=15 * i) for i in range(n)], prices=prices, power_schedule=sp,
        dhw_power_schedule=dh, outdoor_temps=[0.0] * n, room_temp_trajectory=[21.0] * (n + 1),
        dhw_temp_trajectory=[50.0] * (n + 1), space_reasons=None, dhw_reasons=None, price_known=None,
        pv_surplus=None, valve_target_schedule=None, space_cop=[3.0] * n, dhw_cop=[2.5] * n,
        zone_trajectories=lambda _two: None)
    views = _coord._build_plan_views(res)
    view_total = views["space_plan"]["total_cost"] + views["dhw_plan"]["total_cost"]
    slot_total = sum(sl["cost"] for ch in ("space_plan", "dhw_plan") for sl in views[ch]["slots"])
    nar = narrative.build({"powers": sp, "prices": prices, "reasons": []},
                          {"powers": dh, "prices": prices, "reasons": []}, dt)
    nar_total = sum(it["sek"] for it in nar)
    exact = sum((a + b) * c for a, b, c in zip(sp, dh, prices, strict=True)) * dt
    n_slots = sum(len(views[ch]["slots"]) for ch in ("space_plan", "dhw_plan"))
    # tolerance per implementation: its own published 2-decimal output rounding, once per rounded figure
    return exact, {"coordinator:_build_plan_views.total_cost": (view_total, 0.0051 * 2),
                   "plan_slots:plan_slots.cost": (slot_total, 0.0051 * n_slots),
                   "narrative:build.sek": (nar_total, 0.0051 * max(1, len(nar)))}


pc = pc_null = 0
per_pc: dict = {}
pc_maxdiff = 0.0
for seed in range(5):
    for lo, hi in ((0.02, 0.45), (0.3, 3.5)):  # EUR/kWh-like and SEK/kWh-like price levels
        exact, got = _plan_cost_probe(seed, lo, hi, 4)
        for k, (v, tol) in got.items():
            d = abs(v - exact) > tol
            if k.startswith("coordinator"):
                pc_maxdiff = max(pc_maxdiff, abs(v - exact))
            pc += d
            per_pc[k] = per_pc.get(k, 0) + d
        exact, got = _plan_cost_probe(seed, lo, hi, 2)  # null: inputs already at the view's 2 decimals
        pc_null += sum(abs(v - exact) > tol for k, (v, tol) in got.items())
for k, v in per_pc.items():
    print(f"RESULT plan_cost_disagreements[{k}]={v} probes")
print(f"RESULT plan_cost_disagreements_null={pc_null} probes")
print(f"RESULT plan_cost_disagreements={pc} probes")
print(f"RESULT plan_cost_view_max_abs_diff={pc_maxdiff:.4f} currency")
_ex, _g = _plan_cost_probe(0, 0.02, 0.45, 4)
print(f"RESULT plan_cost_example_exact={_ex:.4f} currency")
print(f"RESULT plan_cost_example_view={_g['coordinator:_build_plan_views.total_cost'][0]:.4f} currency")

print(f"RESULT disagreements={hp + sp + lab + pc} probes")
_cpu, _thr = time.process_time() - _cpu0, time.thread_time() - _thr0
print(f"RESULT thread_factor={_cpu / _thr if _thr > 0 else 1.0:.3f}")
print(f"RESULT load1={os.getloadavg()[0]:.2f}")
try:
    sw = [ln for ln in open("/proc/vmstat") if ln.startswith("pswpin")]
    print(f"RESULT swapins={sw[0].split()[1] if sw else 0}")
except OSError:
    print("RESULT swapins=0")
