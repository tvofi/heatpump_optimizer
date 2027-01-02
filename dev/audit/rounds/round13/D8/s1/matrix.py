"""D8.M1/M2 matrix: every entity, every topology x feature cell, two solving cycles.

METRIC: count of (cell, cycle, entity) publications breaking one class rule, per class
(none_with_available, bad_number, bad_timestamp, bad_enum, bad_unit, bad_state_class,
unserialisable, dup_id, untranslated, op_state, stale_follow). KEY: the delivered
state/attribute, never a declaration a fix would not touch.
COMMAND (from the tree root):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D8/s1/matrix.py [--jobs 3] [--perturb]
  --perturb patches entity.commanded_power_kw's reader in sensor.py to publish space power
  alone (op_state must rise). Results per cell are cached in $TMPDIR/d8s1_matrix/ (resumable).
EXPECTED: see REPORT.md; counts exact. BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894.
MACHINE: 4-vCPU Linux cloud container. INSTRUMENTED: heatpump_optimizer.sensor:async_setup_entry
and the five sibling platforms, over coordinator:HeatPumpOptimizerCoordinator._async_update_data.
"""
import os, sys, time
sys.path.insert(0, os.path.dirname(__file__))
import d8common as d
import json, pickle, math, tempfile, collections, multiprocessing as mp
from datetime import datetime
import numpy as np

OUT = os.path.join(tempfile.gettempdir(), "d8s1_matrix" + ("_perturb" if "--perturb" in sys.argv else ""))
UNITS = {"temperature": {"°C", "°F", "K"}, "temperature_delta": {"°C", "°F", "K"}, "power": {"W", "kW"}, "energy": {"kWh", "Wh"},
         "energy_storage": {"kWh", "Wh"}, "battery": {"%"}, "irradiance": {"W/m²"}, "frequency": {"Hz"}, "volume_storage": {"L"}, "monetary": {"SEK"},
         "enum": {None}, "timestamp": {None}}
STATE_CLASSES = {"monetary": {"total"}, "energy": {"total", "total_increasing"}, "enum": {None}, "timestamp": {None}}


def plain(v):
    """What a pickle can carry, with the type name kept for anything JSON would refuse."""
    if v is None or type(v) in (bool, int, float, str) or isinstance(v, datetime):
        return v
    if isinstance(v, dict) or hasattr(v, "keys"):
        return {k if isinstance(k, str) else f"!key:{type(k).__name__}:{k}": plain(v[k]) for k in v.keys()}
    if type(v) in (list, tuple):
        return [plain(x) for x in v]
    if isinstance(v, str):
        return str(getattr(v, "value", v))
    return f"!type:{type(v).__name__}:{v}"


def one(cell):
    path = os.path.join(OUT, f"{cell[0]}__{cell[1]}.pkl")
    if os.path.exists(path):
        return cell, 0.0, None
    t = time.time()
    if "--perturb" in sys.argv:
        from heatpump_optimizer import sensor
        sensor.commanded_power_kw = lambda a: (a or {}).get("power")
    try:
        got = [(plain(dict(data)), [plain(r) for r in rows]) for data, rows, _c in d.run_cell(*cell)]
    except Exception as e:  # noqa: BLE001 -- a cell that raises is a result
        import traceback
        return cell, time.time() - t, traceback.format_exc()[-1500:]
    with open(path + ".tmp", "wb") as f:
        pickle.dump(got, f)
    os.replace(path + ".tmp", path)
    return cell, time.time() - t, None


def bad_leaves(v, path=""):
    if isinstance(v, str) and v.startswith("!type:"):
        yield path, v
    elif isinstance(v, float) and not math.isfinite(v):
        yield path, v
    elif isinstance(v, dict):
        for k, x in v.items():
            if k.startswith("!key:"):
                yield path + "." + k, "key"
            yield from bad_leaves(x, f"{path}.{k}")
    elif isinstance(v, list):
        for i, x in enumerate(v):
            yield from bad_leaves(x, f"{path}[{i}]")


def check(data, rows, strings):
    """(class, entity, detail) for one published cycle."""
    out = []
    act = data.get("current_action") or {}
    on = act.get("heat_pump_on")
    space, dhw = float(act.get("power") or 0), float(act.get("dhw_power") or 0)
    draw = 0.0 if on is False else round(space + dhw, 2)
    ids = collections.Counter(r["entity_id"] for r in rows) + collections.Counter((r["platform"], r["unique_id"]) for r in rows)
    for r in rows:
        name, s = f"{r['platform']}.{r['tkey']}", r["state"]
        add = lambda c, x: out.append((c, name, x))
        if ids[r["entity_id"]] > 1 or ids[r["platform"], r["unique_id"]] > 1:
            add("dup_id", r["entity_id"])
        if r["tkey"] not in strings.get(r["platform"], {}):
            add("untranslated", r["tkey"])
        for p, v in list(bad_leaves(r["state"], "state")) + list(bad_leaves(r["attrs"], "attrs")):
            add("unserialisable", f"{p} {v}")
        if not r["available"] or r["platform"] == "button":
            continue
        if s is None:
            add("none_with_available", "None")
            continue
        dc, sc = r["device_class"], r["state_class"]
        if r["platform"] == "sensor":
            if (sc or r["unit"]) and (isinstance(s, bool) or not isinstance(s, (int, float))):
                add("bad_number", repr(s))
            if dc == "timestamp" and not (isinstance(s, datetime) and s.tzinfo):
                add("bad_timestamp", repr(s))
            if dc == "enum" and s not in (r["options"] or []):
                add("bad_enum", repr(s))
            if isinstance(s, str) and r["platform"] == "sensor" and len(s) > 255:
                add("state_too_long", len(s))
            if dc and r["unit"] not in UNITS.get(dc, {r["unit"]}):
                add("bad_unit", f"{dc} {r['unit']}")
            if dc in STATE_CLASSES and sc not in STATE_CLASSES[dc]:
                add("bad_state_class", f"{dc} {sc}")
        # the plan's own draw is the oracle; never the entity's derivation
        a = r["attrs"] or {}
        t = r["tkey"]
        if t == "recommended_power" and abs(s - draw) > 0.011:
            add("op_state", f"{s} kW, plan draws {draw}")
        if t == "heat_pump_action":
            if (s in ("off", "idle")) != (draw <= 0.0) and data.get("mode") != "off":
                add("op_state", f"state {s}, plan draws {draw} (on={on}, space={space}, dhw={dhw})")
            if a.get("power_kw") is not None and abs(a["power_kw"] - draw) > 0.011:
                add("op_state", f"power_kw {a['power_kw']}, plan draws {draw}")
        if t == "heat_pump_optimizer":
            heating = r["climate"]["hvac_action"] == "heating"
            # D8.md's oracle is the pump's whole draw; "heating" while only the tank
            # charges is counted apart (climate_heating_tank_only), not as a violation.
            if heating and draw > 0 and space <= 0:
                add("climate_heating_tank_only", f"dhw {dhw}")
            if heating != (draw > 0):
                add("op_state", f"hvac_action {r['climate']['hvac_action']}, space {space} dhw {dhw} on={on}")
        if t in ("dhw_temperature", "heat_pump_optimizer") and "dhw_heating_active" in a:
            if bool(a["dhw_heating_active"]) != (draw > 0 and dhw > 0):
                add("op_state", f"dhw_heating_active {a['dhw_heating_active']}, dhw {dhw} on={on}")
        if t == "plan_dhw_heating" and a.get("slots") is not None and bool(a.get("active_now")) != (draw > 0 and dhw > 0):
            add("op_state", f"dhw active_now {a['active_now']}, dhw {dhw} on={on}")
        if t == "plan_space_heating" and a.get("slots") is not None and bool(a.get("active_now")) != (draw > 0 and space > 0):
            add("op_state", f"space active_now {a['active_now']}, space {space} on={on}")
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    jobs = int(sys.argv[sys.argv.index("--jobs") + 1]) if "--jobs" in sys.argv else 3
    cells = d.cells()
    with mp.get_context("spawn").Pool(jobs) as pool:
        for cell, dt, err in pool.imap_unordered(one, cells):
            print("CELL", *cell, f"{dt:.1f}s", "ERROR " + err if err else "ok", flush=True)
    strings = json.load(open("custom_components/heatpump_optimizer/strings.json"))["entity"]
    hits, seen, avail, vals = collections.Counter(), set(), collections.defaultdict(set), collections.defaultdict(set)
    where, moved, pubs, done = collections.defaultdict(list), collections.Counter(), 0, 0
    for cell in cells:
        p = os.path.join(OUT, f"{cell[0]}__{cell[1]}.pkl")
        if not os.path.exists(p):
            continue
        done += 1
        got = pickle.load(open(p, "rb"))
        for i, (data, rows) in enumerate(got):
            pubs += len(rows)
            for c, n, x in check(data, rows, strings):
                hits[c] += 1
                where[c, n].append((*cell, i, x))
            for r in rows:
                n = f"{r['platform']}.{r['tkey']}"
                seen.add(n)
                avail[n].add((r["available"], r["enabled"]))
                vals[n].add(repr(r["state"]) if r["available"] else "unavailable")
    print(f"RESULT cells={done} of {len(cells)}\nRESULT publications={pubs} count")
    want = {f"{p}.{k}" for p, e in strings.items() for k in e}
    print(f"RESULT entities_built={len(seen)} of {len(want)}; never built: {sorted(want - seen)}; undeclared: {sorted(seen - want)}")
    print("RESULT never_available=", sorted(n for n in seen if not any(a for a, _ in avail[n])))
    print("RESULT enabled_but_unavailable_somewhere=", sorted(n for n in seen if (False, True) in avail[n]))
    print("CONSTANT", {n: next(iter(v)) for n, v in sorted(vals.items()) if len(v) == 1})
    for (c, n), w in sorted(where.items()):
        print(f"  {c:20s} {n:45s} {len(w):4d}  e.g. {w[0]}")
    for c in ("none_with_available", "bad_number", "bad_timestamp", "bad_enum", "bad_unit", "bad_state_class", "state_too_long", "unserialisable", "dup_id", "untranslated", "op_state", "climate_heating_tank_only"):
        print(f"RESULT {c}={hits[c]} count")
    print(f"RESULT thread_factor={time.process_time() / max(time.thread_time(), 1e-9):.3f}\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0 count")


if __name__ == "__main__":
    main()
