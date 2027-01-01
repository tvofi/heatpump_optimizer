#!/usr/bin/env python3
"""verify-D6-2, D6-s6-01 and D6-s6-02 (own harness). Metric: per sentence, the production value beside the figure the text states.
Run from the tree root: PYTHONPATH=tests/hastub python3 $HOME/verify-D6-2/v_s6_docs_de.py   Expected: REPORT.md."""
import os
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(v, "1")
import asyncio, inspect, json, sys
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as N
sys.path[:0] = [".", "custom_components", "tests"]
import harness  # noqa
from harness import FakeEntry, FakeHass, FakeState
from heatpump_optimizer import away, const as c, fuse_advisor as fa, legionella as lg, mixing_valve as mv, setup_check as sc, snapshots as sn, sysid, thermal_model as tm
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as HC
T0 = datetime(2026, 2, 1, 6, tzinfo=timezone.utc)
# (1) 704-710 "the cycle ends, says so and stays due"
for st in (True, False):
    g = N(_has_probe=lambda: True, attempt_stalled=st, _params=lambda: N(dhw_legionella_interval_days=7.0))
    print(f"s6-01.1 retry after stalled={st}: {lg.LegionellaGuard._retry_hours(g)} h (text: due at once / a day later)")
# (2) 1473-1505 the fit
src = inspect.getsource(sysid.SystemIdentification._finish)
print("s6-01.2 production arms:", [l.strip()[:120] for l in inspect.getsource(sysid).splitlines() if ".arm(" in l], "| prior sd kW in the slab fit", sysid.SLAB_INTERCEPT_PRIOR_SD_KW, "(text 0.5)")
for mass, xfer in ((None, None), (0.0, 0.4), (0.01, 50.0)):
    p = tm.ThermalParameters() if mass is None else tm.ThermalParameters(slab_thermal_mass=mass, slab_heat_transfer=xfer)
    e = sysid.SystemIdentification(sysid.SysIdConfig()); print("   plant", mass, xfer, "identifiable", sysid.slab_mode_identifiability(p)[0], "arm accepted", bool(e.arm(T0, plant=p)))
print("   _finish chooses identify_slab when a pair is declared:", "identify_slab" in src, "_slab_pair" in src)
# (3) 1583 snapshot bias
print("s6-01.3 snapshots module names Cusum:", "cusum" in inspect.getsource(sn).lower(), "| trip after", sn.BIAS_TRIP_DAYS, "days")
# one mild-bias signal against one huge: a CUSUM trips sooner on the huge, a day counter does not
def days(b):
    r = sn.SnapshotRing()
    for d in range(40):
        r.observe_bias(T0 + timedelta(days=d), b, True)
        if r.alarmed: return d + 1
print("   days to alarm at 0.6 / 2 / 10 K:", [days(b) for b in (0.6, 2.0, 10.0)])
# (4) 926 monthly
print("s6-01.4 fuse advisor interval:", fa.EVERY, "->", round(timedelta(days=30.4) / fa.EVERY, 1), "answers a month; verdict keyed by month")
# (5) 1112 cap
def lead(est):
    async def e(_t): return est
    last = 0
    for m in range(60, 60 * 30, 5):
        s = asyncio.run(away.resolve(away.AwayConfig(), now=T0, presence_raw=None, presence_attributes=None, return_raw=None, comfort_temp=21.0,
            estimate_recovery=e, override_active=True, override_return_time=T0 + timedelta(minutes=m)))
        if s.recovery_active: last = m / 60
    return round(last, 2)
print("s6-01.5 longest lead at estimates 5 / 23 / 24 h:", [lead(x) for x in (5.0, 23.0, 24.0)], "(text: capped at 24)")
# s6-02
de = json.load(open("custom_components/heatpump_optimizer/translations/de.json")); en = json.load(open("custom_components/heatpump_optimizer/translations/en.json"))
q = {s: [(v.state, v.value) for v in sc.building(sc.Evidence(c={}, entity={}, loss_answered=True, loss_scale=s))] for s in (0.3, 0.5, 1.0, 2.0, 3.0)}
print("s6-02.1", de["issues"]["setup_check_building"]["title"], q)
print("s6-02.2 throttling:", {m: mv.is_throttling(m) for m in mv.SELECTABLE_MODES})
for lang in ("sv", "fi", "nb", "da", "fr", "nl"):
    try: print("   title", lang, json.load(open(f"custom_components/heatpump_optimizer/translations/{lang}.json"))["issues"]["setup_check_building"]["title"])
    except FileNotFoundError: pass
gaps = {}
for t in (None, 18.0, 20.0, 22.0, 23.0):
    cfg = {"tibber_token": "x", "weather_entity": "weather.home", "indoor_temp_entity": "sensor.indoor", "max_temperature": 23.0, "mixing_valve_mode": "smart_write", "mixing_valve_write_entity": "number.valve"}
    if t is not None: cfg["mixing_valve_target"] = t
    h = FakeHass({"sensor.indoor": FakeState("21"), "number.valve": FakeState("10")}); e = FakeEntry(data=cfg); e.entry_id = f"v{t}"; co = HC(h, e)
    asyncio.run(co._command_valve_target()); w = [x[2]["value"] for x in h.services.calls if x[1] == "set_value"]
    gaps[t] = (w[-1] if w else None, co._mixing_valve_view()["valve_target_recommendation"]["target"])
print("s6-02.4 entered target -> (written, recommended):", gaps)
