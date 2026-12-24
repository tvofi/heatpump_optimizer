"""D6-s11 list D: hot water, tank, pumps, comfort, away, boost and schedule service sentences (nb) against production.

Command (from the export root):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s11/probes_d.py [probe ...]
Expected: true claims HOLDS, false claims FAILS, 0 ERROR lines.
Baseline: 3b7bae2f. Machine: 4-CPU Linux container.
"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); from probe_lib import probe, main

import asyncio, inspect
from datetime import date, datetime, timedelta, timezone
from types import SimpleNamespace as NS
import numpy as np

from homeassistant.config_entries import ConfigEntryState
from heatpump_optimizer import away, boost, comfort_band, const, dhw_schedule as ds, pump_schedule, services
from heatpump_optimizer import config_flow as cf
from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
from heatpump_optimizer.thermal_model import (ThermalModel, ThermalParameters, ThermalState,
                                              dhw_enabled_from_config, dhw_mixed_litres, mold_safe_room_floor)
from profiles import solve_inputs

UTC = timezone.utc
START = datetime(2026, 1, 6, 0, tzinfo=UTC)          # a Tuesday
N = 96


def run(cfg=None, ocfg=None, prices=None, room=21.0, dhw=48.0, out=-5.0, solar=0.0, since=10.0, ceiling=None):
    p = ThermalParameters.from_config(cfg or {})
    if ceiling is not None:
        p.dhw_legionella_price_ceiling = ceiling
    o = dict(target_temp=21.0, min_temp=19.0, max_temp=23.0, comfort_temp_day=21.0, comfort_temp_night=21.0)
    o.update(ocfg or {})
    opt = HeatPumpOptimizer(ThermalModel(p), OptimizationConfig(horizon_hours=24, time_step_minutes=15, **o))
    st = ThermalState(room_temperature=room, slab_temperature=room + 1, outdoor_temperature=out,
                      dhw_temperature=dhw, dhw_hours_since_legionella=since, buffer_tank_temperature=35.0)
    pr = np.full(N, 1.0) if prices is None else np.asarray(prices, float)
    return opt.optimize(inputs=solve_inputs(
        initial_state=st, prices=pr, outdoor_temps=np.full(N, float(out)), wind_speeds=np.zeros(N),
        precipitation=np.zeros(N), solar_radiation=np.full(N, float(solar)), start_time=START))


DAYNIGHT = [2.0 if 6 <= i // 4 < 22 else 0.5 for i in range(N)]


def cost(r):
    return float(r.predicted_cost)


def rows():
    return {r.key: r for r in cf._OPTION_FIELDS}


def domains(key):
    cfg = rows()[key].widget.config
    d = cfg.get("domain") or [f.get("domain") for f in cfg.get("filter", [])]
    out = []
    for x in ([d] if isinstance(d, str) else d):
        out += x if isinstance(x, list) else [x]
    return out


# ---------------------------------------------------------------- comfort band

@probe
def target_is_thermostat():
    from heatpump_optimizer import climate, coordinator as co
    C = climate.HeatPumpOptimizerClimate
    fake = object.__new__(C)
    fake.coordinator = NS(target_temperature=20.5)
    ok = C.native_target_temperature.fget(fake) == 20.5 and "async_set_target_temperature" in inspect.getsource(C.async_set_temperature)
    return ok, "source: climate reads coordinator.target_temperature and writes async_set_target_temperature"


@probe
def plan_aims_day_night():
    kw = dict(comfort_temp_day=21.0, comfort_temp_night=19.5, min_temp=18.0)
    a = OptimizationConfig(target_temp=19.0, **kw)
    b = OptimizationConfig(target_temp=23.0, **kw)
    got = [(a.get_comfort_temp(h), b.get_comfort_temp(h)) for h in (12, 2)]
    return got == [(21.0, 21.0), (19.5, 19.5)], f"comfort targets (target 19 vs 23) day/night={got}"


@probe
def target_inside_band():
    v = [x.code for x in comfort_band.violations({"target_temperature": 18.0, "min_temperature": 19.0}, {})]
    w = [x.code for x in comfort_band.violations({"target_temperature": 25.0, "max_temperature": 23.0}, {})]
    return "min_above_target" in v and "max_below_target" in w, f"{v} {w}"


@probe
def night_floor_half_k():
    c = OptimizationConfig(min_temp=19.0)
    d, n = c.get_temp_bounds(12)[0], c.get_temp_bounds(2)[0]
    return d == 19.0 and n == 18.5, f"floor day={d} night={n}"


@probe
def economy_never_below_15():
    th = NS(dhw_min_temp=45.0, dhw_idle_min_temp=20.0)
    out = []
    for mt in (19.0, 16.0, 14.0):
        oc = OptimizationConfig(min_temp=mt)
        bands, _ = away.solve_bands(oc, th, None, (const.ECONOMY_MIN_TEMP_WIDENING,))
        c = OptimizationConfig(min_temp=bands["min_temp"])
        out.append((mt, c.get_temp_bounds(12)[0], c.get_temp_bounds(2)[0]))
    ok = (const.ECONOMY_MIN_TEMP_WIDENING == 1.5 and const.OPEN_WINDOW_RELAX_C == 1.0
          and all(n >= 15.0 and d <= mt for mt, d, n in out))
    return ok, f"(configured min, economy day floor, night floor)={out}; selector min={cf.option_range('min_temperature')}"


def _floor_and_save():
    p = ThermalParameters.from_config({})
    opt = HeatPumpOptimizer(ThermalModel(p), OptimizationConfig(min_temp=19.0))
    z = np.zeros(2)
    pen = lambda room: opt._comfort_terms(np.array([21.0, room]), z, z, np.array([21.0]),
                                          np.array([19.0]), np.array([23.0]), np.array([2.0]))[0]
    saved_kwh = p.heat_loss_coefficient * 1.0 * 0.25 / 2.5
    return opt, pen, saved_kwh


@probe
def floor_priced_not_hard():
    opt, pen, saved = _floor_and_save()
    breakeven = pen(18.0) / saved
    cold = run(room=17.0, prices=np.full(N, 1.0))
    hi = run(prices=np.full(N, 30.0))
    low = float(min(hi.room_temp_trajectory))
    ok = np.isfinite(cold.objective_value) and breakeven > 100 and low > 18.7
    return ok, f"cold-start solve status={cold.status}; 1K step breach={pen(18.0):.1f} vs {saved:.4f} kWh saved -> break-even {breakeven:.0f}/kWh; min room at price 30={low:.2f} floor 19"


@probe
def max_priced_like_min():
    opt, pen, _ = _floor_and_save()
    under = [pen(19.0 - d) for d in (0.1, 0.5, 1.0)]
    over = [pen(23.0 + d) for d in (0.1, 0.5, 1.0)]
    return np.allclose(under, over), f"penalty 0.1/0.5/1 K below min={np.round(under,2).tolist()} above max={np.round(over,2).tolist()}"


@probe
def wider_gap_saves():
    a = cost(run(ocfg=dict(min_temp=20.5), prices=DAYNIGHT))
    b = cost(run(ocfg=dict(min_temp=17.0), prices=DAYNIGHT))
    return b < a, f"cost min20.5={a:.2f} min17={b:.2f}"


@probe
def max_is_preheat_limit():
    early = [0.05] * 24 + [3.0] * 72
    r = run(ocfg=dict(max_temp=22.0), prices=early)
    flat = run()
    hi, mean = float(max(r.room_temp_trajectory)), float(np.mean(flat.room_temp_trajectory))
    return hi > 21.3 and hi < 22.3 and mean < 21.3, f"peak with cheap night={hi:.2f} (max 22); flat-price mean={mean:.2f} (target 21)"


@probe
def free_heat_exceeds_max():
    r = run(ocfg=dict(max_temp=22.0), room=21.8, out=18.0, solar=700.0)
    hi = float(max(r.room_temp_trajectory))
    return hi > 22.0, f"peak room with sun={hi:.2f}, max 22, space kW sum={float(np.sum(r.power_schedule)):.2f}"


@probe
def day_night_hours():
    c = OptimizationConfig(comfort_temp_day=21.0, comfort_temp_night=19.0, day_start_hour=7, day_end_hour=22)
    got = [c.get_comfort_temp(h) for h in (6.75, 7, 21.75, 22)]
    return got == [19.0, 21.0, 21.0, 19.0], f"6.75/7/21.75/22 -> {got}"


@probe
def night_lower_saves():
    a = cost(run(ocfg=dict(comfort_temp_night=21.0, min_temp=17.0)))
    b = cost(run(ocfg=dict(comfort_temp_night=19.0, min_temp=17.0)))
    return b < a, f"cost night21={a:.2f} night19={b:.2f}"


SAT = datetime(2026, 1, 10, 12, tzinfo=UTC)
TUE = datetime(2026, 1, 6, 12, tzinfo=UTC)


@probe
def weekend_profile():
    base = dict(comfort_temp_day=21.0, comfort_temp_night=19.0, day_start_hour=7, day_end_hour=22)
    unset = OptimizationConfig(**base)
    setc = OptimizationConfig(**base, comfort_temp_day_weekend=22.0, comfort_temp_night_weekend=18.0,
                              day_start_hour_weekend=9, day_end_hour_weekend=23)
    a = [unset.get_comfort_temp(h, when=SAT) for h in (12, 2)]
    b = [setc.get_comfort_temp(h, when=SAT) for h in (12, 2, 8, 22.5)]
    c = setc.get_comfort_temp(12, when=TUE)
    return a == [21.0, 19.0] and b == [22.0, 18.0, 18.0, 22.0] and c == 21.0, f"unset={a} set sat 12/2/8/22.5={b} tue={c}"


@probe
def holiday_profile():
    c = OptimizationConfig(comfort_temp_day=21.0, comfort_temp_night=19.0, comfort_temp_day_weekend=22.0,
                           holiday_comfort_day=20.0, holiday_comfort_night=17.0, holiday_day_start_hour=9,
                           holiday_day_end_hour=23, holiday_dates=frozenset({SAT.date()}))
    got = [c.get_comfort_temp(h, when=SAT) for h in (12, 2, 8, 22.5)]
    w = ds.windows_in_force(ThermalParameters.from_config({"holiday_dhw_windows": "09:00-10:00"}), None, SAT, {SAT.date()})
    return got == [20.0, 17.0, 17.0, 20.0] and w == [(9.0, 10.0)], f"holiday Sat 12/2/8/22.5={got} dhw={w}"


@probe
def away_beats_holiday():
    c = OptimizationConfig(holiday_comfort_day=22.0, holiday_comfort_night=20.0)
    st = away.AwayState(active=True, target_temperature=16.0)
    bands, _ = away.solve_bands(c, NS(dhw_min_temp=45.0, dhw_idle_min_temp=20.0), st)
    got = (bands["holiday_comfort_day"], bands["holiday_comfort_night"])
    return got == (16.0, 16.0), f"holiday comfort while away={got}"


# ---------------------------------------------------------------- mold guard

def _mold(rh, enabled=True, target=21.0, comfort_night=None, room=21.0):
    from heatpump_optimizer import coordinator as co
    fake = NS(_config=NS(mold_guard_enabled=enabled, thermal_bridge_frsi=0.75, target_temperature=target),
              _current_state=NS(room_temperature=room), _indoor_humidity_value=lambda: rh)
    fake._ctx = fake
    return co.HeatPumpOptimizerCoordinator._mold_floor_series(fake, np.array([-20.0, 0.0]))


@probe
def mold_needs_humidity():
    a, b = _mold(None), _mold(60.0)
    return a is None and b is not None and domains("indoor_humidity_entity") == ["sensor"], f"no rh -> {a}; rh60 -> {b}; domain={domains('indoor_humidity_entity')}"


@probe
def mold_80_percent():
    from heatpump_optimizer.thermal_model import saturation_vapor_pressure as svp
    t = mold_safe_room_floor(21.0, 55.0, -5.0, 0.75, const.MOLD_SURFACE_RH_LIMIT)
    surf = -5.0 + 0.75 * (t + 5.0)
    rh = 0.55 * svp(21.0) / svp(surf)
    return const.MOLD_SURFACE_RH_LIMIT == 0.8 and abs(rh - 0.8) < 0.01 and surf < 21, f"at floor {t:.2f} surface {surf:.2f} rh={rh:.3f}"


@probe
def mold_floor_used_and_capped():
    f = _mold(80.0)
    cap = float(max(f))
    g = _mold(45.0)
    return cap <= 21.0 and g[0] > g[1], f"rh80 floors={f.tolist()} (target 21); rh45 floors -20C/0C={np.round(g,2).tolist()}"


@probe
def mold_breach_sensor():
    from heatpump_optimizer import binary_sensor as bs
    out = []
    for room in (18.0, 19.6):
        s = object.__new__(bs.MoldFloorBreachBinarySensor)
        s.coordinator = NS(effective_config=NS(mold_floor_breach_margin=0.5),
                           mold_floor_series=lambda o: np.array([20.0]))
        data = {"reading_ok": {"upper_floor_temperature": True}, "two_zone_enabled": False,
                "indoor_temperature": room, "heat_pump_signals": {"space_blocked": True}}
        s._data = lambda d=data: d
        s._plan_outdoor_now = lambda d: -5.0
        out.append(s.is_on)
    return out == [True, False], f"floor 20 margin 0.5: room 18 -> {out[0]}, 19.6 -> {out[1]}"


@probe
def mold_frsi_formula():
    t_out, frsi = -10.0, 0.75
    a = mold_safe_room_floor(21.0, 50.0, t_out, 0.6)
    b = mold_safe_room_floor(21.0, 50.0, t_out, 0.75)
    c = mold_safe_room_floor(21.0, 50.0, t_out, 0.9)
    sa, sb = t_out + 0.6 * (a - t_out), t_out + frsi * (b - t_out)
    return a > b > c and abs(sa - sb) < 1e-6, f"floors fRsi .6/.75/.9={a:.2f}/{b:.2f}/{c:.2f}; same surface {sa:.2f}={sb:.2f}"


# ---------------------------------------------------------------- hot water schedule

WIN = {"dhw_enabled": True, "dhw_windows": "17:00-22:00"}


@probe
def dhw_cheapest_before():
    prices = [0.3 if 2 <= i // 4 < 5 else 2.0 for i in range(N)]
    r = run(WIN, prices=prices, dhw=30.0)
    ps = np.array(r.dhw_power_schedule)
    cheap, rest = float(ps[8:20].sum()) / 4, float(ps[:68].sum()) / 4
    at17 = float(r.dhw_temp_trajectory[68])
    return cheap > 0.6 * rest and at17 >= 44.5, f"DHW kWh before 17:00={rest:.2f}, of which in cheap 02-05={cheap:.2f}; tank at 17:00={at17:.1f}"


@probe
def dhw_cools_outside():
    r = run(WIN, dhw=45.0)
    t = np.array(r.dhw_temp_trajectory)
    return float(t[:40].min()) < 45.0 and float(t[68]) >= 44.5, f"tank min 00-10={t[:40].min():.1f}, at 17:00={t[68]:.1f} (min 45)"


@probe
def dhw_off_all_day():
    p = ThermalParameters.from_config({"dhw_enabled": True, "dhw_schedule_enabled": False, "dhw_windows": "17:00-22:00"})
    on = run(WIN, prices=DAYNIGHT)
    off = run(dict(WIN, dhw_schedule_enabled=False), prices=DAYNIGHT)
    a, b = float(on.dhw_heating_cost), float(off.dhw_heating_cost)
    tmin = float(min(off.dhw_temp_trajectory))
    return p.dhw_demand_windows == [(0.0, 24.0)] and b > a * 1.1 and tmin > 43.5, f"off windows={p.dhw_demand_windows} cost on={a:.2f} off={b:.2f} off tank min={tmin:.1f}"


@probe
def dhw_day_selectors():
    a = ds.parse_weekly_windows("weekdays 06:00-08:30, weekend 08:00-09:30")
    b = ds.parse_weekly_windows("Mo 05:30-07:00, Tu-Fr 06:00-08:00, Sa,Su 08:00-09:30")
    c = ds.parse_weekly_windows("06:00-08:30, 17:00-22:00")
    ok = (a[0] == a[4] == [(6.0, 8.5)] and a[5] == [(8.0, 9.5)] and b[0] == [(5.5, 7.0)]
          and b[1] == b[4] == [(6.0, 8.0)] and b[5] == b[6] == [(8.0, 9.5)] and c is None)
    p = ThermalParameters.from_config({"dhw_windows": "06:00-08:30, 17:00-22:00"})
    every = {tuple(ds.windows_in_force(p, None, START + timedelta(days=d))) for d in range(7)}
    return ok and len(every) == 1, f"weekly ok={ok}; no selector windows per day={every}"


@probe
def dhw_min_is_window_floor():
    p = ThermalParameters.from_config(WIN)
    r = run(dict(WIN, dhw_min_temperature=48), dhw=30.0)
    t = np.array(r.dhw_temp_trajectory)
    return float(t[68]) >= 47.5, f"min 48: tank at window start 17:00={t[68]:.1f}"


@probe
def dhw_idle_floor():
    ra = run(dict(WIN, dhw_idle_min_temperature=44, dhw_legionella_enabled=False), dhw=44.0)
    rb = run(dict(WIN, dhw_idle_min_temperature=20, dhw_legionella_enabled=False), dhw=44.0)
    x, y = float(ra.dhw_heating_cost), float(rb.dhw_heating_cost)
    lo = float(min(ra.dhw_temp_trajectory))
    return y < x and lo >= 43.5, f"idle44 cost={x:.2f} min={lo:.1f}; idle20 cost={y:.2f}"


@probe
def dhw_idle_default_room():
    p = ThermalParameters.from_config(WIN)
    return (const.DEFAULT_DHW_IDLE_MIN_TEMP == 20.0 == p.tank_room_temp), f"idle default={const.DEFAULT_DHW_IDLE_MIN_TEMP} tank room={p.tank_room_temp}"


@probe
def dhw_setpoint_limit():
    r = run(dict(WIN, dhw_setpoint=55, dhw_min_temperature=45, dhw_legionella_enabled=False), dhw=30.0)
    hi = float(max(r.dhw_temp_trajectory))
    at = float(r.dhw_temp_trajectory[68])
    return hi <= 55.5 and 45 - 0.5 <= at < 55, f"flat price: peak={hi:.1f} (limit 55), at window start={at:.1f} (min 45)"


@probe
def legionella_above_limit():
    r = run(dict(WIN, dhw_setpoint=52, dhw_legionella_temperature=60), dhw=45.0, since=24 * 7)
    hi = float(max(r.dhw_temp_trajectory))
    return hi > 52.5, f"due cycle: peak={hi:.1f} with limit 52"


@probe
def bigger_tank_more_store():
    a = ThermalParameters.from_config(dict(WIN, dhw_tank_volume=150)).dhw_store.capacity_kwh_per_c
    b = ThermalParameters.from_config(dict(WIN, dhw_tank_volume=400)).dhw_store.capacity_kwh_per_c
    return b > a, f"capacity 150L={a:.3f} 400L={b:.3f} kWh/K"


@probe
def daily_use_drives_storage():
    got = []
    for litres in (50, 400):
        r = run(dict(WIN, dhw_setpoint=65, dhw_daily_consumption=litres, dhw_legionella_enabled=False), dhw=30.0)
        got.append(round(float(r.dhw_temp_trajectory[68]), 1))
    return got[1] > got[0] + 2, f"tank at window start 50L/d and 400L/d={got}"


@probe
def cooling_reference_and_learn():
    from heatpump_optimizer.dhw_learning import StandbyCooling
    p = ThermalParameters.from_config(WIN)
    got = {}

    async def save():
        return None

    s = StandbyCooling(lambda: p, lambda **kw: got.update(kw), save)
    r0 = s.rate
    async def go():
        t = 50.0
        for _ in range(20):
            await s.async_learn(t, t - 1.2, 1.0)
    asyncio.run(go())
    ok = (const.DHW_COOLING_REFERENCE_TANK_TEMP == 45 and const.DHW_COOLING_REFERENCE_AMBIENT_TEMP == 20
          and s.rate > r0 and got.get("dhw_cooling_rate") == s.rate)
    return ok, f"ref 45/20; rate {r0} -> {s.rate:.3f} published {got}"


@probe
def low_loss_charges_ahead():
    prices = [0.3 if i // 4 < 3 else 2.0 for i in range(N)]
    out = []
    for rate in (0.1, 2.0):
        r = run(dict(WIN, dhw_cooling_rate=rate), prices=prices, dhw=30.0)
        ps = np.array(r.dhw_power_schedule)
        out.append(float(ps[:12].sum()) / max(float(ps[:68].sum()), 1e-9))
    return out[0] > out[1], f"share of pre-17h DHW energy bought 00-03: rate0.1={out[0]:.2f} rate2.0={out[1]:.2f}"


@probe
def legionella_periodic():
    r = run(dict(WIN, dhw_legionella_temperature=62), dhw=45.0, since=24 * 7)
    q = run(dict(WIN, dhw_legionella_temperature=62, dhw_legionella_enabled=False), dhw=45.0, since=24 * 7)
    a, b = float(max(r.dhw_temp_trajectory)), float(max(q.dhw_temp_trajectory))
    return 61 <= a and b < 57 and const.DEFAULT_DHW_LEGIONELLA_INTERVAL_DAYS == 7, f"due cycle peak={a:.1f} (62); disabled peak={b:.1f}"


@probe
def legionella_cheapest_before_deadline():
    prices = [0.3 if 3 <= i // 4 < 5 else 2.0 for i in range(N)]
    r = run(WIN, prices=prices, dhw=45.0, since=24 * 7 - 12)
    h = (r.predictive_info or {}).get("dhw_legionella_step_hour")
    return h is not None and 3 <= float(h) < 5, f"deadline in 12 h, cheap 03-05: cycle placed at hour {h}"


@probe
def elastic_day_or_two():
    res = {}
    for interval in (7, 14, 30):
        cfg = dict(WIN, dhw_elastic_legionella_enabled=True, dhw_legionella_interval_days=interval)
        r = run(cfg, dhw=45.0, since=24 * 5 + 2, ceiling=100.0)
        res[interval] = (bool((r.predictive_info or {}).get("dhw_legionella_due")), interval - 5)
    early = max(v[1] for v in res.values() if v[0])
    return early <= 2, f"cheap price, 5.1 days since last: interval->(cycle planned, days early)={res}; interval range={cf.option_range('dhw_legionella_interval_days')}"


@probe
def elastic_deadline_and_min():
    a = run(dict(WIN, dhw_elastic_legionella_enabled=True), dhw=45.0, since=24 * 7 - 6, ceiling=0.001)
    b = run(dict(WIN, dhw_elastic_legionella_enabled=True, dhw_legionella_min_interval_days=5), dhw=45.0, since=24 * 3, ceiling=100.0)
    c = run(dict(WIN, dhw_elastic_legionella_enabled=True, dhw_legionella_min_interval_days=14), dhw=45.0, since=24 * 7 - 6, ceiling=100.0)
    d = run(dict(WIN, dhw_elastic_legionella_enabled=False, dhw_legionella_min_interval_days=1), dhw=45.0, since=24 * 4, ceiling=100.0)
    got = [bool((x.predictive_info or {}).get("dhw_legionella_due")) for x in (a, b, c, d)]
    return got == [True, False, True, False], f"deadline/early<min/min>interval/option off due={got}"


def _guard(free, temps_minutes):
    from heatpump_optimizer import legionella as lg
    g = object.__new__(lg.LegionellaGuard)
    clock = [START]

    async def none():
        return None

    g.store = NS(async_wait_for_read=none)
    g._params = lambda: NS(dhw_legionella_temp=60.0)
    g._config = {"dhw_free_disinfection_enabled": free}
    g.hold_minutes, g.hold_last, g.last_cycle = 0.0, None, None
    g.attempt = g.attempt_peak = None
    g.clear_unreachable_issue = g.clear_unverified_issue = g.check_overdue = lambda: None
    g.async_save = none
    real = lg.dt_util.now
    credited = []
    try:
        for temp, minute in temps_minutes:
            lg.dt_util.now = lambda m=minute: START + timedelta(minutes=m)
            asyncio.run(lg.LegionellaGuard.async_track(g, temp))
            credited.append(g.last_cycle is not None)
    finally:
        lg.dt_util.now = real
    return credited


@probe
def free_disinfection_credit():
    off = _guard(False, [(60.0, 0)])
    on = _guard(True, [(60.0, 0), (60.0, 10), (60.0, 19), (60.0, 20)])
    return off == [True] and on == [False, False, False, True] and const.DHW_LEGIONELLA_HOLD_MINUTES == 20, f"off={off} on@0/10/19/20={on}"


@probe
def disinfect_switch_rules():
    from heatpump_optimizer.disinfection import DisinfectionSwitch
    from heatpump_optimizer import const as c

    def mk(mode, state):
        states = {"switch.x": state}
        calls = []

        async def svc(domain, service, data, blocking=False):
            calls.append(service)
            states[data["entity_id"]] = "on" if service == "turn_on" else "off"

        s = DisinfectionSwitch({c.CONF_DHW_DISINFECTION_SWITCH_ENTITY: "switch.x", c.CONF_DHW_DISINFECTION_MODE: mode}, svc, states.get)
        return s, states, calls

    async def go():
        reader = lambda states: NS(read_bool=lambda *a, entity_id, **k: NS(ok=True, flag=states[entity_id] == "on", problem=None))
        out = []
        for mode, state, blocked in (("observe", "off", False), ("control", "off", False), ("control", "on", False), ("control", "off", True)):
            s, states, calls = mk(mode, state)
            s.observe(reader(states))
            await s.turn_on(dhw_blocked=blocked)
            s.end_boost()
            s.observe(reader(states))
            await s.release(START)
            out.append(list(calls))
        return out

    got = asyncio.run(go())
    return got == [[], ["turn_on", "turn_off"], [], []], f"observe/control/already-on/mode-blocked calls={got}"


@probe
def disinfect_needs_switch():
    o = object.__new__(cf.HeatPumpOptimizerOptionsFlow)
    e = asyncio.run(cf.HeatPumpOptimizerOptionsFlow._disinfection_errors(o, {"dhw_disinfection_mode": "control"}, {}))
    keys = [r.key for r in cf._OPTION_FIELDS if r.step == "hot_water_tank"]
    above = keys.index("dhw_disinfection_switch_entity") < keys.index("dhw_disinfection_mode")
    return bool(e) and above and domains("dhw_disinfection_switch_entity") == ["switch", "input_boolean"], f"errors={e} switch above mode={above} domains={domains('dhw_disinfection_switch_entity')}"


@probe
def observe_state_on_sensor_attributes():
    from heatpump_optimizer import sensor as se
    view = {"dhw_disinfection_switch": {"entity_id": "switch.x", "mode": "observe", "state": True}}
    data = dict(view, predictive_info={}, dhw_enabled=True)
    found, tried = [], []
    for name, cls in vars(se).items():
        if not (isinstance(cls, type) and name.startswith("DHW") and "extra_state_attributes" in dir(cls)):
            continue
        s = object.__new__(cls)
        s.coordinator = NS(data=data, thermal_params=ThermalParameters.from_config(WIN))
        try:
            attrs = s.extra_state_attributes or {}
        except Exception:
            continue
        tried.append(name)
        if any("disinfection" in str(k) for k in attrs):
            found.append(name)
    refs = []
    pkg = os.path.dirname(se.__file__)
    for f in sorted(os.listdir(pkg)):
        if f.endswith(".py") and "dhw_disinfection_switch\"" in open(os.path.join(pkg, f)).read():
            refs.append(f)
    return bool(found), f"DHW sensors tried={tried}; with disinfection attr={found}; source: payload key named only in {refs}"


@probe
def quantile_targets():
    import heatpump_optimizer.coordinator as co
    src = inspect.getsource(co)
    cfg = dict(WIN, dhw_setpoint=65, dhw_daily_consumption=50, dhw_legionella_enabled=False)
    base = run(cfg, dhw=30.0)
    p = ThermalParameters.from_config(cfg)
    from heatpump_optimizer.dhw_draws import labels_for
    lab = labels_for(p.dhw_demand_windows)[0]
    o = HeatPumpOptimizer(ThermalModel(p), OptimizationConfig())
    p.dhw_window_ready_energy = {lab: (12.0, 8)}
    st = ThermalState(dhw_temperature=30.0, room_temperature=21, slab_temperature=22, outdoor_temperature=-5,
                      dhw_hours_since_legionella=10.0, buffer_tank_temperature=35.0)
    r = o.optimize(inputs=solve_inputs(initial_state=st, prices=np.ones(N), outdoor_temps=np.full(N, -5.0),
                                       wind_speeds=np.zeros(N), precipitation=np.zeros(N), solar_radiation=np.zeros(N), start_time=START))
    a, b = float(base.dhw_temp_trajectory[68]), float(r.dhw_temp_trajectory[68])
    gate = "params.dhw_windows_active and ctx._config.dhw_quantile_targets_enabled" in src and "quantile(label, 0.9)" in src
    sensor = "if tank is not None and not combi and (frozen := await self._dhw_learner.async_learn_dynamics(" in src
    return b > a + 0.5 and gate and sensor and const.DHW_QUANTILE_MIN_EVENTS == 8, f"window-start temp mean={a:.1f} heavy-day={b:.1f}; needs windows gate={gate}, tank reading gate={sensor}; full weight after 8 events"


@probe
def shower_and_inlet():
    p = ThermalParameters.from_config(dict(WIN, dhw_inlet_seasonal_amplitude=4, dhw_inlet_temp=10))
    d = {k: p.seasonal_inlet_temp(k) for k in range(1, 366)}
    lo, hi = min(d, key=d.get), max(d, key=d.get)
    flat = ThermalParameters.from_config(WIN)
    ok = 55 <= lo <= 62 and 230 <= hi <= 250 and abs(d[hi] - 14) < 0.01 and flat.seasonal_inlet_temp(60) == flat.seasonal_inlet_temp(240) == 10.0
    return ok, f"coldest day {lo} warmest {hi}; amplitude 0 constant {flat.seasonal_inlet_temp(60)}"


@probe
def shower_flow_only_minutes():
    import heatpump_optimizer as pkg
    d = os.path.dirname(pkg.__file__)
    uses = []
    for f in sorted(os.listdir(d)):
        if f.endswith(".py") and f not in ("const.py", "entry_config.py", "config_flow.py"):
            for i, line in enumerate(open(os.path.join(d, f)), 1):
                if "shower_flow_lpm" in line or "SHOWER_FLOW" in line:
                    uses.append(f"{f}:{i}")
    import heatpump_optimizer.coordinator as co
    s = inspect.getsource(co.HeatPumpOptimizerCoordinator._dhw_mixed_water)
    return len(uses) == 1 and uses[0].startswith("coordinator") and "litres / flow" in s, f"source: uses={uses}"


@probe
def inlet_probe_overrides():
    import heatpump_optimizer.coordinator as co
    s = inspect.getsource(co._live_sensor_fields)
    return "seasonal_inlet_temp(now.timetuple().tm_yday) if inlet is None else inlet" in s and domains("dhw_inlet_entity") == ["sensor"], "source: live inlet wins over seasonal_inlet_temp"


@probe
def greywater_zero_none():
    a = ThermalParameters.from_config(WIN)
    b = ThermalParameters.from_config(dict(WIN, greywater_recovery_effectiveness=0.5))
    return const.DEFAULT_GREYWATER_RECOVERY == 0 and abs(b.dhw_draw_power - 0.5 * a.dhw_draw_power) < 1e-6, f"draw kW 0={a.dhw_draw_power:.3f} 0.5={b.dhw_draw_power:.3f}"


@probe
def tank_page_contents():
    keys = {r.key for r in cf._OPTION_FIELDS if r.step == "hot_water_tank"}
    need = {"dhw_tank_volume", "dhw_inlet_temp", "dhw_quantile_targets_enabled"}
    return need <= keys, f"page fields={len(keys)}"


@probe
def dhw_enabled_gate():
    off = ThermalParameters.from_config({"dhw_enabled": False, "dhw_tank_volume": 200, "dhw_windows": "17:00-22:00"})
    on = ThermalParameters.from_config({"dhw_enabled": True})
    r = run({"dhw_enabled": False, "dhw_tank_volume": 200}, dhw=20.0)
    q = run({"dhw_enabled": True}, dhw=20.0)
    a, b = float(np.sum(r.dhw_power_schedule or [0])), float(np.sum(q.dhw_power_schedule))
    return not off.dhw_enabled and on.dhw_enabled and a == 0 and b > 0, f"off dhw kW sum={a} on={b:.1f}"


@probe
def holiday_grammar_same():
    spec = "Mo 06:00-07:00"
    accepted = ds.spec_problem(spec) is None
    p = ThermalParameters.from_config({"holiday_dhw_windows": spec})
    q = ThermalParameters.from_config({"dhw_windows": spec})
    ordinary = ds.windows_in_force(q, None, SAT)
    hol = ds.windows_in_force(p, None, SAT, {SAT.date()})
    return accepted and hol == ordinary, f"'{spec}' accepted={accepted}; Saturday as ordinary windows={ordinary}, as holiday windows={hol}"


@probe
def holiday_dhw_and_empty():
    p = ThermalParameters.from_config({"dhw_windows": "weekend 10:00-11:00, weekdays 06:00-07:00", "holiday_dhw_windows": ""})
    q = ThermalParameters.from_config({"dhw_windows": "weekend 10:00-11:00, weekdays 06:00-07:00", "holiday_dhw_windows": "12:00-13:00"})
    a = ds.windows_in_force(p, None, SAT, {SAT.date()})
    b = ds.windows_in_force(q, None, SAT, {SAT.date()})
    return a == [(10.0, 11.0)] and b == [(12.0, 13.0)], f"holiday Sat empty={a} set={b}"


@probe
def by_day_precedence():
    base = {"dhw_windows": "06:00-07:00", "holiday_dhw_windows": "12:00-13:00"}
    on = ThermalParameters.from_config(dict(base, dhw_windows_by_day=True, dhw_windows_sat="20:00-21:00"))
    off = ThermalParameters.from_config(dict(base, dhw_windows_by_day=False, dhw_windows_sat="20:00-21:00"))
    w = lambda p, d, hol: ds.windows_in_force(p, None, d, {d.date()} if hol else ())
    got = [w(on, SAT, True), w(on, TUE, True), w(on, TUE, False), w(off, SAT, True), w(off, SAT, False)]
    exp = [[(20.0, 21.0)], [(12.0, 13.0)], [(6.0, 7.0)], [(12.0, 13.0)], [(6.0, 7.0)]]
    return got == exp, f"{got}"


@probe
def by_day_each_field():
    got = []
    for i, key in enumerate(const.CONF_DHW_WINDOWS_DAY):
        p = ThermalParameters.from_config({"dhw_windows": "06:00-07:00", key: "20:00-21:00"})
        days = [(START + timedelta(days=d)) for d in range(7)]
        hit = [d.weekday() for d in days if ds.windows_in_force(p, None, d) == [(20.0, 21.0)]]
        got.append((key[-3:], hit))
    return all(h == [i] for i, (_, h) in enumerate(got)), f"{got}"


@probe
def setpoint_entity_domains():
    d = domains("dhw_setpoint_entity")
    return d == ["number", "input_number", "climate", "water_heater"], f"{d}"


@probe
def setpoint_repair():
    from heatpump_optimizer import setpoint_check as sc
    got = []
    real = (sc.setpoint_and_unit, sc.setpoint_grid, sc.set_issue)
    try:
        sc.setpoint_grid = lambda h, e: None
        sc.set_issue = lambda h, i, active, **k: got.append((active, k.get("data")))
        for pump in (50.0, 61.0):
            sc.setpoint_and_unit = lambda h, e, v=pump: (v, "°C")
            sc._dhw(None, {"dhw_setpoint_entity": "number.x"}, NS(dhw_min_temp=45.0, dhw_disinfection_temp=60.0, dhw_hard_max_temp=70.0))
        sc.setpoint_and_unit = lambda h, e: (40.0, "°C")
        sc._dhw(None, {"dhw_setpoint_entity": "number.x"}, NS(dhw_min_temp=45.0, dhw_disinfection_temp=None, dhw_hard_max_temp=70.0))
    finally:
        sc.setpoint_and_unit, sc.setpoint_grid, sc.set_issue = real
    ok = got[0][0] and got[0][1]["value"] == 60.0 and not got[1][0] and got[2][0] and got[2][1]["value"] == 45.0
    return ok, f"{got}"


# ---------------------------------------------------------------- away

def _resolve(hours_left, est=8.0, presence=None, override=True):
    async def e(t):
        return est
    return asyncio.run(away.resolve(
        away.AwayConfig(presence_entity="person.a"), now=START, presence_raw=presence, presence_attributes=None,
        return_raw=None, comfort_temp=21.0, estimate_recovery=e, override_active=override,
        override_return_time=None if hours_left is None else START + timedelta(hours=hours_left)))


@probe
def recovery_bought_cheapest():
    early, late = _resolve(30.0), _resolve(9.0)
    oc = OptimizationConfig(min_temp=19.0, comfort_temp_day=21.0, comfort_temp_night=21.0)
    th = NS(dhw_min_temp=45.0, dhw_idle_min_temp=20.0)
    b_early, b_late = away.solve_bands(oc, th, early)[0], away.solve_bands(oc, th, late)[0]
    prices = [3.0] * 24 + [0.3] * 72                       # cheap from 06:00, return 09:00
    r = run(room=16.0, prices=prices)
    ps = np.array(r.power_schedule)
    exp, cheap = float(ps[:24].sum()) / 4, float(ps[24:36].sum()) / 4
    ok = exp < cheap
    return ok, (f"30h left: floor {b_early['min_temp']}; 9h left (est 8+1): floor {b_late['min_temp']} from step 0; "
                f"recovery solve: {exp:.1f} kWh in dear 00-06 vs {cheap:.1f} kWh in cheap 06-09")


@probe
def toggle_until_turned_off():
    on, ret = away.expire_override(True, START - timedelta(minutes=1), START)
    on2, _ = away.expire_override(True, None, START)
    return on and on2, f"override after return time passed={on}; with no return time={on2}"


@probe
def person_not_home_away():
    st = _resolve(None, presence="not_home", override=False)
    d = domains("away_presence_entity")
    return st.active and d == ["person", "device_tracker", "calendar", "binary_sensor"], f"active={st.active} domains={d}"


@probe
def away_hold_temp():
    st = _resolve(None)
    oc = OptimizationConfig(min_temp=19.0, comfort_temp_day=21.0, comfort_temp_night=19.5)
    b, dhw = away.solve_bands(oc, NS(dhw_min_temp=45.0, dhw_idle_min_temp=20.0), st)
    return b["comfort_temp_day"] == b["comfort_temp_night"] == b["min_temp"] == 16.0, f"{b}"


@probe
def away_legionella_interval():
    st = _resolve(None)
    p = ThermalParameters.from_config(WIN)
    _, dhw = away.solve_bands(OptimizationConfig(), p, st)
    s = inspect.getsource(away.solve_bands)
    return set(dhw) == {"dhw_min_temp", "dhw_idle_min_temp"} and "legionella" not in s, f"away overrides only {dhw}; source: no legionella field touched"


# ---------------------------------------------------------------- VVC

@probe
def vvc_behaviour():
    p = ThermalParameters.from_config(WIN)
    at = lambda h, m=0, lead=20, par=p: pump_schedule.vvc_should_run_at(datetime(2026, 1, 6, h, m), par, lead)[0]
    got = [at(12), at(16, 30), at(16, 45), at(18), at(22, 30)]
    lead60 = at(16, 10, 60)
    return got == [False, False, True, True, False] and lead60, f"12/16:30/16:45/18/22:30={got} lead60@16:10={lead60}"


@probe
def vvc_on_without_schedule():
    import heatpump_optimizer.coordinator as co
    s = inspect.getsource(co.HeatPumpOptimizerCoordinator._async_drive_pumps)
    on = pump_schedule.vvc_should_run_at(START, None, 20)[0]
    return on and "scheduled = params.dhw_enabled and params.dhw_windows_active" in s, f"no schedule -> run={on}"


@probe
def vvc_switch_slot():
    d = domains("vvc_pump_entity")
    return "switch" in d, f"domains={d}"


# ---------------------------------------------------------------- services

def _hass_with(data=None, options=None, n=1):
    entries = []
    for i in range(n):
        entries.append(NS(entry_id=f"e{i}", domain=const.DOMAIN, state=ConfigEntryState.LOADED,
                          data=dict(data or {}), options=dict(options or {})))

    def upd(entry, options=None, **kw):
        entry.options = options

    ce = NS(async_entries=lambda d=None: entries, async_update_entry=upd,
            async_get_entry=lambda i: next((e for e in entries if e.entry_id == i), None))
    return NS(config_entries=ce), entries


def apply(data, stored=None, n=1):
    hass, entries = _hass_with(stored or {"dhw_enabled": True}, n=n)
    res = asyncio.run(services.handle_apply_schedule(hass, NS(data=data)))
    return res, entries


def _set_away(on, iso, **kw):
    from heatpump_optimizer import coordinator as co

    async def nothing(*a, **k):
        return None

    real = (away.persist_override, boost.session_restored)
    away.persist_override, boost.session_restored = nothing, nothing
    try:
        fake = NS(_away_state=away.AwayState(override_active=on, override_return_iso=iso))
        asyncio.run(co.HeatPumpOptimizerCoordinator.async_set_away(fake, refresh=False, **kw))
    finally:
        away.persist_override, boost.session_restored = real
    return fake._away_state.override_active, fake._away_state.override_return_iso


@probe
def set_away_rules():
    fut = "2099-01-01T10:00:00+00:00"
    try:
        services.SERVICE_SCHEMA_SET_AWAY({})
        empty_refused = False
    except Exception:
        empty_refused = True
    off = _set_away(True, fut, active=False)
    keep = _set_away(True, fut, active=True)
    set_off = _set_away(False, None, return_time=fut)
    clear = _set_away(True, fut, return_time="")
    onoff = _set_away(False, None, active=True)
    ok = (empty_refused and off == (False, None) and keep == (True, fut) and set_off == (False, fut)
          and clear == (True, None) and onoff == (True, None))
    return ok, f"empty refused={empty_refused} off={off} keep={keep} set-while-off={set_off} clear={clear} on={onoff}"


def _block(channel, extend=None, duration=None, dhw=True):
    async def nothing(*a, **k):
        return None

    real = (boost.persist, boost.session_restored)
    boost.persist, boost.session_restored = nothing, nothing

    class C:
        thermal_params = NS(dhw_enabled=dhw)

    c = C()
    try:
        kw = {}
        if extend:
            kw["extend"] = timedelta(minutes=extend)
        if duration:
            kw["duration"] = timedelta(minutes=duration)
        asyncio.run(boost.set_block(c, channel, True, refresh=False, **kw))
    finally:
        boost.persist, boost.session_restored = real
    h = boost.held_for(c)
    now = boost.dt_util.now()
    return {k: round((v - now).total_seconds() / 60) for k, v in h.blocked.items()}


@probe
def boost_lengths():
    b = boost.BoostState()
    now = START
    b.set("space", True, now)
    two = (b.until["space"] - now) == timedelta(hours=2)
    b.set("space", True, now, duration=timedelta(minutes=30))
    restart = (b.until["space"] - now) == timedelta(minutes=30)
    b.set("space", True, now, extend=timedelta(minutes=45))
    ext = (b.until["space"] - now) == timedelta(minutes=75)
    for _ in range(3):
        b.set("space", True, now, extend=timedelta(minutes=480))
    cap = (b.until["space"] - now) == timedelta(hours=8)
    b.set("dhw", True, now, extend=timedelta(minutes=90))
    fresh = (b.until["dhw"] - now) == timedelta(minutes=90)
    b.set("dhw", False, now)
    off = not b.active("dhw", now)
    lim = [boost.length_refused(timedelta(minutes=m)) for m in (14, 15, 480, 481)]
    try:
        services.SERVICE_SCHEMA_SET_BOOST({"channel": "dhw", "duration": 30, "extend": 30})
        excl = False
    except Exception:
        excl = True
    dflt = services.SERVICE_SCHEMA_SET_BOOST({"channel": "dhw"})["active"]
    ok = two and restart and ext and cap and fresh and off and lim == [True, False, False, True] and excl and dflt
    return ok, f"2h={two} restart={restart} extend={ext} cap8h={cap} extend-stopped={fresh} off={off} refused14/15/480/481={lim} exclusive={excl} default active={dflt}"


@probe
def boost_channels():
    ok_all = bool(services.SERVICE_SCHEMA_SET_BOOST({"channel": "all", "block": True}))
    try:
        services._refuse_block_shape(NS(data={}), "all", False)
        refused = False
    except Exception:
        refused = True
    a = _block("all")
    b = _block("all", dhw=False)
    return (boost.CHANNELS == ("dhw", "space") and ok_all and refused and set(a) == {"dhw", "space"} and set(b) == {"space"}), f"channels={boost.CHANNELS} all without block refused={refused} block all={a} tankless={b}"


@probe
def block_all_with_length():
    single = _block("dhw")
    dur = _block("all", duration=60)
    ext = _block("all", extend=60)
    try:
        services._refuse_block_shape(NS(data={"duration": 60}), "dhw", True)
        refused = False
    except Exception:
        refused = True
    ok = single == {"dhw": 120} and dur == {"dhw": 60, "space": 60} and ext == {"dhw": 60, "space": 60} and refused
    return ok, f"single={single} all+duration60={dur} all+extend60 (nothing blocked)={ext} single+duration refused={refused}"


@probe
def block_holds_zero_and_clears():
    b = boost.BoostState()
    b.set("space", True, START, block=True)
    on = b.block_in_force("space", START)
    b.set("space", False, START, block=True)
    return on and not b.block_in_force("space", START), f"in force={on}, after active false={b.block_in_force('space', START)}"


@probe
def boost_entry_all():
    hass, entries = _hass_with(n=2)
    a = [e.entry_id for e in services._loaded_entries(hass, None)]
    b = [e.entry_id for e in services._loaded_entries(hass, "e1")]
    srcs = [inspect.getsource(getattr(services, f)) for f in ("handle_set_boost", "handle_set_thermal_params", "handle_assign_entity", "handle_apply_topology")]
    used = all("_loaded_entries(hass" in s or "_loaded_coordinators(hass" in s for s in srcs)
    return a == ["e0", "e1"] and b == ["e1"] and used, f"omit={a} id={b} four handlers resolve through it={used}"


@probe
def apply_schedule_saves():
    res, es = apply({"dhw_setpoint": 58, "target_temperature": 20.5, "comfort_temp_day": 21.5, "day_start_hour": 6, "day_end_hour": 23}, n=2)
    s = inspect.getsource(services.handle_apply_schedule)
    from heatpump_optimizer import __init__ as _i
    import heatpump_optimizer as pkg
    reload = "async_reload" in inspect.getsource(pkg.async_update_options)
    sim = inspect.getsource(services.handle_simulate_plan)
    ok = all(e.options.get("dhw_setpoint") == 58 and e.options.get("target_temperature") == 20.5 for e in es) and reload and "async_update_entry" not in sim
    return ok, f"both entries stored={ok}; reload on change={reload}; simulate writes nothing={'async_update_entry' not in sim}"


@probe
def apply_schedule_one_entry():
    hass, es = _hass_with({"dhw_enabled": True}, n=2)
    asyncio.run(services.handle_apply_schedule(hass, NS(data={"comfort_temp_day": 21.5, "entry_id": "e1"})))
    return es[0].options == {} and es[1].options.get("comfort_temp_day") == 21.5, f"{[e.options for e in es]}"


@probe
def apply_empty_windows():
    res, es = apply({"dhw_windows": ""})
    stored = es[0].options.get("dhw_windows")
    a = ThermalParameters.from_config(es[0].options | {"dhw_enabled": True})
    b = ThermalParameters.from_config(es[0].options | {"dhw_enabled": True, "dhw_schedule_enabled": False})
    w, learned = HeatPumpOptimizer(ThermalModel(a), OptimizationConfig())._dhw_planner._effective_dhw_windows() \
        if hasattr(HeatPumpOptimizer(ThermalModel(a), OptimizationConfig()), "_dhw_planner") else (None, None)
    if w is None:
        from heatpump_optimizer import dhw_planner as dp
        cls = next(v for v in vars(dp).values() if isinstance(v, type) and "_effective_dhw_windows" in vars(v))
        w, learned = cls._effective_dhw_windows(NS(model=ThermalModel(a)))
        w2, l2 = cls._effective_dhw_windows(NS(model=ThermalModel(b)))
    return stored == "" and learned and w2 == [(0.0, 24.0)] and not l2, f"stored={stored!r} schedule on: learned={learned} {w}; off: {w2}"


@probe
def apply_comfort_day():
    res, es = apply({"comfort_temp_day": 22.0})
    c = OptimizationConfig.from_mapping(es[0].options)
    return c.get_comfort_temp(12) == 22.0, f"day comfort={c.get_comfort_temp(12)}"


@probe
def apply_dhw_min():
    from homeassistant.exceptions import ServiceValidationError
    out = []
    for v in (50, 51):
        try:
            apply({"dhw_min_temperature": v}, {"dhw_enabled": True, "dhw_setpoint": 55})
            out.append(True)
        except ServiceValidationError:
            out.append(False)
    r = run(dict(WIN, dhw_min_temperature=48), dhw=30.0)
    return out == [True, False] and const.DHW_MIN_TEMP_SETPOINT_MARGIN == 5 and float(r.dhw_temp_trajectory[68]) >= 47.5, f"setpoint 55: min50 ok={out[0]} min51 ok={out[1]}"


@probe
def apply_silent_fraction():
    stored = {"silent_mode_power_fraction": 0.7}
    a, ea = apply({"silent_mode_power_fraction": 1.0}, stored)
    b, eb = apply({"comfort_temp_day": 21.5}, stored)
    x = ea[0].options.get("silent_mode_power_fraction")
    y = eb[0].options.get("silent_mode_power_fraction", stored["silent_mode_power_fraction"])
    return x == 1.0 and y == 0.7, f"sent 1.0 stored={x}; omitted keeps {y}"


@probe
def setpoint_is_heating_target():
    got = []
    for sp in (55, 65):
        r = run(dict(WIN, dhw_setpoint=sp, dhw_daily_consumption=50, dhw_legionella_enabled=False), dhw=30.0)
        got.append(round(float(max(r.dhw_temp_trajectory)), 1))
    return abs(got[1] - 65) < 1.5, f"peak planned tank temp with setpoint 55/65 at 50 L/day = {got} (min 45): charged to the need, not to the setpoint"


@probe
def target_is_held():
    got = []
    for target in (19.0, 23.0):
        r = run(ocfg=dict(target_temp=target, comfort_temp_day=21.0, comfort_temp_night=21.0, min_temp=19.0, max_temp=23.0))
        got.append(round(float(np.mean(r.room_temp_trajectory)), 2))
    held = abs(got[0] - 19) < 0.5 and abs(got[1] - 23) < 0.5
    return held, f"mean planned room with target 19 / 23 (comfort temps 21) = {got}"


if __name__ == "__main__":
    sys.exit(main())
