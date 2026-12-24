"""The monthly fuse what-if on stubbed answers: verdict, its instant, and the caps asked for, one line per case.

    python3 advisor_probe.py <root>
"""
import asyncio, json, os, sys, types
from datetime import timedelta
root = os.path.abspath(sys.argv[1]); sys.path[:0] = [root + "/tests/hastub", root + "/tests", root + "/custom_components"]; os.chdir(root)
import plants as P
from homeassistant.util import dt
from heatpump_optimizer import coordinator as cm, solve_gate

NOW = P._R9F13_NOW
OK = {"power_cap_breach_c": 0.0, "projected_peak_kw": 3.0, "min_room_temperature": 20.0, "baseline_min_room_temperature": 20.0}
COLD = {**OK, "power_cap_breach_c": 2.0, "min_room_temperature": 18.5}
OLD = {"candidate_kw": 3.68, "feasible": True, "month": "2020-01"}
CASES = {
    "first, feasible": (OK, None, None, {}), "first, too cold": (COLD, None, None, {}),
    "first, fails": ({"error": "boom"}, None, None, {}), "fails with a verdict in hand": ({"error": "boom"}, OLD, 8, {}),
    "cap not echoed": ({**OK, "overrides": {}}, OLD, 8, {}), "fresh this month": (OK, {**OLD, "month": NOW.strftime("%Y-%m")}, 2, {}),
    "a week old": (OK, {**OLD, "month": NOW.strftime("%Y-%m")}, 8, {}), "month turned": (OK, OLD, 2, {}),
    "channel blocked": (OK, OLD, 8, {"blocked": True}), "not admitted": (OK, OLD, 8, {"admit": False}),
    "stored verdict, fresh": (OK, None, None, {"stored": ({**OLD, "month": NOW.strftime("%Y-%m")}, 1)}),
    "stored verdict, old": (OK, None, None, {"stored": (OLD, 9)}), "no fuse": (OK, None, None, {"amps": 0}), "smallest fuse": (OK, None, None, {"amps": 6}),
}


async def run(name, answer, verdict, age, extra):
    dt.freeze(NOW)
    _h, _e, c = P._r9f13_make("adv_" + name.replace(" ", "_").replace(",", ""), {"fuse_guard_enabled": True, "main_fuse_amperes": extra.get("amps", 22), "main_fuse_phases": 1})
    c._measured_house_power, c._measured_power = 1.0, 0.0
    asked = []

    async def simulate(self, overrides, **kw):
        asked.append((round(overrides["power_cap_kw"], 3), sorted(kw)))
        return {"overrides": dict(overrides), **answer}

    async def stored(_store):
        s = extra.get("stored"); return None if s is None else (dict(s[0]), NOW - timedelta(days=s[1]))
    c.async_simulate = types.MethodType(simulate, c)
    cm._stored_fuse_advisor = stored
    solve_gate.admit_background = lambda _gate: extra.get("admit", True)
    if verdict is not None:
        if hasattr(c, "_fuse"):
            c._fuse.verdict, c._fuse.at = dict(verdict), NOW - timedelta(days=age)
        else:
            c._fuse_advisor, c._fuse_advisor_at = dict(verdict), NOW - timedelta(days=age)
    if extra.get("blocked"):
        from dataclasses import replace
        c._pump_signals = types.SimpleNamespace(space_blocked=True, dhw_blocked=False, mode=c._pump_signals.mode)
    await c._maybe_run_fuse_advisor(None)
    return {"case": name, "verdict": c._fuse_advisor, "at": str(c._fuse_advisor_at), "asked": asked}


for case, (a, v, d, x) in CASES.items():
    print(json.dumps(asyncio.run(run(case, a, v, d, x)), sort_keys=True))
