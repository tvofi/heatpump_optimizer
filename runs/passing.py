"""On the ported prototype: does ``SolveReadings.passing`` say that a standing limit of another automation is something ``lasting`` leaves out?
Run: PYTHONPATH=tests/hastub python3 passing.py REPO"""
import sys, logging
REPO=sys.argv[1]
sys.path[:0]=[f"{REPO}/{d}" for d in ("tests","tests/hastub","custom_components")]
logging.disable(logging.CRITICAL)
from harness import FakeState
from homeassistant.util import dt as dt_util
from plants import _R9F13_NOW as NOW, _r9f13_make as make
from heatpump_optimizer import coordinator as cm, manual_plan
import asyncio
from unittest import mock
from datetime import timedelta
for name,kw,pin in (("no limit",None,0),("limit 1.5 kW","1.5",0),("manual pins (control)",None,1)):
    dt_util.freeze(NOW); hass,_e,c=make("pass"+name,{"power_limit_entity":"input_number.limit","heat_pump_max_power":5.0})
    if kw: hass.states.set("input_number.limit",FakeState(kw,attributes={"unit_of_measurement":"kW"}))
    if pin:
        s={"start":(NOW+timedelta(hours=2)).isoformat(),"end":(NOW+timedelta(hours=5)).isoformat()}
        c._manual_override=manual_plan.build_override(dhw_slots=None,space_slots=[s],expires_at=NOW+timedelta(hours=12),now=NOW)
    rec=c._solve_record(cm.plan_step_start(NOW),c._forecast_arrays(NOW)); r=rec.readings; top=rec.params.max_electrical_power
    def cost(x):
        from dataclasses import replace
        from heatpump_optimizer import solve_record as sr
        from heatpump_optimizer.optimizer import SolveLimits
        lim=SolveLimits(**sr.limits_for(x,rec.config,rec.params,cm.plan_step_start(NOW),len(rec.horizon.prices),{}))
        p=cm.HeatPumpOptimizer(cm.ThermalModel(rec.params),rec.config).optimize(inputs=replace(rec.inputs,limits=lim)); return p.predicted_cost
    print(f"PASSING {name}: passing {r.passing(top)}; plan's cost {cost(r):.2f}, without what ends today {cost(r.lasting()):.2f}",flush=True)
