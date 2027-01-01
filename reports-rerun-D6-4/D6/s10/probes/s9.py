"""D6-s10 s9: solve-level claims of /root/work/s9.txt (fi.json options field descriptions)."""
import asyncio
import contextlib
import json
import pickle
import sys
from dataclasses import replace
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from pathlib import Path
from types import SimpleNamespace as NS

import numpy as np

from probelib import check

sys.path.insert(0, "dev/audit/harnesses")
import golden as G  # noqa: E402
import profiles as PR  # noqa: E402
import r12_d6_coordinator_claims as H  # noqa: E402
from harness import FakeState  # noqa: E402
from homeassistant.util import dt as dt_util  # noqa: E402
from heatpump_optimizer import (  # noqa: E402
    away, config_flow as cf, const as C, coordinator as co, heat_energy, inputs, quick_setup, sysid, tariff as T, thermal_model as TM, valve_store as VS,
)

run = asyncio.run
NOW = H.NOW
TP = TM.ThermalParameters.from_config
S = json.loads(Path("custom_components/heatpump_optimizer/strings.json").read_text())["options"]["step"]


def U(h):
    return "translations/fi.json#" + h


@contextlib.contextmanager
def clock(at=NOW):
    """Frozen time, and the coordinator's solve in this process (a worker start costs seconds)."""
    async def here(_hass, fn, *args):
        return fn(*pickle.loads(pickle.dumps(args)))  # the copy the worker would get

    saved, co._await_process = co._await_process, here
    dt_util.freeze(at)
    try:
        yield
    finally:
        dt_util.freeze(None)
        co._await_process = saved


def solve(spec, opt_over=None, params=None, away_state=None, **over):
    b = G.make(**spec)
    o = b["optimizer"]
    for k, v in (opt_over or {}).items():
        setattr(o.config, k, v)
    for k, v in (params or {}).items():
        setattr(o.model.params, k, v)
    if away_state is not None:
        o.config = replace(o.config, **away.solve_bands(o.config, o.model.params, away_state)[0])
    kw = dict(initial_state=b["state"], prices=b["prices"], outdoor_temps=b["outdoor"], wind_speeds=b["wind"],
              precipitation=b["rain"], solar_radiation=b["solar"], start_time=G.START)
    kw.update(over)
    return o.optimize(inputs=PR.solve_inputs(**kw))


WINTER = (("winter_typical", "winter_cold"), ("winter_extreme", "winter_cold"))
FLAT = np.full(96, 1.2)


def spec(pp="winter_typical", wp="winter_cold", **kw):
    return dict(price_profile=pp, weather_profile=wp, dhw=False, **kw)


# ---------------- buffer tank ------------------------------------------------
def buffer_between():
    p = TP({C.CONF_BUFFER_TANK_VOLUME: 500.0, C.CONF_MIXING_VALVE_MODE: "manual"})
    m = TM.ThermalModel(p)

    def step(tank, kw):
        s = TM.ThermalState(room_temperature=21.0, slab_temperature=22.0, buffer_tank_temperature=tank)
        return m.simulate_step(s, kw, -5.0, dt_hours=1.0)

    for_pump = step(35.0, 5.0).buffer_tank_temperature > step(35.0, 0.0).buffer_tank_temperature
    hot, cold = step(55.0, 0.0), step(22.0, 0.0)
    return for_pump and hot.slab_temperature > cold.slab_temperature and hot.buffer_tank_temperature < 55.0


for uid in ("a3c0039bc9.1", "4ee415644d.1"):
    check(U(uid), "pump heat goes into the buffer and the heating circuits draw from it", buffer_between)
check(U("4ee415644d.1"), "the yes answer records a store-sized 500 l, which a throttling valve turns into a store",
      lambda: quick_setup.QUICK_SETUP_BUFFER_VOLUME == 500.0 > C.DEFAULT_BUFFER_TANK_VOLUME
      and TP({C.CONF_BUFFER_TANK_VOLUME: 500.0, C.CONF_MIXING_VALVE_MODE: "manual"}).buffer_tank_volume == 500.0)


# ---------------- wood furnace -------------------------------------------------
def same_loop():
    s = spec(hours=8, config_overrides={C.CONF_MIXING_VALVE_MODE: "manual"})
    fire = solve(s, external_heat_kw=np.full(32, 4.0))
    none = solve(s)
    return float(np.sum(fire.power_schedule)) < float(np.sum(none.power_schedule))


check(U("6abff6c1a0.1"), "fire heat enters the heating system the pump serves: the plan buys less pump energy (furnace itself external)", same_loop)


# ---------------- hybrid source ----------------------------------------------
def hyb(pp, cost):
    s = spec(pp, hours=6, config_overrides={C.CONF_MIXING_VALVE_MODE: "manual"})
    src = VS.SecondSource(capacity_kw=np.full(24, 100.0), hold_temp_c=None, design_spread_k=C.DEFAULT_HYBRID_SOURCE_DESIGN_SPREAD_K)
    r = solve(s, second_source=src, source_cost=np.full(24, cost))
    b = G.make(**s)
    cop = np.array([b["optimizer"].model.compute_cop(t) for t in b["outdoor"]])
    return np.array(r.power_schedule), np.array(r.source_kw_schedule), b["prices"] / cop


def pump_only_cheaper():
    for pp, _w in WINTER:  # 6 h horizon from midnight: a source solve is slow
        dear, _s0, heat_price = hyb(pp, 100.0)
        cost = float(np.median(heat_price))
        pump, source, heat_price = hyb(pp, cost)
        cheap = hyb(pp, 0.001)[0]
        on = pump > 0.05
        if not (source.sum() > 0 and on.any() and heat_price[on].max() <= cost * 1.02 and cheap.sum() < 0.05 * dear.sum()):
            return False
    return True


check(U("c002726e5f"), "pump heat is planned only where its cost per kWh of heat is at or below the source's", pump_only_cheaper)


def source_never_switched():
    hass, _e, k = H._seed_coordinator("minimal", {
        C.CONF_MIXING_VALVE_MODE: "manual", C.CONF_HYBRID_SOURCE_ENABLED: True,
        C.CONF_HYBRID_SOURCE_AVAILABILITY_ENTITY: "switch.boiler", C.CONF_HYBRID_SOURCE_COST: 0.1,
        C.CONF_HYBRID_SOURCE_CAPACITY_KW: 10.0}, {"switch.boiler": "on"})
    calls = []

    async def call(domain, service, data=None, *a, **kw):
        calls.append(json.dumps([domain, service, data], default=str))

    hass.services.async_call = call
    with clock():
        k._mode = "auto"
        run(k._async_update_data())
    r = k._optimization_result
    return sum(r.source_kw_schedule or [0]) > 0 and not any("switch.boiler" in c for c in calls)


check(U("c002726e5f"), "a cycle that plans the source writes nothing to the source's switch", source_never_switched)


# ---------------- tuning weights ----------------------------------------------
@lru_cache(maxsize=None)
def weighted(pp, key, value):
    r = solve(spec(pp), {key: value})
    return r.predicted_cost, float(np.mean(np.abs(np.array(r.room_temp_trajectory) - 21.0)))


check(U("fb1064e657.1"), "raising comfort weight pulls the room nearer target and costs more, against price weight",
      lambda: weighted("winter_typical", "comfort_weight", 20.0)[1] < weighted("winter_typical", "comfort_weight", 1.0)[1]
      and weighted("winter_typical", "comfort_weight", 20.0)[0] > weighted("winter_typical", "comfort_weight", 1.0)[0])


def most_effective():
    def span(pp, key, lo, hi):
        return abs(weighted(pp, key, hi)[0] - weighted(pp, key, lo)[0])

    return all(span(pp, "comfort_weight", 0.1, 20.0) >= span(pp, "price_weight", 0.1, 10.0) for pp, _w in WINTER)


check(U("fb1064e657.1"), "over each slider's full range comfort weight moves plan cost at least as much as price weight", most_effective)


# ---------------- wear autotune ------------------------------------------------
def plan_of(over):
    _h, _e, k = H._seed_coordinator("dhw", over)
    with clock():
        run(k._update_current_state())
        run(k.async_run_optimization())
    r = k._optimization_result
    return np.round(np.r_[r.power_schedule, r.dhw_power_schedule], 6), k._effective_cycling_cost()


def only_wear_changes_plans():
    wear = {C.CONF_COMPRESSOR_REPLACEMENT_COST: 100000.0, C.CONF_COMPRESSOR_RATED_STARTS: 1000}
    base, c0 = plan_of({})
    priced, c1 = plan_of(wear)
    tiles, c2 = plan_of({C.CONF_PRICE_TILES_ENABLED: True})
    tuned, c3 = plan_of({**wear, C.CONF_WEAR_AUTOTUNE_ENABLED: True})
    return (np.array_equal(base, priced) and np.array_equal(base, tiles) and c0 == c1 == c2 == 0.0 and c3 == 100.0
            and not np.array_equal(base, tuned))


check(U("2520ba684d"), "price tiles and priced wear leave the plan as it was; wear autotune changes it (scores, reports, narrative have no switch)",
      only_wear_changes_plans)


# ---------------- heat curve ------------------------------------------------------
def curve_shift():
    for pp in ("winter_typical", "winter_extreme", "shoulder"):
        s = spec(pp, "shoulder" if pp == "shoulder" else "winter_cold")
        r, f = solve(s), solve(s, prices=FLAT)
        d, p = np.array(r.displace_schedule), np.array(r.prices)
        cheap, dear = p <= np.quantile(p, .25), p >= np.quantile(p, .75)
        flat = np.array(f.displace_schedule)
        gap = d[cheap].mean() - d[dear].mean()
        if not gap > flat[cheap].mean() - flat[dear].mean() + 1.0:
            return False
    return True


check(U("7bb6cb9b4e"), "planned offset is higher in the cheap quarter than the dear quarter; flat prices give no such gap", curve_shift)


def three_ways():
    _h, _e, k = H._seed_coordinator("dhw", {C.CONF_ECL110_DISPLACE_SET_TOPIC: "a/set",
                                            C.CONF_HEAT_CURVE_DISPLACE_ENTITY: "number.n"},
                                    {"number.n": {"state": "0", "attributes": {"min": -10, "max": 10, "step": 1, "unit_of_measurement": "°C"}}})
    got = []

    async def call(domain, service, data=None, *a, **kw):
        got.append((domain, service))

    k.hass.services.async_call = call
    k._mode = "auto"
    with clock():
        run(k.async_publish_ecl110_command(displace_value=3.0, heat_pump_on=True))
    return ("mqtt", "publish") in got and any(d == "number" for d, _ in got) and len(
        {C.HEAT_CURVE_KIND_OFFSET, C.HEAT_CURVE_KIND_PERSISTENT}) == 2


check(U("7bb6cb9b4e"), "the offset goes to the MQTT topic and to a number entity; offset and stored-setting kinds both exist", three_ways)


# ---------------- optional emitter fields ------------------------------------------
def optional(field):
    schema = cf._emitter_fields({C.CONF_TWO_ZONE_MODE: "on"})
    import voluptuous as vol
    marker = next(m for m in schema if str(m.schema) == field)
    return isinstance(marker, vol.Optional) and vol.Schema(schema)({}) == {}


for n, field in enumerate(("upper_emitter_kinds", "upper_radiators_size", "upper_floor_size", "upper_fan_convectors_size",
                           "lower_emitter_kinds", "lower_radiators_size", "lower_floor_size", "lower_fan_convectors_size")):
    check(U(f"5a438c0b4d.{31 + n}"), f"{field} may be left out of the submission", lambda field=field: optional(field))


# ---------------- wind sensitivity ------------------------------------------------------
def preheats():
    for pp in ("flat", "winter_typical"):
        wind = np.zeros(96)
        wind[48:72] = 12.0
        s = spec(pp)

        def before(sens, w):
            return float(np.sum(solve(s, params={"wind_sensitivity": sens}, wind_speeds=w).power_schedule[:48]))

        calm = before(0.15, np.zeros(96)) - before(0.02, np.zeros(96))
        windy = before(0.15, wind) - before(0.02, wind)
        if not (windy > 0.5 and abs(calm) < 0.05):
            return False
    return True


check(U("7b7ea1da99.1"), "with a windy spell forecast, higher sensitivity buys more heat beforehand; calm forecast: no change", preheats)


# ---------------- COP part-load -----------------------------------------------------------
def derate_zero():
    base = {C.CONF_HEAT_PUMP_MIN_POWER: 1.0, C.CONF_HEAT_PUMP_MAX_POWER: 5.0}
    p = TP(base)
    p.cop_partload_derate = 0.0
    flat = {round(float(TM.partload_factor(p, x)), 9) for x in (1.0, 3.0, 5.0)}
    p.cop_partload_derate = 0.1
    return flat == {1.0} and len({round(float(TM.partload_factor(p, x)), 9) for x in (1.0, 3.0, 5.0)}) > 1


check(U("63fc475398"), "derate 0 makes COP independent of power, 0.1 does not (0.05-0.15 for real units is external)", derate_zero)


# ---------------- peak tariff ---------------------------------------------------------------
def offpeak_free():
    load, plan = np.zeros(96), np.full(96, 5.0)

    def cost(f):
        factors = np.full(24, f)
        return T.peak_cost(plan, load, T.PeakBilling(threshold_kw=0.0, price_per_kw=50.0, window_minutes=60, dt_hours=0.25,
                                                     window_factors=factors))

    return cost(0.0) == 0.0 and cost(1.0) > cost(0.5) > 0.0


check(U("d95a039dc1"), "off-peak factor 0 bills stacked off-peak hours nothing, 0.5 half (market half-rate external)", offpeak_free)


def stacks(pp, factor):
    r = solve(dict(price_profile=pp), {"peak_price_per_kw": 60.0, "peak_threshold_kw": 3.0, "peak_offpeak_factor": factor,
                                       "peak_hours": T.peak_tariff_hours("06:00-22:00")})
    hourly = (np.array(r.power_schedule) + np.array(r.dhw_power_schedule)).reshape(24, 4).mean(1)
    return float(max(hourly[:6].max(), hourly[22:].max()))


check(U("d95a039dc1"), "with factor 0 the plan stacks a higher night peak than when night counts in full",
      lambda: all(stacks(pp, 0.0) > stacks(pp, 1.0) + 1.0 for pp, _w in WINTER))


def one_peak():
    load, plan = np.zeros(96), np.zeros(96)
    plan[24:36] = 5.0
    days = T.plan_window_days(24, 60, datetime(2026, 1, 15))

    def cost(distinct):
        return T.peak_cost(plan, load, T.PeakBilling(threshold_kw=0.0, price_per_kw=10.0, window_minutes=60, dt_hours=0.25,
                                                     peaks_averaged=3, window_days=days, distinct_days=distinct))

    return abs(cost(True) - 50.0) < 1e-6 and abs(cost(False) - 150.0) < 1e-6 and C.DEFAULT_PEAK_TARIFF_DISTINCT_DAYS is True


check(U("3c9eed03b6"), "by default three high hours of one morning bill as one peak (Swedish tariffs themselves external)", one_peak)


# ---------------- away -------------------------------------------------------------------------
def recovery_cheap():
    for pp, _w in WINTER:
        s = spec(pp, "winter_mild")

        def st(ret):
            return away.AwayState(active=True, setback_temperature=12.0, target_temperature=12.0,
                                  return_time=None if ret is None else G.START + timedelta(hours=ret), hours_until_return=ret)

        cold = dict(state_overrides={"room_temperature": 19.0, "slab_temperature": 19.5},
                    config_overrides={C.CONF_MIN_TEMP: 19.0})
        s = {**s, **cold}
        gone, back = solve(s, away_state=st(None)), solve(s, away_state=st(18.0))
        prices = np.array(back.prices)
        n = int((18.0 - away.RECOVERY_MARGIN_HOURS) * 4)
        extra = np.maximum(np.array(back.power_schedule[:n]) - np.array(gone.power_schedule[:n]), 0.0)
        room = back.room_temp_trajectory
        if not (extra.sum() > 2.0 and room[n] > gone.room_temp_trajectory[n] + 1.0
                and float(extra @ prices[:n]) / extra.sum() < min(prices[:n].mean(), prices[int(18 * 4)]) - 0.1):
            return False
    return True


check(U("38e38ca30e"), "a stated return adds heat before it, bought below the mean and below the arrival price", recovery_cheap)


# ---------------- staleness ----------------------------------------------------------------------
def flatline_learned_and_kept():
    def reader(on):
        hass = H.FakeHass()
        hass.states.set("sensor.indoor", FakeState("21.4", last_updated=NOW - timedelta(days=3)))
        cfg = {C.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor"}
        return inputs.InputReader(hass, cfg, enabled=on).read(C.CONF_INDOOR_TEMP_ENTITY)

    with clock():
        return reader(False).ok and not reader(True).ok


check(U("bc634ae813"), "with the watchdog off a days-old reading is accepted as current, with it on it is refused", flatline_learned_and_kept)


def learned_survives():
    hass, entry, k = H._seed_coordinator("dhw", {C.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
                                                 C.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
                                                 C.CONF_STALENESS_ENABLED: False})
    stale = NOW - timedelta(days=3)
    hass.states.set("sensor.indoor", FakeState("21.4", last_updated=stale))
    hass.states.set("sensor.outdoor", FakeState("-10.0", last_updated=stale))
    for i in range(16):
        with clock(NOW.replace(hour=0) + timedelta(minutes=30 * i)):
            run(k._update_current_state())
    learned = k._learned.house_heat_loss_scale
    with clock():
        run(k._learned.async_save())
        k2 = type(k)(hass, entry)
        run(k2._learned.async_load())
    return abs(learned - 1.0) > 1e-6 and abs(k2._learned.house_heat_loss_scale - learned) < 1e-9


check(U("bc634ae813"), "the house learner moves on the flat line and the moved scale is restored after a restart", learned_survives)


# ---------------- sysid ------------------------------------------------------------------------------
def small_step():
    e = sysid.SystemIdentification(sysid.SysIdConfig())
    e._baseline_temp = 21.0
    return e._over_excursion(22.0) and e._over_excursion(20.0) and not e._over_excursion(21.5) and e.config.max_excursion_c < 1.0


check(U("2cc7494f26"), "the house step is held within 0.8 degC and aborts beyond it (whether that is noticed is human)", small_step)


# ---------------- meters -----------------------------------------------------------------------------
BASE = {C.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor", C.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor",
        C.CONF_POWER_ENTITY: "sensor.p", C.CONF_COP_LEARNING_ENABLED: True}


@lru_cache(maxsize=None)
def cycles(energy, heat, n=8):
    over = dict(BASE)
    if energy:
        over[C.CONF_ENERGY_ENTITY] = "sensor.e"
    if heat:
        over[C.CONF_HEAT_ENERGY_ENTITY] = "sensor.h"
    hass, _e, k = H._seed_coordinator("minimal", over)
    spans = []
    orig = k._learned._async_learn_house

    async def spy(interval, span_heat_kw=None):
        if span_heat_kw is not None:
            spans.append(span_heat_kw)
        return await orig(interval, span_heat_kw)

    k._learned._async_learn_house = spy
    elec = 100.0
    drawn = []
    for i in range(n):
        at = NOW + timedelta(hours=10, minutes=30 * i)

        def put(eid, v, unit, cls=None):
            hass.states.set(eid, FakeState(str(v), attributes={"unit_of_measurement": unit, "device_class": cls}, last_updated=at))

        kw = max(float(k._commanded_power()), 2.0)
        drawn.append(kw)
        elec += 0.5 * kw
        put("sensor.indoor", 21.0 - 0.02 * i, "°C")
        put("sensor.outdoor", -5.0, "°C")
        put("sensor.p", kw, "kW", "power")
        put("sensor.e", elec, "kWh", "energy")
        put("sensor.h", 3.0 * elec, "kWh", "energy")
        with clock(at):
            k._mode = "auto"
            run(k._async_update_data())
    r = k._optimization_result
    return dict(plan=np.round(np.r_[r.power_schedule, r.dhw_power_schedule], 6).tolist(),
                learned=(k._learned.house_heat_loss_scale, k._learned.cop_scale, k._learned.cop_samples),
                cop=k._learned.measured_cop.cop, spans=spans, drawn=drawn)


def energy_alone_inert():
    a, b = cycles(False, False), cycles(True, False)
    moved = cycles(True, True)
    return a["plan"] == b["plan"] and a["learned"] == b["learned"] and moved["learned"] != b["learned"]


check(U("0c45a43fb3"), "with or without the electric counter alone, plan and learned values match over 8 cycles; adding heat counter differs",
      energy_alone_inert)
check(U("ce99fb6f1f"), "heat plus electric counter gives a measured COP; the electric counter alone gives none",
      lambda: cycles(True, True)["cop"] is not None and cycles(True, False)["cop"] is None)
def span_reaches_house():
    _h, _e, k = H._seed_coordinator("minimal", {**BASE, C.CONF_ENERGY_ENTITY: "sensor.e", C.CONF_HEAT_ENERGY_ENTITY: "sensor.h"})
    got = []

    async def spy(interval, span_heat_kw=None):
        got.append(span_heat_kw)
        return True

    k._learned._async_learn_house = spy
    k._commanded_split = lambda: (2.0, 0.0)
    meter = heat_energy.meter_of(k)
    for i, at in enumerate((NOW, NOW + timedelta(hours=2))):
        meter.observe_counters(at, 100.0 + 12.0 * i, 50.0 + 4.0 * i, configured=True, cadence_h=4.0, bounds_h=(1.0, 6.0), max_heat_kw=20.0)
        if i == 0:
            meter.settle({}, (0.0, 0.0), (TM.ThermalState(), at))
    with clock(NOW + timedelta(hours=2)):
        run(k._learned._async_learn_span({"house": True, "lower": False, "cop": False}))
    return len(got) == 1 and abs(got[0] - 6.0) < 1e-6


check(U("ce99fb6f1f"), "a closed counter span hands the house heat-loss learner the delivered 12 kWh over 2 h as 6 kW", span_reaches_house)


# thermal power
def thermal(power_source="auto", with_thermal=True):
    over = {**BASE, C.CONF_CAPACITY_CURVE_ENABLED: True, C.CONF_POWER_SOURCE: power_source}
    if with_thermal:
        over[C.CONF_THERMAL_POWER_ENTITY] = "sensor.q"
    hass, _e, k = H._seed_coordinator("dhw", over)
    for eid, v, unit in (("sensor.indoor", 21.0, "°C"), ("sensor.outdoor", -5.0, "°C"), ("sensor.p", 2.0, "kW"), ("sensor.q", 5.5, "kW")):
        hass.states.set(eid, FakeState(str(v), attributes={"unit_of_measurement": unit}, last_updated=NOW))
    with clock():
        k._mode = "auto"
        run(k._async_update_data())
        learned = k._learned
        before = learned.cop_scale
        ref = (3.0, False, None)
        learned._fold_cop_evidence(2.0, 2.0, learned.flow_bias.heat_output_kw, ref)
    return NS(replayed=learned.measured_heat_kw(), cop=learned.measured_cop.cop, scale=learned.cop_scale - before,
              cap=dict(learned.capacity_envelope), install=TM.probe_install(over))


check(U("b849f2834f"), "with power and thermal meters the COP is recorded as measured; without thermal none",
      lambda: thermal().cop is not None and thermal(with_thermal=False).cop is None)
check(U("b849f2834f"), "house-loss replay and capacity curve both take the metered 5.5 kW",
      lambda: abs(thermal().replayed - 5.5) < 1e-6 and any(abs(v[0] - 5.5) < 1.5 for v in thermal().cap.values())
      and thermal(with_thermal=False).replayed is None and not thermal(with_thermal=False).cap)

check(U("0f5bae794c"), "only metered heat over metered power is recorded as a measured COP; an estimated power meter is not",
      lambda: thermal("meter").cop is not None and thermal("estimate").cop is None)
check(U("0f5bae794c"), "the COP scale learner trains on metered and on estimated power",
      lambda: thermal("meter").scale != 0 and thermal("estimate").scale != 0)
check(U("0f5bae794c"), "the capacity curve learner also trains on an estimated power meter",
      lambda: bool(thermal("meter").cap) and bool(thermal("estimate").cap))


# ---------------- backup heater -----------------------------------------------------------------
def element(power, entity):
    over = {}
    if power:
        over[C.CONF_POWER_ENTITY] = "sensor.p"
    if entity:
        over[C.CONF_HEAT_PUMP_BACKUP_HEATER_ENTITY] = "binary_sensor.b"
    hass, _e, k = H._seed_coordinator("dhw", over)
    hass.states.set("sensor.p", FakeState("12.0", attributes={"unit_of_measurement": "kW"}, last_updated=NOW))
    hass.states.set("binary_sensor.b", FakeState("on", last_updated=NOW))
    k._commanded_power = lambda: 3.0
    with clock():
        run(k._update_current_state())
        run(k._update_current_state())
    return bool(k._immersion_active or k._pump_signals.electric_heat.resistive_heat)


check(U("02de0d0098"), "with no power meter the element goes unnoticed without this entity and is noticed with it",
      lambda: not element(False, False) and element(False, True))
check(U("02de0d0098"), "with a power meter the element is noticed from the draw without this entity", lambda: element(True, False))


# ---------------- grid fee ----------------------------------------------------------------------------
def fee_added(source):
    fee = {"grid_fee_mode": "rules", "grid_fee_rules": "", "grid_fee_fixed": 0.4}
    out = []
    for over in ({}, fee):
        cfg = dict(over)
        if source == "entity":
            cfg.update({C.CONF_PRICE_SOURCE: C.PRICE_SOURCE_ENTITY, C.CONF_PRICE_ENTITY: "sensor.price"})
        hass, _e, k = H._seed_coordinator("dhw", cfg)
        if source == "entity":
            rows = [{"start": (NOW + timedelta(hours=h)).isoformat(), "end": (NOW + timedelta(hours=h + 1)).isoformat(), "value": 1.0}
                    for h in range(36)]
            hass.states.set("sensor.price", FakeState("1.0", attributes={"raw_today": rows, "unit_of_measurement": "SEK/kWh"}))
            k._prices = []
        with clock():
            if source == "entity":
                run(k._fetch_tibber_prices())
            out.append(np.asarray(k._forecast_arrays().prices, dtype=float)[:24])
    return np.allclose(out[1] - out[0], 0.4)


check(U("5bce4b2aea"), "the configured fee is added to fed Tibber-shaped rows (what Tibber includes is external)", lambda: fee_added("tibber"))
check(U("5bce4b2aea"), "the configured fee is added to a price sensor's own figure", lambda: fee_added("entity"))


# ---------------- GCHV alarm -------------------------------------------------------------------
def alarm_reads_fault():
    hass = H.FakeHass()
    from heatpump_optimizer import modbus_prefill as MP
    hass.states.set("binary_sensor.x_alarm", FakeState("on", last_updated=NOW))
    cfg = {C.CONF_HEAT_PUMP_FAULT_ENTITY: "binary_sensor.x_alarm"}
    with clock():
        r = inputs.InputReader(hass, cfg).read_bool(C.CONF_HEAT_PUMP_FAULT_ENTITY)
    mapped = [v for d in vars(MP).values() if isinstance(d, dict) for k, v in d.items() if k == C.CONF_HEAT_PUMP_FAULT_ENTITY]
    return r.flag is True and mapped == ["binary_sensor.{p}_alarm"]


check(U("0909460595.1"), "the package's alarm entity is prefilled and any 'on' reads as a fault (that it ORs warnings is the package's)", alarm_reads_fault)


# ---------------- assistant ------------------------------------------------------------------------
check(U("b04985386f.1"), "the default cold-water inlet temperature is 10 degC", lambda: C.DEFAULT_DHW_INLET_TEMP == 10.0, kind="value")


def inlet_path():
    step = next((s for s in S.values() if s.get("title") == "Hot water tank and inlet"), None)
    sections = [step or {}] + list((step or {}).get("sections", {}).values())
    return step is not None and any("Cold water inlet temperature" in s.get("data", {}).values() for s in sections)


check(U("b5e210affb.1"), "the named menu 'Hot water tank and inlet' holds 'Cold water inlet temperature'", inlet_path, kind="value")
