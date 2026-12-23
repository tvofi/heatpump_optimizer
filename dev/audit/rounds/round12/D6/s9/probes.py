#!/usr/bin/env python3
"""D6-s9 probes: drive the production code that decides a sentence, and compare.

Metric: false_rows = sentences still present in the text file whose stated fact the driven
        production function contradicts, one count per probe (key: the value the function
        returns against the value the sentence states; never the unit's id).
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s9/probes.py [--perturb]
Expected: RESULT da_false_rows=21, RESULT html_false_rows=6; tolerance 0 (counts).
Perturbation: --perturb patches two production symbols in memory so they honour the text:
        disinfection.ON_ATTEMPTS_PER_BOOST is unbounded (the write is then retried on every
        update) and currency.feed_currency returns None (money then follows the instance
        currency). da_false_rows and html_false_rows must each fall by one or more.
Baseline: 3b7bae2f984dbdc4b29666e326816db30af4c2ce. Machine: linux x86-64, 4 cores.
"""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(v, "1")
import asyncio, dataclasses, inspect, json, re, sys, time
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace as NS
from unittest import mock
sys.path[:0] = ["tests", "custom_components"]
from harness import FakeHass, FakeEntry, FakeState  # noqa: E402
import numpy as np  # noqa: E402
from heatpump_optimizer import (away, comfort_band, config_flow, const, currency, device_prefill, disinfection, dhw_draws, entry_config,  # noqa: E402
                                freq_control, grid_fee, heat_curve, legionella, manual_plan, optimizer, price_model,
                                room_source, services, supply_hold, thermal_model as tm, coordinator)
from heatpump_optimizer import runs  # noqa: E402

DA = Path("custom_components/heatpump_optimizer/translations/da.json").read_text(encoding="utf-8")
HTML = re.sub(r"\s+", " ", re.sub(r"<[^>]*>", " ", Path("docs/index.html").read_text(encoding="utf-8")))
NOW = datetime(2026, 1, 15, 12, 0, tzinfo=timezone.utc)
PROBES = []


def probe(file, phrase):
    return lambda f: PROBES.append((file, phrase, f)) or f


# ---- da.json --------------------------------------------------------------------------------
@probe("da", "dog aldrig under 15 °C")
def economy_floor():
    """Economy at night: solve_bands clamps the day floor at 15, get_temp_bounds then subtracts 0.5."""
    cfg = optimizer.OptimizationConfig(min_temp=16.0)
    bands, _ = away.solve_bands(cfg, NS(dhw_min_temp=45.0, dhw_idle_min_temp=40.0), None, (const.ECONOMY_MIN_TEMP_WIDENING,))
    cfg = dataclasses.replace(cfg, min_temp=bands["min_temp"])
    low = cfg.get_temp_bounds(2.0)[0]
    return "night floor", ">= 15.0", low, low < 15.0


@probe("da", "Prissat på samme måde som minimum")
def max_priced_like_min():
    cfg = optimizer.OptimizationConfig()
    opt = optimizer.HeatPumpOptimizer(tm.ThermalModel(tm.ThermalParameters()), cfg)
    t = np.full((2, 2), 20.0); t[0, 1] = 17.0; t[1, 1] = 25.0     # 1 K under 18, 1 K over 24
    pen, _ = opt._comfort_terms_batch(t, t, t, np.array([20.0]), np.array([18.0]), np.array([24.0]), np.array([1.0]))
    return "penalty 1 K under / 1 K over", 1.0, round(float(pen[0] / pen[1]), 2), not np.isclose(pen[0], pen[1])


@probe("da", "Optimeringen planlægger kun med modellen med to tanke, når en føler er tildelt, og en drosslende blandeventil også er sat op")
def two_tank_needs_two_zones():
    def built(zones):
        return tm.ThermalParameters.from_config({const.CONF_WOOD_TANK_TOP_ENTITY: "sensor.w", const.CONF_WOOD_TANK_VOLUME: 750,
            const.CONF_MIXING_VALVE_MODE: "manual", const.CONF_TWO_ZONE_MODE: zones}).two_tank_modelled
    one, two = built("off"), built("on")
    assert two, "control: two zones with probe and valve must model two tanks"
    return "two_tank_modelled with probe+valve, one zone", True, one, not one


def _switch(service, state):
    return disinfection.DisinfectionSwitch({const.CONF_DHW_DISINFECTION_SWITCH_ENTITY: "switch.d",
                                            const.CONF_DHW_DISINFECTION_MODE: "control"}, service, lambda e: state["v"])


@probe("da", "Skrivningen forsøges igen ved hver opdatering")
def disinfection_retry():
    calls = []
    async def refuse(*a, **k): calls.append(a[1]); raise RuntimeError("refused")
    sw = _switch(refuse, {"v": "off"})
    async def go():
        for _ in range(6): await sw.turn_on(dhw_blocked=False)
    asyncio.run(go())
    return "turn_on writes over 6 updates", 6, len(calls), len(calls) != 6


@probe("da", "og Home Assistant afviste kaldet")
def disinfection_not_refused():
    async def accept(*a, **k): return None
    sw = _switch(accept, {"v": "off"})
    asyncio.run(sw.turn_on(dhw_blocked=False))
    return "failed after an accepted call", False, sw.failed, sw.failed


@probe("da", "Pengefelterne i indstillingsdialogen er mærket {configured}")
def money_label():
    hass = NS(config=NS(currency="DKK"), states=NS(get=lambda e: FakeState("1.0", attributes={"unit_of_measurement": "EUR/kWh", "currency": "EUR"})))
    got = currency.figure_currency(hass, "sensor.p")
    return "money-field currency, instance DKK, feed EUR", "DKK", got, got != "DKK"


@probe("da", "Kompressorfrekvensen, som {entity} rapporterede")
def freq_reporter():
    st = {"number.f": FakeState("50", attributes={"min": 20, "max": 90}), "sensor.f": FakeState("80")}
    hz = freq_control.resolve_reading("number.f", "sensor.f", st.get, 20, 90)[0]
    return "reported Hz ({entity}=number.f reads 50)", 50.0, hz, hz != 50.0


@probe("da", "ISO 8601-tidspunkt, hvor tilsidesættelsen holder op med at gælde")
def expiry_cap():
    asked = NOW + timedelta(hours=40)
    slot = [{"start": (NOW + timedelta(hours=1)).isoformat(), "end": (NOW + timedelta(hours=2)).isoformat()}]
    got = manual_plan.build_override(dhw_slots=[], space_slots=slot, expires_at=asked, now=NOW).expires_at
    h = (got - NOW).total_seconds() / 3600
    return "override ends, hours ahead, asked 40", 40.0, h, h != 40.0


@probe("da", "blot i permanent let overtrædelse af et bånd, den aldrig kan opfylde")
def night_above_day_in_band():
    lo, hi, day, night = 18.0, 24.0, 20.0, 21.0
    found = comfort_band.violations({const.CONF_MIN_TEMP: lo, const.CONF_MAX_TEMP: hi, const.CONF_COMFORT_TEMP_DAY: day,
                                     const.CONF_COMFORT_TEMP_NIGHT: night, "target_temperature": 21.0}, {})
    keys = [v[1] for v in (dataclasses.astuple(x) for x in found)]
    outside = not (lo <= day <= hi and lo <= night <= hi)
    return f"targets outside the band when {keys} is raised", True, outside, bool(keys) and not outside


@probe("da", "Hvordan de to tanke er forbundet: adskilte, eller forbundet med et top- og et bundrør.\"")
def coupling_other_layout():
    try:
        services._refuse_plumbing("valve_upper_direct_slab", {const.CONF_TANK_COUPLING: "separate"}, {}, None); refused = False
    except Exception as e:  # noqa: BLE001 - the refusal is the measurement
        refused = type(e).__name__ == "ServiceValidationError"
    return "tank_coupling accepted on another layout (limit unstated)", True, not refused, refused


@probe("da", "intet krediteres, og den forsøges igen cirka en dag senere")
def legionella_retry():
    def hours(cfg):
        g = NS(_params=lambda: NS(dhw_legionella_interval_days=7.0), _config=cfg)
        g._has_probe = lambda: legionella.LegionellaGuard._has_probe(g)
        return legionella.LegionellaGuard._retry_hours(g)
    assert hours({const.CONF_DHW_TEMP_ENTITY: "sensor.t"}) == 24.0, "control: a probe gives a day"
    h = hours({})
    return "retry hours without a tank sensor", 24.0, h, h != 24.0


@probe("da", "samt øvre grænse ved lagret afgivelse")
def rated_is_no_bound():
    spec = room_source.RoomSpec("a", "masonry", True, "both", "sensor.s", None, None, 0.05, 20.0, 2.0, 12.0, 1.0, 2.0)
    out = room_source.slot_forecast(spec, room_source.SlotState(release_kw=5.0, stored_kwh=60.0), 4, 0.5)
    return "stored forecast peak kW, rated 2.0", "<= 2.0", round(float(np.max(out)), 2), float(np.max(out)) > 2.0


@probe("da", "det målte indløbsvand plus dette")
def flow_lift():
    k = tm.start_flow_min_lift_k({const.CONF_FLOW_MIN_LIFT_K: 2.0}, 6.0)
    return "lift K, configured 2.0, pump start hysteresis 6.0", 2.0, k, k != 2.0


@probe("da", "der er intet fremløbssætpunkt med målt gennemstrømning")
def sysid_needs_power_not_flow():
    base = {const.CONF_PUMP_DUTY_MODE: "control", const.CONF_SPACE_SETPOINT_ENTITY: "number.s", const.CONF_SPACE_SETPOINT_UNIT: "flow"}
    no_meter, with_power = tm.ceiling_probe_install(base), tm.ceiling_probe_install({**base, const.CONF_POWER_ENTITY: "sensor.p"})
    return "armed with a power meter and no water-flow meter", False, with_power, with_power and not no_meter


@probe("da", "Læst fra pumpens register for DHW normalt setpunkt (0194H), gange 0,1.")
def prefill_scale():
    scale = device_prefill._TUYA_HEAT_PUMP[("number", "DHWSET")][1]
    return "device pre-fill scale", 0.1, scale, scale != 0.1


@probe("da", "Bruges til at læse dine timepriser på el")
def tibber_resolution():
    seen = []
    async def post(session, token, body): seen.append(body); return 401, None
    with mock.patch.object(price_model, "_tibber_post", post):
        asyncio.run(price_model.pull_prices(None, {const.CONF_TIBBER_TOKEN: "x"}))
    q = "QUARTER" in json.dumps(seen[0]).upper()
    return "first Tibber query", "hourly", "quarter-hourly" if q else "hourly", q


@probe("da", "ellers tænder optimeringen den igen inden for et minut")
def restart_wait():
    m = runs.MIN_PAUSE.total_seconds() / 60
    sw = FakeState("off"); inp = NS(mode=const.MODE_AUTO, action={}, config={}, plan=None)
    with mock.patch.object(supply_hold, "_held_for", lambda *a: timedelta(minutes=1)), \
         mock.patch.object(supply_hold, "_ends_soon", lambda *a: False):
        got = supply_hold.hold_supply(NS(supply_held=False, held_until=None), lambda: inp, NS(active=lambda *a: False), True, NOW)
    return f"ON written 1 min after a hand switch-off (minimum pause {m:g} min)", True, got, got is None


@probe("da", 'kurven \\"Nederste etage (modelleret)\\"')
def modelled_series_name():
    card = Path("custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js").read_text(encoding="utf-8")
    names = re.findall(r'"series\.lower_floor_modelled": "([^"]+)"', card)
    return "Danish series name on the card", "Nederste etage (modelleret)", "Underetage (modelleret)" if "Underetage (modelleret)" in names else names, "Nederste etage (modelleret)" not in names


@probe("da", "Dine sensorer og andre tildelte entiteter")
def reset_keeps_entities():
    opts = {const.CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES: ["sensor.a"], const.CONF_HEAT_PUMP_FAULT_ENTITY: "binary_sensor.f"}
    dropped = sorted(entry_config.settings_of({}, opts)[1])
    return "assigned entities a settings reset drops", [], dropped, bool(dropped)


@probe("da", "felter for spidstarif, som du stadig kan redigere")
def dso_edits_kept():
    product = next(k for k in grid_fee.CATALOG if grid_fee.apply_catalog(k)) if hasattr(grid_fee, "CATALOG") else next(
        o for o in json.loads(DA)["selector"]["dso_product"]["options"] if grid_fee.apply_catalog(o))
    written = config_flow._apply_dso_catalog({const.CONF_DSO_PRODUCT: product}, {}, None)
    key = next(k for k, v in written.items() if isinstance(v, (int, float)) and not isinstance(v, bool))
    edited = {**written, key: written[key] + 1}
    again = config_flow._apply_dso_catalog(dict(edited), {}, None)
    return f"{key} after an edit and a save ({product})", edited[key], again[key], again[key] != edited[key]


@probe("da", "stiger komfortbunden med netop den forventede fejl")
def margin_scaled():
    ctx = NS(_config=NS(confidence_margins_enabled=True), _opt_config=NS(time_step_minutes=60))
    c = NS(_ctx=ctx, _accuracy=NS(trust=lambda: 0.75, sigma=lambda lead: 0.4))
    m = float(coordinator.HeatPumpOptimizerCoordinator._confidence_margins(c, 3)[0])
    return "floor raise K, expected error 0.4 and trust 0.75", 0.4, round(m, 3), not np.isclose(m, 0.4)


# ---- docs/index.html ------------------------------------------------------------------------
@probe("html", "Monetary units follow your instance currency")
def page_currency():
    return money_label()


@probe("html", "stay unavailable until they do")
def heavy_day_after_one():
    from heatpump_optimizer import sensor
    d = dhw_draws.DrawStats()
    d.fold(NOW, "06-09", 2.0); d.fold(NOW + timedelta(days=1), "06-09", 0.0)
    label = "06-09"
    data = {"dhw_draw_stats": {label: {"events": d.count(label), "p90_kwh": d.quantile(label, 0.9)}}}
    s = sensor.DHWHeavyDaySensor.__new__(sensor.DHWHeavyDaySensor)
    s._data = lambda: data
    s.coordinator = NS(last_update_success=True, data=data)
    base = sensor.HeatPumpOptimizerSensorBase
    with mock.patch.object(base, "available", property(lambda self: True)):
        ok = s.available
    return f"heavy-day sensor available after {d.count(label)} occurrence", False, ok, bool(ok) and s.native_value == 2.0


@probe("html", "Every learner is snapshotted weekly")
def snapshot_coverage():
    class Any_:
        def __getattr__(self, n): return Any_()
        def __call__(self, *a, **k): return {}
    taken = set(coordinator.HeatPumpOptimizerCoordinator._learner_snapshot_payloads(Any_()))
    stores = {n for n, _ in coordinator._FACTORY_VOID}
    miss = sorted(stores - taken)
    return "learned stores absent from the weekly snapshot", [], miss, bool(miss)


@probe("html", "a heat-pump on/off decision and an integer parallel shift")
def mqtt_payload():
    sent = []
    class S:
        async def async_call(self, d, s, data, **k): sent.append(data)
    asyncio.run(heat_curve.publish_ecl110_topics(NS(services=S()), "ecl/set", None, 0, False, 3, {"displace": 3, "heat_pump_on": True}))
    pay = [m["payload"] for m in sent]
    return "payloads on the offset topic", "on/off and shift", pay, pay == ["3"]


@probe("html", "buys the recovery heat in the cheapest hours before you get home")
def recovery_ignores_price():
    async def est(_): return 4.0
    cfg = away.AwayConfig.from_config({}) if hasattr(away.AwayConfig, "from_config") else None
    cfg = cfg or NS(presence_entity=None, away_temperature=16.0, away_dhw_min_temperature=40.0)
    def st(h):
        return asyncio.run(away.resolve(cfg, now=NOW, presence_raw=None, presence_attributes=None, return_raw=None, comfort_temp=21.0,
                           estimate_recovery=est, override_active=True, override_return_time=NOW + timedelta(hours=h)))
    # 12 h before return, inside the plan's 24 h horizon: every step still solves at the setback
    s = st(12); start = next(h for h in range(24, 0, -1) if st(h).recovery_active)
    temp = away._setback_target(s)
    priced = [p for p in inspect.signature(away.resolve).parameters if "price" in p]
    return f"comfort target 12 h before return (recovery starts {start} h before, price inputs {priced})", 21.0, temp, temp == 16.0 or (temp is not None and temp < 21.0 and not priced)


@probe("html", "Complete automation examples using only the entities and services the integration creates")
def automation_examples():
    text = Path("docs/automations.md").read_text(encoding="utf-8")
    yaml = "\n".join(re.findall(r"```yaml(.*?)```", text, re.S))
    services_ = json.loads(Path("custom_components/heatpump_optimizer/translations/en.json").read_text())["services"]
    calls = set(re.findall(r"(?:service|action):\s*([a-z_]+\.[a-z_]+)", yaml)); ents = set(re.findall(r"entity_id:\s*([a-z_]+\.[a-z0-9_]+)", yaml))
    alien = sorted(c for c in calls if c.startswith("notify.")) + sorted(e for e in ents if "heat_pump" not in e and "heatpump" not in e)
    assert services_
    return "entities and services not created here", [], alien, bool(alien)


def main():
    if "--perturb" in sys.argv:
        disinfection.ON_ATTEMPTS_PER_BOOST = 10**6
        currency.feed_currency = lambda *a, **k: None
    c0, t0 = time.process_time(), time.thread_time()
    n = {"da": 0, "html": 0}; ran = 0
    for file, phrase, f in PROBES:
        present = phrase in (DA if file == "da" else HTML)
        try: what, says, does, wrong = f(); ran += 1
        except Exception as e: print(f"ERROR {f.__name__}: {type(e).__name__}: {e}"); continue
        hit = bool(present and wrong); n[file] += hit
        print(f"{'FALSE' if hit else 'ok   '} {file} {f.__name__}: {what}: text says {says!r}, code gives {does!r}{'' if present else ' (sentence absent)'}")
    print(f"RESULT probes_run={ran} count\nRESULT da_false_rows={n['da']} count\nRESULT html_false_rows={n['html']} count")
    print(f"RESULT thread_factor={(time.process_time()-c0)/max(1e-9, time.thread_time()-t0):.3f} ratio")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    sw = next((l.split()[1] for l in open('/proc/vmstat') if l.startswith('pswpin')), '0') if os.path.exists('/proc/vmstat') else '0'
    print(f"RESULT swapins={sw} count")
    return 0 if ran == len(PROBES) else 1


if __name__ == "__main__":
    sys.exit(main())
