"""R11-OUTSIDE-HYBRID-SOURCE (#4001, Markus8510): a priced second source in series on a valve's flow, part 1 (the kernel).

    PYTHONPATH=tests/hastub:tests:custom_components \\
        python3 dev/audit/harnesses/r11_outside_hybrid_source.py

Synthetic installs only: the golden fixtures' house (``profiles.house``),
single-zone and two-zone, valve ``manual`` at 21 C, a 750 l buffer capped at
70 C, -5 C outdoor, calm, dark, pump at 1.5 kW for 96 quarter-hour steps from
a 20 C house and a 30 C tank, unless a row says otherwise.

  share   the store's share of the emitter heat against the tank temperature
          at the curve the valve holds (``valve_flow_set``): ``kernel`` is
          ``valve_store.series_lift``'s store kW over the emitter kW;
          ``water`` is the water-side balance written out here from the mass
          flow (capacity rate = design output / design spread, return = flow -
          q / rate, store heat = rate * (min(tank, lift) - return), normalised
          to the curve's delivery). ``diff`` is kernel - water.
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
            Per row the objective of the shipped plan, of pump-never (zeros) and of
            the request's rule (the pump at its maximum where price / COP is below
            the fuel's cost, off elsewhere), each scored by the solve's own
            objective, with the pump kWh and source kWh of the plan. ``off`` is the
            solve with no source, the null: its objective is the mode-off one.
"""

import math

import numpy as np

from heatpump_optimizer import valve_store as vs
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
