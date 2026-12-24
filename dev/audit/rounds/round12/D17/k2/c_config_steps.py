"""D17 k2 C: every config-step / config-field item of slice C, end to end.

Items: steps temperature, thermal, building, building_describe, building_extras,
weather_sensitivity and their fields (python3 tools/audit/enumerate.py
d17-features --kind config-step|config-field, the slice-C lines).
Metric (one per item): ok_<item>=1 when the documented effect (strings.json
config.step.<step>.data_description.<field>, docs/configuration.md sections 4-5)
is present end to end -- field submitted through the real flow step and its
schema, persisted in the create_entry (data|options), in force on a
coordinator built from that entry, and moving the published plan / entity /
interval in the documented direction -- with the paired number printed.
Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D17/k2/c_config_steps.py
Expected at baseline: RESULT items_ok=33/33 (every documented effect present).
Perturbation (null check of the instrument): --drop-weather removes the
weather_sensitivity answers from the flow's accumulated data before
create_entry (in memory) -> ok_weather_sensitivity.* fall to 0.
Baseline SHA 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import asyncio  # noqa: E402
import sys  # noqa: E402
import time  # noqa: E402
from unittest import mock  # noqa: E402

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import c_rig as rig  # noqa: E402
import numpy as np  # noqa: E402
from harness import FakeEntry, FakeHass  # noqa: E402
from heatpump_optimizer import config_flow, const  # noqa: E402
from heatpump_optimizer.climate import HeatPumpOptimizerClimate  # noqa: E402

t0p, t0t = time.process_time(), time.thread_time()
OK = {}

if "--drop-weather" in sys.argv:
    _orig_ws = config_flow.HeatPumpOptimizerConfigFlow.async_step_weather_sensitivity

    async def _drop(self, user_input=None):
        if user_input is not None:
            return await self.async_step_setup_overview()
        return await _orig_ws(self, user_input)

    config_flow.HeatPumpOptimizerConfigFlow.async_step_weather_sensitivity = _drop


def W(**kw):
    return asyncio.run(rig.walk(**kw))


def run(kw, bkw=None, extra_opts=None):
    data, options = W(**kw)
    options.update(extra_opts or {})
    _h, entry, c = rig.build(data, options, **(bkw or {}))
    out = rig.solve(c)
    return c, entry, options, out


def rec(item, ok, **nums):
    OK[item] = int(bool(ok))
    detail = " ".join(f"{k}={v}" for k, v in nums.items())
    print(f"RESULT ok_{item}={int(bool(ok))} flag  # {detail}")


def tp(c):
    return c._ctx._thermal_params


def oc(c):
    return c._ctx._opt_config


# ---- steps: reachability and hand-offs -------------------------------------
trail = []
W(path="describe", trail=trail)
trail2 = []
W(path="thermal", trail=trail2)
rec("step.temperature", trail[0][1] == "menu" and trail[0][2] == "building"
    and set(trail[0][3]) == {"building_describe", "thermal"}, next=trail[0][2])
rec("step.building_extras", trail[1][2] == "dhw", next_after_extras=trail[1][2])
rec("step.weather_sensitivity", trail[2][2] == "weather_sensitivity" and trail[3][2] == "setup_overview",
    after_dhw=trail[2][2], after_weather=trail[3][2])
# thermal step leads to zones (rendered from the menu choice)
async def _thermal_next():
    f = config_flow.HeatPumpOptimizerConfigFlow(); f.hass = FakeHass(); f._data.update(rig.FIRST)
    await rig.step(f, "temperature", rig.TEMP)
    r = await rig.step(f, "thermal", rig.THERMAL)
    return r.get("step_id"), dict(f._data)
nxt, acc = asyncio.run(_thermal_next())
rec("step.thermal", nxt == "zones" and all(acc.get(k) == v for k, v in rig.THERMAL.items()), next=nxt)
async def _describe_acc():
    f = config_flow.HeatPumpOptimizerConfigFlow(); f.hass = FakeHass(); f._data.update(rig.FIRST)
    await rig.step(f, "temperature", rig.TEMP)
    r = await rig.step(f, "building_describe", rig.QUEST)
    return r.get("step_id"), dict(f._data)
nxt, acc = asyncio.run(_describe_acc())
rec("step.building_describe", nxt == "building_extras" and acc.get("building_preset_enabled") is True
    and all(k in acc for k in ("house_thermal_mass", "house_heat_loss_coefficient", "slab_thermal_mass", "slab_heat_transfer"))
    and "upper_floor_thermal_mass" not in acc, next=nxt)
rec("step.building", set(trail[0][3]) == {"building_describe", "thermal"} and nxt == "building_extras"
    and trail2[1][2] == "dhw", menu=sorted(trail[0][3]), describe_leads=nxt, thermal_zones_then=trail2[1][2])

# ---- temperature fields ------------------------------------------------------
c0, e0, o0, (_, r0, T0, P0, h0, p0) = run(dict(path="describe"))
c1, e1, o1, _ = run(dict(path="describe", temp={"target_temperature": 22.0}))
cl0 = HeatPumpOptimizerClimate(c0, e0); cl1 = HeatPumpOptimizerClimate(c1, e1)
rec("temperature.target_temperature", cl0.native_target_temperature == 21.0 and cl1.native_target_temperature == 22.0,
    climate_target_21=cl0.native_target_temperature, climate_target_22=cl1.native_target_temperature)

cA, _, _, (_, rA, TA, PA, hA, pA) = run(dict(path="describe"))
cB, _, _, (_, rB, TB, PB, hB, pB) = run(dict(path="describe", temp={"min_temperature": 20.0, "comfort_temp_night": 20.0}))
dayA = (hA >= 7) & (hA < 22)
bA = oc(cA).get_temp_bounds(12.0), oc(cA).get_temp_bounds(2.0)
bB = oc(cB).get_temp_bounds(12.0), oc(cB).get_temp_bounds(2.0)
rec("temperature.min_temperature",
    bA[0][0] == 19.0 and bA[1][0] == 18.5 and bB[0][0] == 20.0 and bB[1][0] == 19.5
    and TA[dayA].min() >= 19.0 - 0.01 and TB[dayA].min() >= 20.0 - 0.01 and PB.sum() > PA.sum(),
    bound_day_night_19=bA, bound_day_night_20=bB, plan_day_min_19=round(float(TA[dayA].min()), 3),
    plan_day_min_20=round(float(TB[dayA].min()), 3), kWh_19=round(PA.sum() / 4, 2), kWh_20=round(PB.sum() / 4, 2))

RADQ = {"lower_floor_emitter": "radiators"}
cM1, _, _, (_, _, TM1, *_r) = run(dict(path="describe", quest=RADQ, temp={"max_temperature": 21.5}), {"price_kind": "neg", "neg": -0.5})
cM2, _, _, (_, _, TM2, *_r) = run(dict(path="describe", quest=RADQ, temp={"max_temperature": 23.0}), {"price_kind": "neg", "neg": -0.5})
rec("temperature.max_temperature", oc(cM1).max_temp == 21.5 and TM1.max() <= 21.5 + 0.01 and TM2.max() > TM1.max(),
    plan_max_at_21_5=round(float(TM1.max()), 3), plan_max_at_23=round(float(TM2.max()), 3),
    note="default weights; overshoot at lower comfort_weight is c_ceiling_pricing.py")

CW20 = {"comfort_weight": 20.0}
def day_night(kw, sel):
    c, _, _, (_, r, T, P, h, p) = run(kw, {"price_kind": "flat"}, CW20)
    return c, float(T[sel(h)].mean())
cD1, d1 = day_night(dict(path="describe"), lambda h: (h >= 9) & (h < 22))
cD2, d2 = day_night(dict(path="describe", temp={"comfort_temp_day": 22.0, "max_temperature": 23.0}), lambda h: (h >= 9) & (h < 22))
rec("temperature.comfort_temp_day", oc(cD2).get_comfort_temp(12.0) == 22.0 and d2 - d1 > 0.2,
    plan_day_mean_21=round(d1, 3), plan_day_mean_22=round(d2, 3))
cN1, n1 = day_night(dict(path="describe"), lambda h: (h >= 0) & (h < 6))
cN2, n2 = day_night(dict(path="describe", temp={"comfort_temp_night": 20.5}), lambda h: (h >= 0) & (h < 6))
rec("temperature.comfort_temp_night", oc(cN2).get_comfort_temp(2.0) == 20.5 and n2 - n1 > 0.5,
    plan_night_mean_19_5=round(n1, 3), plan_night_mean_20_5=round(n2, 3))
cS1, s1 = day_night(dict(path="describe"), lambda h: (h >= 4) & (h < 6))
cS2, s2 = day_night(dict(path="describe", temp={"day_start_hour": 4}), lambda h: (h >= 4) & (h < 6))
rec("temperature.day_start_hour", oc(cS2).get_comfort_temp(4.5) == 21.0 and oc(cS1).get_comfort_temp(4.5) == 19.5 and s2 - s1 > 0.3,
    plan_04_06_mean_start7=round(s1, 3), plan_04_06_mean_start4=round(s2, 3))
cE1, x1 = day_night(dict(path="describe"), lambda h: (h >= 22.5))
cE2, x2 = day_night(dict(path="describe", temp={"day_end_hour": 24}), lambda h: (h >= 22.5))
rec("temperature.day_end_hour", oc(cE2).get_comfort_temp(23.5) == 21.0 and oc(cE1).get_comfort_temp(23.5) == 19.5 and x2 - x1 > 0.3,
    plan_2230_24_mean_end22=round(x1, 3), plan_2230_24_mean_end24=round(x2, 3))

# ---- thermal (expert) fields: in force, and the plan moves -------------------
cT, _, oT, (_, rT, TT, PT, hT, pT) = run(dict(path="thermal"))
base_E = PT.sum() / 4
def thermal_cell(item, th, attr, val, check, bkw=None, extra=None):
    c, _, o, (_, r, T, P, h, p) = run(dict(path="thermal", thermal=th), bkw)
    persisted = all(o.get(k) == v for k, v in th.items())
    inforce = getattr(tp(c), attr) == val if attr else True
    ok, nums = check(c, r, T, P, h, p)
    rec(item, persisted and inforce and ok and not tp(c).two_zone_enabled, persisted=int(persisted), in_force=int(inforce), **nums)
thermal_cell("thermal.house_thermal_mass", {"house_thermal_mass": 20.0}, "room_thermal_mass", 20.0,
             lambda c, r, T, P, h, p: (abs(P.sum() / 4 - base_E) > 0.5, {"kWh_C10": round(base_E, 2), "kWh_C20": round(P.sum() / 4, 2)}))
thermal_cell("thermal.house_heat_loss_coefficient", {"house_heat_loss_coefficient": 0.25}, "heat_loss_coefficient", 0.25,
             lambda c, r, T, P, h, p: (P.sum() / 4 > 1.4 * base_E, {"kWh_UA0_15": round(base_E, 2), "kWh_UA0_25": round(P.sum() / 4, 2)}))
thermal_cell("thermal.slab_thermal_mass", {"slab_thermal_mass": 10.0}, "slab_thermal_mass", 10.0,
             lambda c, r, T, P, h, p: (abs(P.sum() / 4 - base_E) > 0.5, {"kWh_slab5": round(base_E, 2), "kWh_slab10": round(P.sum() / 4, 2)}))
thermal_cell("thermal.slab_heat_transfer", {"slab_heat_transfer": 0.3}, "slab_heat_transfer", 0.3,
             lambda c, r, T, P, h, p: (abs(P.sum() / 4 - base_E) > 0.5, {"kWh_k0_8": round(base_E, 2), "kWh_k0_3": round(P.sum() / 4, 2)}))
thermal_cell("thermal.heat_pump_cop_nominal", {"heat_pump_cop_nominal": 5.0}, "cop_nominal", 5.0,
             lambda c, r, T, P, h, p: (P.sum() / 4 < 0.85 * base_E, {"kWh_cop3_5": round(base_E, 2), "kWh_cop5": round(P.sum() / 4, 2)}))
thermal_cell("thermal.heat_pump_max_power", {"heat_pump_max_power": 3.0}, "max_electrical_power", 3.0,
             lambda c, r, T, P, h, p: (P.max() <= 3.0 + 1e-6 and PT.max() > 3.0, {"plan_peak_kW_cap5": round(float(PT.max()), 3), "plan_peak_kW_cap3": round(float(P.max()), 3)}))
def _submin(P, pmin):
    return int(((P > 1e-3) & (P < pmin - 1e-6)).sum())
thermal_cell("thermal.heat_pump_min_power", {"heat_pump_min_power": 2.0}, "min_electrical_power", 2.0,
             lambda c, r, T, P, h, p: (_submin(P, 2.0) > _submin(PT, 1.0), {"sub_min_steps_min1": _submin(PT, 1.0), "sub_min_steps_min2": _submin(P, 2.0),
                                       "space_kWh_min1": round(base_E, 2), "space_kWh_min2": round(P.sum() / 4, 2)}))
cI, _, oI, _ = run(dict(path="thermal", thermal={"optimization_interval": 60}))
rec("thermal.optimization_interval", cT.update_interval.total_seconds() == 1800 and cI.update_interval.total_seconds() == 3600,
    update_interval_s_30=cT.update_interval.total_seconds(), update_interval_s_60=cI.update_interval.total_seconds())
def avgp(kw):
    c, _, o, (_, r, T, P, h, p) = run(kw, {"price_kind": "saw"})
    return float((P * p).sum() / P.sum()), o
a1, _ = avgp(dict(path="thermal"))
a5, o5 = avgp(dict(path="thermal", thermal={"price_weight": 5.0}))
rec("thermal.price_weight", o5["price_weight"] == 5.0 and a5 < a1, avg_paid_price_pw1=round(a1, 4), avg_paid_price_pw5=round(a5, 4))
def rms(kw):
    c, _, o, (_, r, T, P, h, p) = run(kw, {"price_kind": "saw"})
    tgt = np.array([oc(c).get_comfort_temp(t.hour + t.minute / 60, t) for t in r.timestamps])
    return float(np.sqrt(np.mean((T - tgt) ** 2))), o
q1, _ = rms(dict(path="thermal", thermal={"comfort_weight": 1.0}))
q5, _ = rms(dict(path="thermal"))
q20, o20 = rms(dict(path="thermal", thermal={"comfort_weight": 20.0}))
rec("thermal.comfort_weight", o20["comfort_weight"] == 20.0 and q1 > q5 > q20,
    rms_dev_from_comfort_cw1=round(q1, 3), cw5=round(q5, 3), cw20=round(q20, 3))

# ---- building_describe fields: derived physics move as documented ------------
def derived(quest, seed=None):
    data, options = W(path="describe", quest=quest, seed=seed)
    _h, _e, c = rig.build(data, options)
    p = tp(c)
    return p, options
pb, ob = derived({})
pm, om = derived({"building_structure": "masonry"})
rec("building_describe.building_structure", om["building_structure"] == "masonry"
    and pm.room_thermal_mass + pm.slab_thermal_mass > pb.room_thermal_mass + pb.slab_thermal_mass,
    mass_timber_slab=round(pb.room_thermal_mass + pb.slab_thermal_mass, 3), mass_masonry=round(pm.room_thermal_mass + pm.slab_thermal_mass, 3))
pe, _ = derived({"building_era": "post_2005"})
pe2, _ = derived({"building_era": "pre_1960"})
rec("building_describe.building_era", pe.heat_loss_coefficient < pb.heat_loss_coefficient < pe2.heat_loss_coefficient,
    UA_pre1960=pe2.heat_loss_coefficient, UA_1980_2005=pb.heat_loss_coefficient, UA_post2005=pe.heat_loss_coefficient)
pc, _ = derived({"building_foundation": "crawlspace"})
ph, _ = derived({"building_foundation": "heated_basement"})
rec("building_describe.building_foundation",
    pc.heat_loss_coefficient > pb.heat_loss_coefficient and ph.heat_loss_coefficient > pb.heat_loss_coefficient
    and ph.room_thermal_mass + ph.slab_thermal_mass > pb.room_thermal_mass + pb.slab_thermal_mass,
    UA_none=pb.heat_loss_coefficient, UA_crawl=pc.heat_loss_coefficient, UA_basement=ph.heat_loss_coefficient,
    mass_none=round(pb.room_thermal_mass + pb.slab_thermal_mass, 3), mass_basement=round(ph.room_thermal_mass + ph.slab_thermal_mass, 3))
pa, _ = derived({"heated_area_m2": 280.0})
ratios = [round(getattr(pa, a) / getattr(pb, a), 3) for a in ("room_thermal_mass", "heat_loss_coefficient", "slab_thermal_mass", "slab_heat_transfer")]
rec("building_describe.heated_area_m2", all(abs(x - 2.0) < 0.05 for x in ratios), ratio_280_over_140=ratios)
pu, _ = derived({"upper_floor_emitter": "floor"})
same1z = all(getattr(pu, a) == getattr(pb, a) for a in ("room_thermal_mass", "heat_loss_coefficient", "slab_thermal_mass", "slab_heat_transfer", "radiator_power_fraction"))
TZ = {const.CONF_TWO_ZONE_MODE: const.TWO_ZONE_MODE_ON}
pr2, _ = derived({}, TZ)
pf2, _ = derived({"upper_floor_emitter": "floor"}, TZ)
rec("building_describe.upper_floor_emitter", same1z and pr2.two_zone_enabled
    and pf2.upper_floor_thermal_mass > pr2.upper_floor_thermal_mass and pf2.radiator_power_fraction < pr2.radiator_power_fraction,
    one_zone_unchanged=int(same1z), two_zone_upper_mass_rad=pr2.upper_floor_thermal_mass, two_zone_upper_mass_floor=pf2.upper_floor_thermal_mass,
    rad_fraction_rad=pr2.radiator_power_fraction, rad_fraction_floor=pf2.radiator_power_fraction)
pl, _ = derived({"lower_floor_emitter": "radiators"})
rec("building_describe.lower_floor_emitter", pb.slab_thermal_mass > 10 * pl.slab_thermal_mass,
    store_kWh_per_K_floor=pb.slab_thermal_mass, store_kWh_per_K_radiators=pl.slab_thermal_mass)

# ---- building_extras fields ----------------------------------------------------
cX, _, oX, (_, rX, TX, PX, hX, pX) = run(dict(path="describe"))
bE = PX.sum() / 4
def extras_cell(item, ex, attr, val, check):
    c, _, o, (_, r, T, P, h, p) = run(dict(path="describe", extras=ex))
    persisted = all(o.get(k) == v for k, v in ex.items())
    ok, nums = check(r, P)
    rec(item, persisted and getattr(tp(c), attr) == val and ok, persisted=int(persisted), **nums)
extras_cell("building_extras.heat_pump_cop_nominal", {"heat_pump_cop_nominal": 5.0}, "cop_nominal", 5.0,
            lambda r, P: (P.sum() / 4 < 0.85 * bE, {"kWh_cop3_5": round(bE, 2), "kWh_cop5": round(P.sum() / 4, 2)}))
extras_cell("building_extras.heat_pump_max_power", {"heat_pump_max_power": 3.0}, "max_electrical_power", 3.0,
            lambda r, P: (P.max() <= 3.0 + 1e-6 and PX.max() > 3.0, {"plan_peak_cap5": round(float(PX.max()), 3), "plan_peak_cap3": round(float(P.max()), 3)}))
def _dhw_cost(pmin):
    c, _, o, (_, r, T, P, h, p) = run(dict(path="describe", extras={"heat_pump_min_power": pmin}, dhw={"dhw_enabled": True}))
    return round(r.predicted_cost, 3), getattr(tp(c), "min_electrical_power")
d1c, _ = _dhw_cost(1.0)
d2c, d2p = _dhw_cost(2.0)
extras_cell("building_extras.heat_pump_min_power", {"heat_pump_min_power": 2.0}, "min_electrical_power", 2.0,
            lambda r, P: (d2p == 2.0 and d1c != d2c, {"space_cost_min1": round(rX.predicted_cost, 3), "space_cost_min2": round(r.predicted_cost, 3),
                                                       "with_dhw_cost_min1": d1c, "with_dhw_cost_min2": d2c}))

# ---- weather_sensitivity --------------------------------------------------------
def kwh(weather, bkw):
    c, _, o, (_, r, T, P, h, p) = run(dict(path="describe", weather=weather), bkw)
    return P.sum() / 4, o
w0a, ow = kwh({"wind_sensitivity_factor": 0.0}, {"wind": 0.0})
w0b, _ = kwh({"wind_sensitivity_factor": 0.0}, {"wind": 5.0})
w3, _ = kwh({"wind_sensitivity_factor": 0.03}, {"wind": 5.0})
w30, o30 = kwh({"wind_sensitivity_factor": 0.3}, {"wind": 5.0})
rec("weather_sensitivity.wind_sensitivity_factor", o30.get("wind_sensitivity_factor") == 0.3 and abs(w0a - w0b) < 1e-6 and w30 > w3 > w0b,
    kWh_f0_calm=round(w0a, 2), kWh_f0_wind5=round(w0b, 2), kWh_f0_03_wind5=round(w3, 2), kWh_f0_3_wind5=round(w30, 2))
r1a, _ = kwh({"rain_heat_loss_multiplier": 1.0}, {"rain": 0.0})
r1b, _ = kwh({"rain_heat_loss_multiplier": 1.0}, {"rain": 2.0})
r15, o15 = kwh({"rain_heat_loss_multiplier": 1.5}, {"rain": 2.0})
r115, _ = kwh({"rain_heat_loss_multiplier": 1.15}, {"rain": 2.0})
rec("weather_sensitivity.rain_heat_loss_multiplier", o15.get("rain_heat_loss_multiplier") == 1.5 and abs(r1a - r1b) < 1e-6 and r15 > r115 > r1b,
    kWh_m1_dry=round(r1a, 2), kWh_m1_rain=round(r1b, 2), kWh_m1_15_rain=round(r115, 2), kWh_m1_5_rain=round(r15, 2))

# ---- restart and reconfigure keep every slice-C key ----------------------------
KEYS = list(rig.TEMP) + list(rig.THERMAL) + list(rig.QUEST) + list(rig.WEATHER)
dT, oT2 = W(path="thermal", weather={"wind_sensitivity_factor": 0.07, "rain_heat_loss_multiplier": 1.3},
            temp={"target_temperature": 21.5, "min_temperature": 18.5, "max_temperature": 24.0, "comfort_temp_day": 21.5,
                  "comfort_temp_night": 19.0, "day_start_hour": 6, "day_end_hour": 23},
            thermal={"house_thermal_mass": 12.0, "price_weight": 2.0, "comfort_weight": 7.0, "optimization_interval": 45})
_h, _e, ca = rig.build(dT, oT2)
_h, _e, cb = rig.build(dict(dT), dict(oT2))
same = (vars(oc(ca)) == vars(oc(cb))) and (tp(ca) == tp(cb)) and ca.update_interval == cb.update_interval
rec("restart.same_entry_same_config", same, update_interval_s=ca.update_interval.total_seconds())
async def _reconf():
    hass = FakeHass()
    entry = FakeEntry(data=dict(dT), options=dict(oT2), entry_id="e1", unique_id=config_flow.entry_identity({**dT, **oT2}))
    hass.config_entries.entries.append(entry)
    flow = config_flow.HeatPumpOptimizerConfigFlow(); flow.hass = hass
    flow.context = {"source": "reconfigure", "entry_id": "e1"}
    async def _ok(*_a, **_k):
        return "ok"
    with mock.patch.object(config_flow, "validate_tibber_token", _ok):
        await flow.async_step_reconfigure(None)
        creds = {k: {**dT, **oT2}[k] for k in ("name", const.CONF_TIBBER_TOKEN, const.CONF_WEATHER_ENTITY)}
        r = await flow.async_step_user(creds)
        if r.get("step_id") == "user_sensors":
            r = await flow.async_step_user_sensors({k: {**dT, **oT2}[k] for k in (const.CONF_HEAT_PUMP_SWITCH_ENTITY, const.CONF_INDOOR_TEMP_ENTITY, const.CONF_OUTDOOR_TEMP_ENTITY)})
    eff = {**entry.data, **entry.options}
    before = {**dT, **oT2}
    lost = [k for k in KEYS if k in before and eff.get(k) != before[k]]
    return r, lost
rr, lost = asyncio.run(_reconf())
rec("reconfigure.keeps_slice_keys", rr.get("reason") == "reconfigure_successful" and not lost, result=rr.get("reason"), lost=lost)

items = [k for k in OK if not k.startswith(("restart", "reconfigure"))]
print(f"RESULT items_ok={sum(OK[k] for k in items)}/{len(items)} count")
print(f"RESULT extra_checks_ok={sum(v for k, v in OK.items() if k not in items)}/{len(OK) - len(items)} count")
rig.footer(t0p, t0t)
