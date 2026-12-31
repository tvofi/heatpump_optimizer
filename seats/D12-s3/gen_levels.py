#!/usr/bin/env python3
"""Generality ledger rows through the coordinator (D12.M3): one house per check, two real cycles each,
solved under the product's counted work budget (no clock, so deterministic).

Metric: levels whose switch, alone, moves what the coordinator publishes, plans or writes.
Search: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s3/gen_levels.py --search 0/4
Emit:   ... gen_levels.py --emit   (writes gen_configs.json, lv_NNN.py, generality.tsv)
Verdict is not this file's: tools/audit/product_reads.py generality --ledger .../generality.tsv
Perturbation: the level switch itself. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import asyncio, hashlib, json, sys
from datetime import timedelta
from pathlib import Path
from unittest import mock
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE)]
import cycle_houses as ch
import numpy as np
import profiles
from harness import Results
from heatpump_optimizer import const, coordinator as cm
from homeassistant.util import dt as dt_util

VOLATILE = {"last_optimization", "next_optimization", "solve_time_ms"}
UNHELD = "sensor.product_reads_unheld"
TMP = Path(os.environ.get("TMPDIR", "/tmp")) / "d12s3"


def hourly(a, n=50):
    a = np.asarray(a, dtype=float).reshape(-1)
    a = a[: len(a) // 4 * 4].reshape(-1, 4).mean(axis=1)
    return np.concatenate([a] * (n // len(a) + 1))[:n]


def publish(cfg, row):
    """(ok, digest): two cycles' payload, action and service calls; ``ok`` is that nothing broke."""
    dt_util.freeze(ch.T0)
    hass, _entry, c = ch.build(cfg, row)
    start = ch.T0.replace(tzinfo=None, hour=0)
    pr = hourly(profiles.prices(row.get("price_shape", "winter_typical"), start))
    ot, wi, ra, so = (hourly(x) for x in profiles.weather(row.get("climate", "winter_cold"), start))
    c._prices = [{**p, "total": float(pr[i])} for i, p in enumerate(c._prices)]
    c._weather_forecast = [{**w, "temperature": float(ot[i]), "wind_speed": float(wi[i]), "precipitation": float(ra[i])} for i, w in enumerate(c._weather_forecast)]
    c._solar_radiation_forecast = [float(x) for x in so[:48]]
    slots = {e: n for e, n in ch.slot_map(dict(c.entry.data)).items() if e != UNHELD}
    seen = []

    async def go():
        for k in range(2):
            dt_util.freeze(ch.T0 + timedelta(minutes=30 * k))
            ch.set_states(hass, slots, row, k)
            d = await c._async_update_data()
            seen.append({k2: v for k2, v in d.items() if k2 not in VOLATILE})
            seen.append(c._current_action)

    with mock.patch.object(cm, "_await_optimize", ch.solve_least):
        asyncio.run(go())
    seen.append(hass.services.calls)
    seen.append(sorted(x[1] for x in getattr(hass, "issues", ())))
    ok = c._optimization_result is not None and not any(ch.nonfinite(s) for s in seen[0:3:2])
    text = json.dumps(seen, default=str, sort_keys=True).replace(c.entry.entry_id, "E")
    return ok, hashlib.sha256(text.encode()).hexdigest()[:16]


def observables():
    axes = ch.gm.load_population()[0]
    sys.path.insert(0, "tools/audit")
    import product_reads as pr
    sys.path.pop(0)
    return axes, pr.OPTION_KEYS, pr.PROFILE_AXES


def switched(cfg, row, axis, level, axes, okeys, prof):
    """The house with that one level switched as product_reads switches it, or None if it does not carry it."""
    if axis.startswith("CONF_"):
        k = getattr(const, axis)
        if level == "present":
            return ({x: v for x, v in cfg.items() if x != k}, row) if cfg.get(k) else None
        return None if cfg.get(k) else ({**cfg, k: UNHELD}, row)
    nxt = axes[axis][(axes[axis].index(level) + 1) % len(axes[axis])]
    if axis in prof:
        return (cfg, {**row, axis: nxt}) if row.get(axis) == level else None
    if axis in okeys:
        ks = [getattr(const, n) for n in okeys[axis]]
        if not any(cfg.get(k) == level for k in ks):
            return None
        return {**cfg, **{k: nxt for k in ks if cfg.get(k) == level}}, row
    return None


def customs():
    """Houses with the feature behind an otherwise inert slot switched on, each with and without its entities."""
    b = {"tibber_token": "x", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.matrix_indoor_temp", "outdoor_temp_entity": "sensor.matrix_outdoor_temp",
         "dhw_enabled": True, "dhw_tank_volume": 200.0, "dhw_temp_entity": "sensor.matrix_dhw_temp"}
    hy = {"hybrid_source_enabled": True, "hybrid_source_cost": 0.4, "hybrid_source_capacity_kw": 8.0}
    kinds = ("stove", "electric-panel")
    out = [{**b, "away_enabled": True, "away_temperature": 17.0, "away_presence_entity": "person.matrix_away"}, {**b, "away_enabled": True, "away_temperature": 17.0},
           {**b, "holiday_calendar_entity": "calendar.matrix_holiday", "holiday_comfort_temp_day": 22.5, "holiday_comfort_temp_night": 22.0, "holiday_dhw_windows": "09:00-12:00"},
           {**b, **hy, "hybrid_source_availability_entity": "binary_sensor.matrix_hybrid", "hybrid_source_cost_entity": "sensor.matrix_hybrid_source_cost"}, {**b, **hy},
           {**b, "price_source": "entity", "price_entity": "sensor.matrix_price"}, {**b, "grid_fee_mode": "entity"}, {**b, "grid_fee_mode": "entity", "grid_fee_entity": "sensor.matrix_grid_fee"},
           {**b, "mixing_valve_mode": "smart_write", "buffer_tank_volume": 500.0, "mixing_valve_write_entity": "number.matrix_valve"}, {**b, "mixing_valve_mode": "smart_write", "buffer_tank_volume": 500.0},
           {**b, "pump_duty_mode": "control", "heat_pump_switch_entity": "switch.matrix_pump"}, {**b, "pump_duty_mode": "control", "dhw_setpoint_entity": "number.matrix_dhw_sp", "heat_pump_switch_entity": "switch.matrix_pump"}]
    for k in kinds:
        for s in "ab":
            src = {f"room_source_{s}_kind": k, f"room_source_{s}_zone": "upper", f"room_source_{s}_rated_kw": 2.0}
            ent = {f"room_source_{s}_surface_entity": f"sensor.matrix_rs_{s}_surface", f"room_source_{s}_power_entity": f"sensor.matrix_rs_{s}_power", f"room_source_{s}_flag_entity": f"binary_sensor.matrix_rs_{s}_flag"}
            out += [{**b, **src, **ent}] + [{**b, **src, **{x: v for x, v in ent.items() if x != y}} for y in ent]
    for st, er, fo, em in (("timber_slab", "1960_1980", "crawlspace", "radiators"), ("concrete_slab", "1980_2005", "heated_basement", "floor"), ("masonry", "post_2005", "none", "radiators"),
                           ("timber_crawlspace", "pre_1960", "none", "floor"), ("timber_slab", "low_energy", "none", "floor")):
        out.append({**b, "building_preset_enabled": True, "building_structure": st, "building_era": er, "building_foundation": fo, "upper_floor_emitter": em, "lower_floor_emitter": em, "heated_area_m2": 150.0})
    for kind in ("offset", "persistent"):
        out.append({**b, "heat_curve_displace_entity": "number.matrix_curve", "heat_curve_target_kind": kind})
    for ct in ("external_station", "internal_coil", "tank_in_tank"):
        out.append({**b, "mixing_valve_mode": "manual", "buffer_tank_volume": 500.0, "combi_store": "layered", "dhw_combi_tank_type": ct})
    out += [{**b, "topology_layout": lay} for lay in ("no_valve", "two_tank_4way")] + [{**b, "mixing_valve_mode": "manual", "buffer_tank_volume": 500.0, "topology_layout": "single_tank_valve"}]
    out += [{**b, "heat_pump_mode_entity": "select.matrix_mode", "heat_pump_switch_entity": "switch.matrix_pump"}, {**b, "vvc_pump_entity": "switch.matrix_vvc"}, b]
    return out


_state_for = ch.state_for


def state_for(name, row, k):
    if row.get("custom"):  # the feature's own active reading: nobody home, a holiday, a fire
        now = {"last_updated": dt_util.now()}
        if name == "CONF_AWAY_PRESENCE_ENTITY":
            return ch.FakeState("not_home", **now)
        if name == "CONF_HOLIDAY_CALENDAR_ENTITY" or name.endswith("FLAG_ENTITY"):
            return ch.FakeState("on", **now)
        if name.startswith("CONF_ROOM_SOURCE") and name.endswith("SURFACE_ENTITY"):
            return ch.FakeState("80", unit="°C", **now)
    return _state_for(name, row, k)


ch.state_for = state_for


def load():
    H, c = ch.load_houses(), customs()
    return {"rows": H["rows"] + [{"custom": "1"}] * len(c), "configs": H["configs"] + c, "base": len(H["rows"])}


def search(shard):
    i, n = map(int, shard.split("/"))
    H = load()
    axes, okeys, prof = observables()
    todo = [(a, x) for a in sorted(axes) for x in axes[a] if a.startswith("CONF_") or a in okeys or a in prof]
    out = TMP / f"lv{i}.jsonl"
    done = set()
    if out.exists():  # a level no house moved is searched again
        kept = [l for l in out.read_text().splitlines() if json.loads(l)["house"] is not None or json.loads(l)["tried"] >= 15]
        done = {json.loads(l)["level"] for l in kept}
        out.write_text("".join(l + "\n" for l in kept))
    base = {}
    quick = sorted((j for j, c in enumerate(H["configs"]) if ch.substeps(c) <= 8), key=lambda j: (j < H["base"], ch.substeps(H["configs"][j])))
    for a, x in todo[i::n]:
        name = f"level {a}={x}"
        if name in done:
            continue
        tried, hit, errs = 0, None, []
        for h in list(base) + [j for j in quick if j not in base]:
            cfg, row = H["configs"][h], H["rows"][h]
            sw = switched(cfg, row, a, x, axes, okeys, prof)
            if sw is None or tried >= 15:
                continue
            tried += 1
            if h not in base:
                base[h] = publish(cfg, row)
            if not base[h][0]:
                continue
            try:
                got = publish(*sw)
            except Exception as e:  # noqa: BLE001
                errs.append(f"{h}: {type(e).__name__}: {e}")
                continue
            if got[1] != base[h][1]:
                hit = h
                break
        with out.open("a") as f:
            f.write(json.dumps({"level": name, "house": hit, "tried": tried, "errs": errs[:2]}) + "\n")
        print(name, hit, tried, errs[:1], flush=True)


def retry(shard):
    """The levels no house moved, on every purpose-built house."""
    i, n = map(int, shard.split("/"))
    H = load()
    axes, okeys, prof = observables()
    base = {}
    rows = [r for f in sorted(TMP.glob("lv?.jsonl")) for r in map(json.loads, f.read_text().splitlines()) if r["house"] is None]
    for r in rows[i::n]:
        a, x = r["level"].removeprefix("level ").split("=", 1)
        for h in range(H["base"], len(H["rows"])):
            sw = switched(H["configs"][h], H["rows"][h], a, x, axes, okeys, prof)
            if sw is None:
                continue
            if h not in base:
                base[h] = publish(H["configs"][h], H["rows"][h])
            if base[h][0] and publish(*sw)[1] != base[h][1]:
                r["house"] = h
                break
        with (TMP / f"retry{i}.jsonl").open("a") as f:
            f.write(json.dumps(r) + "\n")
        print(r["level"], r["house"], flush=True)


def emit():
    H = load()
    rows = [json.loads(l) for p in sorted(TMP.glob("lv?.jsonl")) for l in p.read_text().splitlines()]
    again = {r["level"]: r for p in TMP.glob("retry?.jsonl") for r in map(json.loads, p.read_text().splitlines())}
    rows = [again.get(r["level"], r) for r in rows]
    used = sorted({r["house"] for r in rows if r["house"] is not None})
    (HERE / "gen_configs.json").write_text(json.dumps({str(h): {"row": H["rows"][h], "config": H["configs"][h]} for h in used}, sort_keys=True, indent=0))
    rel = HERE.relative_to(Path.cwd())
    for h in used:
        (HERE / f"lv_{h:03d}.py").write_text(f'"""House {h} of gen_configs.json through two coordinator cycles; see gen_levels.py."""\nimport sys\nfrom pathlib import Path\nsys.path.insert(0, str(Path(__file__).resolve().parent))\nimport gen_levels\ngen_levels.check({h})\n')
    (HERE / "generality.tsv").write_text("".join(f"{r['level']}\tsimulation\t{rel}/lv_{r['house']:03d}.py::house_{r['house']:03d}\n" for r in rows if r["house"] is not None))
    print(f"RESULT level_rows={sum(r['house'] is not None for r in rows)} count\nRESULT houses_used={len(used)} count")
    print("no mover:", [r["level"] for r in rows if r["house"] is None])


def check(h):
    d = json.loads((HERE / "gen_configs.json").read_text())[str(h)]
    ok, digest = publish(d["config"], d["row"])
    r = Results("coordinator generality")
    r.check(f"house_{h:03d}", ok, digest)


if __name__ == "__main__":
    search(sys.argv[2]) if sys.argv[1] == "--search" else retry(sys.argv[2]) if sys.argv[1] == "--retry" else emit()
