"""D6-s10 s6: Finnish UI sentences of /root/work/s6.txt."""
import asyncio, json, logging, os, sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace as NS

import numpy as np
import probelib
from probelib import check

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, "dev/audit/harnesses", "tests"]
_n = len(probelib.CHECKS)
import b2  # noqa: E402  reuse rigs, drop its checks
del probelib.CHECKS[_n:]
import r12_d6_coordinator_claims as H  # noqa: E402
import r12_d6_flow_claims as F  # noqa: E402
from harness import FakeState  # noqa: E402
from heatpump_optimizer import (  # noqa: E402
    boost, comfort_learning as col, config_flow as cf, const as c, coordinator as co, dhw_schedule as ds, emitters,
    external_heat as eh, flow_meter, frost_hold as fh, heat_curve as hc, manual_plan, optimizer as opt, price_model as pm,
    scenario_savings as ss, services as svc, sysid, tariff, thermal_learning as tl, thermal_model as tm, wear,
    wood_fuel as wf, worker_pipe, accuracy,
)
from heatpump_optimizer.entry_config import EntryConfig  # noqa: E402
logging.disable(logging.CRITICAL)
NOW = H.NOW
run = asyncio.run
ROOT = Path(c.__file__).parent
FI = json.loads((ROOT / "translations" / "fi.json").read_text())


def C(uid, fact, fn, kind="drive"):
    check("translations/fi.json#" + uid, fact, fn, kind=kind)


def raised(fn):
    try:
        fn()
    except Exception as e:  # noqa: BLE001
        return e
    return None


def call(name, data, over=None):
    hass, entry, coord = H._seed_coordinator("dhw", over, None)
    svc.async_register_services(hass)
    return raised(lambda: run(hass.services.async_call(c.DOMAIN, name, dict(data), blocking=True, return_response=True))), entry


def rows(*keys):
    return pm.prices_from_entity_attributes({k: [{"start": NOW.isoformat(), "value": 2.0}] for k in keys})


C("94a95e63b0", "raw_today and raw_tomorrow are both read as the price series",
  lambda: len(rows("raw_today")) == 1 and len(rows("raw_tomorrow")) == 1 and len(rows("raw_today", "raw_tomorrow")) == 2)


def scenario_price(factor):
    cfg = EntryConfig.from_mapping({"scenario_currency_factor": factor})
    st = FakeState("1", unit="SEK/kWh", attributes={"raw_today": [{"start": NOW.isoformat(), "value": 2.0}]})
    return ss._resolve_entity_price(cfg, "SEK", st, 1.0, 0.0, NOW, owner=None)


C("6d3a9f503d", "the factor multiplies the scenario entity's price into the feed currency; 1.0 leaves it",
  lambda: scenario_price(1.0) == (2.0, "ok") and scenario_price(11.0)[0] == 22.0)

C("0c6a94daa8", "0.4 gives the radiator (upper) zone 40 percent of the pump's heat",
  lambda: emitters.heat_shares(NS(two_zone_enabled=True, radiator_power_fraction=0.4)) == (0.4, 0.6))


def dhw_floors():
    p = tm.ThermalParameters.from_config({c.CONF_DHW_ENABLED: True})
    o = opt.DhwPlanner(tm.ThermalModel(p), opt.OptimizationConfig.from_mapping({}))
    hours = np.arange(96) * 0.25
    out = o._dhw_window_floors(p, ds.parse_windows("06:00-08:00"), hours, None, 0.25, 96, None)
    mask = (hours >= 6) & (hours < 8)
    floors = out[2]
    return bool(len(set(floors[mask])) == 1 and len(set(floors[~mask])) == 1 and floors[mask][0] > floors[~mask][0])


C("10c01695ac", "inside the typed times the hot-water floor is raised, outside it is the idle floor", dhw_floors)


def idle_free():
    p = tm.ThermalParameters.from_config({c.CONF_DHW_ENABLED: True})
    m = tm.ThermalModel(p)
    t = c.DEFAULT_DHW_IDLE_MIN_TEMP
    after = t
    for i in range(96):
        after = m.simulate_dhw_step(after, 0.0, i / 4, 0.25, draw_power=0.0)
    return t == p.tank_room_temp == 20.0 and abs(after - t) < 1e-9 and m.simulate_dhw_step(50.0, 0.0, 0.0, 0.25, draw_power=0.0) < 50.0


C("bb4200ba8f", "default idle floor equals the tank's room air, so holding it loses and costs no heat", idle_free)

C("3279f9635f", "with only the top probe the average is top minus 5 C", lambda: eh.wood_mean_temperature(60.0, None) == 55.0)
C("cfa10cee1d", "top probe alone gives a remaining-energy state of charge, read 5 C low",
  lambda: wf.wood_tank_soc_from_probes(eh.wood_mean_temperature(60.0, None), 21.0)
  == wf.wood_tank_soc_from_probes(55.0, 21.0) > 0)
C("cfa10cee1d", "bottom probe alone gives no estimate",
  lambda: wf.wood_tank_soc_from_probes(eh.wood_mean_temperature(None, 60.0), 21.0) is None)


def step_bound():
    step = opt.OptimizationConfig.from_mapping({}).time_step_minutes
    w = ds.binding_windows(ds.parse_windows("06:05-06:10"), step / 60)
    return (step == ds.MIN_WINDOW_MINUTES and cf._WINDOW_PLACEHOLDERS["min_window_minutes"] == f"{step:g}"
            and ds.spec_problem("06:05-06:10") == "dhw_window_too_short"
            and ds.hour_in_windows(6.0, w) and not ds.hour_in_windows(6.25, w))


C("f02e1e9eb5", "plan steps are the named length; a shorter frame binds the whole step", step_bound)


def deadband(service, key):
    sp = 55.0
    ceiling = sp - c.DHW_MIN_TEMP_SETPOINT_MARGIN
    bad, _ = call(service, {"dhw_min_temperature": ceiling + 1}, {c.CONF_DHW_SETPOINT: sp})
    ok, _ = call(service, {"dhw_min_temperature": ceiling}, {c.CONF_DHW_SETPOINT: sp})
    return (getattr(bad, "translation_key", None) == key and getattr(ok, "translation_key", None) != key
            and bad.translation_placeholders == {"minimum": f"{ceiling + 1:g}", "setpoint": "55", "ceiling": f"{ceiling:g}"})


C("89d8dc8cb0", "set_thermal_parameters refuses a minimum above setpoint less the deadband, naming the ceiling",
  lambda: deadband("set_thermal_parameters", "set_thermal_params_dhw_min_no_deadband"))
C("89d8dc8cb0.1", "apply_schedule refuses a minimum above setpoint less the deadband, naming the ceiling",
  lambda: deadband("apply_schedule", "apply_schedule_dhw_min_no_deadband"))


def boost_len():
    ok = all(not boost.length_refused(timedelta(minutes=m)) for m in (15, 480))
    bad = True
    for block, field, mins in ((False, "duration", 14), (False, "duration", 481), (True, "duration", 481)):
        e, _ = call("set_boost", {"channel": "all" if block else "dhw", "block": block, field: mins})
        bad &= (e.translation_key == "boost_invalid_duration"
                and e.translation_placeholders == {"field": field, "value": str(mins), "min": "15", "max": "480"})
    return ok and bad


C("d95f4eda2a", "boost and block lengths outside 15..480 minutes are refused with field and value", boost_len)


def beyond():
    def go(h):
        s = NOW + timedelta(hours=h)
        return raised(lambda: manual_plan.build_override(
            dhw_slots=None, space_slots=[{"start": s.isoformat(), "end": (s + timedelta(hours=1)).isoformat()}],
            expires_at=NOW + timedelta(hours=20), now=NOW))
    e = go(21)
    return (getattr(e, "reason", None) == "slot_beyond_window" and go(19) is None
            and c.MANUAL_PLAN_WINDOW_HOURS == 20 and "20" in str(e))


C("c8b18c0610", "a slot starting past the window from now is refused with that reason", beyond)

C("c4feb4e809", "three priced steps do not run, four do; the refusal is run_optimization_no_prices",
  lambda: not co.ForecastArrays.has_min_prices(NS(price_known=[1, 1, 1, 0]))
  and co.ForecastArrays.has_min_prices(NS(price_known=[1, 1, 1, 1]))
  and svc.not_run_error({"a": "no_prices"}).translation_key == "run_optimization_no_prices")


def slot(**kw):
    d = {"start": NOW.isoformat(), "end": (NOW + timedelta(hours=2)).isoformat(), "liters": 40}
    d.update(kw)
    return {k: v for k, v in d.items() if v is not None}


FUEL = {c.CONF_WOOD_TYPE: "birch", c.CONF_WOOD_PACKING: next(iter(wf.WOOD_KWH_M3["birch"])),
        c.CONF_WOOD_PRICE_SEK_M3: 600.0, c.CONF_WOOD_FURNACE_EFFICIENCY: 75.0}


def sim(slots, cfg=FUEL):
    return wf.simulate_wood_slots({"wood_slots": slots}, cfg, 96, 0.25, NOW)[0]


C("1f3faf294d", "wood slots must be a list of fires with start, later end and litres; else invalid_wood_slots",
  lambda: sim([slot()]) is None and sim([]) is None
  and all(sim(x) == wf.INVALID_WOOD_SLOTS for x in (slot(), [slot(start=None)], [slot(end=None)], [slot(end=NOW.isoformat())],
                                                     [slot(liters=None)], [slot(liters=0)]))
  and svc._simulate_refused({"e": {"error": wf.INVALID_WOOD_SLOTS}}).translation_key == "simulate_plan_invalid_wood_slots")
C("60823be17f", "missing type, packing or price, or efficiency outside 10..95, is wood_fuel_not_ready",
  lambda: all(sim([slot()], {**FUEL, k: v}) == wf.WOOD_FUEL_NOT_READY for k, v in (
      (c.CONF_WOOD_TYPE, None), (c.CONF_WOOD_PACKING, None), (c.CONF_WOOD_PRICE_SEK_M3, None),
      (c.CONF_WOOD_FURNACE_EFFICIENCY, 9.0), (c.CONF_WOOD_FURNACE_EFFICIENCY, 96.0)))
  and sim([slot()], {**FUEL, c.CONF_WOOD_FURNACE_EFFICIENCY: 10.0}) is None
  and sim([slot()], {**FUEL, c.CONF_WOOD_FURNACE_EFFICIENCY: 95.0}) is None
  and svc._simulate_refused({"e": {"error": wf.WOOD_FUEL_NOT_READY}}).translation_key == "simulate_plan_wood_fuel_not_ready")


def sysid_toggle():
    def arm(on):
        _h, _e, k = H._seed_coordinator("dhw", {c.CONF_SYSID_ENABLED: on}, None)
        return run(co.async_arm_sysid(k))
    label = FI["options"]["step"]["learning"]["data"][c.CONF_SYSID_ENABLED]
    msg = FI["exceptions"]["system_identification_disabled"]["message"]
    return arm(False) == sysid.ARM_REFUSED_DISABLED and arm(True) != sysid.ARM_REFUSED_DISABLED and label in msg


C("717efb8eb6", "arming is refused while the named option is off and not for that reason when on", sysid_toggle)


def killed():
    import signal
    w = NS(wait=lambda timeout=0: -signal.SIGKILL, kill=lambda: None)
    err = worker_pipe.broken(w, OSError("pipe"), None, 1.0)
    return isinstance(err, worker_pipe.ProcessWorkerKilled) and b2.worker(err).translation_key == "process_worker_killed"


def restart_next():
    saved = co._ensure_worker, co.worker_pipe.send_job, co._PROCESS_WORKER
    fake = NS(stdin=1, stdout=1)
    co._ensure_worker, co._PROCESS_WORKER = (lambda: fake), fake

    def send(*a):
        raise worker_pipe.ProcessWorkerKilled("k")

    co.worker_pipe.send_job = send
    try:
        raised(lambda: co._run_in_process(len, ("a",)))
        return co._PROCESS_WORKER is None
    finally:
        co._ensure_worker, co.worker_pipe.send_job, co._PROCESS_WORKER = saved


def no_rerun(exc, times):
    saved, ran = co._await_process, []

    async def boom(*a):
        raise exc

    co._await_process = boom
    gate = co.solve_gate.SolveGate()
    token = co.solve_gate.CURRENT.set(gate)

    class Hs(b2.FakeHass):
        async def async_add_executor_job(self, f, *a):
            ran.append(1)

    try:
        got = [raised(lambda: run(co._await_optimize(Hs(), NS(), NS()))) for _ in range(times)]
        return got, len(ran)
    finally:
        co._await_process = saved
        co.solve_gate.CURRENT.reset(token)


C("a012ff7a55", "a SIGKILLed worker is reported as killed by the system and no solve is run in its place",
  lambda: killed() and (lambda g: g[1] == 0 and g[0][0].translation_key == "process_worker_killed")(
      no_rerun(worker_pipe.ProcessWorkerKilled("k"), 1)))
C("a012ff7a55", "the dead worker is dropped, so the next cycle starts a new one", restart_next)


def unusable():
    got, ran = no_rerun(co.ProcessWorkerUnavailable("x"), co.WORKER_FALLBACK_CAP + 1)
    e = got[-1]
    return (ran == co.WORKER_FALLBACK_CAP and e.translation_key == "process_worker_unusable"
            and e.translation_placeholders == {"cycles": str(co.WORKER_FALLBACK_CAP + 1)})


C("ef21dc1e6e", "after consecutive failures the solve is skipped (last plan kept) and the count is named", unusable)
C("1f7e2e761f", "an unexpected error is raised as update_failed carrying its text",
  lambda: (lambda e: e.translation_key == "update_failed" and e.translation_placeholders == {"error": "boom"})(
      raised(lambda: co._fail_update_held(ValueError("boom")))))
C("fa8ee44800", "a raw price failure is raised as tibber_fetch_failed carrying its detail",
  lambda: (lambda e: e.translation_key == "tibber_fetch_failed" and e.translation_placeholders == {"error": "HTTP x"})(
      raised(lambda: co._raise_price_failed(pm.PriceFailure("HTTP x"), False))))


def debug_inactive():
    e, entry = call("debug_collect", {"action": "stop"})
    return e.translation_key == "debug_collect_inactive" and e.translation_placeholders == {"entry_id": entry.entry_id}


C("991d64f532", "stopping with no collection running raises debug_collect_inactive for the entry", debug_inactive)


def adj(vat, extra, v=2.0):
    return pm.prices_from_entity_attributes({"raw_today": [{"start": NOW.isoformat(), "value": v}]}, vat, extra)[0]["total"]


C("e9ed73ac0e", "the surcharge is added after VAT, in the price unit unconverted", lambda: abs(adj(1.25, 0.1) - 2.6) < 1e-9)
C("abefea0251", "VAT 1.0 leaves the sensor value unchanged", lambda: adj(1.0, 0.0, 1.234) == 1.234)


def room_target():
    saved = pa._planned_room
    pa._planned_room = lambda r, n: 21.5
    try:
        return pa._space_target(b2.AI({c.CONF_SPACE_SETPOINT_ENTITY: b2.SP, c.CONF_SPACE_SETPOINT_UNIT: "indoor"},
                                      {b2.SP: b2.num(20, lo=5, hi=30)}), NS(), NOW, "space", boosted=False) == 21.5
    finally:
        pa._planned_room = saved


pa = b2.pa
C("8d68fc076f", "with unit Indoor the planned room temperature is what is written to the set-point", room_target)

C("00e210a960", "frost threshold default is 2 C", lambda: EntryConfig.from_mapping({}).frost_hold_below_c == 2.0, "value")


def tank_room():
    def temp(room):
        p = tm.ThermalParameters.from_config({c.CONF_DHW_ENABLED: True, c.CONF_TANK_ROOM_TEMP: room})
        return tm.ThermalModel(p).simulate_dhw_step(50.0, 0.0, 0.0, 24.0, draw_power=0.0)
    return tm.ThermalParameters.from_config({}).tank_room_temp == 20.0 and temp(5.0) < temp(20.0)


C("d102907ea0", "default 20 C; a colder set surrounding makes the tank lose more", tank_room)


def combi(kind, stored_kind, eff=0.5, vol=7.0):
    d = cf._combi_preset_fill({c.CONF_DHW_COMBI_TANK_TYPE: kind, c.CONF_COMBI_DHW_EFFECTIVENESS: eff,
                               c.CONF_COMBI_POTABLE_VOLUME_L: vol}, {c.CONF_DHW_COMBI_TANK_TYPE: stored_kind})
    return d[c.CONF_COMBI_DHW_EFFECTIVENESS], d[c.CONF_COMBI_POTABLE_VOLUME_L]


C("9870998484", "a newly chosen type fills both numbers; edits under a kept type stand; Custom keeps typed ones",
  lambda: combi("tank_in_tank", "internal_coil") == (0.95, 150.0) and combi("tank_in_tank", "tank_in_tank") == (0.5, 7.0)
  and combi(c.COMBI_TANK_CUSTOM, "internal_coil") == (0.5, 7.0))
C("18f1477f4b", "coil 0.85, tank-in-tank 0.95, fresh-water station 0.75",
  lambda: [c.COMBI_TANK_PRESETS[k].effectiveness for k in ("internal_coil", "tank_in_tank", "external_station")] == [0.85, 0.95, 0.75], "value")
C("875e1e58af", "the fresh-water station preset fills 0 litres",
  lambda: combi("external_station", "internal_coil")[1] == 0.0)


def effectiveness():
    for e in (0.1, 0.5, 1.0):
        p = tm.ThermalParameters.from_config({c.CONF_DHW_ENABLED: True, c.CONF_DHW_COMBI_TANK_ENABLED: True,
                                              c.CONF_COMBI_DHW_EFFECTIVENESS: e, c.CONF_BUFFER_TANK_VOLUME: 500.0,
                                              c.CONF_COMBI_STORE: "layered", c.CONF_MIXING_VALVE_MODE: "manual"})
        s = p.dhw_store
        tank = s.store_temp_for_tap(40.0)
        if abs((40.0 - p.dhw_inlet_reference) / (tank - p.dhw_inlet_reference) - e) > 1e-6:
            return False
    field = next(f for f in F._flatten_schema(F._make_flow("options")[0] and run(F._make_flow("options")[0].async_step_building(None))["data_schema"])
                 if f["key"] == c.CONF_COMBI_DHW_EFFECTIVENESS)
    sel = field.get("selector_config") or field
    return "0.1" in str(sel) and "1.0" in str(sel)


C("a5d239a182", "the number is (tap-inlet)/(tank-inlet) and the field runs 0.1..1", effectiveness)


def legio(vol, force=False):
    return tm.ThermalParameters.legionella_cycle_active.fget(NS(
        dhw_legionella_enabled=True, one_store=True, combi_potable_volume_l=vol, dhw_combi_legionella_force=force))


C("7955b6dbae", "at 3 L or less the cycle is off by default, above it runs, force turns it on",
  lambda: not legio(3.0) and not legio(0.0) and legio(3.1) and legio(3.0, True)
  and EntryConfig.from_mapping({}) is not None and c.DEFAULT_DHW_COMBI_LEGIONELLA_FORCE is False)

C("470bb2f56e", "useful energy is the wood's energy times the percent figure",
  lambda: abs(wf.useful_kwh_m3("birch", FUEL[c.CONF_WOOD_PACKING], 50.0) - 0.5 * wf.WOOD_KWH_M3["birch"][FUEL[c.CONF_WOOD_PACKING]]) < 1e-9)


def booked(cost, rated):
    got = []
    me = NS(_entry_released=False, _ledger=NS(add=lambda at, kind, **k: got.append(k["sek"])), _schedule_ledger_save=lambda: None)
    me._wear_price = lambda: wear.wear_price_per_start(cost, rated)
    co.HeatPumpOptimizerCoordinator._book_starts(me, [NOW, NOW])
    return got


C("1433157348", "each counted start books cost/rated starts; cost 0 books no money",
  lambda: booked(20000.0, 10000) == [2.0, 2.0] and booked(0.0, 10000) == [])
C("bf4f39999b", "with risk weight 0 the guessed prices are used as they are",
  lambda: b2.premium(0.0) == [1.0, 1.0] and b2.premium(1.0) != [1.0, 1.0])

# heat curve
C("e67ab0ac66", "the offset written to the entity is clamped to the band either way",
  lambda: [hc.offset_target(NS(value=0.0, unit="K", lo=-20.0, hi=20.0), d, 3.0)[0] for d in (9.0, -9.0, 2.0)] == [3.0, -3.0, 2.0])


def persistent_writes(budget):
    sent = []
    saved = hc._send, hc.off_restore, hc.number_reading, hc.state_for, hc.setpoint_step

    class Ctx:
        async def __aenter__(self):
            return None

        async def __aexit__(self, *a):
            return False

    async def yes(*a):
        return True

    async def send(*a):
        sent.append(1)
        return True

    hc.setpoint_step = lambda *a: 1.0
    hc._send, hc.number_reading, hc.state_for = send, lambda *a: NS(value=1.0), lambda e: NS(send_failed=False)
    hc.off_restore = NS(writing=lambda *a: Ctx(), async_arm=yes, async_save_state=yes)
    try:
        cfg = NS(heat_curve_persistent_writes_per_day=budget, heat_curve_displace_entity="number.c",
                 heat_curve_persistent_min_dwell_minutes=0)
        run(hc._write_persistent_target(None, b2.FakeEntry(), cfg, {}, 1.0, 3.0, "ours"))
        return len(sent)
    finally:
        hc._send, hc.off_restore, hc.number_reading, hc.state_for, hc.setpoint_step = saved


C("253b2b1984", "a daily budget of 0 or 1 sends nothing (2 does send)",
  lambda: persistent_writes(0) == 0 and persistent_writes(1) == 0 and persistent_writes(2) == 1)


def derate_share():
    p = tm.ThermalParameters.from_config({c.CONF_HEAT_PUMP_MIN_POWER: 1.0, c.CONF_HEAT_PUMP_MAX_POWER: 3.0})
    p.cop_partload_derate = 0.1
    return abs(tm.partload_factor(p, 1.0) - 1.0) < 1e-9 and abs(tm.partload_factor(p, 3.0) - 0.9) < 1e-9


C("b5cbda49cf", "0.1 takes 10 percent off COP at max power relative to min power", derate_share)

C("fbd7298ded", "COP learning is on by default",
  lambda: c.DEFAULT_COP_LEARNING_ENABLED is True and tl.learns_cop({}) is True
  and tl.learns_cop({c.CONF_COP_LEARNING_ENABLED: False}) is False)
C("fbd7298ded", "the correction comes from power (ratio), a heat reading or a COP sensor figure",
  lambda: flow_meter.cop_evidence(3.0, 2.0, 2.5, None, 1.0)[1] != 1.0
  and flow_meter.cop_evidence(3.0, 2.0, 2.0, 7.0, 1.0)[1] != 1.0
  and flow_meter.cop_evidence(3.0, 2.0, 2.0, None, 1.0, 4.0)[1] != 1.0)


def peak(enabled):
    cfg = EntryConfig.from_mapping({c.CONF_PEAK_TARIFF_ENABLED: enabled, c.CONF_PEAK_TARIFF_PRICE: 100.0})
    t = co.HeatPumpOptimizerCoordinator._capacity_tariff(NS(_ctx=NS(_config=cfg), _tariff_months=lambda: frozenset(),
                                                            _tariff_hours=lambda: ()))
    ocfg = opt.OptimizationConfig.from_mapping({})
    for k, v in co.solve_record.tariff_fields(t, 0.0, None).items():
        setattr(ocfg, k, v)
    o = opt.HeatPumpOptimizer(tm.ThermalModel(tm.ThermalParameters.from_config({})), ocfg)
    cap = o._grid_terms(96, 0.25, NOW)[0]
    flat, peaky = np.full(96, 1.0), np.full(96, 0.5)
    peaky[:4] = 13.0
    return cap(flat), cap(peaky)


C("ec0f1a1879", "enabled: the monthly fee term charges a peaky plan more than a flat one; off: nothing",
  lambda: peak(True)[1] > peak(True)[0] > 0 and peak(False) == (0.0, 0.0))

JAN, JUL = datetime(2026, 1, 14, 3, 0), datetime(2026, 7, 18, 14, 0)
T = tariff.CapacityTariff
C("f5a6b55abc", "empty months: every month is billed",
  lambda: all(T(months=tariff.peak_tariff_months("")).sample_factor(datetime(2026, m, 15, 12)) == 1.0 for m in range(1, 13))
  and T(months=tariff.peak_tariff_months("Nov-Mar")).sample_factor(JUL) == 0.0)
C("4876e85397", "empty hours: every hour counts in full even with a low off-peak factor",
  lambda: all(T(peak_hours=tariff.peak_tariff_hours(""), offpeak_factor=0.0).sample_factor(datetime(2026, 1, 14, h)) == 1.0
              for h in range(24)))
C("12e42766e4", "weekdays only: Saturday and Sunday count at the off-peak factor, Friday in full",
  lambda: [T(weekdays_only=True, offpeak_factor=0.3).sample_factor(datetime(2026, 1, d, 12)) for d in (16, 17, 18)] == [1.0, 0.3, 0.3])
C("09371eb9c1", "off-peak factor 1.0 counts every hour and day the same",
  lambda: {T(weekdays_only=True, peak_hours=tariff.peak_tariff_hours("07:00-19:00"), offpeak_factor=1.0).sample_factor(
      datetime(2026, 1, d, h)) for d in (14, 17) for h in range(24)} == {1.0})


def learning_defaults():
    flow = F._make_flow("options")[0]
    schema = run(flow.async_step_learning(None))["data_schema"]
    bools = {f["key"]: f.get("default") for f in F._flatten_schema(schema) if isinstance(f.get("default"), bool)}
    return (len(bools) >= 4 and {k for k, v in bools.items() if v} == {c.CONF_STALENESS_ENABLED, c.CONF_PRICE_PRIOR_ENABLED})


C("5ca020885c", "on the learning page only the watchdog and the price estimate default on", learning_defaults)


def override(delta):
    l = col.ComfortLearner()
    for i in range(30):
        l.record_override(col.OverrideEvent(NOW + timedelta(days=i), delta, 20.0, 21.0, 1.0))
    return l.learned_weight - 5.0


C("4929419ccb", "a warmer override raises and a cooler one lowers the comfort weight",
  lambda: override(1.5) > 0 > override(-1.5))


def outside_hours():
    t = T(peak_hours=tariff.peak_tariff_hours("07:00-19:00"), offpeak_factor=0.3)
    return [t.sample_factor(datetime(2026, 1, 14, h)) for h in (6, 7, 18, 19)] == [0.3, 1.0, 1.0, 0.3]


C("6b6b2e1e72", "outside the typed peak hours a window counts at the off-peak factor", outside_hours)
