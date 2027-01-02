"""One solve of a winter day per house and power limit, at a running pump that holds 3.2 kW over what the plan asks.

Arms: ``today`` (no level told), ``round1`` (the level as the lowest of the whole horizon, limits unread) and ``rule``
(``solve_record.run_level`` and ``on_level``). A line gives space and hot-water kWh, the hours the pump runs, the coldest planned
zone, the lowest planned tank, the breach the solver reports, and whether the plan is today's, step for step.
The review's ``rpl_solve.py`` asked the same of three houses through two functions this shape no longer has.

Run from the repository root:
  PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/r13_power_loop_solve.py [house ...] [--json FILE]
  CAPS=0,1,5 takes those of the limits below; LEVEL_KW another level.
"""
import copy
import dataclasses
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import r13_power_loop as h  # noqa: E402
from heatpump_optimizer import draw_range, hybrid_source, solve_record  # noqa: E402

h.UNIT[0] = "flow"
LEVEL_KW = float(os.environ.get("LEVEL_KW", "3.2"))
#: (kW, from hour, to hour): none; all day; a silent window at night; a cap of the evening's price peak; one over the level.
CAPS = (None, (3.0, 0, 24), (2.5, 0, 24), (2.5, 22, 6), (2.5, 17, 21), (4.0, 0, 24))
CAPS = tuple(CAPS[int(i)] for i in os.environ.get("CAPS", "0,1,2,3,4,5").split(","))
#: A house with a configured loss of efficiency over its band: the level must not move the curve it is read off.
DERATED = {"floor_derate": ("floor", 0.2)}


def solve(house, arm, cap, wx="winter_mild", price="winter_moderate"):
    setup, derate = DERATED.get(house, (house, None))
    cfg, params = h.build(setup)
    if derate is not None:
        params = dataclasses.replace(params, cop_partload_derate=derate)
    target, combi = cfg["target_temperature"], params.combi_heat_stop_c is not None
    store = 50.0 if combi else 35.0
    out, wind, rain, sun = (x[:96] for x in h.weather(wx, h.START))
    hour = np.arange(96) / 4.0
    limit = None
    if cap:
        kw, a, b = cap
        limit = np.where((hour >= a) & (hour < b) if a < b else (hour >= a) | (hour < b), kw, 99.0)
    state = h.ThermalState(
        room_temperature=target, slab_temperature=target + 1, outdoor_temperature=float(out[0]), upper_floor_temperature=target,
        lower_floor_temperature=target, dhw_temperature=store if combi else 52.0, buffer_tank_temperature=store,
        wood_tank_temperature=60.0 if params.wood_tank_configured else None)
    surplus = h.SURPLUS_KW.get(setup, 0.0) * np.clip(np.sin((hour - 8) / 8 * np.pi), 0, None) * (hour < 16)
    inputs = h.solve_inputs(
        initial_state=state, prices=h.prices(price, h.START)[:96], outdoor_temps=out, wind_speeds=wind, precipitation=rain,
        solar_radiation=sun, start_time=h.START, power_caps_extra=limit, pv_surplus=surplus if surplus.any() else None)
    source, _ = hybrid_source.forecast(h.EntryConfig.from_mapping(cfg), hybrid_source.HybridFlags(True, False), None, 96, cooling=False)
    if source:
        inputs = dataclasses.replace(inputs, forecast=dataclasses.replace(inputs.forecast, **source))
    band = solve_record.solve_band(draw_range.DrawRange(), params, cfg, h.START.timestamp())
    own, config = dataclasses.replace(copy.deepcopy(params), **solve_record.band_fields(band)), h.solve_config(cfg)
    if arm == "round1":
        level = LEVEL_KW
        config = dataclasses.replace(config, clamp_planned_levels=True)
        own = dataclasses.replace(own, min_electrical_power=min(max(own.min_electrical_power, level), own.max_electrical_power))
    else:
        level = solve_record.run_level(LEVEL_KW, cfg, own, limit) if arm == "rule" else None
        config, own = solve_record.on_level(config, own, level)
    began = time.monotonic()
    result = h.HeatPumpOptimizer(h.ThermalModel(own), config).optimize(inputs=dataclasses.replace(inputs, compressor_running=True))
    space, tank = np.asarray(result.power_schedule[:96]), np.asarray((result.dhw_power_schedule or [0.0] * 96)[:96])
    zones = (result.upper_temp_trajectory, result.lower_temp_trajectory) if params.two_zone_enabled else (result.room_temp_trajectory,)
    return {"house": house, "arm": arm, "cap": cap, "level": level, "space_kwh": float(space.sum()) / 4, "tank_kwh": float(tank.sum()) / 4,
            "run_h": float(((space > 0.05) | (tank > 0.05)).sum()) / 4, "coldest_c": min(float(np.min(z)) for z in zones if len(z)),
            "tank_c": float(np.min(result.dhw_temp_trajectory)) if result.dhw_temp_trajectory else None,
            "breach_c": float(result.predictive_info.get("power_cap_breach_c", 0.0)), "seconds": time.monotonic() - began,
            "plan": [*np.round(space, 9).tolist(), *np.round(tank, 9).tolist()]}


def main():
    args, out = sys.argv[1:], None
    if "--json" in args:
        i = args.index("--json")
        out, args = args[i + 1], args[:i] + args[i + 2:]
    rows = []
    for house in args or [*h.SETUPS, *DERATED]:
        for cap in CAPS:
            own = None
            for arm in ("today", "round1", "rule"):
                try:
                    got = solve(house, arm, cap)
                except ValueError as err:
                    print(f"SKIPPED {house}: {err}", flush=True)
                    break
                own = got if own is None else own
                got["same"] = got["plan"] == own["plan"]
                rows.append(got)
                tank = "" if got["tank_c"] is None else f", tank {got['tank_kwh']:.1f} kWh, lowest {got['tank_c']:.1f}"
                name = "no cap" if cap is None else f"{cap[0]} kW {cap[1]:02d}-{cap[2]:02d}"
                print(f"{house:16s} {name:12s} {arm:6s} level {got['level'] or 0:.2f}: space {got['space_kwh']:5.1f} kWh{tank}, "
                      f"runs {got['run_h']:5.2f} h, coldest {got['coldest_c']:.2f} ({got['coldest_c'] - own['coldest_c']:+.2f}), "
                      f"breach {got['breach_c']:.2f} K, {'the same plan' if got['same'] else 'another plan'} [{got['seconds']:.1f} s]", flush=True)
            if out:
                with open(out, "w") as f:
                    json.dump([{k: v for k, v in r.items() if k != "plan"} for r in rows], f)


if __name__ == "__main__":
    main()
