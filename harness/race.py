"""A solve squeezed between the new state and the new health record of the same cycle."""
import sys,os,asyncio
S=os.path.abspath('.'); sys.path.insert(0,S); sys.argv=['x',os.environ['HOME']+'/v12']
import houses; from heatpump_optimizer import supply_hold,solve_gate,coordinator as K
import json,gather; from page import run,Ev; from test_v3 import RECORDS
print('solving modes',getattr(solve_gate,'SOLVING_MODES',None) or getattr(K,'SOLVING_MODES',None))
for n,e,r in(('mode_dhw_only','sensor.indoor','plan_cold'),('mode_heat_only_full','sensor.tank','plan_dhw')):
    c=houses.build(n); houses.answer(c,n,e,False); old=supply_hold.cycle_pass; hit=[]
    async def inside(*a,**k):
        if not hit: hit.append(1); await c.async_run_optimization()
        return await old(*a,**k)
    K.supply_hold.cycle_pass=inside
    with houses.frozen(): asyncio.run(houses.published(c))
    K.supply_hold.cycle_pass=old
    with houses.frozen(): t=json.loads(json.dumps(gather.gather(c,RECORDS,card='13.0.0').tree,default=str))
    x=run(Ev(t,'D'))[r]; print(n,'solve inside the cycle, sensor just died: hit',hit,'start',c._pipeline.hub.start,'page',x[0],x[1][0]['code'])
g=json.load(open(os.environ['HOME']+'/v12/dev/programme/rosters/wave-r13-groups.json')) if os.path.exists(os.environ['HOME']+'/v12/dev/programme/rosters/wave-r13-groups.json') else None
import subprocess
s=subprocess.run(['git','show','origin/main:dev/programme/rosters/wave-r13-groups.json'],capture_output=True,text=True).stdout
print('roster on main names R12-OWNER-COMBI-LAYERED:','R12-OWNER-COMBI-LAYERED' in s,'R13-HELP-PAGE:','R13-HELP-PAGE' in s,'| at ground:',g is not None)
import inspect
print(inspect.getsource(solve_gate.async_optimize_now))
