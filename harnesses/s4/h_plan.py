"""Backend checks for plan/score/advisor/setup sentences. Run from the tree root:
PYTHONPATH=tests/hastub:tests:custom_components python3 <this file>"""
import asyncio, inspect, itertools
from types import SimpleNamespace as NS
from datetime import datetime, timedelta, timezone
import numpy as np
from harness import FakeHass, FakeState, FakeEntry
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as C, compose_scores
from heatpump_optimizer import (optimizer as O, thermal_model as TM, duty_legs, heat_price, accuracy as A,
    ledger as LG, driving_grade as DG, narrative, whatif, price_tiles, process_plant, topology, comfort_band, const)
T0 = datetime(2026, 1, 10, tzinfo=timezone.utc)
def out(k, *v): print(k, "|", *v, flush=True)
def guard(k, f):
    try: f()
    except Exception as e: out(k, "HARNESS-ERR", type(e).__name__, str(e)[:200])

def SI(st, prices, outdoor, limits=None, **series):
    return dict(inputs=O.SolveInputs(state=st, forecast=O.ForecastSeries(prices=prices, outdoor_temps=outdoor, **series), start_time=T0, limits=limits or O.SolveLimits()))
def vvc():
    cfg = {"dhw_enabled": True}
    p = TM.ThermalParameters.from_config(cfg)
    b = process_plant._Builder(p.topology_layout, [])
    process_plant._add_dhw(b, cfg, p)
    out("pump_dhw", "no vvc configured: parts=", sorted(b.parts))
guard("pump_dhw", vvc)

def series_note():
    p = TM.ThermalParameters(); p.cop_partload_derate = 0.0
    names = [a for a in vars(p) if "partload" in a or "part_load" in a]
    for a in names: setattr(p, a, 0.3)
    res = NS(space_cop=[4.0], power_schedule=[p.max_electrical_power])
    bare = heat_price.space_heat_cops(res, p, None)
    with_pl = heat_price.space_heat_cops(res, p, TM.partload_factor)
    out("heat_note", names, "at max power: bare cop", bare, "divisor used", with_pl)
    out("heat_note", "coordinator passes partload_factor:", "partload_factor" in open("custom_components/heatpump_optimizer/coordinator.py").read())
guard("heat_note", series_note)

def band():
    t = A.AccuracyTracker()
    leads = {1.0: 0.9, 6.0: 0.5, 24.0: 0.3}
    obj = [v for v in vars(A).values() if isinstance(v, type) and "sigma" in vars(v)][0]
    o = obj.__new__(obj); o.lead_sigma = dict(leads); o.lead_counts = {k: 30 for k in leads}
    out("dhw_band_note", "sigma at lead 1,3,6,12,24,36 h =", [o.sigma(h) for h in (1, 3, 6, 12, 24, 36)])
guard("dhw_band_note", band)

def solve():
    p = TM.ThermalParameters(); m = TM.ThermalModel(p); cfg = O.OptimizationConfig()
    opt = O.HeatPumpOptimizer(m, cfg)
    n = 96
    st = TM.ThermalState(room_temperature=21.0, outdoor_temperature=-5.0)
    prices = np.array([1.0 + 0.5 * np.sin(i / 8) for i in range(n)])
    for blocked in (False, True):
        r = opt.optimize(**SI(st, prices, np.full(n, -5.0), O.SolveLimits(space_blocked=blocked)))
        out("space_blocked", f"space_blocked={blocked}: planned space kWh=", round(float(sum(r.power_schedule)) * 0.25, 3),
            "room trace end=", round(float(r.room_temp_trajectory[-1]), 2))
guard("space_blocked", solve)

def preheat():
    m = TM.ThermalModel(TM.ThermalParameters())
    n = 96
    wind = np.zeros(n); wind[:8] = 8.0  # windy now, calm after; temperature flat
    f = O._weather_loss_factors(m, wind, np.zeros(n), n)
    reasons = O.classify_space_steps(np.full(n, 1.0), np.full(n, 1.0), np.full(n + 1, 22.0), np.full(n, 19.0), f, None, n)
    out("preheat_weather", "windy first 8 steps then calm, flat temperature: reasons[0..2]=", reasons[:3], "reasons[20]=", reasons[20])
    f2 = O._weather_loss_factors(m, wind[::-1], np.zeros(n), n)
    r2 = O.classify_space_steps(np.full(n, 1.0), np.full(n, 1.0), np.full(n + 1, 22.0), np.full(n, 19.0), f2, None, n)
    out("preheat_weather", "calm now, wind in the last 8 steps: reasons[0]=", r2[0])
guard("preheat_weather", preheat)

def other():
    codes = O.idle_codes(4, np.zeros(4), np.ones(4), np.full(4, 55.0), np.full(4, 45.0), None, np.full(4, 0.3), np.full(4, 5.0), 0.05)
    out("sub_other", "hot-water idle, tank 55 (floor 45), space draws 0.3 kW under 5 kW cap ->", codes[0])
guard("sub_other", other)

def pins():
    b = O._apply_pins([(0.0, 0.0), (0.0, 3.0)], np.array([1.0, 1.0]), 0.5) if "min_on_power" in inspect.signature(getattr(O, "_apply_pins", lambda: 0)).parameters else None
    name = [n for n, f in vars(O).items() if inspect.isfunction(f) and "A forced-on step has its" in (f.__doc__ or "")][0]
    f = getattr(O, name)
    pars = list(inspect.signature(f).parameters)
    r = f([(0.0, 0.0), (0.0, 3.0)], np.array([1.0, 1.0]), 0.5)
    out("pinned", name, pars, "forced-on pin with ceiling 0 ->", r[0], "| with ceiling 3 ->", r[1])
    n = 96
    opt = O.HeatPumpOptimizer(TM.ThermalModel(TM.ThermalParameters()), O.OptimizationConfig())
    st = TM.ThermalState(room_temperature=21.0, outdoor_temperature=-5.0)
    res = opt.optimize(**SI(st, np.ones(n), np.full(n, -5.0), O.SolveLimits(space_blocked=True, space_pins=np.ones(n))))
    out("pinned", "full solve: all steps pinned on, space blocked: space kWh=", round(float(sum(res.power_schedule)) * .25, 3),
        "released=", {k: v for k, v in vars(res).items() if "release" in k})
guard("pinned", pins)

def shared():
    for sp, off in (((0.0, 0.0), (0.0, 0.0)), ((0.0, 0.5), (0.0, 180.0)), ((0.5, 0.0), (180.0, 0.0)), ((0.5, 0.5), (180., 180.))):
        out("shared_order", "stop_probability(dir0,dir1)=", sp, "->", duty_legs.leg_rule(sp, off))
guard("shared_order", shared)

def refit():
    out("refit_wait", "days=8.3 pairs=10 dt=.25 ->", A._clipped_refit_scale(1.0, 1.0, 1.0, 10, 8.3, 0.2, 0.25),
        "| days=8.3 pairs=200 ->", A._clipped_refit_scale(1.0, 1.0, 1.0, 200, 8.3, 0.2, 0.25), "need", A.REFIT_SETTLED_DAYS)
guard("refit_wait", refit)

def feedback():
    base = {}
    out("feedback", "no sensor ->", [g["class"] for g in TM.feedback_gaps(base)])
    out("feedback", "energy meter only ->", TM.feedback_gaps({"heat_pump_energy_entity": "sensor.e"}))
    pr = TM.probe_install({"heat_pump_energy_entity": "sensor.e"})
    out("feedback", "energy only: measured_power=", pr.measured_power, "cop_electric=", pr.cop_electric())
    fake = C(FakeHass({"sensor.e": FakeState("1234", unit="kWh")}), FakeEntry(data={"tibber_token": "x", "weather_entity": "weather.home", "heat_pump_energy_entity": "sensor.e"}))
    asyncio.run(fake._update_current_state())
    out("feedback", "energy only: coordinator measured power=", fake._measured_power)
guard("feedback", feedback)

def dhwsweep():
    out("advisor_candidates", "optional temperature candidates=", list(topology._ADVISOR_CANDIDATES))
    src = inspect.getsource(C)
    i = src.index("covers = best is not None")
    out("dhw_covers", "no candidate covers -> highest recommended:", "best = candidates[-1]" in src[i:i+200])
guard("dhw_covers", dhwsweep)

def replay():
    def s(h, cost): return NS(when=T0 + timedelta(hours=h), actual_cost=cost, actual_temp=None)
    m = A.measured_since([s(1, 1.0), s(2, 1.0)], T0)
    out("replay_cost", "2 of 24 intervals recorded: measured cumulative cost=", m["cost"], "n=", len(m["t"]))
    out("no_meter", "metered day with no recorded sample ->", A.measured_since([], T0)["cost"])
guard("replay", replay)

def woodfuel(kind):
    led = LG.MonthlyLedger()
    for i in range(30):
        pend = {"baseline_kw": 2.0, "power": 2.0}
        if i > 5:
            pend.update(wood_heated=False, fuel={}) if kind == "wood" else pend.update(hybrid_heat_kw=0.0, fuel={})
        led.observe_spot_and_settle_savings(T0 + timedelta(hours=i), 1.0, pend, 2.0, 1.0)
    rows = led.savings_months(T0 + timedelta(hours=40), **{kind + "_configured": True})
    out(f"{kind}_note", "added after first settlement: cost=", rows[0].get(f"saving_{kind}_cost"))
guard("wood_note", lambda: woodfuel("wood"))
guard("hybrid_note", lambda: woodfuel("hybrid"))

def drivers():
    for label, hours in (("falling day, buys 13-18 (all above mean 12.5)", None),):
        spot = [float(24 - h) for h in range(24)]  # mean 12.5
        book = {}
        for h, pr in enumerate(spot):
            kwh = 1.0 if 13 <= pr <= 18 else 0.0
            book = DG.tally(book, kwh, kwh * pr, pr, 1.0)
        out("drv_cheap", label, "day mean", sum(spot) / 24, "kwh_lo=", book.get("kwh_lo"), "of", book.get("kwh"), "bought at", 13, "-", 18)
    spot = [float(h + 1) for h in range(24)]
    book = {}
    for h, pr in enumerate(spot):
        kwh = 1.0 if h < 6 else 0.0
        book = DG.tally(book, kwh, kwh * pr, pr, 1.0)
    d = DG.day_drivers(book, 12.5, 50.0)
    out("drv_dear", "rising day, buys six cheapest hours: kwh_lo=", book.get("kwh_lo", 0), "drivers=", {k: round(v, 1) for k, v in d.items()})
    book = {"kwh": 1.0, "sek": 22.5, "kwh_lo": 0.0, "sek_lo": 0.0}
    drv = {}
    g = DG.fold(drv, None, book, 12.5)
    out("drv_typical", "bought at 22.5 vs mean 12.5: grade=", g, "drivers=", drv, "published=", [(x["code"], x["points"]) for x in DG.published(drv, g)])
guard("drivers", drivers)

def score():
    s = compose_scores((5.0, None, []), (100.0, None, []), (100.0, None, []))
    out("score_title", "house 5 machine 100 operation 100 -> overall", s["overall"], "envelope", s["envelope"])
    for name, cfg in (("cop sensor+power", {"heat_pump_cop_entity": "c", "heat_pump_power_entity": "p", "heat_pump_cop_source": "measured"}),
                      ("heat_energy+power", {"heat_pump_heat_energy_entity": "h", "heat_pump_power_entity": "p"}),
                      ("heat_energy+energy", {"heat_pump_heat_energy_entity": "h", "heat_pump_energy_entity": "e"}),
                      ("thermal+power", {"heat_pump_thermal_power_entity": "t", "heat_pump_power_entity": "p", "heat_pump_thermal_power_source": "measured"})):
        pr = TM.probe_install(cfg)
        out("part_machine", name, "cop_measured=", pr.cop_measured(False), "measured_heat=", pr.measured_heat)
guard("score", score)

def money():
    p = [1.0, 1.0]
    g = narrative.group_by_reason([2.0, 2.0], p, ["x", "x"], 1.0)
    opt = O.HeatPumpOptimizer(TM.ThermalModel(TM.ThermalParameters()), O.OptimizationConfig())
    sig = inspect.signature(opt._energy_cost_fn)
    out("narrative_total", "group_by_reason cost=", sum(v["sek"] for v in g.values()), "group_by_reason params=", list(inspect.signature(narrative.group_by_reason).parameters))
    src = open("custom_components/heatpump_optimizer/coordinator.py").read()
    i = src.index('"total_cost": round(\n                sum(p * pr')
    out("tiles_cost", "plan view total_cost = sum(power*price):", i > 0)
guard("money", money)

def pvsolve():
    n = 96
    prices = np.ones(n)
    surplus = np.full(n, 10.0)
    opt = O.HeatPumpOptimizer(TM.ThermalModel(TM.ThermalParameters()), O.OptimizationConfig())
    st = TM.ThermalState(room_temperature=20.0, outdoor_temperature=-5.0)
    opt.config.pv_export_price = 0.1
    r = opt.optimize(**SI(st, prices, np.full(n, -5.0), pv_surplus=surplus))
    imp = float(np.sum(np.asarray(r.power_schedule) * np.asarray(r.prices)) * .25)
    out("pv_cost", "surplus covers all: predicted_cost=", round(float(r.predicted_cost), 2), "sum(power*import price)=", round(imp, 2))
guard("pv_cost", pvsolve)

def whatif_checks():
    held = NS(last_at=T0, answer={})
    out("rate_limited", "no held answer:", whatif.limited_answer(held, T0 + timedelta(seconds=1)))
    s = price_tiles.schedule_figure(10.0, 11.0, 1.0, -0.9, 24.0, 0.3)
    out("basis_schedule", "live 10 sim 11 kWh, mean price 1.0, realised 0.3, wood extra -0.9:", s)
    o = comfort_band
    src = inspect.getsource(comfort_band)
    out("cap", "DHW_MIN_TEMP_SETPOINT_MARGIN=", const.DHW_MIN_TEMP_SETPOINT_MARGIN, "DHW_MIN_TEMP default", const.DEFAULT_DHW_MIN_TEMP)
    out("min_dhw", "_sim_dhw_low with no tank trajectory:", __import__("heatpump_optimizer.coordinator", fromlist=["x"])._sim_dhw_low(NS(dhw_temp_trajectory=[])))
    rd = inspect.getsource(O.HeatPumpOptimizer.reference_day)
    out("dearer", "reference_day mentions wood/external heat:", any(w in rd for w in ("wood", "external_heat")))
guard("whatif", whatif_checks)
def extheat_c():
    from heatpump_optimizer import external_heat as E
    d = E.ExternalHeatDetector(E.ExternalHeatConfig(enabled=True))
    for i in range(3):
        d.update(E.ExternalHeatObservation(now=T0 + timedelta(minutes=15 * i), override=True, space_demand_kw=3.0))
    fc = d.forecast_free_heat(8, 0.25)
    out("external_heat", "flue entity on, no valve/tank sensors: suppressing=", d.suppressing, "free_heat forecast=", max(fc))
    p = TM.ThermalParameters(); p.dhw_enabled = False
    opt = O.HeatPumpOptimizer(TM.ThermalModel(p), O.OptimizationConfig())
    prices = np.array([1.0 + 0.5 * np.sin(i / 8) for i in range(96)])
    k = []
    for flag in (False, True):
        st = TM.ThermalState(room_temperature=20.0, outdoor_temperature=-5.0, external_heat_active=flag)
        r = opt.optimize(**SI(st, prices, np.full(96, -5.0)))
        k.append(round(float(np.sum(r.power_schedule)) * .25, 3))
    out("external_heat", "no-DHW solve space kWh with flag False/True=", k)
guard("external_heat", extheat_c)
def wood():
    for combi in (False, True):
        cfg = {"dhw_enabled": True, "wood_tank_top_entity": "sensor.t", "wood_tank_bottom_entity": "sensor.b",
               "external_heat_detection_enabled": True, "dhw_combi_tank_enabled": combi, "mixing_valve_mode": "none"}
        p = TM.ThermalParameters.from_config(cfg)
        p.dhw_combi_tank_enabled = combi
        m = TM.ThermalModel(p)
        res = []
        for ext in (0.0, 8.0):
            st = TM.ThermalState(room_temperature=21.0, outdoor_temperature=0.0, buffer_tank_temperature=30.0)
            for _ in range(8):
                st = m.simulate_step(st, 0.0, 0.0, external_heat_kw=ext)
            res.append((round(st.buffer_tank_temperature, 2), round(st.slab_temperature, 2), round(st.room_temperature, 3)))
        out("wood", f"no valve, combi={combi}: two_tank={p.two_tank_modelled} coil_active={p.dhw_coil_active} combi_active={p.combi_tank_active} (buffer,slab,room) after 2h at 0 kW vs 8 kW wood:", res)
    cfg = {"dhw_enabled": True, "wood_tank_top_entity": "sensor.t", "mixing_valve_mode": "smart_write", "buffer_tank_volume": 750, "dhw_combi_tank_enabled": True, "external_heat_detection_enabled": True}
    p = TM.ThermalParameters.from_config(cfg)
    out("wood", "with valve combi: two_tank=", p.two_tank_modelled, "buffer_is_store=", p.buffer_is_store, "combi_active=", p.combi_tank_active, "coil_active=", p.dhw_coil_active)
    m = TM.ThermalModel(p); res = []
    for ext in (0.0, 8.0):
        st = TM.ThermalState(room_temperature=21.0, outdoor_temperature=0.0, buffer_tank_temperature=30.0, dhw_temperature=30.0)
        for _ in range(8):
            st = m.simulate_step(st, 0.0, 0.0, external_heat_kw=ext, valve_target=20.0)
        res.append(round(st.buffer_tank_temperature, 2))
    out("wood", "with valve combi: buffer after 2h, 0 vs 8 kW wood:", res)
guard("wood", wood)
def unobs():
    from heatpump_optimizer import flow_meter as F
    cfg = {"heat_pump_thermal_power_entity": "sensor.th"}
    out("unobservable", "replay_freeze(unmetered, thermal meter, 3 kW measured) ->", F.replay_freeze(F.UNMETERED_POWER_FREEZE, cfg, 3.0),
        "| without meter ->", F.replay_freeze(F.UNMETERED_POWER_FREEZE, {}, None))
guard("unobservable", unobs)
def fee():
    c = C(FakeHass({}), FakeEntry(data={"tibber_token": "x", "weather_entity": "weather.home", "grid_fee_mode": "rules", "grid_fee_fixed": 0.5}))
    s = [T0 + timedelta(hours=i) for i in range(3)]
    out("price_help", "fee series with a configured grid fee:", list(np.round(c._fee_series(s), 3)), "| added to plan prices:",
        "prices = prices + self._fee_series(step_starts)" in open("custom_components/heatpump_optimizer/coordinator.py").read())
    c._current_action = {"mode": "heating"}; 
    from heatpump_optimizer.sensor import HeatPumpActionSensor as S
    src = inspect.getsource(S)
    out("actioned", "action sensor state reads current_action mode:", 'current_action' in src and 'get("mode"' in src, "| reads a measured draw:", "measured" in src)
guard("price_help", fee)
def comfort():
    from heatpump_optimizer import const as K
    c = C(FakeHass({"sensor.indoor": FakeState("21.0", unit="°C"), "switch.hp": FakeState("off")}),
          FakeEntry(data={"tibber_token": "x", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.indoor", "heat_pump_switch_entity": "switch.hp"}))
    c._mode = K.MODE_COMFORT
    async def go():
        await c._update_current_state()
        from heatpump_optimizer import boost
        boost.adopt_plan(c, c._fixed_mode_action())
        await c._apply_action()
        return c._build_data_dict()
    d = asyncio.run(go())
    calls = getattr(c.hass.services, "calls", None)
    out("fallback", "comfort mode, no solve: optimization_result=", c._optimization_result, "plan_view=", (d.get("plan_view") or d.get("plans") or None),
        "| service calls=", [str(x)[:90] for x in (calls or [])][:3])
guard("fallback", comfort)
