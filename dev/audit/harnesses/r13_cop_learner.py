#!/usr/bin/env python3
"""The pump's efficiency, where the finders' harnesses stop (R13-COP-LEARNER).

Arms:

  * ``--carnot`` -- D2-s2-71: a map whose every knot is at or just under Carnot, and one at 0.65
    of it under a learned scale of 1.6, asked over a grid of supply and outdoor
    temperatures: how many answers are over Carnot, and how many are not a finite COP of 1 or
    more on a missing or infinite input. The map typed upside down is refused or not.
  * ``--charge`` -- D2-s2-74's other end: the pump ALONE charges a cold tank to 65 C at full
    power through ``ThermalModel.simulate_step``, and ``ExternalHeatDetector`` reads the tank
    every 5, 15 or 60 minutes against ``_max_pump_rise``. ``charge_false_alarms`` counts
    charges it calls outside heat. ``charge_closest`` is the largest rise over the threshold
    (1 trips it), ``--before`` against the threshold at the outdoor temperature alone.
  * ``--null OUT`` -- every kind of house (one or two zones x no tank, a buffer, two joined tanks x the
    four valve modes x hot water on or off): a plan on the nameplate and on a map, and five
    days of the COP learner with a heat meter, with no meter at all, and with a power meter on a
    pump that delivers the heat (``led``). ``--compare A B``
    reads two trees' files: these may not differ. The ``ask`` arm, a power meter on a pump that draws the power asked, is
    the one the group changes: ``moved_ask`` shows that the comparison sees a change.

With no arm named, ``--carnot`` and ``--charge``.

EXPECTED RESULT carnot_exceeded=0
EXPECTED RESULT nonfinite=0
EXPECTED RESULT inverted_accepted=0
EXPECTED RESULT charge_false_alarms=0

Run: PYTHONPATH=tests/hastub:custom_components:tests python3 dev/audit/harnesses/r13_cop_learner.py
"""
from __future__ import annotations

import os

for _name in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
              "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_name, "1")

import itertools
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timedelta, timezone

import numpy as np

T0 = datetime(2026, 1, 5, tzinfo=timezone.utc)
REAL_MAP = "-15 -7 2 7 15\n35 2.3 2.8 3.5 4.4 5.2\n45 1.9 2.3 2.9 3.6 4.2\n55 1.6 1.9 2.3 2.9 3.4"


def carnot() -> None:
    from heatpump_optimizer import cop_law
    from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters

    def grid(eta: float) -> str:
        outs, supplies = (-20.0, 20.0), (30.0, 80.0)
        return "\n".join([" ".join(map(str, outs))] + [
            " ".join([str(s)] + [f"{min(eta * (s + 273.15) / (s - o), 10.0):.6f}" for o in outs]) for s in supplies])

    asked = over = bad = 0
    for eta, scale in ((0.999, 1.0), (0.65, 1.6)):
        model = ThermalModel(ThermalParameters(cop_map=cop_law.parse_map(grid(eta)), cop_scale=scale, cop_flow_carnot=True))
        for outdoor, supply in itertools.product(np.arange(-35.0, 30.0, 2.5), np.arange(36.0, 80.0, 2.0)):
            limit = (supply + 273.15) / (supply - outdoor)
            asked, over = asked + 1, over + (model.compute_cop(outdoor, flow_temp=supply) > limit * (1 + 1e-9))
        for outdoor, supply in itertools.product((np.nan, np.inf, -np.inf, 2.0), (np.nan, np.inf, -np.inf, 40.0)):
            cop = model.compute_cop(outdoor, flow_temp=supply)
            bad += not (np.isfinite(cop) and cop >= 1.0)
    try:
        inverted = int(cop_law.parse_map("-10 10\n35 2.0 4.0\n55 3.0 5.0") is not None)
    except cop_law.CopMapError:
        inverted = 0
    print(f"asked={asked}")
    print(f"RESULT carnot_exceeded={over}")
    print(f"RESULT nonfinite={bad}")
    print(f"RESULT inverted_accepted={inverted}")


def _minute(model, state, tank: str, power: float, outdoor: float):
    """One minute of the pump at ``power`` on that store alone, nothing drawn from the tap."""
    from dataclasses import replace
    from heatpump_optimizer.thermal_model import dhw_charge_kw

    if tank == "buffer":
        return replace(model.simulate_step(state, power, outdoor, dt_hours=1 / 60), room_temperature=21.0)
    heat = dhw_charge_kw(model, state.dhw_temperature, power, outdoor)
    return replace(state, dhw_temperature=model.simulate_dhw_step(state.dhw_temperature, heat, 3.0, 1 / 60, 0.0))


def _charge(cell: tuple) -> tuple[tuple, bool, float]:
    import homeassistant.util.dt  # noqa: F401  (the stub must be in place before the package)
    import profiles
    from harness import FakeEntry, FakeHass
    from heatpump_optimizer import external_heat as eh
    from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
    from heatpump_optimizer.thermal_model import ThermalState, delivered_heat_kw

    tank, volume, power, derate, outdoor, minutes = cell
    coord = HeatPumpOptimizerCoordinator(FakeHass({}), FakeEntry(data=profiles.house(
        mixing_valve_mode="smart_read", buffer_tank_volume=volume, dhw_tank_volume=volume,
        heat_pump_max_power=power, heat_pump_cop_partload_derate=derate)))
    model, params = coord._thermal_model, coord._thermal_params
    state = ThermalState(room_temperature=21.0, slab_temperature=24.0, outdoor_temperature=outdoor,
                         buffer_tank_temperature=15.0, dhw_temperature=15.0)
    detector = coord._external_heat
    detector.config = eh.ExternalHeatConfig(enabled=True)
    closest, tripped, before = 0.0, False, None
    for i in range(int(12 * 60 / minutes)):
        water = state.dhw_temperature if tank == "dhw" else state.buffer_tank_temperature
        coord._current_state = state
        ceiling = (float(delivered_heat_kw(params, model.compute_cop(outdoor), power))
                   / (params.dhw_store.capacity_kwh_per_c if tank == "dhw" else params.buffer_tank_thermal_mass)
                   if "--before" in sys.argv else coord._max_pump_rise(tank))
        key = "dhw" if tank == "dhw" else "buffer"
        seen = detector.update(eh.ExternalHeatObservation(
            now=T0 + timedelta(minutes=minutes * i), measured_power_kw=power,
            **{f"{key}_temp": water, f"{key}_max_rise_c_per_h": ceiling}))
        tripped = tripped or seen.active or seen.source == "pending"
        if before is not None:
            closest = max(closest, (water - before) * 60.0 / minutes / (ceiling * detector.config.capacity_margin))
        if water >= 65.0:
            break
        before = water
        for _ in range(minutes):
            state = _minute(model, state, tank, power, outdoor)
    return cell, tripped, closest


def charge() -> None:
    cells = list(itertools.product(("dhw", "buffer"), (100.0, 300.0), (3.0, 9.0), (0.0, 0.25), (-15.0, 2.0, 15.0), (5, 15, 60)))
    with ProcessPoolExecutor(4) as pool:
        rows = list(pool.map(_charge, cells, chunksize=6))
    for tank, minutes in itertools.product(("dhw", "buffer"), (5, 15, 60)):
        print(f"{tank} read every {minutes} min: closest {max(c for cell, _, c in rows if cell[0] == tank and cell[5] == minutes):.3f} of the threshold")
    print(f"charges={len(rows)}")
    print(f"RESULT charge_false_alarms={sum(t for _, t, _ in rows)}")
    print(f"RESULT charge_closest={max(c for *_, c in rows):.3f}")


def _learned(config: dict, meter: str) -> dict:
    """Five days of half-hour cycles through the COP learner, its meter 6 % under what the pump was asked for."""
    import homeassistant.util.dt as dt
    from heatpump_optimizer import draw_range
    from heatpump_optimizer.thermal_model import ThermalState
    from plants import _t2_coord, learners_of

    entities = {"heat": {"heat_pump_power_entity": "sensor.kw", "heat_pump_thermal_power_entity": "sensor.heat"},
                "ask": {"heat_pump_power_entity": "sensor.kw"}, "led": {"heat_pump_power_entity": "sensor.kw"}, "none": {}}[meter]
    coord = _t2_coord(**config, **entities)
    learners, real, rng, spaces = learners_of(coord), dt.now, np.random.default_rng(3), []
    try:
        for i in range(48 * 5):
            dt.now = lambda now=T0 + timedelta(minutes=30 * i): now
            outdoor = 9.0 + 2.0 * float(np.sin(i / 8))
            ask = float(rng.uniform(1.5, 3.5))
            coord._current_state = ThermalState(room_temperature=21.0, slab_temperature=24.0, outdoor_temperature=outdoor,
                                                     buffer_tank_temperature=42.0, dhw_temperature=50.0)
            coord._current_action = {"power": ask, "dhw_power": 0.0}
            if meter != "none":
                coord._measured_power = drawn = 0.94 * ask * (learners.cop_scale if meter == "led" else 1.0)
                draw_range.fold(coord._accuracy.draw, drawn, (ask, 0.0), coord._thermal_params, frozen=False, distorted=False, defrost=False)
            learners.flow_bias.heat_output_kw = 3.1 * ask if meter == "heat" else None
            learners._learn_cop(coord._accuracy.draw)
            spaces.append(coord._interval_space_power())
    finally:
        dt.now = real
    payload = learners.payload()
    payload.pop("updated_at", None)
    if meter == "led":  # the watch reads this pump and finds nothing: its own record is new, nothing it guards may move
        payload["measured_cop"].pop("echo", None)
    return {"payload": payload, "space": spaces, "samples": learners.cop_samples}


def _house(cell: tuple) -> tuple[str, dict]:
    import homeassistant.util.dt  # noqa: F401
    import profiles
    from heatpump_optimizer.optimizer import HeatPumpOptimizer, OptimizationConfig
    from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState

    two, tank, valve, dhw = cell
    config = dict(profiles.house(two_zone=two, dhw=dhw), dhw_enabled=dhw, mixing_valve_mode=valve, two_zone_mode="on" if two else "off",
                  buffer_tank_volume=0.0 if tank == "none" else 300.0)
    if tank == "joined":
        config.update(wood_furnace_enabled=True, wood_tank_volume=500.0, wood_tank_top_entity="sensor.wt", wood_tank_bottom_entity="sensor.wb",
                      topology_layout="two_tank_4way", tank_coupling="joined", pump_inlet="joining_pipe")
    hours, out = np.arange(12), {}
    for law, extra in (("nameplate", {}), ("map", {"heat_pump_cop_map": REAL_MAP})):
        params = ThermalParameters.from_config({**config, **extra})
        assert (params.cop_map is not None) == (law == "map"), "the map did not reach the parameters"
        plan = HeatPumpOptimizer(ThermalModel(params), OptimizationConfig(horizon_hours=12, time_step_minutes=60)).optimize(
            inputs=profiles.solve_inputs(
                initial_state=ThermalState(room_temperature=21.0, slab_temperature=24.0, outdoor_temperature=-2.0, buffer_tank_temperature=40.0, dhw_temperature=50.0),
                prices=1.0 + 0.6 * np.sin(hours / 12 * 2 * np.pi), outdoor_temps=-2.0 + 4.0 * np.sin((hours - 9) / 24 * 2 * np.pi),
                wind_speeds=np.zeros(12), precipitation=np.zeros(12), solar_radiation=np.zeros(12), start_time=datetime(2026, 1, 5)))
        out[law] = {"power": [float(v) for v in plan.power_schedule], "room": [float(v) for v in plan.room_temp_trajectory]}
    return "/".join(map(str, cell)), {**out, **{meter: _learned(config, meter) for meter in ("heat", "none", "led", "ask")}}


def null(path: str) -> None:
    from heatpump_optimizer import mixing_valve

    with ProcessPoolExecutor(4) as pool:
        out = dict(pool.map(_house, itertools.product((False, True), ("none", "buffer", "joined"), mixing_valve.MODES, (False, True))))
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, default=str, sort_keys=True)
    print(f"RESULT houses={len(out)}")


def compare(base_path: str, head_path: str) -> None:
    with open(base_path, encoding="utf-8") as one, open(head_path, encoding="utf-8") as two:
        base, head = json.load(one), json.load(two)
    assert set(base) == set(head), "the two files hold different houses"
    for arm in ("nameplate", "map", "heat", "none", "led", "ask"):
        print(f"RESULT moved_{arm}={sum(base[house][arm] != head[house][arm] for house in base)} of {len(base)} houses")
    print(f"RESULT heat_arm_samples={min(house['heat']['samples'] for house in head.values())}")


if __name__ == "__main__":
    if "--compare" in sys.argv:
        compare(*sys.argv[2:4])
    elif "--null" in sys.argv:
        null(sys.argv[2])
    else:
        arms = {"--carnot": carnot, "--charge": charge}
        for arm in [a for a in arms if a in sys.argv] or list(arms):
            arms[arm]()
