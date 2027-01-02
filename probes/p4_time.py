"""What one solve costs at two trees: processor time, the trees taking turns on the same server, and the calls it makes.

    python3 p4_time.py <tree before> <tree after> [rounds]        Group: r13-one-engine-end.

Houses: one zone and two floors without and with a valve and 300 l, and three zone groups behind it, a day of quarters."""
import json
import subprocess
import sys

ROWS = ("one zone, no valve", "one zone, valve", "two floors, no valve", "two floors, valve", "three groups, valve", "three groups, no valve")


def one(tree, profiled):
    import cProfile
    import logging
    import pstats
    import time
    from dataclasses import replace
    from datetime import datetime, timezone

    from lib import use
    use(tree)
    logging.disable(logging.CRITICAL)
    import numpy as np
    from heatpump_optimizer import optimizer as om, zone_answers as za
    from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState
    from profiles import solve_inputs
    rooms = ["sensor.a", "sensor.b", "sensor.c"]
    n = 96
    t = np.arange(n) / 4.0
    price = 1.0 + 1.2 * np.exp(-((t - 8.0) / 1.5) ** 2) + 1.6 * np.exp(-((t - 18.5) / 2.0) ** 2)
    got = {}
    for name in ROWS:
        cfg = {"indoor_temp_entity": "sensor.room", "room_temperature_entities": rooms, "heat_pump_max_electrical_power": 3.0, "heat_pump_cop_nominal": 4.0, "dhw_enabled": False}
        if ", valve" in name:
            cfg.update({"mixing_valve_mode": "manual", "buffer_tank_volume": 300.0})
        if "two floors" in name:
            cfg.update({"two_zone_mode": "on", "upper_floor_heat_loss": 0.10, "lower_floor_heat_loss": 0.12})
        if "groups" in name:
            answers = [za.ZoneAnswer("a", ("sensor.a",), "slab", 50.0), za.ZoneAnswer("b", ("sensor.b",), "direct", 50.0, 1.4), za.ZoneAnswer("c", ("sensor.c",), "direct", 30.0, 1.0, 19.0)]
            cfg["zone_groups"] = za.build_groups(answers, cfg, ThermalParameters.from_config(cfg))
        p = ThermalParameters.from_config(cfg)
        opt = om.HeatPumpOptimizer(ThermalModel(p), replace(om.OptimizationConfig.from_mapping(cfg), horizon_hours=24, time_step_minutes=15))
        start = ThermalState(room_temperature=20.4, slab_temperature=23.0, upper_floor_temperature=20.6, lower_floor_temperature=20.2, buffer_tank_temperature=38.0, outdoor_temperature=-4.0,
                             **({"zone_temperatures": (20.4, 20.9, 19.0), "zone_slab_temperatures": (23.0, 24.0, 19.0)} if p.nzone_active else {}))
        inputs = solve_inputs(initial_state=start, prices=price, outdoor_temps=-4.0 + 4.0 * np.cos((t - 15.0) * np.pi / 12.0), wind_speeds=np.full(n, 3.0), precipitation=np.zeros(n),
                              solar_radiation=np.maximum(0.0, 200.0 * np.cos((t - 12.5) * np.pi / 8.0)) * (abs(t - 12.5) < 4.0), start_time=datetime(2026, 1, 13, tzinfo=timezone.utc))
        run = cProfile.Profile() if profiled else None
        begun = time.process_time()
        if run is not None:
            run.enable()
        opt.optimize(inputs=inputs)
        if run is not None:
            run.disable()
            stats = pstats.Stats(run)
            of = {key: sum(row[0] for (_f, _l, fn), row in stats.stats.items() if fn == key) for key in ("zone_circuits", "_circuit_places", "zone_arrays", "house_emitters", "zone_temperatures", "simulate_step")}
            got[name] = [stats.total_calls, of]
        else:
            got[name] = time.process_time() - begun
    print(json.dumps(got))


if sys.argv[1] == "--one":
    one(sys.argv[2], "--calls" in sys.argv)
else:
    before, after, rounds = sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 5

    def ask(tree, *more):
        return json.loads(subprocess.run([sys.executable, __file__, "--one", tree, *more], stdout=subprocess.PIPE, text=True, check=True).stdout.splitlines()[-1])

    calls = {tree: ask(tree, "--calls") for tree in (before, after)}
    least = {before: {}, after: {}}
    for i in range(rounds):
        for tree in ((before, after) if i % 2 == 0 else (after, before)):
            for name, took in ask(tree).items():
                least[tree][name] = min(took, least[tree].get(name, took))
    for name in ROWS:
        (c0, of0), (c1, of1) = calls[before][name], calls[after][name]
        print(f"{name:24s} {least[before][name]:.2f} -> {least[after][name]:.2f} s ({100 * (least[after][name] / least[before][name] - 1):+.1f} %), calls {c0} -> {c1} ({100 * (c1 / c0 - 1):+.1f} %)")
        print("    " + ", ".join(f"{k} {of0[k]} -> {of1[k]}" for k in of0 if of0[k] != of1[k]))
