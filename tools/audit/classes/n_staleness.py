#!/usr/bin/env python3
"""N-staleness enumerator (round 11, SW2): every limit applied to a source that
reports only on change, flagged where it is shorter than that source's
legitimate quiet interval.

Since #2683 (R10 barrier) the reader picks INPUT_ON_CHANGE_MAX_AGE_MINUTES for a
source it has never seen re-report (inputs.age_limit_for / source_polls), so the
on-change table -- not INPUT_MAX_AGE_MINUTES, which round 10's enumerator read --
is the limit a quiet push source meets.  Seams: every key of
const.INPUT_ON_CHANGE_MAX_AGE_MINUTES, plus every module-level *_MAX_AGE_MINUTES
constant in the package (AST) that is not the quiet-store anchor.  FLAG when
limit < QUIET[name] (minutes a source pushed on change legitimately holds; inf =
indefinitely: a flag 'off' all day, 0 W idle).  QUIET is round 10's table
(dev/audit/rounds/round10/D14/sweep-N-staleness/enumerate.py) extended with the
keys the package has gained since; a key without a QUIET entry is flagged
'unknown' so a new source cannot pass unread.

Run:  PYTHONPATH=tests/hastub:custom_components python3 n_staleness.py [--null | --perturb | --controls]
"""
import ast
import math
import os
import pathlib
import sys

INF = math.inf
QUIET = {
    "CONF_POWER_ENTITY": INF, "CONF_HEAT_PUMP_MODE_ENTITY": INF,
    "CONF_ENERGY_ENTITY": INF, "CONF_HEAT_ENERGY_ENTITY": INF,
    "CONF_HOUSE_POWER_ENTITY": INF, "CONF_THERMAL_POWER_ENTITY": INF,
    "CONF_PV_PRODUCTION_ENTITY": INF, "CONF_SOLAR_RADIATION_ENTITY": INF,
    "CONF_INDOOR_TEMP_ENTITY": 360.0, "CONF_DHW_TEMP_ENTITY": 360.0,
    "CONF_FLOOR_RETURN_TEMP_ENTITY": 360.0, "CONF_LOWER_FLOOR_TEMP_ENTITY": 360.0,
    "CONF_BUFFER_TANK_TEMP_ENTITY": 360.0, "CONF_OUTDOOR_TEMP_ENTITY": 60.0,
    "CONF_INDOOR_HUMIDITY_ENTITY": 240.0,
    "CONF_INDOOR_HUMIDITY_TEMP_ENTITY": 360.0,
    # Another automation's figure: the contract is that it is written again within six hours (docs/configuration.md).
    "CONF_POWER_LIMIT_ENTITY": 360.0,
    "CONF_VALVE_OUTLET_TEMP_ENTITY": INF, "CONF_WOOD_TANK_TOP_ENTITY": INF,
    "CONF_WOOD_TANK_BOTTOM_ENTITY": INF, "CONF_EXTERNAL_HEAT_ENTITY": INF,
    "CONF_HEAT_PUMP_FAULT_ENTITY": INF, "CONF_HEAT_PUMP_DEFROST_ENTITY": INF,
    "CONF_HEAT_PUMP_ONLINE_ENTITY": INF, "CONF_HEAT_PUMP_BACKUP_HEATER_ENTITY": INF,
    "CONF_HEAT_PUMP_DHW_BOOSTER_ENTITY": INF,
    "CONF_HEAT_PUMP_CAPACITY_LIMITED_ENTITY": INF,
    "CONF_HEAT_PUMP_SUPPLY_TEMP_ENTITY": 120.0,
    "CONF_HEAT_PUMP_RETURN_TEMP_ENTITY": 120.0, "CONF_FLOW_METER_ENTITY": INF,
    "CONF_HOUSE_FLOW_METER_ENTITY": INF, "CONF_HOUSE_SUPPLY_TEMP_ENTITY": INF,
    "CONF_HOUSE_RETURN_TEMP_ENTITY": INF, "CONF_HYBRID_SOURCE_COST_ENTITY": INF,
    "CONF_COP_ENTITY": INF, "CONF_BUFFER_ROOM_TEMP_ENTITY": 360.0,
    "CONF_HEAT_PUMP_DUTY_ENTITY": INF,
    "CONF_ROOM_SOURCE_A_POWER_ENTITY": INF, "CONF_ROOM_SOURCE_B_POWER_ENTITY": INF,
    "CONF_ROOM_SOURCE_A_SURFACE_ENTITY": 360.0, "CONF_ROOM_SOURCE_B_SURFACE_ENTITY": 360.0,
    "CONF_PV_FORECAST_ENTITIES": 1440.0,
    "CONF_DHW_INLET_ENTITY": INF,
    "CONF_COMPRESSOR_FREQ_ENTITY": INF,
    "CONF_PV_EXPORT_PRICE_ENTITY": INF, "CONF_GRID_FEE_ENTITY": INF,
    "DHW_INLET_MAX_AGE_MINUTES": 720.0,
    "MODE_LAST_GOOD_MAX_AGE_MINUTES": INF,
    "OPEN_METEO_OBSERVED_MAX_AGE_MINUTES": None,  # an HTTP payload, not an entity
}


def table_seams(on_change, names):
    """on_change: {key value: limit}; names: {key value: CONF_* name}."""
    return [("const.py", names.get(k, str(k)), float(v)) for k, v in on_change.items()]


def constant_seams(pkg):
    out = []
    for f in sorted(pathlib.Path(pkg).glob("*.py")):
        for st in ast.parse(f.read_text()).body:
            tgt = st.targets[0] if isinstance(st, ast.Assign) and len(st.targets) == 1 else \
                st.target if isinstance(st, ast.AnnAssign) else None
            if not isinstance(tgt, ast.Name) or not tgt.id.endswith("_MAX_AGE_MINUTES"):
                continue
            if tgt.id in ("QUIET_STORE_MAX_AGE_MINUTES", "INPUT_MAX_AGE_MINUTES",
                          "INPUT_ON_CHANGE_MAX_AGE_MINUTES"):  # the tables, read by key above
                continue
            try:
                v = float(eval(compile(ast.Expression(st.value), "<c>", "eval"), {}))
            except Exception:  # noqa: BLE001 -- a non-literal limit is reported unknown
                v = None
            out.append((f.name, tgt.id, v))
    return out


def judge(seams):
    rows = []
    for fname, sym, lim in seams:
        q = QUIET.get(sym, "unknown")
        if q is None:
            flag = False
        elif q == "unknown" or lim is None:
            flag = True
        else:
            flag = lim < q
        rows.append((fname, sym, lim, q, flag))
    return rows


def real():
    from heatpump_optimizer import const
    names = {getattr(const, n): n for n in dir(const)
             if n.startswith("CONF_") and (n.endswith("_ENTITY") or n.endswith("_ENTITIES"))}
    pkg = pathlib.Path(const.__file__).parent
    return table_seams(const.INPUT_ON_CHANGE_MAX_AGE_MINUTES, names) + constant_seams(pkg), names, const


# A clean on-change table: every limit at or above its source's quiet interval.
CLEAN = {"indoor": 360.0, "outdoor": 180.0, "power": INF}
CLEAN_NAMES = {"indoor": "CONF_INDOOR_TEMP_ENTITY", "outdoor": "CONF_OUTDOOR_TEMP_ENTITY",
               "power": "CONF_POWER_ENTITY"}


def main(argv):
    if "--controls" in argv:
        sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
        import ratchet
        return ratchet.main(["--controls", "N-staleness"])
    if "--null" in argv or "--perturb" in argv:
        table = dict(CLEAN)
        if "--perturb" in argv:
            table["power"] = 30.0  # the one-line re-introduction (#2683's pre-barrier power row)
        seams = table_seams(table, CLEAN_NAMES)
    else:
        seams, _n, _c = real()
    rows = judge(seams)
    for fname, sym, lim, q, fl in rows:
        print(f"{'FLAG' if fl else 'ok  '} {fname} {sym} limit={lim} quiet={q}")
    print(f"RESULT seams={len(rows)} flagged={sum(r[4] for r in rows)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
