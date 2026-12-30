"""Reviewer's harness: every way a disinfection can end, per house, on the tree in cwd.
Run from a checkout: PYTHONPATH=tests/hastub:tests python3 endings.py"""
import asyncio, sys, os
sys.path[:0] = [os.path.join(os.getcwd(), "tests"), os.path.join(os.getcwd(), "tests/hastub")]
from datetime import datetime, timedelta, timezone
from harness import FakeHass
import homeassistant.util.dt as dt
from heatpump_optimizer import legionella as L, disinfection as D
from heatpump_optimizer.thermal_model import ThermalParameters
T0 = datetime(2026, 1, 12, 12, 0, tzinfo=timezone.utc)
PIPED = dict(dhw_combi_tank_enabled=True, buffer_tank_volume=300.0, mixing_valve_mode="manual", two_zone_enabled=True)
HOUSES = {
 "direct-slab combi": {**PIPED, "topology_layout_override": "valve_upper_direct_slab"},
 "combi, no direct slab": {**PIPED, "topology_layout_override": "single_tank_valve"},
 "direct slab, own tank": {**PIPED, "topology_layout_override": "valve_upper_direct_slab", "dhw_combi_tank_enabled": False},
 "radiators, own tank": {},
}
class Rig:
    def __init__(s, house, shown=True, probe=True, sw=None, **kw):
        s.hass = FakeHass(); s.action = {}; s.why = None; s.shown = shown
        s.p = ThermalParameters(**{**dict(dhw_enabled=True, dhw_legionella_enabled=True, dhw_legionella_temp=60.0,
              dhw_setpoint=52.0, dhw_legionella_interval_days=7), **HOUSES[house], **kw})
        s.cfg = {"dhw_temp_entity": "sensor.tank"} if probe else {}
        s.g = L.LegionellaGuard(s.hass, "e", lambda: s.p, s.cfg,
              action=lambda: {**s.action, "plan_start": None, "cycle_shown": s.shown},
              disinfect=D.DisinfectionSwitch(s.cfg, lambda *a, **k: None, lambda e: None),
              dhw_blocked=lambda: False, interrupted=lambda t: s.why, read_tank=lambda: None)
        s.g.sensor_step.observe(50.1)
        # last confirmed 7 days before T0: due now
        s.g.last_cycle = T0 - timedelta(days=7)
    def at(s, h, temp, cmd=True):
        dt.freeze(T0 + timedelta(hours=h)); s.action = {"dhw_reason": L.REASON_LEGIONELLA if cmd else "idle"}
        asyncio.run(s.g.async_track_cycle(temp))
    def out(s):
        k = [i[2]["translation_key"] for i in getattr(s.hass, "issues", []) if i[1] == "dhw_legionella_unreachable"]
        due = s.g.due_in_hours()
        return (k[-1].replace("dhw_legionella_unreachable", "~") if k else None), due
def unshown(h):
    r = Rig(h, shown=False); r.at(0, 45.); r.at(.5, 49.); r.at(.75, 49., False); return r
def moved_disabled_midway(h):      # plan moves on, held boost lost its probe duty: not shown -> commanded only
    r = Rig(h); r.at(0, 45.); r.at(.25, 48.); r.p.dhw_enabled = False; r.at(.5, 48., False); r.p.dhw_enabled = True; return r
def cut_off(h):
    r = Rig(h); r.at(0, 45.); r.at(.25, 48.); r.why = "cut_off"; r.at(.5, 48.); r.why = None; return r
def stalled(h):
    r = Rig(h); r.at(0, 45.); r.at(.5, 50.9); r.at(1.75, 50.9); r.at(2.75, 50.9); r.at(4, 50.9); return r
def bound(h):                       # still warming at the time bound
    r = Rig(h); n = int(L.DHW_LEGIONELLA_BOOST_MAX_HOURS * 2)
    for i in range(n + 1): r.at(i / 2, 45. + 13.0 * i / n)
    return r
def hot_not_credited(h):            # store reached 60, hold not credited (free disinfection's hold too short)
    r = Rig(h); r.cfg["dhw_free_disinfection_enabled"] = True; r.shown = False
    r.at(0, 45.); r.at(.5, 60.2); r.at(.75, 60.2, False); return r
def silent_probe(h):
    r = Rig(h, shown=False); r.at(0, None); r.at(.5, None); r.at(.75, None, False); return r
def programme_off(h):
    r = Rig(h); r.at(0, 45.); r.g.cycle.programme_was_on = True; r.g.cycle.programme_went_off = True
    for x in (.5, 1.75, 2.75, 4): r.at(x, 49.)
    return r
def outlet50(h):
    r = Rig(h, pump_max_outlet_c=50.0); r.at(0, 45.)
    for x in (.5, 1.75, 2.75, 4): r.at(x, 50.)
    return r
def credited(h):
    r = Rig(h); r.at(0, 45.); dt.freeze(T0 + timedelta(hours=1)); asyncio.run(r.g.async_track(60.2)); r.at(1., 60.2); return r
for h in HOUSES:
    print("##", h, "direct_slab_fed =", Rig(h).p.slab_fed_direct, "combi =", Rig(h).p.dhw_store.combi)
    for f in (unshown, moved_disabled_midway, cut_off, stalled, bound, hot_not_credited, silent_probe, programme_off, outlet50, credited):
        try: k, due = f(h).out(); print(f"  {f.__name__:22s} notice={str(k):22s} due again in {due} h")
        except Exception as e: print(f"  {f.__name__:22s} raised {type(e).__name__}: {e}")
