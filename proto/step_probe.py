"""What one cycle's write half sends when a step begins during it (D16-s2-01).

    python3 step_probe.py <root> [off] [experiment]

The plan's step 0 and step 1 differ in displace (2, 9), valve target (20, 18) and frequency (40, 60 Hz,
read off the running action). The action is cut at minute 14 and the write half runs from there. ``cross``
is where the clock passes minute 15: ``never`` (null), ``before`` the write half (the solve's own tail),
``call N``, while the device takes the cycle's N-th service call, or ``arm N``, while the N-th off-restore
record is saved. A write is stale when it is sent in step 1 with step 0's value. After the cycle the minute
tick runs from minute 16 on, and ``right_at`` is the minute each output first carries step 1's value.
"""
import asyncio, json, os, sys
from datetime import timedelta
from types import SimpleNamespace
root = os.path.abspath(sys.argv[1]); sys.path[:0] = [root + "/tests/hastub", root + "/tests", root + "/custom_components"]; os.chdir(root)
import plants as P
from dataclasses import replace
from harness import FakeEntry
from heatpump_optimizer import off_restore, pump_arbiter as pa
from heatpump_optimizer.optimizer import HeatPumpOptimizer

OFF = "off" in sys.argv[2:]  # step 1 stops the pump: the supply switch must follow
T0, dt = P._R11AR_T0, P._r11ar_dt
OLD = {"mqtt:ecl110/displace/set": 2.0, "mqtt:ecl110/command": 2.0, "number.offset": 2.0, "number.valve": 20.0, "number.freq": 40.0}
NEW = {"mqtt:ecl110/displace/set": 9.0, "mqtt:ecl110/command": 9.0, "number.offset": 9.0, "number.valve": 18.0, "number.freq": 60.0}
real_arm = off_restore.async_arm


def value(data):
    v = data.get("value", data.get("payload"))
    if isinstance(v, str) and v.startswith("{"):
        v = json.loads(v)["command"]["displace"]
    return float(v) if v is not None else None


async def run(cross):
    hass, cfg = P._r11ar_hass(), P._r11ar_config()
    c = P._r11ar_coord(hass, FakeEntry(data=cfg, entry_id=f"step_{'_'.join(map(str, cross))}"))
    c._mode = P._R11AR_AUTO
    plan = replace(P._r11ar_plan("ssss"), displace_schedule=[2.0, 9.0, 9.0, 9.0], heat_pump_on_schedule=[True, not OFF, not OFF, not OFF], power_schedule=[1.5] + [0.0 if OFF else 1.5] * 3,
                            valve_target_schedule=[20.0, 18.0, 18.0, 18.0])
    c._freq_map.recommend = lambda *_a, **_k: 40.0 if (c._current_action or {}).get("displace_value") == 2.0 else 60.0
    clock = {"calls": 0, "arms": 0}
    sent, inner = [], hass.services.async_call

    async def call(domain, service, data=None, **kw):
        sent.append((dt.now(), P._r11ar_key(data), {"turn_on": 1.0, "turn_off": 0.0}.get(service, value(data or {}))))
        out = await inner(domain, service, data, **kw)
        clock["calls"] += 1
        if cross == ("call", clock["calls"]):
            dt.freeze(T0 + timedelta(minutes=15, seconds=1))
        return out

    async def arm(*a, **k):
        clock["arms"] += 1
        if cross == ("arm", clock["arms"]):
            dt.freeze(T0 + timedelta(minutes=15, seconds=1))
        return await real_arm(*a, **k)

    hass.services.async_call, off_restore.async_arm = call, arm
    try:
        dt.freeze(T0 + timedelta(minutes=14, seconds=50))
        if hasattr(c, '_pipeline'):
            c._pipeline.hub.commit(plan, SimpleNamespace(as_dict=dict), dt.now())
        else:
            c._optimization_result, c._last_optimization = plan, dt.now()
        c._cut_action(HeatPumpOptimizer(c._thermal_model, c._ctx._opt_config))
        if 'experiment' in sys.argv[2:]:  # its override is not the plan's: no step may be cut over it
            from heatpump_optimizer import boost
            boost.adopt_plan(c, {**c._current_action, 'mode': 'system_identification'})
        if cross == ("before",):
            dt.freeze(T0 + timedelta(minutes=15, seconds=1))
        if hasattr(c, "_actuate_plan"):
            await c._actuate_plan()
        else:
            c._overlay_boost()
            await c._apply_action()
            async with pa.state_for(c).tail_lock:
                await pa.state_for(c).run_tail(c._async_step_tail)
        cycle = list(sent)
        P._r11ar_settle(hass)
        held = pa.state_for(c)
        for minute in range(16, 30):
            dt.freeze(T0 + timedelta(minutes=minute, seconds=1))
            await pa.supply_tick(held, held.wiring)
            P._r11ar_settle(hass)
    finally:
        off_restore.async_arm = real_arm
    step1 = T0 + timedelta(minutes=15)
    stale = [k for at, k, v in cycle if at >= step1 and k in OLD and v == OLD[k]]
    outs = sorted({k for _at, k, _v in sent if k in NEW})
    right = {k.split(":")[-1]: next((round((at - T0).total_seconds() / 60) for at, q, v in sent if q == k and v == NEW[k]), None) for k in outs}
    if OFF:
        right["switch.hp off"] = next((round((at - T0).total_seconds() / 60) for at, q, v in sent if q == "switch.hp" and v == 0.0), None)
    return {"cross": " ".join(map(str, cross)), "stale": len(stale), "which": stale, "right_at": right,
            "cycle_calls": len(cycle), "arms": clock["arms"], "calls_total": len(sent)}


async def main():
    null = await run(("never",))
    print(json.dumps(null))
    print(json.dumps(await run(("before",))))
    worst = {"call": 0, "arm": 0}
    for kind, n in (("call", null["cycle_calls"]), ("arm", null["arms"])):
        for i in range(1, n + 1):
            r = await run((kind, i))
            worst[kind] = max(worst[kind], r["stale"])
            print(json.dumps(r))
    print(json.dumps({"root": os.path.basename(root), "worst": worst}))
asyncio.run(main())
