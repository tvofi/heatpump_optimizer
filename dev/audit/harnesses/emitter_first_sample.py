#!/usr/bin/env python3
"""What the emitter learner's first samples do to the figure the plan uses (#5067).

Drives a coordinator's own ``_update_current_state`` with quarter-hour sensor readings of a house that
draws on a large store while the pump stands, and whose emitters give ``--truth`` times what the plan's own circuits say at the readings (1: every sample agrees
with the model), and prints, per house of the matrix, the circuits' conductance, the emitters' output at
the sample's own water temperature and the space heating a fixed day's plan asks for, before any sample
and after ``--samples`` of them. ``--store old`` instead loads the record v12.0.0 wrote after that many
samples, built by the old prior's own formula, and prints what the update makes of it.

Perturbation: ``--truth 0.4`` (a house that does draw less) must move the figure; ``--samples 0`` is the
null control. ``--slab 4`` starts the floors warmer than the learner takes them to be: what that
does to a sample that agrees. A house in which the plan keeps the nameplate (no valve, combi) must print equal columns.

    PYTHONPATH=tests/hastub python3 dev/audit/harnesses/emitter_first_sample.py --truth 1 --samples 1

The fixed plan is skipped with ``--no-plan``. ``--tree DIR`` measures another checkout.
"""
from __future__ import annotations

import argparse
import asyncio
import copy
import logging
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
os.environ.setdefault("MKL_NUM_THREADS", "1")
os.environ.setdefault("NUMEXPR_NUM_THREADS", "1")
os.environ.setdefault("VECLIB_MAXIMUM_THREADS", "1")

T0 = datetime(2026, 1, 10, tzinfo=timezone.utc)
TANK_C, ROOM_C, OUT_C = 31.0, 21.0, -5.0
ENTRY = {
    "tibber_token": "x", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.up", "lower_floor_temp_entity": "sensor.low",
    "outdoor_temp_entity": "sensor.out", "buffer_tank_temp_entity": "sensor.tank", "heat_pump_power_entity": "sensor.power",
    "valve_outlet_temp_entity": "sensor.outlet", "mixing_valve_mode": "manual", "min_temperature": 20.0, "max_temperature": 23.0,
    "target_temperature": 21.0, "upper_floor_heat_loss": 0.10, "lower_floor_heat_loss": 0.08, "house_heat_loss_coefficient": 0.18,
    "heat_pump_max_power": 5.0, "heat_pump_cop_nominal": 4.0, "buffer_tank_volume": 5000.0, "wood_furnace_enabled": False,
}
TWO, ONE = {}, {"two_zone_mode": "off", "lower_floor_temp_entity": None}
FANS = {**ONE, "zone_emitters": {"house": [{"kind": "fan_convectors"}]}, "lower_floor_emitter": "radiators"}
#: name -> (the entry's keys, the parameters set over them)
HOUSES = {
    "two-zone radiators/floor": ({**TWO, "upper_floor_emitter": "radiators", "lower_floor_emitter": "floor"}, {}),
    "two-zone radiators/radiators": ({**TWO, "upper_floor_emitter": "radiators", "lower_floor_emitter": "radiators"}, {}),
    "two-zone floor/floor": ({**TWO, "upper_floor_emitter": "floor", "lower_floor_emitter": "floor"}, {}),
    "two-zone fans/floor": ({**TWO, "upper_floor_emitter": "radiators", "lower_floor_emitter": "floor",
                             "zone_emitters": {"upper": [{"kind": "fan_convectors"}]}}, {}),
    "one-zone radiators": ({**ONE, "lower_floor_emitter": "radiators"}, {}),
    "one-zone floor": ({**ONE, "lower_floor_emitter": "floor"}, {}),
    "one-zone fans": (FANS, {}),
    "one-zone radiators, smart valve": ({**ONE, "lower_floor_emitter": "radiators", "mixing_valve_mode": "smart_read"}, {}),
    "one-zone radiators, no valve": ({**ONE, "lower_floor_emitter": "radiators", "mixing_valve_mode": "none"}, {}),
    "two-zone, no valve": ({**TWO, "upper_floor_emitter": "radiators", "lower_floor_emitter": "floor", "mixing_valve_mode": "none"}, {}),
    "one-zone radiators, two stores": ({**ONE, "lower_floor_emitter": "radiators"}, {"dhw_enabled": True}),
    "one-zone radiators, combi": ({**ONE, "lower_floor_emitter": "radiators", "combi_store": "layered"}, {}),
}


def output_kw(em, p, water_c: float = TANK_C, slab_c: float = ROOM_C + 3.0) -> float:
    """What the plan's circuits give at the sample's water temperature, into slabs at ``slab_c``."""
    return sum(em.bent(c.ua * (water_c - node), water_c - node, c.bend)
               for c in em.emitter_circuits(p) for node in (ROOM_C if c.slab is None else slab_c,))


def old_record(el, p, samples: int, truth: float, em) -> dict:
    """The record v12.0.0 wrote after ``samples`` hourly windows of ``truth`` times the plan's own draw,
    and the day windows of as many hours: prior 1, SD 0.7."""
    import numpy as np
    specs = el.zone_specs(p)
    unit = np.array([el._zone_unit_draw(s, TANK_C, ROOM_C, ROOM_C + 3.0 if s.has_slab else None, 1.0)[0] for s in specs])
    drawn = truth * output_kw(em, p)
    var = 9.0 * (0.1 + 0.15 * drawn) ** 2
    a0 = np.eye(len(specs)) / 0.49
    a, b = a0 + samples * np.outer(unit, unit) / var, a0 @ np.ones(len(specs)) + samples * unit * drawn / var
    days, by_zone = samples // 24, [0.0] * len(specs)
    for c in em.emitter_circuits(p):
        over = TANK_C - ROOM_C - (3.0 if c.slab is not None else 0.0)
        by_zone[c.zone] += 24.0 * truth * em.bent(c.ua * over, over, c.bend)
    for k, used in enumerate(by_zone):  # a day's heat use per read zone, its error 0.3 of the loss, a week's repeats counted once
        a[k, k] += days * (24.0 * unit[k]) ** 2 / (7.0 * (0.3 * used) ** 2)
        b[k] += days * 24.0 * unit[k] / (7.0 * 0.3 ** 2 * used)
    return {"zones": {s.zone_id: {"value": 1.0, "first_value": s.first_total, "count": days, "excess_max": 21.0,
                                  "fingerprint": list(s.ua_fingerprint)} for s in specs},
            "count": samples, "prior_scales": [1.0] * len(specs), "precision": a.tolist(), "rhs": b.tolist(), "excess_sum": 21.0,
            "excess_weight": 1.0, "excess_max": 21.0, "states_disagree": False, "on_residuals": [], "off_residuals": [],
            "seeded_from_evidence": False, "pump_off_confirmed": True}


def measure(name: str, args: argparse.Namespace) -> str:
    os.chdir(args.tree)
    logging.disable(logging.ERROR)
    sys.path[:0] = ["tests", "custom_components", "tests/hastub"]
    import golden
    import numpy as np
    from harness import FakeEntry, FakeHass, FakeState, learners_of
    from heatpump_optimizer import emitter_learning as el, emitters as em
    from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator
    from homeassistant.util import dt as dt_util
    keys, over = HOUSES[name]
    coord = HeatPumpOptimizerCoordinator(FakeHass({}), FakeEntry(data={k: v for k, v in {**ENTRY, **keys}.items() if v is not None}, entry_id="h"))
    model, learner = coord._thermal_model, learners_of(coord).emitter_learner
    for key, value in over.items():
        for p in (model.params, coord._ctx._thermal_params):
            setattr(p, key, value)
    before = copy.deepcopy(model.params)
    def advance(tank: float, slab: float, hours: float) -> tuple[float, float]:
        """The store and the floors after ``hours`` of the house's own draw, pump standing."""
        for _ in range(50):
            into = [args.truth * em.bent(c.ua * (tank - slab), tank - slab, c.bend) for c in em.emitter_circuits(before) if c.slab is not None]
            tank -= (args.truth * output_kw(em, before, tank, slab) + float(el.buffer_loss_kw(before, tank))) * hours / 50 / el.buffer_capacity(before)
            floors = em.slabs(before)
            if floors:
                slab += (sum(into) - sum(f.transfer for f in floors) * (slab - ROOM_C)) * hours / 50 / sum(f.mass for f in floors)
        return tank, slab

    async def cycles() -> None:
        tank, slab, filled = TANK_C + 1.0, ROOM_C + args.slab, False
        for i in range(4 * args.hours):
            if learner.count >= args.samples:
                return
            at = T0 + timedelta(minutes=15 * i)
            dt_util.freeze(at)
            unit = {"unit_of_measurement": "°C"}
            for key, value in (("up", ROOM_C), ("low", ROOM_C), ("out", OUT_C), ("tank", tank), ("outlet", tank)):
                coord.hass.states._states[f"sensor.{key}"] = FakeState(str(value), attributes=unit, last_updated=at)
            watts = 3000.0 if filled else 0.0
            coord.hass.states._states["sensor.power"] = FakeState(str(watts), attributes={"unit_of_measurement": "W"}, last_updated=at)
            coord._pipeline.hub.action = {"power": watts / 1e3, "space_power": watts / 1e3, "dhw_power": 0.0, "mode": "heat"}
            await coord._update_current_state()
            tank, slab = advance(tank, slab, 0.25)
            if filled := tank < TANK_C - 2.0:
                tank = TANK_C + 1.0

    if args.first_day:
        args.samples = 0
    if args.store == "old":
        learners_of(coord)._load_folds({"emitter_output": old_record(el, before, args.samples, args.truth, em)})
    else:
        asyncio.run(cycles())
        dt_util.freeze(None)
    after = copy.deepcopy(before)
    after.emitter_output, after.emitter_evidence = model.params.emitter_output, model.params.emitter_evidence

    def planned(p) -> float:
        built = golden.make(two_zone=p.two_zone_enabled, dhw=p.dhw_enabled)
        built["optimizer"].model.params = copy.deepcopy(p)
        day = built["optimizer"].optimize(inputs=golden.solve_inputs(
            initial_state=built["state"], prices=built["prices"], outdoor_temps=built["outdoor"], wind_speeds=built["wind"],
            precipitation=built["rain"], solar_radiation=built["solar"], start_time=golden.START))
        return float(sum(day.power_schedule)) * golden.DT

    def first_day() -> str:
        """The nameplate's plan and the one of a model that knows the truth, each run in the house as it is."""
        from heatpump_optimizer.thermal_model import ThermalModel, WeatherSeries
        true = copy.deepcopy(before)
        true.emitter_output = tuple((s.zone_id, args.truth * s.start) for s in el.zone_specs(before))
        out = []
        for p in (before, true):
            built = golden.make(two_zone=p.two_zone_enabled, dhw=False)
            built["optimizer"].model.params = copy.deepcopy(p)
            day = built["optimizer"].optimize(inputs=golden.solve_inputs(
                initial_state=built["state"], prices=built["prices"], outdoor_temps=built["outdoor"], wind_speeds=built["wind"],
                precipitation=built["rain"], solar_radiation=built["solar"], start_time=golden.START))
            power = np.asarray(day.power_schedule, dtype=float)
            ran = ThermalModel(copy.deepcopy(true)).simulate_trajectory(built["state"], power, WeatherSeries(
                outdoor_temps=built["outdoor"], wind_speeds=built["wind"], precipitation=built["rain"], solar_radiation=built["solar"]), dt_hours=golden.DT)
            out.append(f"{float(power.sum()) * golden.DT:5.1f} kWh, {float(np.dot(power, built['prices'])) * golden.DT:5.2f} paid, "
                       f"room least {float(np.min(ran.room)):.2f} mean {float(np.mean(ran.room)):.2f} degC")
        return f"{name:34} nameplate's plan {out[0]} | the true house's {out[1]}"

    if args.first_day:
        return first_day()

    def row(p) -> str:
        uas = "/".join(f"{ua:.3f}" for ua in em.zone_conductances(p))
        return f"{uas:>13} {output_kw(em, p):7.2f} {'-' if args.no_plan else format(planned(p), '.1f'):>6}"
    return f"{name:34} n={learner.count:<3d} {row(before)} -> {row(after)}"


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--truth", type=float, default=1.0)
    ap.add_argument("--samples", type=int, default=1)
    ap.add_argument("--slab", type=float, default=1.5, help="K the floors stand over the room at the start; the learner takes 1.5")
    ap.add_argument("--hours", type=int, default=400)
    ap.add_argument("--store", choices=("live", "old"), default="live")
    ap.add_argument("--first-day", action="store_true", help="what the nameplate's plan does in a house of --truth, before any sample")
    ap.add_argument("--no-plan", action="store_true")
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--house", choices=tuple(HOUSES))
    ap.add_argument("--tree", default=str(Path(__file__).resolve().parents[3]))
    args = ap.parse_args()
    print(f"truth {args.truth}, samples {args.samples}, store {args.store}: kW/K by zone, kW at {TANK_C:.0f} degC, planned kWh electric")
    with ProcessPoolExecutor(args.jobs) as pool:
        for line in pool.map(measure, [args.house] if args.house else list(HOUSES), [args] * len(HOUSES)):
            print(line, flush=True)


if __name__ == "__main__":
    main()
