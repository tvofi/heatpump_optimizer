"""Zones answered in the options form, each with its own target. For the first zone: the floor the plan holds, the rail's floor, and the block."""
import sys; sys.argv = sys.argv[:1]
import rig, asyncio; from rig import *
from heatpump_optimizer import zone_answers as za, boost, const, away
from heatpump_optimizer.zone_solver import zone_configs
from heatpump_optimizer.thermal_model import ThermalParameters
flat = lambda t: 0.8
Z = za.ZoneAnswer
CASES = {"no zones": (), "form, no own target": (Z("House"), Z("Other")),
 "form, first 17/17": (Z("Bedrooms", day_c=17., night_c=17.), Z("Living", day_c=21., area_m2=60.)),
 "form, first 18/17": (Z("Bedrooms", day_c=18., night_c=17.), Z("Living", day_c=21., area_m2=60.)),
 "form, first 23/23": (Z("Bath", day_c=23., night_c=23.), Z("Living", day_c=21., area_m2=60.)),
 "form, unheated first 12": (Z("Store", emitter="none", day_c=12.), Z("Living", day_c=21., area_m2=60.))}
async def main():
    for name, answers in CASES.items():
        cfg = {"min_temperature": 19.0}
        if answers: cfg["zone_groups"] = za.build_groups(answers, {**HOUSE, **cfg}, ThermalParameters())
        fresh(); r = Rig(cfg, price=flat, t_out=3.0); r.vals["sensor.indoor"] = ("17.25", "°C"); await r.start(); c = r.c
        conf, _p, _s = c._solve_hubs(96, banded=True)
        plan = [round(z.min_temp, 2) for z in zone_configs(conf)] if conf.zones else [conf.min_temp]
        rails = (getattr(c, "floor_rails", None) or c._floor_rails)(dt_util.now())
        await r.ents["switch.block_space"].async_turn_on(); await r.settle(); cells = []
        for room in (18.25, 17.25, 16.25, 15.25):
            r.vals["sensor.indoor"] = (str(room), "°C"); boost.held_for(c).held_off.clear(); await r.cycle(2)
            w = (r.ents["switch.block_space"].extra_state_attributes or {}).get("block_release"); cells.append(f"{room}:{'released' if w else 'held'}")
        print(name, "| plan floors", plan, "| rail floors", [f for _a, f in rails], "| groups", len(c._ctx._thermal_params.zone_groups), "|", *cells, r.errors or "")
asyncio.run(main())
