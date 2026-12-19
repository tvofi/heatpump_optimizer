"""D8 seat s1 (M2 slice): operating-state entities against the plan's own draw.

    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12pre/D8/opstate.py [--cells a,b] [-v]
    python3 dev/audit/rounds/round12pre/D8/opstate.py --enumerate   # the slice's universe

``--enumerate`` prints, one per line, every concrete entity class of the five
platforms whose own source or a same-module base's reads an operating-state
or pump-power key (OPSTATE_TOKENS); it needs no stub and imports nothing.

Reuses matrix.py's cell builder, cycle and real ``async_setup_entry`` entity
construction.  Per cell it runs matrix.py's two real ``_async_update_data``
cycles, then WALKS every step of the live plan through the production step
re-cut (``HeatPumpOptimizerCoordinator._cut_action`` at the step start plus
one minute, then ``coordinator._publish_uncycled``, the step tick's publish),
so steps at the pump's minimum power, steps below the floor (duty cycled) and
DHW-only steps are all read, not only step 0.  At every reading each entity
that publishes an operating state or a pump-attributed power is compared with
the ORACLE, read from the published payload's ``current_action`` only:

    draw  = current_action["power"] + current_action.get("dhw_power", 0)
    on    = current_action["heat_pump_on"]
    space = on and power > CHANNEL_ACTIVE_KW;  dhw = on and dhw_power > CHANNEL_ACTIVE_KW
    expected published kW = draw if on else 0

never against the entity's own derivation.

Cells: feat_tuya_dhw_only (pump mode select "DHW (Hot Water)", space heating
blocked), feat_min_modulation (0.8..3.0 kW), feat_fixed_speed (min == max ==
2.0 kW: every running step is at the minimum power), feat_tuya_dhw_min
(the DHW-only overlay on the 0.8..3.0 kW pump), and the null control
coord_minimal (no DHW, no mode select).

Count key: one count per (cell, reading, entity field) whose PUBLISHED value
(the entity property Home Assistant reads) differs from the oracle; the class
names the entity field.  ``RESULT readings=`` is the denominator.  The headline
class is ``schedule_step_power_missing_dhw``: the Optimization Schedule
sensor's ``schedule`` attribute row covering now, its ``power`` (plus the
row's ``dhw_power`` where a row carries one) against the oracle's draw, on a reading whose action heats hot water (dhw_on).
Thread pin: OMP/OPENBLAS/MKL threads = 1.  Temp paths: matrix.py's private mkdtemp.
"""
from __future__ import annotations

import os

for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ.setdefault(_v, "1")

import asyncio
import sys
from collections import defaultdict
from datetime import timedelta, timezone
from pathlib import Path

OPSTATE_TOKENS = (r'current_action|commanded_power_kw|action_heating|heat_pump_on|hvac_action|'
                  r'dhw_heating_active|active_now|"schedule"|"battery"|duty_ledger|freq_control|'
                  r'_commanded_power|"mode"|compressor_starts|hybrid_source')


def enumerate_universe():
    import ast
    import re
    rx = re.compile(OPSTATE_TOKENS)
    root = Path(__file__).resolve().parents[5] / "custom_components" / "heatpump_optimizer"
    for plat in ("sensor", "binary_sensor", "climate", "switch", "button"):
        src = (root / f"{plat}.py").read_text()
        classes = {n.name: n for n in ast.parse(src).body if isinstance(n, ast.ClassDef)}

        def hits(name, seen=()):
            node = classes.get(name)
            if node is None or name in seen:
                return set()
            own = set(rx.findall(ast.get_source_segment(src, node)))
            for b in node.bases:
                if isinstance(b, ast.Name):
                    own |= hits(b.id, (*seen, name))
            return own

        for name, node in classes.items():
            if name.startswith("_") or not hits(name):
                continue
            print(f"{plat}.{name}\t{','.join(sorted(hits(name)))}")


if "--enumerate" in sys.argv:
    enumerate_universe()
    raise SystemExit(0)

sys.path.insert(0, str(Path(__file__).resolve().parent))
import matrix as M  # noqa: E402  (sets cwd, sys.path and HPO_STATE_DIR)

from homeassistant.util import dt as dt_util  # noqa: E402

from heatpump_optimizer import coordinator as C  # noqa: E402
from heatpump_optimizer.thermal_model import CHANNEL_ACTIVE_KW  # noqa: E402

EXTRA = {
    "feat_fixed_speed": {"heat_pump_min_power": 2.0, "heat_pump_max_power": 2.0},
    "feat_tuya_dhw_min": {**M.FEATURES["tuya_dhw_only"],
                          "heat_pump_min_power": 0.8, "heat_pump_max_power": 3.0},
}
DEFAULT_CELLS = ("feat_tuya_dhw_only", "feat_min_modulation", "feat_fixed_speed",
                 "feat_tuya_dhw_min", "coord_minimal")

#: The universe of this slice: every entity field that publishes an operating
#: state or a pump-attributed power.  (entity key, field) -> what it is.
UNIVERSE = (
    ("sensor.current_power", "state"),
    ("sensor.heat_pump_action", "state"),
    ("sensor.heat_pump_action", "power_kw"),
    ("sensor.heat_pump_action", "heat_pump_on"),
    ("sensor.heat_pump_action", "power_normalized"),
    ("sensor.measured_power", "recommended_power"),
    ("sensor.space_heating_plan", "state"),
    ("sensor.space_heating_plan", "active_now"),
    ("sensor.dhw_heating_plan", "state"),
    ("sensor.dhw_heating_plan", "active_now"),
    ("sensor.dhw_temperature", "dhw_heating_active"),
    ("sensor.schedule", "schedule[now].power(+dhw_power)"),
    ("sensor.schedule", "schedule[now].heat_pump_on"),
    ("sensor.thermal_battery", "charge_power_electrical_kw"),
    ("climate.heat_pump_optimizer", "hvac_action"),
    ("climate.heat_pump_optimizer", "recommended_power_kw"),
    ("climate.heat_pump_optimizer", "heat_pump_on"),
    ("climate.heat_pump_optimizer", "optimizer_mode"),
    ("climate.heat_pump_optimizer", "dhw_heating_active"),
)




def _f(v, d=0.0):
    try:
        return float(v)
    except (TypeError, ValueError):
        return d


def oracle(data):
    a = data.get("current_action") or {}
    power, dhw = _f(a.get("power")), _f(a.get("dhw_power"))
    on = a.get("heat_pump_on")
    draw = round(power + dhw, 2)
    return {"power": power, "dhw": dhw, "draw": draw, "on": on, "mode": a.get("mode"),
            "kw": draw if on else 0.0,
            "space_on": bool(on) and power > CHANNEL_ACTIVE_KW,
            "dhw_on": bool(on) and dhw > CHANNEL_ACTIVE_KW}


def _step_row(rows, now):
    best = None
    for r in rows or []:
        t = r.get("time") or r.get("t")
        if t is None:
            continue
        if dt_util.parse_datetime(t) <= now:
            best = r
    return best


def check(cell, tag, data, recs, now, viol, seen, extra):
    if not (data.get("current_action") or {}):
        # the light first refresh publishes no action: no oracle to read against
        extra["no_oracle"] += 1
        return
    o = oracle(data)
    if o["on"] is False and o["draw"] > 0.1:
        viol["oracle_incoherent"].append(f"{cell}\t{tag}\tdraw={o['draw']} on=False")
    by = {M.key_of(e) if p == "sensor" else f"{p}": (p, e, r) for p, e, r in recs}

    def get(platform, key):
        for p, e, r in recs:
            if p == platform and r["key"] == key:
                return r
        return None

    def cmp(cls, entity, field, got, want, *, num=False):
        seen.add((entity, field))
        bad = (abs(_f(got, 1e9) - _f(want, -1e9)) > 0.011) if num else (got != want)
        if bad:
            viol[cls].append(f"{cell}\t{tag}\t{entity}.{field}\tgot={got!r} want={want!r}"
                             f"\t[power={o['power']} dhw={o['dhw']} on={o['on']} mode={o['mode']}]")

    r = get("sensor", "current_power")
    if r and r["available"]:
        cmp("current_power_state", "sensor.current_power", "state", r["state"], o["kw"], num=True)
    r = get("sensor", "heat_pump_action")
    if r and r["available"]:
        a = r["attrs"] or {}
        cmp("action_power_kw", "sensor.heat_pump_action", "power_kw", a.get("power_kw"), o["kw"], num=True)
        cmp("action_heat_pump_on", "sensor.heat_pump_action", "heat_pump_on", a.get("heat_pump_on"), o["on"])
        cmp("action_state_off", "sensor.heat_pump_action", "state",
            r["state"] == "off", not o["on"])
        # a running step whose space share is below the running floor is hot water
        if o["on"] and o["power"] < 0.095:  # the action rounds power to 2 dp: 0.1 may be 0.104
            cmp("action_state_hot_water", "sensor.heat_pump_action", "state", r["state"], "hot_water")
        if r["state"] == "hot_water":
            cmp("action_hot_water_without_dhw", "sensor.heat_pump_action", "state(hot_water)->dhw_on",
                o["dhw_on"], True)
        pn = a.get("power_normalized")
        if pn is not None:
            seen.add(("sensor.heat_pump_action", "power_normalized"))
            if (_f(pn) > 0.0) and not o["on"]:
                viol["action_power_normalized_off"].append(f"{cell}\t{tag}\tpn={pn} on=False")
    r = get("sensor", "measured_power")
    if r:
        cmp("measured_recommended_power", "sensor.measured_power", "recommended_power",
            (r["attrs"] or {}).get("recommended_power"), o["kw"], num=True)
    for key, flag in (("space_heating_plan", "space_on"), ("dhw_heating_plan", "dhw_on")):
        r = get("sensor", key)
        if r and r["available"]:
            a = r["attrs"] or {}
            cmp(f"{key}_active_now", f"sensor.{key}", "active_now", bool(a.get("active_now")), o[flag])
            cmp(f"{key}_state", f"sensor.{key}", "state", r["state"] == "heating now", o[flag])
    r = get("sensor", "dhw_temperature")
    if r and r["available"]:
        cmp("dhw_temperature_heating_active", "sensor.dhw_temperature", "dhw_heating_active",
            bool((r["attrs"] or {}).get("dhw_heating_active")), o["dhw_on"])
    r = get("sensor", "schedule")
    if r and r["available"]:
        row = _step_row((r["attrs"] or {}).get("schedule"), now)
        if row is not None:
            # split by mechanism: a running step whose DHW share the row's power omits,
            # and an off step whose sub-floor space trickle the row still carries
            cls = ("schedule_step_power_missing_dhw" if o["dhw_on"]
                   else "schedule_step_power_other")
            # the row's draw: its power plus a DHW share where the row carries one, so a
            # fix that adds the DHW share beside ``power`` re-derives under the same key
            row_kw = _f(row.get("power")) + _f(row.get("dhw_power"))
            cmp(cls, "sensor.schedule", "schedule[now].power(+dhw_power)", round(row_kw, 3), o["kw"], num=True)
            cmp("schedule_step_on", "sensor.schedule", "schedule[now].heat_pump_on",
                row.get("heat_pump_on"), o["on"])
    r = get("sensor", "thermal_battery")
    if r and r["available"]:
        got = (r["attrs"] or {}).get("charge_power_electrical_kw")
        seen.add(("sensor.thermal_battery", "charge_power_electrical_kw"))
        # a rating, not a draw: recorded against the configured maximum
        if abs(_f(got) - extra["p_max"]) > 0.011:
            viol["battery_charge_power_not_rating"].append(f"{cell}\t{tag}\tgot={got} p_max={extra['p_max']}")
        if abs(_f(got) - o["kw"]) > 0.011:
            extra["battery_differs_from_draw"] += 1
    r = get("climate", "HeatPumpOptimizerClimate") or next(
        (x for p, e, x in recs if p == "climate"), None)
    if r and r["available"]:
        a = r["attrs"] or {}
        want = "heating" if o["on"] else ("off" if r["state"] == "off" else "idle")
        cmp("climate_hvac_action", "climate.heat_pump_optimizer", "hvac_action",
            str(r["hvac_action"]) if r["hvac_action"] is not None else None, want)
        cmp("climate_recommended_power", "climate.heat_pump_optimizer", "recommended_power_kw",
            a.get("recommended_power_kw"), o["kw"], num=True)
        cmp("climate_heat_pump_on", "climate.heat_pump_optimizer", "heat_pump_on", a.get("heat_pump_on"), o["on"])
        cmp("climate_optimizer_mode", "climate.heat_pump_optimizer", "optimizer_mode",
            a.get("optimizer_mode"), o["mode"])
        if a.get("dhw_enabled"):
            cmp("climate_dhw_heating_active", "climate.heat_pump_optimizer", "dhw_heating_active",
                bool(a.get("dhw_heating_active")), o["dhw_on"])


def read_all(ents):
    return [(p, e, M.read(p, e)) for p, e in ents]


def run_cell(cell, config, viol, seen, counts, verbose):
    dt_util.freeze(M.START)
    hass, entry, coord = M.build(config)
    asyncio.run(M.cycle(coord, solve=False))
    ents = M.entities(hass, entry)
    extra = {"p_max": float(coord._thermal_model.params.max_electrical_power),
             "battery_differs_from_draw": 0, "no_oracle": 0}
    check(cell, "c1", coord.data, read_all(ents), M.START, viol, seen, extra)
    counts["readings"] += 1
    t2 = M.START + timedelta(minutes=15)
    dt_util.freeze(t2)
    M.put(hass, M.SENSORS2, t2)
    coord._prices = M._prices(3)
    coord._weather_forecast = M._weather(4.0)
    asyncio.run(M.cycle(coord, solve=True))
    ents = M.entities(hass, entry)
    check(cell, "c2", coord.data, read_all(ents), t2, viol, seen, extra)
    counts["readings"] += 1
    plan = coord._optimization_result
    stamps = list(plan.timestamps) if plan is not None else []
    kinds = defaultdict(int)
    p_min = float(coord._thermal_model.params.min_electrical_power)
    for i, ts in enumerate(stamps):
        now = ts + timedelta(minutes=1)
        dt_util.freeze(now)
        coord._cut_action()
        asyncio.run(C._publish_uncycled(coord))
        o = oracle(coord.data)
        if o["on"] and o["power"] <= 0.1 and o["dhw"] > 0.1:
            kinds["dhw_only"] += 1
        if o["on"] and o["power"] > 0.1 and abs(o["draw"] - p_min) <= 0.011:
            kinds["at_min"] += 1
        if o["on"] and 0.1 < o["draw"] < p_min - 0.011:
            kinds["below_floor"] += 1
        if not o["on"]:
            kinds["off"] += 1
        check(cell, f"step{i:02d}", coord.data, read_all(ents), now, viol, seen, extra)
        counts["readings"] += 1
    counts["steps"] += len(stamps)
    print(f"CELL {cell}\tsteps={len(stamps)}\tp_min={p_min}\tp_max={extra['p_max']}\t"
          + " ".join(f"{k}={v}" for k, v in sorted(kinds.items()))
          + f"\tbattery_differs_from_draw={extra['battery_differs_from_draw']}"
          + f"\tno_oracle={extra['no_oracle']}")


def main():
    if "--enumerate" in sys.argv:
        return
    verbose = "-v" in sys.argv
    names = DEFAULT_CELLS
    if "--cells" in sys.argv:
        names = tuple(sys.argv[sys.argv.index("--cells") + 1].split(","))
    every = M.cells()
    base = M.coordinator_scenarios()["coord_minimal"]
    for k, ov in EXTRA.items():
        every[k] = {**base, **M.BASE_IO, **ov}
    viol, seen = defaultdict(list), set()
    counts = defaultdict(int)
    saved = dt_util.DEFAULT_TIME_ZONE
    dt_util.DEFAULT_TIME_ZONE = timezone.utc
    try:
        for name in names:
            run_cell(name, every[name], viol, seen, counts, verbose)
    finally:
        dt_util.freeze(None)
        dt_util.DEFAULT_TIME_ZONE = saved
    print(f"RESULT cells={len(names)} readings={counts['readings']} plan_steps_walked={counts['steps']}")
    print(f"RESULT universe={len(UNIVERSE)} examined={len(seen & set(UNIVERSE))}")
    for item in UNIVERSE:
        if item not in seen:
            print(f"  not_reached\t{item[0]}.{item[1]}")
    classes = ("oracle_incoherent", "current_power_state", "action_power_kw", "action_heat_pump_on",
               "action_state_off", "action_state_hot_water", "action_hot_water_without_dhw",
               "action_power_normalized_off", "measured_recommended_power",
               "space_heating_plan_active_now", "space_heating_plan_state",
               "dhw_heating_plan_active_now", "dhw_heating_plan_state",
               "dhw_temperature_heating_active", "schedule_step_power_missing_dhw",
               "schedule_step_power_other", "schedule_step_on",
               "battery_charge_power_not_rating", "climate_hvac_action", "climate_recommended_power",
               "climate_heat_pump_on", "climate_optimizer_mode", "climate_dhw_heating_active")
    for cls in classes:
        print(f"RESULT {cls}={len(viol[cls])}")
    for cls in classes:
        by_cell = defaultdict(int)
        for row in viol[cls]:
            by_cell[row.split("\t")[0]] += 1
        if by_cell:
            print(f"  {cls}\t" + " ".join(f"{c}={n}" for c, n in sorted(by_cell.items())))
        for row in viol[cls][: (10**6 if verbose else 4)]:
            print(f"    {row}")


if __name__ == "__main__":
    main()
