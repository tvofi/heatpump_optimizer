"""Control of the cure (cwd = the cured tree): steady_pair solves the capped side only when the cap can change it."""
import sys, asyncio
from types import SimpleNamespace as N
sys.path[:0] = ["tests/hastub", "custom_components"]
from heatpump_optimizer import whatif
job = (N(model=N(params=N(min_electrical_power=0.5))), None)
def solves(ask, dhw=(1.0, 0.0)):
    n = []
    async def solve(j): n.append(1); return N(power_schedule=[1.5, 2.0], dhw_power_schedule=list(dhw) if dhw else None)
    pair = asyncio.run(whatif.steady_pair(whatif.WhatIfState(), object(), lambda a: job, solve, ask))
    assert pair is not None; return len(n)
ok = True
for name, ask, dhw, want in [("cap above every step", {"power_cap_kw": 3.0}, (1.0, 0.0), 1), ("cap equal to the top step", {"power_cap_kw": 2.5}, (1.0, 0.0), 1),
    ("cap under space plus hot water", {"power_cap_kw": 2.4}, (1.0, 0.0), 2), ("no hot water channel", {"power_cap_kw": 2.0}, None, 1),
    ("cap under the lowest level", {"power_cap_kw": 0.4}, (1.0, 0.0), 2), ("cap and a degree", {"power_cap_kw": 3.0, "target_temp": 20.0}, (1.0, 0.0), 2),
    ("a degree", {"target_temp": 20.0}, (1.0, 0.0), 2)]:
    got = solves(ask, dhw); ok &= got == want; print("ok" if got == want else "FAIL", name, "solves", got, "want", want)
sys.exit(not ok)
