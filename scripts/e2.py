"""Scene E2: as E, with a plan step that books 2 kW: the heating set-point `_flow_target` asks for, the plan's own and in a boost."""
from plant import *
from heatpump_optimizer import pump_arbiter as pa
async def one(high):
    h = House(out=5.0, room=20.6); h.pump["number.flow"] = ("35", {"min": 20, "max": high, "step": 1}); await h.boot(); await h.go(35)
    pa._step_kw = lambda *a, **k: 2.0
    inp = h.c.arbiter_inputs(); return {"planned 2 kW step": pa._flow_target(inp, "space", h.now), "the same step under a boost": pa._flow_target(inp, "space", h.now, boosted=True)}
for high in (60, 100): print("RESULT E2", os.path.basename(os.getcwd()), "entity max", high, run(one(high)), flush=True)
