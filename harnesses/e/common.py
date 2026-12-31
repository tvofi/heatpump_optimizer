import asyncio, sys, logging
sys.path[:0] = [__file__.rpartition("/")[0] or "."]
from coordkit import solve_coord, FakeState, cm, dt_util
logging.disable(logging.CRITICAL)
READ = cm.HeatPumpOptimizerCoordinator._update_current_state

def make(states=None, config=None):
    c = solve_coord()
    for k, v in (states or {}).items():
        c.hass.states.set(k, v)
    if config:
        from harness import with_config
        with_config(c, config)
    c.__dict__.pop("_update_current_state", None)  # the builder stubs it; drive the real one
    return c

def run(c):
    async def go():
        await c._update_current_state()
        await c.async_run_optimization()
        return c._optimization_result
    return asyncio.run(go())

def kwh(r):
    return round(float(sum(r.power_schedule)) * 0.25, 2), round(float(sum(getattr(r, "dhw_power_schedule", []) or [0])) * 0.25, 2)
