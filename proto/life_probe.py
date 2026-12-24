"""What one solve leaves behind when it does not end well; the same line on the base and on the pipeline is the check.

    python3 life_probe.py <root>

Per case: the answer, plan adopted, failure count, the step the action was cut for, the gate free, solves started.
"""
import asyncio, json, os, sys, unittest.mock as mock
from datetime import timedelta
root = os.path.abspath(sys.argv[1]); sys.path[:0] = [root + "/tests/hastub", root + "/tests", root + "/custom_components"]; os.chdir(root)
import plants as P
from homeassistant.util import dt
from heatpump_optimizer import coordinator as cm, pump_arbiter as pa, solve_gate
NOW = P._R9F13_NOW
PLAN = []


async def case(name):
    dt.freeze(NOW)
    _h, _e, c = P._r9f13_make("life_" + name, {"dhw_enabled": True})
    n = [0]

    async def solve(hass, optimizer, inputs):
        n[0] += 1
        if name == "solver raises":
            raise RuntimeError("no plan")
        if name == "cancelled in the solve":
            asyncio.current_task().cancel()
            await asyncio.sleep(0)
        if not PLAN:
            PLAN.append(await P._r9f13_inline(hass, optimizer, inputs))
        if name == "result two steps late":
            dt.freeze(NOW + timedelta(minutes=31))
        if name == "entry released in the solve":
            c._entry_released = True
        if name == "fixed mode in the solve":
            c._mode = "comfort"
        if name == "request in the solve" and n[0] == 1:
            await c.async_run_optimization()
        return PLAN[0]

    async def experiment(_prices):
        if name == "experiment raises after the commit":
            raise RuntimeError("experiment")
        if name == "cancelled after the commit":
            asyncio.current_task().cancel()
            await asyncio.sleep(0)
    c._run_system_identification = experiment
    with mock.patch.object(cm, "_await_optimize", solve):
        try:
            answer = await asyncio.ensure_future(c.async_run_optimization())
        except asyncio.CancelledError:
            answer = "cancelled"
    cut = pa.state_for(c).step_cut
    return {"case": name, "answer": answer, "plan": c._optimization_result is not None, "failures": c._solve_failures,
            "cut for": None if cut is None else round((cut - NOW).total_seconds() / 60), "mode": (c._current_action or {}).get("mode"),
            "gate free": not solve_gate.gate_for(c).solving, "solves": n[0]}


for k in ("plain", "solver raises", "result two steps late", "entry released in the solve", "fixed mode in the solve",
          "request in the solve", "cancelled in the solve", "experiment raises after the commit", "cancelled after the commit"):
    print(json.dumps(asyncio.run(case(k))), flush=True)
