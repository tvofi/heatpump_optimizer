#!/usr/bin/env python3
"""R12-ONE-ENGINE-P3: plans of houses whose floor slab is fed around the valve, on the zone law's curve against the curve that added up the two losses.

    PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r12_direct_slab_curve.py run OUT.jsonl PART/OF [VARIANTS] [ROWS]
    PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r12_direct_slab_curve.py follow OUT.jsonl PART/OF [VARIANTS] [ROWS]
    PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r12_direct_slab_curve.py parity [PART/OF] [ROWS]
    PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r12_direct_slab_curve.py read OUT.jsonl...

The rows are every install of ``tests/plant_cells.py`` with an active direct slab, as it stands and again with drawn emitters, losses, valve mode and
further parts, each from a start its thermostat settled over five days. Both plans of a row are played in ONE plant of 30 s steps, once with the valve
holding the old curve and once the new: a plan may not win by the plant it was judged in. A row's number is the product's own objective in that plant
(bill, comfort at the product's weights, starts, end heat). VARIANTS solves run at prices moved by a millionth, both arms on the same ones: their spread is the null.
``follow`` lives a day, planning anew every two hours from the plant's state, in plants that lose LOSSES times what is planned.
A stored key that changes neither the solver's parameters nor its settings refuses the row, but for an entity or a value that is the default.
``read`` marks a row worse when the new curve's mean rises by more than the spread of either arm, and names houses with the same numbers.
"""
import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")

import dataclasses
import json
import random
import sys
import time
import warnings
from datetime import timedelta
from types import SimpleNamespace

import r12_exact_zone_step as base  # first: it sets the paths
import numpy as np
import plant_cells

from heatpump_optimizer import mixing_valve, optimizer as O, thermal_model as TM, valve_store as VS, zone_groups as ZG, zone_physics as ZP

N, LOSSES, EVERY = base.N, (0.9, 1.0, 1.1), 8
NEW = VS.nzone_flow_set


def summed(p, zone_loss_kw_k, outdoor, valve_targets, room_heat_kw=None):
    """The curve before: for a direct slab the two losses added up, over the emitters alone."""
    if not (p.two_zone_enabled and p.slab_fed_direct and not p.nzone_active):
        return NEW(p, zone_loss_kw_k, outdoor, valve_targets, room_heat_kw)
    default = p.mixing_valve_target or p.comfort_ceiling
    losses = np.asarray(zone_loss_kw_k, dtype=np.float64)
    ua = VS.valve_ua(p)
    targets = [None] * len(outdoor) if valve_targets is None else valve_targets
    free = (
        [0.0] * len(outdoor)
        if room_heat_kw is None
        else (np.asarray(room_heat_kw, dtype=np.float64)[:, 0] + np.asarray(room_heat_kw, dtype=np.float64)[:, 1]).tolist()
    )
    return [
        mixing_valve.flow_setpoint(
            target_temp=default if target is None else float(target),
            outdoor_temp=out,
            heat_loss_coefficient=float(loss[0] + loss[1]),
            emitter_ua=ua,
            free_heat_kw=float(fk),
        )
        for target, out, loss, fk in zip(targets, outdoor, losses, free)
    ]


CURVES = {"old": summed, "new": NEW}


def hold(curve):
    VS.nzone_flow_set = TM.nzone_flow_set = ZP.nzone_flow_set = CURVES[curve]


def active(config):
    p = TM.ThermalParameters.from_config(config)
    return (p.two_zone_enabled or p.nzone_active) and p.slab_fed_direct and mixing_valve.is_throttling(p.mixing_valve_mode)


def drawn(config, rng):
    """The same layout with the figures the two curves differ by drawn, and one further part."""
    part = rng.choice(({}, {"heat_pump_max_outlet_temp": 55.0}, {"upper_floor_emitter": "radiators", "lower_floor_emitter": "floor"},
                       {"room_source_a_kind": "masonry", "room_source_a_zone": "lower", "room_source_a_surface_entity": "sensor.m"}, {"pv_enabled": True}))
    return {**config, **part, "mixing_valve_mode": rng.choice(("smart_read", "smart_write")), "radiator_power_fraction": rng.choice((0.3, 0.45, 0.65)),
            "inter_zone_heat_transfer": rng.choice((0.02, 0.07, 0.2)), "upper_floor_area_ratio": rng.choice((0.35, 0.6)),
            "upper_floor_heat_loss": rng.choice((0.05, 0.09, 0.13)), "lower_floor_heat_loss": rng.choice((0.045, 0.085, 0.12))}


def nzone_rows():
    """Valid bypassing ``CONF_ZONE_GROUPS`` shapes (2-group off, 3-group off, 2-group two_zone on)."""
    g2 = [
        {"group_id": "slab", "label": "Slab", "area_share": 0.5, "ua_share": 0.08, "emitter_share": 0.6,
         "emitter_kind": "slab", "slab_mass_kwh_per_k": 4.0, "slab_transfer_kw_per_k": 0.6, "bypasses_valve": True},
        {"group_id": "direct", "label": "Direct", "area_share": 0.5, "ua_share": 0.08, "emitter_share": 0.4},
    ]
    g3 = [*g2, {"group_id": "extra", "label": "Extra", "area_share": 0.3, "ua_share": 0.04, "emitter_share": 0.2}]
    base_cfg = {"mixing_valve_mode": "smart_write", "buffer_tank_volume": 500.0, "internal_gains": 0.5}
    return [
        ("nzone bypass 2g (two_zone off)", {**base_cfg, "two_zone_mode": "off", "zone_groups": g2}, "winter_cold", "winter_typical"),
        ("nzone bypass 3g (two_zone off)", {**base_cfg, "two_zone_mode": "off", "zone_groups": g3}, "winter_cold", "winter_typical"),
        ("nzone bypass 2g (two_zone on)", {**base_cfg, "two_zone_mode": "on", "zone_groups": g2}, "winter_cold", "winter_typical"),
    ]


def rows():
    out = []
    for j, (label, config) in enumerate((x for x in plant_cells.cells() if active(x[1]))):
        for again, made in enumerate((config, drawn(config, random.Random(j)))):
            rng = random.Random(1000 * again + j)
            out.append((label + (" | drawn" if again else ""), made, rng.choice(("winter_cold", "winter_mild")), rng.choice(("winter_typical", "winter_extreme"))))
    out.extend(nzone_rows())
    return out


def read_back(config):
    def built(c):
        return TM.ThermalParameters.from_config(c), O.OptimizationConfig.from_mapping(c)

    params, cfg = built(config)
    if not active(config):
        raise ValueError("the direct slab is not active")
    if config.get("zone_groups") and len(params.zone_groups) != len(config["zone_groups"]):
        raise ValueError("zone_groups were not read")
    unread = [key for key in config if built({k: v for k, v in config.items() if k != key}) == (params, cfg)]
    return params, dataclasses.replace(cfg, horizon_hours=24, time_step_minutes=15), unread


def problem_of(row):
    _label, config, climate, price = row
    params, cfg, unread = read_back(config)
    w = [np.asarray(x, float)[:N] for x in base.weather_day(climate, base.START)]
    hold("old")
    return (params, cfg, base.settled(params, cfg, w), np.asarray(base.price_day(price, base.START), float)[:N], w), unread


def about(d, problem, unread):
    p = problem[0]
    m = TM.ThermalModel(p)
    curve = {}
    for name in CURVES:
        hold(name)
        curve[name] = round(
            VS.nzone_flow_set(p, ZG.zone_loss(m, [0.0], [0.0]), [-15.0], None)[0],
            2,
        )
    return d | {"unread": unread, "valve": p.mixing_valve_mode, "dhw": bool(p.dhw_enabled), "combi": bool(p.combi_tank_active), "curve": curve}


def parity(part="0/1", only=""):
    """Verify flow_target_for_indoor matches the plant curve (nzone_flow_set) and _valve_draw_circuits."""
    hold("new")
    bad, nzone_seen, legacy_seen = [], 0, 0
    for j, (label, config, _climate, _price) in selected(part, only):
        p, _cfg, _unread = read_back(config)
        m = TM.ThermalModel(p)
        st = TM.ThermalState(room_temperature=21.0, slab_temperature=22.0, upper_floor_temperature=21.0,
                             lower_floor_temperature=21.0, outdoor_temperature=-15.0, buffer_tank_temperature=40.0)
        default = p.mixing_valve_target or p.comfort_ceiling
        if p.nzone_active:
            nzone_seen += 1
            non_bypass = [idx for idx, g in enumerate(p.zone_groups) if not g.bypasses_valve][0]
            loss = ZG.zone_loss(m, [0.0], [0.0])
            for out in (-15.0, -5.0, 5.0):
                for target in (21.0, 23.0, default):
                    got = m.flow_target_for_indoor(target, out)
                    want = VS.nzone_flow_set(p, loss, [out], [target])[0]
                    if got != want:
                        bad.append((j, label, out, target, round(got - want, 6)))
                got_def = m.flow_target_for_indoor(default, out)
                want_circ = VS._valve_draw_circuits(m, st, out, 0.0, 0.0)[non_bypass][1]
                if got_def != want_circ:
                    bad.append((j, label, out, "circuit", round(got_def - want_circ, 6)))
        else:
            legacy_seen += 1
            loss = ZG.zone_loss(m, [0.0], [0.0])
            for out in (-15.0, -5.0, 5.0):
                for target in (21.0, 23.0, default):
                    got = m.flow_target_for_indoor(target, out)
                    want = VS.nzone_flow_set(p, loss, [out], [target])[0]
                    if got != want:
                        bad.append((j, label, out, target, round(got - want, 6)))
                got_def = m.flow_target_for_indoor(default, out)
                want_circ = VS._valve_draw_circuits(m, st, out, 0.0, 0.0)[0][1]
                if abs(got_def - want_circ) > 1e-9:
                    bad.append((j, label, out, "circuit", round(got_def - want_circ, 6)))
    print(f"parity: rows={nzone_seen + legacy_seen} nzone={nzone_seen} legacy={legacy_seen} mismatches={len(bad)}")
    for item in bad[:10]:
        print("  MISMATCH:", item)
    if bad:
        sys.exit(1)


def selected(part, only):
    k, of = map(int, part.split("/"))
    all_rows = rows()
    for j in map(int, only.split(",")) if only else range(k, len(all_rows), of):
        yield j, all_rows[j]


def write(out, d):
    with open(out, "a", encoding="utf-8") as f:
        print(json.dumps(d), file=f, flush=True)


def run(out, part, variants=5, only=""):
    base.O.HeatPumpOptimizer._solve_objectives = base._spy
    for j, row in selected(part, only):
        d = {"row": j, "label": row[0], "climate": row[2], "price": row[3], "got": {}}
        try:
            problem, unread = problem_of(row)
            d, h = about(d, problem, unread), None
            for v in range(int(variants)):
                for arm in CURVES:
                    hold(arm)
                    plan, cpu, seen = base.solve(base.NEW, problem, v)
                    h = h or seen
                    for plant in CURVES:
                        hold(plant)
                        d["got"].setdefault(f"in {plant}", {}).setdefault(arm, []).append({"cpu": round(cpu, 2), "status": str(plan.status)[:30], **base.judge(plan, h, problem)})
        except Exception as err:  # noqa: BLE001 - a row that cannot run is a row of the report
            d["error"] = f"{type(err).__name__}: {err}"[:300]
        write(out, d)


def follow(out, part, variants=3, only=""):
    base.O.HeatPumpOptimizer._solve_objectives = base._spy
    for j, row in selected(part, only):
        d = {"row": j, "label": row[0] + ", followed", "climate": row[2], "price": row[3], "got": {}}
        try:
            problem, unread = problem_of(row)
            d, h = about(d, problem, unread), None
            for loss in LOSSES:
                for plant in CURVES:
                    for v in range(int(variants)):
                        for arm in CURVES:
                            lived, h, lossy, cpu = live(problem, arm, plant, loss, v, h)
                            hold(plant)
                            d["got"].setdefault(f"in {plant}, losing {loss}", {}).setdefault(arm, []).append(
                                {"cpu": round(cpu, 2), "status": "followed", **base.judge(lived, h, lossy), "miss_k": 0.0})
        except Exception as err:  # noqa: BLE001 - a row that cannot run is a row of the report
            d["error"] = f"{type(err).__name__}: {err}"[:300]
        write(out, d)
    print(f"RESULT thread_factor={time.process_time() / max(time.thread_time(), 1e-9):.2f}")


def live(problem, arm, plant, loss, variant, h):
    params, cfg, state, px, w = problem
    lossy = dataclasses.replace(params, house_heat_loss_scale=params.house_heat_loss_scale * loss)
    fine, space, valve, cpu = base.Fine(lossy), np.zeros(N), np.full(N, np.nan), 0.0
    for at in range(0, N, EVERY):
        ahead = [np.roll(x, -at) for x in w]
        prices = np.roll(px, -at) * (1.0 + 1e-6 * np.random.default_rng(1000 * variant + at).uniform(-1, 1, N) * (variant > 0))
        hold(arm)
        opt, t = O.HeatPumpOptimizer(TM.ThermalModel(params), cfg), time.process_time()
        plan = opt.optimize(inputs=base.solve_inputs(initial_state=state, prices=prices, outdoor_temps=ahead[0], wind_speeds=ahead[1], precipitation=ahead[2],
                                                     solar_radiation=ahead[3], start_time=base.START + timedelta(hours=at / 4)))
        cpu, h, cut = cpu + time.process_time() - t, h or base.SEEN[0], slice(at, at + EVERY)
        space[cut] = np.asarray(plan.power_schedule, float)[:EVERY]
        targets = np.asarray(plan.valve_target_schedule, float)[:EVERY] if len(plan.valve_target_schedule or ()) else None
        valve[cut] = np.nan if targets is None else targets
        hold(plant)
        got = fine.simulate_trajectory_batch(state, space[None, cut], TM.WeatherSeries(outdoor_temps=w[0][cut], wind_speeds=w[1][cut], precipitation=w[2][cut],
                                                                                      solar_radiation=w[3][cut]), dt_hours=0.25, valve_targets=targets)
        if lossy.nzone_active:
            state = dataclasses.replace(
                ZG.with_zone_temperatures(lossy, state, got["zone_air"][0, :, -1], got["zone_slab"][0, :, -1]),
                buffer_tank_temperature=float(got["buffer"][0, -1]),
                outdoor_temperature=float(w[0][(at + EVERY) % N]),
            )
        else:
            end = {name: float(got[key][0, -1]) for name, key in (("room_temperature", "room"), ("slab_temperature", "slab"), ("upper_floor_temperature", "upper"),
                                                                  ("lower_floor_temperature", "lower"), ("buffer_tank_temperature", "buffer"))}
            state = dataclasses.replace(state, **end, outdoor_temperature=float(w[0][(at + EVERY) % N]))
    return SimpleNamespace(power_schedule=space, dhw_power_schedule=(), dhw_temp_trajectory=None, room_temp_trajectory=np.zeros(N),
                           valve_target_schedule=() if np.isnan(valve).any() else valve), h, (lossy, cfg, problem[2], px, w), cpu


def each_in_its_own(got):
    """A valve whose curve the product writes: the plant's curve moves with the plan's. For a valve nobody writes this compares two houses."""
    if set(got) == {"in old", "in new"}:
        yield "each in its own", {"old": got["in old"]["old"], "new": got["in new"]["new"]}


def read(*paths):
    joined, tally, seen, sums = {}, {}, {}, {}
    for d in (json.loads(line) for path in paths for line in open(path, encoding="utf-8")):
        joined[d["row"], d["label"]] = d
    print("| row | house | valve | curve at -15, old / new | plant | old | new - old | spread old / new | cold K.h old / new | verdict |\n" + "|---" * 10 + "|")
    for (j, label), d in sorted(joined.items()):
        if "error" in d:
            tally["error"] = tally.get("error", 0) + 1
            print(f"| {j} | {label} | {d['error']} |")
            continue
        key = tuple(x["number"] for x in next(iter(d["got"].values()))["old"])
        if key in seen:
            print(f"SUSPECT: rows {seen[key]} and {j} are different houses with the same numbers")
        seen[key] = j
        for plant, arms in (*d["got"].items(), *each_in_its_own(d["got"])):
            old, new = (np.array([x["number"] for x in arms[a]]) for a in ("old", "new"))
            cold = [np.mean([x["cold_kh"] for x in arms[a]]) for a in ("old", "new")]
            gap, spread = new.mean() - old.mean(), (float(np.ptp(old)), float(np.ptp(new)))
            verdict = "equal" if abs(gap) <= max(*spread, 1e-9) else "worse" if gap > 0 else "better"
            hot = [min((x["dhw_min_c"] for x in arms[a] if x["dhw_min_c"] is not None), default=0.0) for a in ("old", "new")]
            verdict += " HOT WATER" if hot[1] < hot[0] - 0.5 else ""
            tally[f"{plant}: {verdict}"] = tally.get(f"{plant}: {verdict}", 0) + 1
            sums.setdefault(plant, []).append((old.mean(), gap, *cold))
            print(f"| {j} | {label} | {d['valve']}{' combi' * d['combi']} | {d['curve']['old']} / {d['curve']['new']} | {plant} | {old.mean():.3f} | {gap:+.4f} | "
                  f"{spread[0]:.4f} / {spread[1]:.4f} | {cold[0]:.2f} / {cold[1]:.2f} | {verdict} |")
    print("houses", len(joined), json.dumps(tally, sort_keys=True))
    for plant, got in sums.items():
        print(f"{plant}: sum old {sum(x[0] for x in got):.2f}, new - old {sum(x[1] for x in got):+.3f}, cold K.h {sum(x[2] for x in got):.3f} / {sum(x[3] for x in got):.3f}")
    print("keys that change nothing the solver reads (entities, defaults):", sorted({key for d in joined.values() for key in d.get("unread", ())}))


if __name__ == "__main__":
    warnings.simplefilter("ignore")
    modes = {"run": run, "follow": follow, "parity": parity, "read": read}
    if len(sys.argv) < 2 or sys.argv[1] not in modes:
        sys.exit(__doc__)
    modes[sys.argv[1]](*sys.argv[2:])
