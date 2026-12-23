"""Reviewer's probe, #4854. Metric: for each heat-curve kind, heat_curve.publish's answer and the set_value
calls a step-boundary republish of the SAME displace sends, after the entity dropped to unavailable while
off_restore.async_arm saved and then came back. Null: no drop. Control `raise`: the service call raises instead."""
import asyncio, sys
sys.path[:0] = ["tests", "custom_components"]
from harness import FakeEntry, FakeHass, FakeState
from heatpump_optimizer import heat_curve as hc, off_restore
from heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Coord
ENT = "number.curve"
def st(v, k): return FakeState(v, unit="°C" if k == "persistent" else "K", attributes={"step": .5, "min": 5. if k == "persistent" else -10., "max": 35. if k == "persistent" else 10.})
def run(kind, arm):
    hass = FakeHass(); start = "22" if kind == "persistent" else "0"
    hass.states.set(ENT, st(start, kind))
    cfg = {"tibber_token": "x", "weather_entity": "weather.home", "heat_curve_displace_entity": ENT}
    if kind == "persistent": cfg["heat_curve_target_kind"] = "persistent"
    c = Coord(hass, FakeEntry(data=cfg, entry_id=f"p_{kind}_{arm}"))
    real, answers, rp = off_restore.async_arm, [], hc.publish
    async def arm_(*a, **k):
        r = await real(*a, **k)
        if arm == "drop" and a[3] == hc.CONSUMER: hass.states.set(ENT, st("unavailable", kind))
        return r
    async def pub(*a, **k):
        r = await rp(*a, **k); answers.append(r); return r
    rw = hc.write_setpoint
    async def boom(*a, **k): raise RuntimeError("refused")
    hc.publish = pub; off_restore.async_arm = arm_
    if arm == "raise": hc.write_setpoint = boom
    def sent(): return [x for x in map(str, hass.services.calls) if "set_value" in x]
    try:
        asyncio.run(c.async_publish_ecl110_command(2.0, True))
        off_restore.async_arm = real; hc.write_setpoint = rw
        n = len(sent())
        if arm != "null": hass.states.set(ENT, st(start, kind))
        else: hass.states.set(ENT, st("24" if kind == "persistent" else "2", kind))
        asyncio.run(c.async_publish_ecl110_command(2.0, True, boundary=True))
    finally: hc.publish = rp; off_restore.async_arm = real; hc.write_setpoint = rw
    print(f"RESULT {kind} {arm}: publish_answers={answers} first_sends={n} boundary_sends={len(sent())-n}")
for k in ("offset", "persistent"):
    for a in ("null", "raise", "drop"): run(k, a)
