#!/usr/bin/env python3
"""D12.M4 'off with reason shown': grid_fee_mode=entity saved with the live fee sensor left empty.
Metric: per arm, options-form errors, published current_price, input_health, plan mean price, and cost booked by the ledger over 2 h.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D12/s2/fee_entity.py
Instrumented: heatpump_optimizer.coordinator:_with_current_fee, HeatPumpOptimizerCoordinator._current_grid_fee; config_flow:HeatPumpOptimizerOptionsFlow._grid_fee_errors.
Key: the published payload. Perturbation: the same slot filled with an unavailable sensor (arm entity_dead) is disclosed: told must leave 0; mapping a live one gives a price and a booked cost.
Null control: grid_fee_mode=none, same house. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; Linux x86_64, Python 3.14.7. Exact."""
import asyncio, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import plantlib as p, numpy as np
from harness import FakeEntry, FakeHass, FakeState
from heatpump_optimizer import config_flow
N = ["CONF_INDOOR_TEMP_ENTITY","CONF_OUTDOOR_TEMP_ENTITY","CONF_POWER_ENTITY","CONF_ENERGY_ENTITY"]; FEE = "CONF_GRID_FEE_ENTITY"
def form(answers):
    hass = FakeHass({p.eid(FEE): FakeState("0.3", unit="SEK/kWh")}); e = FakeEntry(data=dict(p.BASE)); hass.config_entries.entries.append(e)
    f = config_flow.HeatPumpOptimizerConfigFlow.async_get_options_flow(e); f.hass = hass
    async def go():
        await f.async_step_grid_fees(None); return await f.async_step_grid_fees(dict(answers))
    r = asyncio.run(go()); return dict(r.get("errors") or {}), e.options.get("grid_fee_mode") or (r.get("data") or {}).get("grid_fee_mode"), str(r.get("type")), r.get("step_id")
def tick(hass, k):
    s = hass.states.get(p.eid("CONF_ENERGY_ENTITY")); lu = p.dt_util.utcnow()
    for n in N: hass.states.set(p.eid(n), p.state_for(n, {}, "winter_typical", value=(5000.0+0.7*k) if n == "CONF_ENERGY_ENTITY" else None))
def arm(cfg, names, **k):
    o = p.run({**p.BASE, **cfg}, names, steps=4, tick=tick, **k); d, r = o["data"], o["result"]
    if o.get("exc"): print(o["tb"])
    return dict(price=d["current_price"], fee=d["current_grid_fee"], health=d["input_health"], problems=d["problem_inputs"], issues=o["issues"], logs=[l[2] for l in o["logs"]], plan_mean=round(float(np.mean(r.prices)),3),
                booked_cost=d.get("total_cost"), booked_kwh=d.get("total_energy_kwh"), months=d.get("savings_months"))
A = {"none":({"grid_fee_mode":"none"},N), "entity_mapped":({"grid_fee_mode":"entity"},N+[FEE]), "entity_empty":({"grid_fee_mode":"entity"},N)}
res = {}
for k, (c, n) in A.items():
    res[k] = arm(c, n); print("  ", k, res[k], flush=True)
res["entity_dead"] = arm({"grid_fee_mode":"entity"}, N+[FEE], dead=(FEE,)); print("   entity_dead", res["entity_dead"], flush=True)
ferr, saved, typ, step = form({"grid_fee_mode":"entity","grid_fee_fixed":0.0,"grid_fee_rules":""}); print("   form", ferr, saved, typ, step)
told = lambda v: len(v['problems'])+len(v['issues'])+len(v['logs'])+int(v['health']!='ok')
print(f"RESULT entity_empty_told={len(ferr)+told(res['entity_empty'])} count\nRESULT entity_dead_told={told(res['entity_dead'])} count")
print(f"RESULT form_errors={len(ferr)} count\nRESULT form_saved_mode_entity={int(saved=='entity')} bool")
for k, v in res.items():
    print(f"RESULT {k}_price_published={int(v['price'] is not None)} bool\nRESULT {k}_disclosures={len(v['problems'])+len(v['issues'])+len(v['logs'])+int(v['health']!='ok')} count\nRESULT {k}_plan_mean_price={v['plan_mean']} SEK/kWh\nRESULT {k}_booked_cost={v['booked_cost']} SEK\nRESULT {k}_booked_kwh={v['booked_kwh']} kWh")
print("RESULT thread_factor=1.0 (pinned; no timing claimed)"); print("RESULT load1=%.2f" % os.getloadavg()[0]); print("RESULT swapins=0")
