"""One solve at a time through the product's own held_record, on_level, optimize and landed, in houses the designer did not run slow.
  PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/harnesses/one.py attack|null house ...
attack: what a plan on a level of 3.2 kW asks where it lands. null: a hash of the plan with no lead time and a level, and with a
lead time and no level; the same lines from the tree before the three rules (9c2ac66f4) and this one must be equal."""
import copy
import dataclasses
import hashlib
import itertools
import os
import sys
from datetime import timedelta
from types import SimpleNamespace as N

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import r13_power_loop as h  # noqa: E402
from heatpump_optimizer import draw_range, hybrid_source, solve_lead, solve_record  # noqa: E402
from heatpump_optimizer.zone_groups import ZoneGroupSpec as G, serialize_zone_groups  # noqa: E402

h.UNIT[0] = "flow"
LEVEL = 3.2
SLAB = {"emitter_kind": "slab", "slab_mass_kwh_per_k": 4.0, "slab_transfer_kw_per_k": 0.4}


def groups(n, **own):
    ids = [chr(97 + i) for i in range(n)]
    return serialize_zone_groups([G(g, g, thermal_mass_kwh_per_k=3.0, adjacency=tuple((o, 0.1) for o in ids if o != g),
                                    comfort_day_c=21.0 - i, comfort_night_c=20.0 - i, comfort_min_c=18.0 - i, **own) for i, g in enumerate(ids)])


h.SETUPS.update({
    "rad_2zone": (dict(h._derived(emitter=h.EMITTER_RADIATORS), two_zone=True), False, "radiators", {}),
    "two_zone_dhw": (dict(two_zone=True), True, "zones shut", {}),
    "groups3": (dict(h._derived(emitter=h.EMITTER_RADIATORS), zone_groups=groups(3)), False, "radiators", {}),
    "groups3_slab_dhw": (dict(h._derived(), zone_groups=groups(3, **SLAB)), True, "floor", {}),
    "groups2_valve": (dict(h._derived(), zone_groups=groups(2), buffer_tank_volume=500.0, mixing_valve_mode="smart_write"), False, "buffer", {}),
    "source_dhw": (dict(h._derived(), buffer_tank_volume=500.0, mixing_valve_mode="smart_write", hybrid_source_enabled=True,
                        hybrid_source_cost=0.9, hybrid_source_capacity_kw=6.0), True, "buffer", {}),
})
FORCE = {"heats": ([0.6] * 8, [0.0] * 8), "off next": ([0.6] + [0.0] * 7, [0.0] * 8), "tank next": ([0.6] + [0.0] * 7, [0.0] + [2.0] * 7),
         "both now": ([0.6] * 8, [0.8] + [0.0] * 7)}


def solve(house, room, tank, force, at, lead_s, cap, level_on=True):
    cfg, params = h.build(house)
    combi = params.combi_heat_stop_c is not None
    store = 50.0 if combi else 33.0
    out, wind, rain, sun = (x[:96] for x in h.weather("winter_mild", h.START))
    state = h.ThermalState(room_temperature=room, slab_temperature=room + 1, outdoor_temperature=float(out[0]), upper_floor_temperature=room,
                           lower_floor_temperature=room, dhw_temperature=store if combi else tank, buffer_tank_temperature=store,
                           wood_tank_temperature=60.0 if params.wood_tank_configured else None)
    if cfg.get("zone_groups"):
        state = dataclasses.replace(state, zone_temperatures=tuple(room - i for i in range(len(params.zone_groups))))
    inputs = h.solve_inputs(initial_state=state, prices=h.prices("winter_moderate", h.START)[:96], outdoor_temps=out, wind_speeds=wind,
                            precipitation=rain, solar_radiation=sun, start_time=h.START, power_caps_extra=None if cap is None else np.full(96, cap))
    source, _ = hybrid_source.forecast(h.EntryConfig.from_mapping(cfg), hybrid_source.HybridFlags(True, False), None, 96, cooling=False)
    if source:
        inputs = dataclasses.replace(inputs, forecast=dataclasses.replace(inputs.forecast, **source))
    band = solve_record.solve_band(draw_range.DrawRange(), params, cfg, h.START.timestamp())
    own, config = dataclasses.replace(copy.deepcopy(params), **solve_record.band_fields(band)), h.solve_config(cfg)
    level = solve_record.run_level(LEVEL if level_on else None, cfg, own, cap if cap is None else np.full(96, cap))
    space, hot = FORCE[force]
    plan = N(timestamps=[h.START + timedelta(minutes=15 * k) for k in range(8)], duty_floor_kw=None, power_schedule=space, dhw_power_schedule=hot)
    now = h.START + timedelta(minutes=at)
    record = solve_record.SolveRecord(config, own, dataclasses.replace(inputs, compressor_running=True), dataclasses.replace(band, held_kw=level))
    record = solve_lead.held_record(record, plan, now, lead_s)
    config, own = solve_record.on_level(config, own, record.band.held_kw)
    opt = h.HeatPumpOptimizer(h.ThermalModel(own), config)
    booked = opt.optimize(inputs=record.inputs)
    return record.band.held_kw, booked, solve_lead.landed(booked, record.inputs.limits, opt)


def attack(houses):
    bad = total = 0
    for house in houses:
        for (room, tank), force, (at, lead_s), cap in itertools.product(
                ((20.6, 50.0), (19.4, 44.5)), FORCE, ((5, 60), (2, 180), (10, 400), (13, 180)), (None, 4.0)):
            level, booked, got = solve(house, room, tank, force, at, lead_s, cap)
            k = int((at + lead_s / 60) // 15)
            s, a = float(booked.power_schedule[k]), float(got.power_schedule[k])
            ds, da = (float((x.dhw_power_schedule or [0] * 9)[k]) for x in (booked, got))
            total += 1
            say = []
            if level:
                say += ["PUSH"] * (a > max(level, s) + 0.01) + ["UNDER"] * (0.05 < a < level - 0.01) + ["STOP"] * (a <= 0.05 and da <= 0.05)
                say += ["CUT"] * (a < s - 0.01)
            say += ["OVERCAP"] * (cap is not None and a + da > cap + 0.01) + ["OVERMAX"] * (a + da > 6.01)
            bad += any(w in say for w in ("PUSH", "OVERCAP", "OVERMAX", "UNDER", "CUT"))
            if say or "-v" in sys.argv:
                print(f"{house:16s} room {room} tank {tank} force {force:9s} at {at:2d}+{lead_s:3d}s cap {cap}: level {level or 0:.1f} step {k} "
                      f"heat {s:.2f}>{a:.2f} tank {ds:.2f}>{da:.2f} {' '.join(say)}", flush=True)
        print(f"{house}: done, {total} solves so far, {bad} flagged", flush=True)


def null(houses):
    for house in houses:
        for room, tank in ((20.6, 50.0), (19.4, 44.5)):
            for name, lead_s, on in (("no lead, level", 0.0, True), ("180 s, no level", 180.0, False)):
                level, _, got = solve(house, room, tank, "heats", 5, lead_s, None, on)
                body = np.asarray([*got.power_schedule, *(got.dhw_power_schedule or []), *got.room_temp_trajectory], dtype=float).tobytes()
                print(f"{house:16s} {room} {name:15s} level {level or 0:.1f} {hashlib.sha256(body).hexdigest()[:16]}", flush=True)


if __name__ == "__main__":
    {"attack": attack, "null": null}[sys.argv[1]]([a for a in sys.argv[2:] if a != "-v"])
