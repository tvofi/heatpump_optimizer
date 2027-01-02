"""Eight homes, from the home's side. HELP_TREE=<tree> python3 mine.py <case> ..."""
import asyncio, sys
ASKED = sys.argv[1:]; sys.argv = sys.argv[:1]
import probe as P
from probe import *
START0 = golden.START
TZ2 = H.extra("coord_two_zone")
FUSE = {C.CONF_MAIN_FUSE_A: 20, C.CONF_FUSE_GUARD_ENABLED: True}
LOWER = {C.CONF_LOWER_FLOOR_TEMP_ENTITY: "sensor.lower"}
INFO = ("power_cap_breach_c", "power_cap_breach_causes", "dhw_floor_breach_c", "dhw_floor_breach_causes", "dhw_required_temperature_now")

def info(c):
    i = c.data.get("predictive_info") or {}
    return {k: i.get(k) for k in INFO if k in i}

def lower_cold():
    for low in (20.5, 16.5):
        c = make({**BASE, **MIN20, **TZ2, **LOWER, **FUSE}, st(21.5, {"sensor.lower": (low, T)}))
        r = c.plan_result
        up, lo = r.zone_trajectories(True) or ([], [])
        print("   info", info(c), "| lower floor planned: first", round(float(lo[1]), 2), "lowest", round(float(min(lo[1:])), 2), "last", round(float(lo[-1]), 2), "| upper lowest", round(float(min(up[1:])), 2))
        show(f"two zones, fuse guard, upper 21.5, lower {low}", c, ("rooms", "plan_cold"))

def no_cause():
    for t in (17.0, 18.9):
        c = make({**BASE, **MIN20, **FUSE}, st(t))
        print("   info", info(c))
        show(f"fuse guard 20 A, room {t} at the start", c, ("rooms", "plan_cold"), langs=("en", "sv"))

def weekend():
    golden.START = START0 + timedelta(days=2, hours=10)  # Saturday 10:00
    try:
        conf = {**BASE, C.CONF_COMFORT_TEMP_DAY: 21.0, C.CONF_COMFORT_TEMP_DAY_WEEKEND: 23.0}
        c = make(conf, st(21.0))
        now = c.probe_clock
        print("   ", now, now.strftime("%A"), "the program's own wanted now:", c._opt_config.get_comfort_temp(now.hour, now) if hasattr(c, "_opt_config") else cm._ctx_of(c)._opt_config.get_comfort_temp(now.hour, now))
        show("Saturday 10:00, 21 by day, 23 by day at weekends, room 21.0", c, ("rooms",))
    finally:
        golden.START = START0

def pump_meter():
    c = make({**BASE, C.CONF_MAIN_FUSE_A: 20, C.CONF_POWER_ENTITY: "sensor.pw"}, st(21.0, {"sensor.pw": (2.0, "kW")}))
    print("   ", {k: v for k, v in c.data["power_headroom"].items() if k != "horizon_headroom_kw"})
    show("20 A fuse, a meter on the heat pump only", c, ("holds",))

def stopped_plan():
    for mode in (C.MODE_COMFORT, C.MODE_OFF):
        async def between(coord, i, mode=mode):
            if i < 1: coord._mode = mode
        c = make({**SW, **SEPARATE}, {**SWS, "sensor.tank": (50.0, T)}, cycles=2, between=between)
        for tank in (50.0, 44.0):
            pass
        print("   mode", c.data["mode"], "plan age", c.data["plan_age_minutes"], info(c), "tank", c.data["dhw_temperature"], "status", c.data["optimization_status"])
        show(f"{mode}, one cycle after the last plan", c, ("hot_water", "why_water", "plan_dhw", "your_choice"), symptom="d")

def second_setting():
    h = H.HOUSES["duty_control"]
    c = make(h["config"], {**h["states"], "number.dhw_setpoint": ("unavailable", None), "sensor.tank": (50.0, T)})
    show("pump control by set-points; the hot water set-point is unavailable", c, ("run_pump", "sensors", "obeyed"), symptom="d")
    c = make({**h["config"], C.CONF_HEAT_PUMP_MODE_ENTITY: "select.pump_mode"}, {**h["states"], "select.pump_mode": ("Heating + DHW", None), "number.dhw_setpoint": ("unavailable", None), "number.space_setpoint": ("unavailable", None), "sensor.tank": (50.0, T)})
    show("mode select alive, both set-points unavailable", c, ("run_pump", "sensors"), symptom="d")

def groups():
    g = [{"group_id": "a", "label": "Cellar", "sensor_entity": "sensor.cellar", "comfort_day_c": 16.0, "comfort_night_c": 16.0, "comfort_min_c": 12.0, "comfort_max_c": 20.0},
         {"group_id": "b", "label": "Living", "sensor_entity": "sensor.living"},
         {"group_id": "c", "label": "Bath", "sensor_entity": "sensor.bath", "comfort_day_c": 23.0, "comfort_night_c": 23.0, "comfort_min_c": 22.0, "comfort_max_c": 25.0}]
    from heatpump_optimizer.zone_groups import ZoneGroupSpec
    from dataclasses import asdict
    try:
        from heatpump_optimizer import zone_groups as zg
        full = []
        for item in g:
            d = asdict(ZoneGroupSpec(**{**item}))
            d.pop("from_house", None); full.append(d)
        conf = {**BASE, C.CONF_ZONE_GROUPS: full, **FUSE}
        c = make(conf, st(16.0, {"sensor.cellar": (16.0, T), "sensor.living": (21.0, T), "sensor.bath": (20.0, T)}))
    except Exception as err:
        print("   groups refused:", type(err).__name__, err); raise
    print("   groups in force:", [x.group_id for x in cm._ctx_of(c)._thermal_params.zone_groups], "zone temps planned:", {k: round(float(min(v[1:])), 2) for k, v in (c.plan_result.zone_temps or {}).items()}, info(c))
    show("three zone groups: cellar 16 (lowest 12), living 21, bath 20 (lowest 22); house sensor in the cellar", c, ("rooms", "plan_cold", "sensors"), symptom="c")

def restart():
    h = H.HOUSES["separate_tank"]
    old = make({**SW, **SEPARATE}, {**SWS, **TANK_STATE})
    with at(old.probe_clock):
        hass = FakeHass()
        for e, (v, u) in {**SWS, **TANK_STATE}.items(): hass.states.set(e, FakeState(str(v), last_updated=old.probe_clock, unit=u))
        for title, hand in (("after a reload, before its first plan", dict(old.data)), ("after a restart, before its first plan", None)):
            coord = cm.HeatPumpOptimizerCoordinator(hass, FakeEntry(data={**SW, **SEPARATE}, entry_id=f"house_{next(HOUSE)}"), skip_first_solve=True, reload_handover=hand)
            coord._snapshots_loaded = True
            async def reads(coord=coord):
                await coord._update_current_state(); H.seed(coord)
            coord._async_read_inputs = reads
            try:
                coord.data = asyncio.run(coord._async_update_data())
            except Exception as err:
                print("   update raised", type(err).__name__, err); continue
            coord.probe_clock = old.probe_clock
            print("   plan_read", coord.plan_read, "age", coord.data.get("plan_age_minutes"), "status", coord.data.get("optimization_status"), "action", bool(coord.data.get("current_action")))
            show(title, coord, tuple(r for r, _s, _j in help_page.PAGE_ROWS), symptom="k")

def dst():
    from heatpump_optimizer.plan_step import PLAN_STEP_MINUTES
    golden.START = START0.replace(month=3, day=29, hour=0)
    try:
        conf = {**SW, **MIN20, C.CONF_NIGHT_MIN_OFFSET: 3.0, C.CONF_COMFORT_TEMP_NIGHT: 18.0}
        c = make(conf, st(18.0, {"switch.pump": ("on", None)}), start=golden.START)
        opt = cm._ctx_of(c)._opt_config
        now = c.probe_clock
        from datetime import timezone
        wrong = []
        with at(now):
            for i in range(0, 96):
                page_when = now + timedelta(minutes=15 * i)
                real = (now.astimezone(timezone.utc) + timedelta(minutes=15 * i)).astimezone(now.tzinfo)
                fl = lambda w: float(opt.in_force_at(w).get_temp_bounds(w.hour + w.minute / 60, w)[0])
                if fl(page_when) != fl(real): wrong.append((i, str(real)[11:16], fl(page_when), fl(real)))
        print("   clock-change day, zone", now.tzinfo, "steps judged at another floor than the plan's:", wrong)
        show("29 March, lowest 20 by day, 3 under at night", c, ("plan_cold",))
    finally:
        golden.START = START0

def roles():
    import json
    words = asyncio.run(help_page._words(None, "sv"))
    from heatpump_optimizer import inputs
    seen = {}
    for name in ("separate_tank", "two_zones", "duty_control", "mode_pump", "wood_boiler", "peak_fee_meter", "price_sensor", "combi_layered"):
        h = H.HOUSES[name]
        c = make(h["config"], h["states"])
        for k, r in c.input_health.readings.items():
            if r.entity_id: seen[k] = words.label(k)
    for k, v in sorted(seen.items()): print("  ", k, "->", v, "" if k != v else "   <<< no label")

CASES2 = {f.__name__: f for f in (lower_cold, no_cause, weekend, pump_meter, stopped_plan, second_setting, groups, restart, dst, roles)}
def old_need():
    """A plan of 06:15 asks for the morning's hot water; then the person chooses Comfort, and five hours go by."""
    async def between(coord, i):
        if i < 1: coord._mode = C.MODE_COMFORT
    c = make({**SW, **SEPARATE}, {**SWS, "sensor.tank": (44.0, T)}, cycles=21, between=between, start=START0 + timedelta(hours=6, minutes=15))
    print("   now", c.probe_clock, "mode", c.data["mode"], "plan age", c.data["plan_age_minutes"], info(c), "in a hot water window:", c.data["dhw_in_demand_window"], "windows", c.data["dhw_windows"])
    show("Comfort since five hours, tank 44", c, ("hot_water", "plan_dhw", "plan"), symptom="d", langs=("en", "sv"))

def dst2():
    """The page's floor of each step against the floor at the plan's own instant, on both clock-change days."""
    from zoneinfo import ZoneInfo
    from types import SimpleNamespace as NS
    zone = ZoneInfo("Europe/Stockholm")
    from datetime import datetime
    h = H.HOUSES["separate_tank"]
    conf = {**SW, **SEPARATE, **MIN20, C.CONF_NIGHT_MIN_OFFSET: 3.0, C.CONF_COMFORT_TEMP_NIGHT: 18.0}
    c = make(conf, {**SWS, **TANK_STATE})
    opt = cm._ctx_of(c)._opt_config
    for day in ((2026, 3, 29), (2026, 10, 25)):
        now = datetime(*day, 0, 0, tzinfo=zone)
        saved = dt_util.DEFAULT_TIME_ZONE; dt_util.DEFAULT_TIME_ZONE = zone
        try:
            steps = c._horizon_step_starts(now, 96)
            fl = lambda w: round(float(opt.in_force_at(w).get_temp_bounds(w.hour + w.minute / 60, w)[0]), 2)
            page = [fl(now + timedelta(minutes=15 * i)) for i in range(96)]
            plan = [fl(w.astimezone(zone)) for w in steps]
            bad = [(str(w.astimezone(zone))[11:16], p, q) for w, p, q in zip(steps, page, plan) if p != q]
            # a plan that holds its own floor exactly
            flat = NS(sensor_trajectory=lambda two: [plan[0], *[q + 0.2 for q in plan]])
            got = help_page._lowest_point(opt, {"two_zone_enabled": False}, flat, now)
        finally:
            dt_util.DEFAULT_TIME_ZONE = saved
        print("  ", day, "steps at another floor than the plan's (time, page, plan):", bad)
        print("      a plan 0.2 over its floor at every step reads:", got)

CASES2.update({f.__name__: f for f in (old_need, dst2)})
def outage():
    """The price sensor dies, the last known price runs out: the product's own refresh fails from then on."""
    conf = {**SW, **SEPARATE, C.CONF_PRICE_SOURCE: C.PRICE_SOURCE_ENTITY, C.CONF_PRICE_ENTITY: "sensor.price"}
    c = make(conf, {**SWS, **TANK_STATE, "sensor.price": (0.8, "SEK/kWh")}, cycles=17, start=START0 + timedelta(hours=43, minutes=45))
    print("   last good cycle", c.probe_clock, "age", c.data["plan_age_minutes"], "status", c.data["optimization_status"])
    hass, clock = c.hass, c.probe_clock
    async def reads():  # the product's own order, without weather and sun
        await c._update_current_state()
        await c._fetch_tibber_prices()
    c._async_read_inputs = reads
    good = len(hass.services.calls)
    async def run():
        nonlocal clock
        for i in range(12):
            clock = clock + timedelta(minutes=30); dt_util.freeze(clock)
            for e, (v, u) in {**SWS, **TANK_STATE}.items(): hass.states.set(e, FakeState(str(v), last_updated=clock, unit=u))
            hass.states.set("sensor.price", FakeState("unavailable", last_updated=clock))
            await c.async_refresh()
    with at(clock):
        asyncio.run(run())
        dt_util.freeze(clock)
        print("   six hours later: last_update_success", c.last_update_success, "|", type(c.last_exception).__name__, str(c.last_exception)[:90])
        print("   the coordinator's own plan age", round(c._plan_age_minutes(), 1), "min, stale", c._plan_is_stale(), "| payload: age", c.data["plan_age_minutes"], "stale", c.data["plan_stale"])
        print("   service calls in the good cycle", good, "| in the six hours after", [(d, s) for d, s, *_ in [tuple(x)[:2] if not isinstance(x, dict) else (x.get("domain"), x.get("service")) for x in hass.services.calls[good:]]])
    c.probe_clock = clock
    show("six hours without a price for now", c, ("run_pump", "plan", "why_heat", "why_water", "holds", "your_choice", "hot_water", "plan_cold", "plan_dhw"), symptom="i", langs=("en", "sv"))

def between():
    """Asked at the end of an ordinary half hour (the default interval), and of an hour."""
    for minutes in (30, 60):
        c = make({**SW, C.CONF_OPTIMIZATION_INTERVAL: minutes}, SWS)
        late = c.probe_clock + timedelta(minutes=minutes - 1)
        with at(late): print("   interval", minutes, "asked", minutes - 1, "min after the plan; the coordinator's own age", round(c._plan_age_minutes(), 1))
        show(f"{minutes - 1} min after the plan", c, ("plan",), when=late, langs=("en", "sv"))

CASES2.update({f.__name__: f for f in (outage, between)})
for name in ASKED or CASES2:
    print(f"\n# {name}", flush=True)
    try: CASES2[name]()
    except Exception as err:
        import traceback; print("   FAILED", type(err).__name__, err); traceback.print_exc(limit=-4, file=sys.stdout)
