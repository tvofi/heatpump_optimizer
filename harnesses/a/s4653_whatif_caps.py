"""Sibling of #4653/#3: the what-if solve does not carry the fuse-guard or capacity-curve ceiling the live solve
carries. Args: 'capacity' (capacity curve instead of fuse guard), 'null' (both off). Ask = the target already in
force, on the card path and on the background (price tile) path. Exit 1 when a no-change ask reports a delta."""
import os, asyncio, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from coordkit import solve_coord, cm
from harness import with_config

async def main(arm):
    c = solve_coord()
    if arm == "fuse":
        with_config(c, {"main_fuse_amperes": 10.0, "fuse_guard_enabled": True, "main_fuse_phases": 1})
    if arm == "capacity":
        with_config(c, {"capacity_curve_enabled": True})
        c._learned.capacity_envelope = {-2: [6.0, 100]}   # -6..-3 C bucket: 6 kW heat delivered
    await c.async_run_optimization()
    r = c._optimization_result
    cur = c._opt_config.target_temp
    rec = c._solve_record(cm.plan_step_start(cm.dt_util.now()), c._forecast_arrays(cm.dt_util.now()))
    caps = rec.inputs.limits.power_caps_extra
    print(arm, "live ceiling kW", None if caps is None else (round(float(caps.min()), 2), round(float(caps.max()), 2)),
          "published max kW", round(float(max(r.power_schedule)), 2), "cost", round(r.predicted_cost, 2))
    worst = 0.0
    for label, kw in (("card", {}), ("price tile", {"limited": False, "base": rec})):
        cm.whatif.state_for(c).last_at = None
        p = await c.async_simulate({"target_temp": cur}, **kw)
        print(f"  {label}: baseline {p.get('baseline_cost')} simulated {p.get('simulated_cost')} delta {p.get('cost_delta')} peak_kw {p.get('projected_peak_kw')} {p.get('error') or ''}")
        worst = max(worst, abs(p.get("cost_delta") or 0.0))
    return 1 if worst > 0.05 else 0

arm = "null" if "null" in sys.argv else "capacity" if "capacity" in sys.argv else "fuse"
sys.exit(asyncio.run(main(arm)))
