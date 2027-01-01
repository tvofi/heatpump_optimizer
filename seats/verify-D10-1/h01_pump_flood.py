#!/usr/bin/env python3
"""D10-s1-01, independent. METRIC: WARNING+ records per N coordinator pump steps (_async_drive_pumps, not
circulation.command) while the switch call raises, at N=1,12,48, minus the one record the condition earns.
RUN (from the tree root): $HOME/venv-ci/bin/python3 $HOME/verify-D10-1/h01_pump_flood.py
EXPECTED warnings N at every N (linear, no spacing); 0 with the pump unavailable or answering."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import R, tail
import asyncio, logging, re, pathlib
from harness import FakeEntry, FakeHass, FakeState
import golden
from homeassistant.exceptions import HomeAssistantError
from custom_components.heatpump_optimizer import const as c
from custom_components.heatpump_optimizer.coordinator import HeatPumpOptimizerCoordinator as Co
class Tap(logging.Handler):
    def __init__(s): super().__init__(0); s.rows=[]
    def emit(s, r): s.rows.append((r.levelno, r.name.rsplit(".",1)[-1], r.getMessage()))
async def run(n, state, fail, vanish=False):
    cfg = dict(golden.coordinator_scenarios()["coord_dhw"]); cfg[c.CONF_VVC_PUMP_ENTITY]="switch.vvc"
    hass = FakeHass({"weather.home": FakeState("sunny", attributes={"temperature":1.0}), "switch.vvc": FakeState(state)})
    sent=[0]
    async def call(domain, service, data=None, blocking=False, **k):
        sent[0]+=1
        if fail: raise HomeAssistantError("device did not answer")
    hass.services.async_call = call
    co = Co(hass, FakeEntry(data=cfg))
    t=Tap(); lg=logging.getLogger("custom_components.heatpump_optimizer"); lg.addHandler(t); lg.setLevel(10); lg.propagate=False
    try:
        for _ in range(n): await co._async_drive_pumps()
    finally: lg.removeHandler(t)
    w=[r for r in t.rows if r[0]>=30]
    return sent[0], len(w), sorted({r[2] for r in w})
for n in (1,12,48):
    s,w,tx=asyncio.run(run(n,"off",True)); R(f"warnings_n{n}",w,f"records (calls {s}, texts {len(tx)}) {tx}")
    R(f"excess_n{n}", w-1, "records")
s,w,_=asyncio.run(run(48,"unavailable",True)); R("warnings_pump_unavailable_48",w,f"records (calls {s})")
s,w,_=asyncio.run(run(48,"off",False)); R("warnings_pump_answers_48",w,f"records (calls {s})")
P=pathlib.Path("custom_components/heatpump_optimizer")
n=0
for f in ("circulation","pump_arbiter","supply_hold"):
    for i,l in enumerate((P/f"{f}.py").read_text().splitlines(),1):
        if re.search(r"_LOGGER\.(warning|error|exception)\(",l): n+=1; print("seam",f"{f}.py:{i}",l.strip()[:90])
R("seam_rule_hits", n); tail()
