"""What p3_houses.py leaves open, one line of text per case, so that two trees are compared with diff.

    python3 p5_more.py <tree> <out.txt> [section,section]

night    the target and the floor of a zone with figures of its own, by hour, day, allowance, mode, beside the plain house with the same figures
edits    a learned level and ratio stored under one house and loaded under another: the house's measured loss before and after
quarter  which zones the quarter rule lets learn, at 24 temperatures of the tank
closed   what leaves the tank in a replay whose thermostats were all shut, and with all open
views    the battery view, the kept tank level, the day's refusal
night, edits and views also name the cases whose figures are wrong by themselves. Group: r13-one-engine-end."""
import sys
from dataclasses import replace
from datetime import datetime, timezone
from itertools import product
from types import SimpleNamespace

import p3_houses as h
import numpy as np
from heatpump_optimizer import battery, const as c, fabric_learning as fl, optimizer as om, tank_memory as tm, work, zone_learning as zl, zone_solver as zs
from heatpump_optimizer.entry_config import EntryConfig
from heatpump_optimizer.thermal_model import ThermalModel, ThermalParameters, ThermalState

want = sys.argv[3].split(",") if len(sys.argv) > 3 else ["night", "edits", "quarter", "closed", "views"]
sink = open(sys.argv[2], "w")


def say(*parts):
    print(*parts, file=sink, flush=True)


TUE, SAT = (datetime(2026, 1, day, tzinfo=timezone.utc) for day in (13, 17))


def night():
    plain = {"comfort_temp_day": 21.0, "comfort_temp_night": 19.5, "min_temperature": 19.0, "max_temperature": 23.0, "target_temperature": 21.0}
    own = {
        "its own minimum, a night under it": {"comfort_day_c": 21.5, "comfort_night_c": 18.5, "comfort_min_c": 19.0, "comfort_max_c": 23.0},
        "its own minimum, a night on it": {"comfort_day_c": 21.5, "comfort_night_c": 19.0, "comfort_min_c": 19.0, "comfort_max_c": 23.0},
        "its own minimum, a night over it": {"comfort_day_c": 21.5, "comfort_night_c": 20.5, "comfort_min_c": 19.0, "comfort_max_c": 23.0},
        "its own minimum, no night": {"comfort_day_c": 21.5, "comfort_min_c": 20.0, "comfort_max_c": 23.0},
        "a night, no minimum": {"comfort_day_c": 21.5, "comfort_night_c": 17.0},
        "a minimum alone": {"comfort_min_c": 20.0}, "nothing": {},
        "a day under its minimum's house": {"comfort_day_c": 17.0, "comfort_night_c": 16.0, "comfort_min_c": 16.0, "comfort_max_c": 20.0},
    }
    weekends = {"no weekend": {}, "a colder weekend night": {"comfort_temp_night_weekend": 17.5, "comfort_temp_day_weekend": 20.0}, "a warmer one": {"comfort_temp_night_weekend": 21.0}}
    for (name, figures), (wname, weekend), off in product(own.items(), weekends.items(), (0.0, 0.5, 1.5, 3.0)):
        group = {"group_id": "g0", "label": "g0", "rooms": [h.ROOMS[0]], "sensor_entity": h.ROOMS[0], **figures}
        cfg = {**plain, **weekend, "night_min_offset": off, "zone_groups": [group], "room_temperature_entities": h.ROOMS}
        conf = om.OptimizationConfig.from_mapping(cfg)
        if not conf.zones:
            say("night", name, wname, off, "REFUSED")
            continue
        house = {**plain, **weekend, "night_min_offset": off, **{k: figures[g] for k, g in (
            ("comfort_temp_day", "comfort_day_c"), ("comfort_temp_night", "comfort_night_c"), ("min_temperature", "comfort_min_c"), ("max_temperature", "comfort_max_c")) if g in figures}}
        alone = om.OptimizationConfig.from_mapping(house)
        for mode, (away, widen) in {"as set": (None, ()), "away 16": (16.0, ()), "widened 1 K": (None, (1.0,))}.items():
            zone = zs.with_house_band(conf, conf.zones[0])
            held = zs.zone_configs(replace(conf, zone_bands=(zs.own_figures(conf, zone, away, widen),)))[0]
            row = []
            for when, hour in product((TUE, SAT), (3.0, 12.0)):
                target, (floor, top) = held.get_comfort_temp(hour, when), held.get_temp_bounds(hour, when)
                row.append(f"{target:.2f}/{floor:.2f}..{top:.2f}" + ("" if mode != "as set" else f" (house {max(alone.get_comfort_temp(hour, when), alone.get_temp_bounds(hour, when)[0]):.2f})"))
                if target < floor - 1e-9 and mode == "as set":
                    row[-1] += " UNDER ITS FLOOR"
            say("night", f"{name} | {wname} | {off} | {mode}:", "; ".join(row))


def edits():
    halves = lambda f: {**h.TWO, "upper_floor_heat_loss": 0.10 * f, "lower_floor_heat_loss": 0.12 / f}  # noqa: E731
    base = {"indoor_temp_entity": "sensor.room", "room_temperature_entities": h.ROOMS}
    cfgs = {"1z": base, "1z loss x2": {**base, "house_heat_loss_coefficient": 0.3}, "2f": {**base, **h.TWO}, "2f shifted": {**base, **halves(1.5)},
            "2f no lower thermometer": {k: v for k, v in {**base, **h.TWO}.items() if k != "lower_floor_temp_entity"}}
    for two, house in (("1z", {}), ("2f", h.TWO)):
        for name in ("floors x2", "floor+radiators+none", "radiators x3, own nights", "1 zone floor"):
            cfg = {**base, **house}
            cfgs[f"{two} editor {name}"] = {**cfg, "zone_groups": h.za.build_groups(h.EDITOR[name], cfg, ThermalParameters.from_config(cfg))}
        cfgs[f"{two} stated"] = {**base, **house, "zone_groups": h.STATED["stated x3 one unheated"]}
        cfgs[f"{two} stated, one loses 0"] = {**base, **house, "zone_groups": [{**g, "ua_share": 0.0 if i == 1 else g["ua_share"]} for i, g in enumerate(h.STATED["stated x3 one unheated"])]}
    made = {name: (cfg, EntryConfig.from_mapping(cfg), ThermalParameters.from_config(cfg)) for name, cfg in cfgs.items()}

    def worn(p, level, splits):
        return replace(p, house_heat_loss_scale=level, **zl.published(p, splits))

    def total(p):
        return p.house_heat_loss_scale * sum(p.zone_heat_losses)

    for (a, (_, ea, pa)), (b, (_, eb, pb)) in product(made.items(), made.items()):
        if a == b:
            continue
        ids = [*zl.split_keys(pa)] if len(pa.zones) > 1 else []
        for level, ratios in ((1.3, (0.7, 1.4)), (0.8, (2.5, 1.0))):
            splits = {zl.LOWER: zl.Split(), **{key: zl.Split(r, 300) for key, r in zip(ids, ratios)}}
            before = worn(pa, level, splits)
            stored = {**fl.heat_loss_anchors(before, ea, False, splits[zl.LOWER].ratio), **zl.saved_splits(before, splits)}
            now = {zl.LOWER: splits[zl.LOWER], **zl.stored_splits(stored, pb.zone_groups)}
            live = {**fl.heat_loss_anchors(worn(pb, level, now), eb, False, now[zl.LOWER].ratio), **zl.saved_splits(worn(pb, level, now), now)}
            void = zl.swapped(stored, live)
            got = zl.reanchored((level, 400), now, {k: s.ratio for k, s in now.items()}, stored, live)
            (lv, n), after = got if got is not None else ((level, 400), now)
            lv = min(max(lv, fl.HOUSE_HEAT_LOSS_SCALE_MIN), fl.HOUSE_HEAT_LOSS_SCALE_MAX)
            after = {**now, **{k: s._replace(ratio=zl.clipped(s.ratio)) for k, s in after.items()}}
            say("edits", f"{a} -> {b} | {level} {ratios}: {total(before):.6f} -> {total(worn(pb, lv, after)):.6f} level {lv:.6f} n {n}",
                " ".join(f"{k}:{s.ratio:.6f}/{s.samples}" for k, s in sorted(after.items())), "void", void)


def quarter():
    for name, cfg, learnt in h.houses():
        if cfg is None or not learnt or "| dry |" not in name:
            continue
        p, entry = h.params_of(cfg, learnt), EntryConfig.from_mapping(cfg)
        k = len(p.zones)
        zones = zl.split_zones(p, entry)
        got = []
        for tank in np.linspace(18.0, 41.0, 24):
            s = ThermalState(room_temperature=20.4, slab_temperature=23.0, upper_floor_temperature=20.6, lower_floor_temperature=20.2, buffer_tank_temperature=float(tank), outdoor_temperature=-6.0,
                             **({"zone_temperatures": (20.4, 20.9, 14.0)[:k], "zone_slab_temperatures": (23.0, 24.0, 14.0)[:k]} if p.nzone_active else {}))
            got.append("".join("x" if z in zl.quarter_zones(zones, p, s) else "." for z in zones))
        say("quarter", name, " ".join(got))


def closed():
    for name, cfg, learnt in h.houses():
        if cfg is None or "editor" not in name or "manual 300 | dry" not in name:
            continue
        p = h.params_of(cfg, learnt)
        k = len(p.zones)
        s = ThermalState(room_temperature=20.4, slab_temperature=23.0, buffer_tank_temperature=45.0, outdoor_temperature=-6.0, zone_temperatures=(20.4, 20.9, 14.0)[:k], zone_slab_temperatures=(23.0, 24.0, 14.0)[:k])
        fell = {}
        for what, calls in (("all shut", (0.0,) * k), ("first open", (1.0, *(0.0,) * (k - 1))), ("all open", (1.0,) * k), ("unknown", (None,) * k)):
            end = ThermalModel(zl.replay_params(p, calls)).simulate_step(s, 0.0, -6.0, 0.0, 0.0, 0.0, 1.0)
            fell[what] = f"{s.buffer_tank_temperature - end.buffer_tank_temperature:.6f}"
        say("closed", name, fell)


def views():
    for name, cfg, learnt in h.houses():
        if cfg is None or ("no valve | dry" not in name and "manual 300 | dhw" not in name):
            continue
        p = h.params_of(cfg, learnt)
        k, entry = len(p.zones), EntryConfig.from_mapping(cfg)
        s = ThermalState(room_temperature=20.4, slab_temperature=23.0, upper_floor_temperature=20.6, lower_floor_temperature=20.2, buffer_tank_temperature=38.0, outdoor_temperature=-6.0,
                         **({"zone_temperatures": (20.4, 20.9, 14.0)[:k], "zone_slab_temperatures": (23.0, 24.0, 14.0)[:k]} if p.nzone_active else {}))
        view = battery.build(p, s, comfort_min=19.0, comfort_max=23.0, dhw_min=45.0, dhw_max=60.0, cop=3.0)
        rows = [(one.name, round(one.capacity_kwh_per_c, 6), round(one.loss_kw_per_c, 6), round(float(one.temperature), 3)) for one in view.components]
        loss, mass = sum(r[2] for r in rows if r[0] in ("house", "upper_floor", "lower_floor")), sum(r[1] for r in rows if r[0] != "dhw_tank" and "buffer" not in r[0] and "slab" not in r[0])
        true_loss, true_mass = p.house_heat_loss_scale * sum(p.zone_heat_losses), sum(z.thermal_mass_kwh_per_k for z in p.zones)
        kept = tm.TankMemory.stand_in(SimpleNamespace(records={}), p, entry, datetime(2026, 1, 13, tzinfo=timezone.utc))("buffer")
        odd = ("" if abs(loss - true_loss) < 1e-6 else f" LOSS {loss:.4f} NOT {true_loss:.4f}") + ("" if abs(mass - true_mass) < 1e-5 else f" MASS {mass:.4f} NOT {true_mass:.4f}")
        conf = om.OptimizationConfig.from_mapping(cfg)
        asked = [work._day_refusal(p, conf, SimpleNamespace(state=s, limits=SimpleNamespace(power_caps_extra=None), forecast=SimpleNamespace(outdoor_temps=np.full(round(24 / conf.dt_hours), t), solar_radiation=None))) for t in (-10.0, 5.0, 17.0, 19.0)]
        say("views", name, rows, kept, asked, odd)


for section in want:
    try:
        {"night": night, "edits": edits, "quarter": quarter, "closed": closed, "views": views}[section]()
    except Exception as err:  # noqa: BLE001
        import traceback
        say(section, "RAISED", type(err).__name__, err)
        traceback.print_exc()
print(h.label, "done")
