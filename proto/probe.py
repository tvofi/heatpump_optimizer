"""Re-measure D1-s2-10, D1-s2-79, D1-s3-84 and D7-s3-05 on the tree in cwd.

Run at main, then with shape.patch applied: PYTHONPATH=tests/hastub python3 <path>/probe.py
"""
import os, sys, types, math
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS
from zoneinfo import ZoneInfo

sys.path.insert(0, os.getcwd())
sys.path.insert(0, os.path.join(os.getcwd(), "tests"))
import importlib

P = "custom_components.heatpump_optimizer."


def mod(n):
    return importlib.import_module(P + n)


def show(name, f):
    try:
        print(f"{name}: {f()}")
    except Exception as e:  # report, never hide
        print(f"{name}: RAISED {type(e).__name__}: {e}")


def s2_10():
    eh = mod("external_heat")
    D = eh.ExternalHeatDetector
    t = datetime(2026, 1, 10, 12, tzinfo=timezone.utc)
    out = {}
    for back in (-60, 0, 30):  # minutes of `now` after last_active
        state = NS(wood_energy_kwh=None, last_active=t, confidence=1.0, fading=False)
        self_ = NS(state=state, config=NS(decay_minutes=90.0))
        D._decay(self_, t + timedelta(minutes=back))
        out[back] = round(state.confidence, 4)
    return out


def s2_79():
    i = mod("inputs")
    z = ZoneInfo("Europe/Stockholm")
    err = 0.0
    parts = []
    for u in (datetime(2026, 3, 29, 0, 30, tzinfo=timezone.utc), datetime(2026, 10, 25, 0, 30, tzinfo=timezone.utc),
              datetime(2026, 1, 10, 0, 30, tzinfo=timezone.utc)):
        a, b = u.astimezone(z), (u + timedelta(minutes=60)).astimezone(z)
        st = NS(state="1", last_reported=a, last_updated=a, last_changed=a, attributes={})
        age = i.state_age(st, b)
        m = age.total_seconds() / 60
        parts.append(m)
        err += abs(m - 60)
    return f"ages spring/autumn/null {parts} summed error {err}"


def s3_84():
    o = mod("open_meteo")
    blk = lambda vs: {"time": ["2026-06-01T10:00", "2026-06-01T11:00"], "x": vs}
    return {repr(v): len(o._parse_block(blk(v), "x").values) for v in ([True, False], [1.0, 0], ["1.5", "2"], [None, 1.0])}


def s7_05():
    c, t, f = mod("coordinator"), mod("thermal_model"), mod("config_flow")
    n = {}
    away = NS(as_dict=lambda: {"away_active": True, "away_recovery_active": False, "away_target_temperature": 0.5})
    n["_fold_away"] = "configured_min_temperature" in c._fold_away(away, {"min_temperature": True})
    p = t.ThermalParameters()
    p.dhw_inlet_current = True
    n["dhw_inlet_reference"] = p.dhw_inlet_reference == 1.0
    n["_on_grid"] = f._on_grid(0.0, 1.5, 0.0, True, math.floor) != 1.5
    n["_same_setting(True,'1')"] = f._same_setting(True, "1")
    n["_same_setting('1',True)"] = f._same_setting("1", True)
    n["_same_setting(1,True)"] = f._same_setting(1, True)
    n["_same_setting(True,1.0)"] = f._same_setting(True, 1.0)
    n["null _same_setting('5',5)"] = f._same_setting("5", 5)
    n["null _same_setting(5,5.0)"] = f._same_setting(5, 5.0)
    n["null _same_setting(True,True)"] = f._same_setting(True, True)
    return n


def leads():
    s, a = mod("store"), mod("assistant")
    out = {}
    for name, fn in {
        "store._number(10**400)": lambda: s._number(10**400, NS(lo=0, hi=1)),
        "assistant._validate_number(10**400)": lambda: a._validate_number(NS(key="k", minimum=None, maximum=None, step=None), 10**400),
        "drift._finite_floats([10**400])": lambda: mod("drift")._finite_floats([10**400]),
        "config_flow._same_setting('inf',1)": lambda: mod("config_flow")._same_setting("inf", 1),
        "thermal dhw_inlet 10**400": lambda: setattr(q := mod("thermal_model").ThermalParameters(), "dhw_inlet_current", 10**400) or q.dhw_inlet_reference,
    }.items():
        try:
            out[name] = repr(fn())
        except Exception as e:
            out[name] = "RAISED " + type(e).__name__
    return out


def text_and_numpy():
    """Text and numpy scalars at the three sites: refused at main, and still refused with the patch."""
    import numpy as np
    c, t, f = mod("coordinator"), mod("thermal_model"), mod("config_flow")
    away = NS(as_dict=lambda: {"away_active": True, "away_recovery_active": False, "away_target_temperature": 16.0})
    out = {}
    for v in ("20", np.float32(20), np.int64(20), 20.0, 20, float("nan")):
        p = t.ThermalParameters()
        p.dhw_inlet_current = v
        try:
            grid = f._on_grid(0.0, 27.0, 0.0, v, math.floor)
        except Exception as e:  # report, never hide
            grid = "RAISED " + type(e).__name__
        out[repr(v)] = ("configured_min_temperature" in c._fold_away(away, {"min_temperature": v}), p.dhw_inlet_reference, grid)
    return out


for k, fn in (("D1-s2-10", s2_10), ("D1-s2-79", s2_79), ("D1-s3-84", s3_84), ("D7-s3-05", s7_05), ("text (folded, inlet, grid)", text_and_numpy), ("leads", leads)):
    show(k, fn)
