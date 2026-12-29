"""R11-OUTSIDE-HYBRID-SOURCE (#4001, Markus8510): a priced second source in series on a valve's flow, part 1 (the kernel).

    PYTHONPATH=tests/hastub:tests:custom_components \\
        python3 dev/audit/harnesses/r11_outside_hybrid_source.py

Synthetic installs only: the golden fixtures' house (``profiles.house``),
single-zone and two-zone, valve ``manual`` at 21 C. It uses a 750 l buffer
capped at 70 C, -5 C outdoor, calm, dark, pump at 1.5 kW for 96 quarter-hour
steps from a 20 C house and a 30 C tank, unless a row says otherwise.

  share   the store's share of the emitter heat against the tank temperature
          at the curve the valve holds (``valve_flow_set``). Here ``kernel`` is
          ``valve_store.series_lift``'s store kW over the emitter kW. Next,
          ``water`` is the water-side balance written out here from the mass
          flow. That formula uses capacity rate = design output / design spread,
          return = flow - q / rate, and store heat = rate * (min(tank, lift) -
          return), normalised to the curve's delivery. ``diff`` is kernel - water.

  spread  the share at a 26 C tank (between return and curve) for a design spread of 3, 5 and 10 K.

  hold    the share at a 40 C tank for no hold and a section held at 45 and 55 C.

  null    ``max|zero - none|`` over every scalar track and batch key: the
          trajectory with a zero-capacity source against one with none;
          ``hot`` the source kW booked at the first step from a 58 C tank.

  cap     capacity inf, 2, 1, 0.5, 0.2 kW: source kWh over the day, its
          largest step kW, the last room temperature.

The control for the share arm is its perturbation: a law not reading the
spread or the hold would print one value across each row.

    priced  part 2 (R11-OUTSIDE-HYBRID-SOURCE-P2): the solve with the source's fuel
            at 0, 0.1, 0.3, 1 and 3 per kWh of heat, prices 1.0 +- 0.8 over the day.
            Per row it prints the objective of the shipped plan, of pump-never (zeros)
            and of the request's rule (the pump at its maximum where price / COP is below
            the fuel's cost, off elsewhere). Each is scored by the solve's own
            objective, printed with the pump kWh and source kWh of the plan. ``off`` is the
            solve with no source, the null: its objective is the mode-off one.
"""

import math

import numpy as np

from heatpump_optimizer import valve_store as vs
import solve_state  # noqa: E402,F401  (setters for the pipeline's read-only names)
from heatpump_optimizer.thermal_model import (
    ThermalModel, ThermalParameters, ThermalState, WeatherSeries)
from profiles import house

N = 96
OUT = -5.0


def params(two_zone):
    cfg = {**house(two_zone=two_zone, dhw=False), "mixing_valve_mode": "manual",
           "buffer_tank_volume": 750.0, "buffer_max_temperature": 70.0,
           "mixing_valve_target": 21.0}
    p = ThermalParameters.from_config(cfg)
    p.dhw_enabled = False
    return p


def water_share(flow, zone, tank, spread, design_dt, hold=None):
    """The store's share from the circulating water alone, per unit of the curve's delivery."""
    ua = 1.0  # cancels: the share is a ratio of heats carried by one flow
    q = ua * (flow - zone)
    rate = ua * design_dt / spread
    ret = flow - q / rate
    lift = flow if hold is None else max(flow, hold)
    return rate * (min(tank, lift) - ret) * (flow - ret) / (lift - ret) / q


def kernel_share(flow, zone, tank, spread, design_dt, hold=None):
    q = 2.0
    (st,), _ = vs.series_lift([(q, zone)], flow, tank, lambda d: d,
                              vs.SourceStep(math.inf, hold, spread), design_dt)
    return float(st) / q


p1 = params(False)
assert p1.mixing_valve_mode == "manual" and not p1.two_zone_enabled
m1 = ThermalModel(p1)
flow = vs.valve_flow_set(p1, None, OUT, m1.effective_heat_loss_coefficient(
    p1.heat_loss_coefficient, 0.0, 0.0), vs.valve_ua(p1))
slab, dd = 22.0, p1.emitter_design_delta_t_floored
print(f"curve {flow:.3f} C, slab {slab:.1f} C, design flow-to-zone {dd:.1f} K")
for tank in np.arange(22.0, 44.0, 2.0):
    k, w = kernel_share(flow, slab, tank, 5.0, dd), water_share(flow, slab, tank, 5.0, dd)
    print(f"share tank {tank:4.1f}: kernel {k:+.6f} water {w:+.6f} diff {k - w:+.2e}")
for spread in (3.0, 5.0, 10.0):
    k, w = kernel_share(flow, slab, 26.0, spread, dd), water_share(flow, slab, 26.0, spread, dd)
    print(f"spread {spread:4.1f} K: kernel {k:+.6f} water {w:+.6f}")
for hold in (None, 45.0, 55.0):
    k, w = kernel_share(flow, slab, 40.0, 5.0, dd, hold), water_share(flow, slab, 40.0, 5.0, dd, hold)
    print(f"hold {hold}: kernel {k:+.6f} water {w:+.6f}")


def run(p, cap, tank=30.0, n=N, power=1.5):
    m = ThermalModel(p)
    st = ThermalState(room_temperature=20.0, slab_temperature=22.0, upper_floor_temperature=20.0,
                      lower_floor_temperature=20.0, buffer_tank_temperature=tank,
                      outdoor_temperature=OUT)
    src = None if cap is None else vs.SecondSource(capacity_kw=np.full(n, cap), design_spread_k=5.0)
    w = WeatherSeries(outdoor_temps=np.full(n, OUT), second_source=src)
    return (m.simulate_trajectory(st, np.full(n, power), w),
            m.simulate_trajectory_batch(st, np.full((2, n), power), w))


for label, two_zone in (("single", False), ("two-zone", True)):
    p = params(two_zone)
    (none, noneb), (zero, zerob) = run(p, None), run(p, 0.0)
    gap = max(float(np.max(np.abs(np.asarray(a) - np.asarray(b))))
              for a, b in zip(none[:7], zero[:7]) if a is not None)
    gapb = max(float(np.max(np.abs(noneb[k] - zerob[k]))) for k in noneb if noneb[k] is not None)
    (hot, _) = run(p, math.inf, tank=58.0, n=1, power=0.0)
    print(f"null {label}: max|zero - none| scalar {gap:.1e} batch {gapb:.1e}; "
          f"source track none={none[7]} zero sum {float(zero[7].sum()):.1f}; hot {float(hot[7][0]):.6f} kW")
    for cap in (math.inf, 2.0, 1.0, 0.5, 0.2):
        (sc, _) = run(p, cap)
        print(f"cap {label} {cap:>4}: source {float(sc[7].sum()) * 0.25:7.3f} kWh, "
              f"max {float(sc[7].max()):.3f} kW, room {float(sc[0][-1]):.3f} C")
    print(f"cap {label} none: room {float(none[0][-1]):.3f} C")


# -- priced: part 2's objective against pump-never and the request's rule.
from datetime import datetime, timezone  # noqa: E402

from heatpump_optimizer import optimizer as om  # noqa: E402

_PRICES = 1.0 + 0.8 * np.sin(2 * np.pi * (np.arange(N) - 30) / 96.0)
_captured = []
_real = om.HeatPumpOptimizer._optimize_space_only


def _capture(self, h):
    _captured.append(h)
    return _real(self, h)


om.HeatPumpOptimizer._optimize_space_only = _capture
for label, two_zone in (("single", False), ("two-zone", True)):
    for cost in (None, 0.0, 0.1, 0.3, 1.0, 3.0):
        p = params(two_zone)
        opt = om.HeatPumpOptimizer(ThermalModel(p), om.OptimizationConfig())
        src = None if cost is None else vs.SecondSource(capacity_kw=np.full(N, math.inf), design_spread_k=5.0)
        state = ThermalState(room_temperature=20.0, slab_temperature=22.0, upper_floor_temperature=20.0,
                             lower_floor_temperature=20.0, buffer_tank_temperature=30.0, outdoor_temperature=OUT)
        res = opt.optimize(inputs=om.SolveInputs(
            state=state, start_time=datetime(2026, 1, 10, tzinfo=timezone.utc),
            forecast=om.ForecastSeries(prices=_PRICES, outdoor_temps=np.full(N, OUT), second_source=src,
                                       source_cost=None if cost is None else np.full(N, cost))))
        h = _captured[-1]
        _, objective, _, _ = opt._solve_objectives(h)
        cop = opt.model.compute_cop(OUT)
        rule = np.where(_PRICES / cop < (math.inf if cost is None else cost), p.max_electrical_power, 0.0)
        plan = float(objective(np.asarray(res.power_schedule)))
        never, ruled = float(objective(np.zeros(N))), float(objective(rule))
        print(f"priced {label} {'off' if cost is None else cost:>4}: plan {plan:9.3f} never {never:9.3f} "
              f"rule {ruled:9.3f} plan<=never {plan <= never} plan<=rule {plan <= ruled}; "
              f"pump {sum(res.power_schedule) * 0.25:6.2f} kWh source "
              f"{0.0 if res.source_kw_schedule is None else sum(res.source_kw_schedule) * 0.25:6.2f} kWh")
om.HeatPumpOptimizer._optimize_space_only = _real

# Part 3c carry n6: away.estimate_recovery_hours is pump-only and over-estimates when
# a second source is available; measured here without passing capacity to away.py.
import asyncio as _asyncio  # noqa: E402
from dataclasses import replace as _replace  # noqa: E402
from datetime import timedelta as _timedelta  # noqa: E402
from heatpump_optimizer import (  # noqa: E402
    away as _away,
    const as _c,
    flow_anchor as _flow_anchor,
    flow_meter as _flow_meter,
    heat_energy as _heat_energy,
    hybrid_source as _hy,
    room_record as _room_record,
    rooms as _rooms,
    slab_seed as _slab_seed,
    thermal_model as tm,
)
from heatpump_optimizer.coordinator import (  # noqa: E402
    HeatPumpOptimizerCoordinator as _Coord,
    _ctx_of,
)
from heatpump_optimizer.inputs import entry_reader as _entry_reader  # noqa: E402
from harness import FakeEntry as _FakeEntry, FakeHass as _FakeHass, FakeState as _FakeState  # noqa: E402
from homeassistant.helpers import storage as _storage  # noqa: E402
from homeassistant.util import dt as _dt  # noqa: E402

_p_n6 = _replace(
    tm.ThermalParameters.from_config({
        _c.CONF_MIXING_VALVE_MODE: "manual",
        _c.CONF_BUFFER_TANK_VOLUME: 750.0,
        _c.CONF_BUFFER_MAX_TEMP: 55.0,
    }),
    max_electrical_power=2.0, min_electrical_power=0.5,
)
_m_n6 = tm.ThermalModel(_p_n6)
_st_n6 = tm.ThermalState(room_temperature=17.5, slab_temperature=17.5, lower_floor_temperature=17.5, buffer_tank_temperature=22.0)


def _n6_with_source(step_obj):
    s = _replace(_st_n6)
    for i in range(int(round(_away.MAX_RECOVERY_HOURS / 0.25))):
        if s.room_temperature >= 19.5:
            return i * 0.25
        s = _m_n6.simulate_step(s, _p_n6.max_electrical_power, -2.0, dt_hours=0.25, source=step_obj)
    return _away.MAX_RECOVERY_HOURS


_n6_pump = _away.estimate_recovery_hours(_m_n6, _st_n6, 19.5, -2.0)
_n6_topup = _n6_with_source(tm.SourceStep(12.0, None, 5.0))
_n6_hold55 = _n6_with_source(tm.SourceStep(12.0, 55.0, 5.0))
print(f"n6 [pump=2.0kW out=-2C 17.5->19.5C tank=22C]: pump_only={_n6_pump:.2f} h "
      f"source_topup={_n6_topup:.2f} h source_12kw_hold55={_n6_hold55:.2f} h")


# Part 3c carry dr3-loop: outlet, return and flow learners across a synthetic season
# with and without source delivery (558aa60aa6 section 4 & Carry dr3-loop).
async def _dr3_season(two_zone: bool, mode_on: bool, deliver: bool):
    _storage._reset_store_disk()
    now_end = datetime(2026, 12, 14, 6, 45, tzinfo=timezone.utc)
    t0 = now_end - _timedelta(minutes=15 * 120)
    cfg = {
        "tibber_token": "x", "weather_entity": "weather.home",
        _c.CONF_MIXING_VALVE_MODE: "manual", _c.CONF_BUFFER_TANK_VOLUME: 750.0, _c.CONF_BUFFER_MAX_TEMP: 55.0,
        _c.CONF_TWO_ZONE_MODE: "on" if two_zone else "off",
        _c.CONF_OUTDOOR_TEMP_ENTITY: "sensor.outdoor", _c.CONF_INDOOR_TEMP_ENTITY: "sensor.indoor",
        _c.CONF_ROOM_TEMPERATURE_ENTITIES: ["sensor.room1", "sensor.room2"],
        _c.CONF_POWER_ENTITY: "sensor.hp_power", _c.CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY: "sensor.hp_supply",
        _c.CONF_HEAT_PUMP_RETURN_TEMP_ENTITY: "sensor.hp_return", _c.CONF_FLOW_METER_ENTITY: "sensor.flow",
        _c.CONF_THERMAL_POWER_ENTITY: "sensor.thermal_power", _c.CONF_THERMAL_POWER_SOURCE: "heat_pump",
        _c.CONF_VALVE_OUTLET_TEMP_ENTITY: "sensor.valve_outlet", _c.CONF_FLOOR_RETURN_TEMP_ENTITY: "sensor.floor_return",
        _c.CONF_COP_ENTITY: "sensor.cop", _c.CONF_BUFFER_TANK_TEMP_ENTITY: "sensor.tank",
        _c.CONF_FLOW_CURVE_COP_ENABLED: True,
        _c.CONF_HYBRID_SOURCE_ENABLED: mode_on,
        _c.CONF_HYBRID_SOURCE_COST: 0.15 if mode_on else None,
        _c.CONF_HYBRID_SOURCE_CAPACITY_KW: 12.0, _c.CONF_HYBRID_SOURCE_HOLD_TEMP: 55.0,
    }
    hass = _FakeHass()
    c = _Coord(hass, _FakeEntry(data=cfg, entry_id=f"dr3_{two_zone}_{mode_on}_{deliver}"))
    c._commanded_power = lambda: 2.5
    c._current_action = {"power": 2.5, "dhw_heating": False}
    served, ctx = None, _ctx_of(c)

    def put(eid, val, unit, ts):
        s = _FakeState(val, unit=unit)
        s.last_updated = s.last_changed = s.last_reported = ts
        hass.states.set(eid, s)

    for i in range(1, 120):
        ts = t0 + _timedelta(minutes=15 * i)
        _dt.freeze(ts)
        out_c = -6.0 + (i % 12) * 1.1
        call = (i % 6) < 3
        r1 = 20.5 + (0.4 if call else -0.2) + (0.8 if deliver else 0.0)
        r2 = 20.0 + (0.3 if call else -0.1) + (0.5 if deliver else 0.0)
        fr_v = 32.0 if deliver else 27.0
        vo_v = 38.0 if deliver else 33.0
        put("sensor.outdoor", f"{out_c:.1f}", "°C", ts)
        put("sensor.indoor", "21.0", "°C", ts)
        put("sensor.room1", f"{r1:.2f}", "°C", ts)
        put("sensor.room2", f"{r2:.2f}", "°C", ts)
        put("sensor.hp_power", "2.5", "kW", ts)
        put("sensor.hp_supply", "46.0" if deliver else "35.0", "°C", ts)
        put("sensor.hp_return", "38.0" if deliver else "30.0", "°C", ts)
        put("sensor.flow", "0.35", "kg/s", ts)
        put("sensor.thermal_power", "8.5" if deliver else "6.0", "kW", ts)
        put("sensor.valve_outlet", f"{vo_v:.1f}", "°C", ts)
        put("sensor.floor_return", f"{fr_v:.1f}", "°C", ts)
        put("sensor.cop", "4.2" if deliver else "3.5", None, ts)
        put("sensor.tank", "28.0", "°C", ts)
        if mode_on:
            _hy.observe(c, interval=(3.0, 0.5) if deliver else (0.0, 0.0))
        reader = _entry_reader(hass, ctx._config, now=ts)
        _rooms.record(c, [_rooms.RoomReading("sensor.room1", r1, 21.0, call, "heat"),
                          _rooms.RoomReading("sensor.room2", r2, 20.5, call, "heat")])
        _flow_meter.observe_water(c._learned.flow_bias, reader, c.effective_config, running=True,
                                  signals=c._pump_signals, meter=_heat_energy.meter_of(c),
                                  power_kw=2.5, cooling=False)
        c._learned.fold_flow_lift(c._commanded_split())
        wl = c._learned._watch_lift(False)
        fr = reader.read(_c.CONF_FLOOR_RETURN_TEMP_ENTITY)
        vo = reader.read(_c.CONF_VALVE_OUTLET_TEMP_ENTITY)
        if fr.ok:
            _slab_seed.seed(c._thermal_model, ctx._current_state, fr.value, c._pump_signals, False)
        served = _flow_anchor.note(served, "space", ts, _timedelta(minutes=15),
                                   vo.ok_value if vo.ok else None, 2.5, 0.5)
        await _room_record.async_note_cycle(
            c, ts, _rooms.readings_of(c),
            _room_record.House(out_c, fr.ok_value if fr.ok else None, 2.5 if call else 0.0, space_alone=True),
        )
    _dt.freeze(None)
    return {
        "flow_bias_k": round(c._learned.flow_bias.bias_k, 4),
        "flow_samples": c._learned.flow_bias.samples,
        "watch_lift": (round(wl[0], 4), wl[1]) if wl else None,
        "heat_output_kw": c._learned.flow_bias.heat_output_kw,
        "last_supply_c": c._learned.flow_bias.last_supply_c,
        "slab_c": round(ctx._current_state.slab_temperature, 4),
        "anchor_inlet_c": None if served.space_inlet is None else served.space_inlet[0],
        "room_house": (_room_record.report_of(c) or {}).get("house"),
    }


async def _print_dr3():
    for tz in (False, True):
        for label, on, d in (("off", False, False), ("on_idle", True, False), ("on_deliv", True, True)):
            print(f"dr3-loop tz={tz} {label}: {await _dr3_season(tz, on, d)}")


_asyncio.run(_print_dr3())

# -- settled: part 4's planned fuel, refill cap and settled savings.
from heatpump_optimizer.inputs import InputReader as _P4Reader  # noqa: E402
from heatpump_optimizer.ledger import (  # noqa: E402
    HYBRID_FUEL_BASIS_META as _P4_META,
    MonthlyLedger as _P4Ledger,
    hybrid_month as _p4_hybrid_month,
)

for cost in (None, 0.0, 0.3, 1.0):
    p = params(False)
    opt = om.HeatPumpOptimizer(ThermalModel(p), om.OptimizationConfig())
    src = None if cost is None else vs.SecondSource(capacity_kw=np.full(N, 5.0), design_spread_k=5.0)
    st = ThermalState(room_temperature=20.0, slab_temperature=22.0, buffer_tank_temperature=35.0,
                      outdoor_temperature=OUT)
    res = opt.optimize(inputs=om.SolveInputs(
        state=st, start_time=datetime(2026, 1, 10, tzinfo=timezone.utc),
        forecast=om.ForecastSeries(prices=np.full(N, 1.0), outdoor_temps=np.full(N, OUT),
                                   second_source=src,
                                   source_cost=None if cost is None else np.full(N, cost))))
    assert res.fuel_cost == ({} if cost is None else {_hy.HYBRID_SOURCE: res.source_fuel_cost})
    print(f"part4 planned cost={'off' if cost is None else cost}: "
          f"fuel_cost={res.fuel_cost} source_fuel_cost={res.source_fuel_cost} "
          f"predicted_savings={res.predicted_savings:.4f}")

_p4_cfg = {
    _c.CONF_HYBRID_SOURCE_ENABLED: True,
    _c.CONF_MIXING_VALVE_MODE: "manual",
    _c.CONF_BUFFER_TANK_VOLUME: 750.0,
    _c.CONF_HYBRID_SOURCE_COST: 0.5,
}
_p4_now = datetime(2026, 1, 10, 12, 0, tzinfo=timezone.utc)
_p4_p_ok = _hy.pending_settlement(_p4_cfg, _hy.HybridFlags(), _P4Reader(_FakeHass(), _p4_cfg, now=_p4_now), cooling=False)
_p4_p_nocost = _hy.pending_settlement(
    {k: v for k, v in _p4_cfg.items() if k != _c.CONF_HYBRID_SOURCE_COST},
    _hy.HybridFlags(), _P4Reader(_FakeHass(), _p4_cfg, now=_p4_now), cooling=False)
_p4_s_ok = _hy.settled_snapshot(_p4_cfg, _p4_p_ok, (0.5, 0.0), 0.25)
_p4_s_unpriced = _hy.settled_snapshot(_p4_cfg, _p4_p_nocost, (0.5, 0.0), 0.25)
_p4_s_disabled = _hy.settled_snapshot(
    _p4_cfg,
    _hy.pending_settlement(_p4_cfg, _hy.HybridFlags(enabled=False), _P4Reader(_FakeHass(), _p4_cfg, now=_p4_now), cooling=False),
    (0.5, 0.0), 0.25)
_p4_s_unoffered = _hy.settled_snapshot({}, {}, (0.5, 0.0), 0.25)
assert _p4_s_ok == {"hybrid_basis": True, "fuel": {_hy.HYBRID_SOURCE: [2.0, 0.5]}}
assert _p4_s_unpriced == {"hybrid_basis": True, "fuel": {_hy.HYBRID_SOURCE: [2.0, None]}}
assert _p4_s_disabled == {"hybrid_basis": True}
assert _p4_s_unoffered == {}
_p4_led = _P4Ledger()
for _i in range(400):
    _p4_led.observe_spot_and_settle_savings(
        datetime(2026, 1, 1, tzinfo=timezone.utc) + _timedelta(minutes=15 * _i),
        1.0, {"power": 1.6, "baseline_kw": 2.0, **_p4_s_ok}, 0.4, 0.25)
_p4_row_on = _p4_led.savings_months(datetime(2026, 2, 10, tzinfo=timezone.utc), hybrid_configured=True)[0]
_p4_row_off = _p4_led.savings_months(datetime(2026, 2, 10, tzinfo=timezone.utc), hybrid_configured=False)[0]
assert _p4_hybrid_month(_p4_led.months["2026-01"]) is True
assert _P4_META in (_p4_led.months["2026-01"].get("meta") or {})
assert _p4_row_on["fuel_sek"] == {_hy.HYBRID_SOURCE: 100.0} and _p4_row_off["fuel_sek"] == {_hy.HYBRID_SOURCE: 100.0}
_p4_led.observe_spot_and_settle_savings(
    datetime(2026, 1, 20, tzinfo=timezone.utc), 1.0, {"power": 1.6, "baseline_kw": 2.0, **_p4_s_unpriced}, 0.4, 0.25)
assert (_p4_led.months["2026-01"].get("meta") or {}).get("hybrid_unpriced_hours", {}).get("sum") == 0.25
_p4_row_unp = _p4_led.savings_months(datetime(2026, 2, 10, tzinfo=timezone.utc), hybrid_configured=True)[0]
assert _p4_row_unp["savings_sek"] is None and _p4_row_unp["saving_hybrid_cost"] == "not_counted"
print(f"part4 settled: snap={_p4_s_ok} row_on={_p4_row_on['savings_sek']} row_off={_p4_row_off['savings_sek']} unp={_p4_row_unp['saving_hybrid_cost']}")
