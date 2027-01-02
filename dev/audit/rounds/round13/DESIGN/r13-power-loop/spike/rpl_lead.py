"""What a plan on a held level asks of the running pump where the solve takes 5, 60, 180 or 400 seconds (``solve_lead``).

Each row is the product's own ``expected_s``, ``run_level``, ``held_record``, ``on_level``, one whole solve and ``landed``. The pump holds
3.2 kW while the plan in force asks 0.6; ``asked`` is round 2's shape, where the part of a step that is gone counts at 0.6.

  PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/rpl_lead.py [house:room ...]     from the repository root
"""
import dataclasses
import os
import sys
from datetime import timedelta
from types import SimpleNamespace as N

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import r13_power_loop as h  # noqa: E402
import r13_power_loop_solve as s  # noqa: E402
from heatpump_optimizer import solve_lead, solve_record  # noqa: E402

HELD, ASK = 3.2, 0.6
Base, TS, ROOM, CASE, GOT = h.HeatPumpOptimizer, h.ThermalState, {}, {}, {}


class Opt(Base):
    """The solve of ``r13_power_loop_solve`` with the record held as ``solve_pipeline._plan_and_commit`` holds it."""

    def optimize(self, inputs):
        now = h.START + timedelta(minutes=CASE["at"])
        h.LEAD_S = CASE["lead"]
        force = N(timestamps=[h.START + timedelta(minutes=15 * k) for k in range(8)], duty_floor_kw=None,
                  power_schedule=CASE["space"], dhw_power_schedule=CASE["tank"])
        level = self.model.params.min_electrical_power if self.config.clamp_planned_levels else None
        band = CASE["band"]
        record = solve_record.SolveRecord(CASE["config"], CASE["own"], inputs, dataclasses.replace(band, held_kw=level if CASE["arm"] == "run" else None))
        record = solve_lead.held_record(record, force, now, h.expected_lead_s())
        kept = level if CASE["arm"] == "asked" else record.band.held_kw
        config, params = solve_record.on_level(CASE["config"], CASE["own"], kept)
        opt = Base(h.ThermalModel(params), config)
        plan = opt.optimize(inputs=record.inputs)
        got = h.landed(plan, record.inputs.limits, opt, CASE["arm"] == "asked")
        k = int((CASE["at"] + CASE["lead"] / 60) // 15)
        GOT.update(level=kept, booked=float(plan.power_schedule[k]), asked=float(got.power_schedule[k]), before=float(plan.power_schedule[0]), k=k)
        return plan


on_level = solve_record.on_level


def noted(config, params, level):
    """Keeps the house's own pair, which the solve above takes its record from."""
    if "own" not in CASE:
        CASE.update(config=config, own=params)
    return on_level(config, params, level)


bands = solve_record.solve_band


def banded(*a):
    CASE["band"] = bands(*a)
    return CASE["band"]


def main():
    h.HeatPumpOptimizer, solve_record.on_level, solve_record.solve_band = Opt, noted, banded
    h.ThermalState = lambda **k: TS(**{**k, **{n: ROOM["c"] for n in ("room_temperature", "upper_floor_temperature", "lower_floor_temperature")},
                                       "slab_temperature": ROOM["c"] + 1.0})
    heats, stops = [ASK] * 8, [ASK] + [0.0] * 7
    worst = {}
    for arg in sys.argv[1:] or ["floor:19.8", "radiators:19.3"]:
        house, ROOM["c"] = arg.split(":")[0], float(arg.split(":")[1])
        for name, space, tank in (("heats on", heats, [0.0] * 8), ("stops at the next step", stops, [0.0] * 8), ("hot water in the next step", stops, [0.0] + [2.0] * 7)):
            for at in (5, 10):
                for lead in (5, 60, 180, 400):
                    if name != "heats on" and at * 60 + lead < 900:
                        continue
                    for arm in ("asked", "run"):
                        CASE.clear()
                        CASE.update(at=at, lead=lead, arm=arm, space=space, tank=tank)
                        s.solve(house, "rule", None)
                        if GOT["level"]:
                            worst[arm] = max(worst.get(arm, 0.0), GOT["asked"] - max(GOT["booked"], HELD))
                        print(f"{house:10s} plan in force {name:27s} solve at minute {at:2d}, {lead:3d} s, {arm:5s}: level {GOT['level'] or 0:.1f}, first step "
                              f"{GOT['before']:.2f}, lands in step {GOT['k']}: booked {GOT['booked']:.2f}, asked {GOT['asked']:.2f}", flush=True)
    print("most a plan on the level asks over it and over what it booked, kW:", {k: round(v, 3) for k, v in worst.items()})


if __name__ == "__main__":
    main()
