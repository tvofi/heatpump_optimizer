"""P1: climate.set_temperature passes nan into target, comfort learner and stored options. usage: r_target.py [VALUE=nan]."""
# Run from the repository root with PYTHONPATH=tests/hastub:tests:custom_components (common.py and coordkit.py beside it).
# Exit 1: the fault shows. Control (exit 0): r_target.py 21.5
import sys, asyncio, math; sys.path[:0]=[__file__.rpartition("/")[0] or "."]
from common import *
import solve_state
v=float(sys.argv[1]) if len(sys.argv)>1 else float("nan")
c = make(config={"comfort_learning_enabled":True})
L=c._comfort_learner
async def go():
    await READ(c)
    c._current_action={"setpoint":21.0}
    try:
        await c.async_set_target_temperature(v, override=True)
    except Exception as e:
        print("refused:",type(e).__name__, e); return
    for t in list(asyncio.all_tasks()):
        if t is not asyncio.current_task(): t.cancel()
asyncio.run(go())
saved=c.entry.options.get("target_temperature")
w=c._comfort_learner.learned_weight
cw=c._ctx._opt_config.comfort_weight
nul=cm
print(f"value={v}: live_target={c._ctx._opt_config.target_temp} stored={saved} evidence={L.evidence} learned_weight={w} solver_comfort_weight={cw}")
r=run(c)
print("  next plan:", None if r is None else (r.status, kwh(r), float(min(r.room_temp_trajectory))))
sys.exit(1 if not (math.isfinite(L.evidence) and math.isfinite(w) and math.isfinite(cw) and math.isfinite(c._ctx._opt_config.target_temp)) else 0)
