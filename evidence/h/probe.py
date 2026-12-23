import ast,sys,json,pathlib,asyncio,time,types,os
sys.path[:0]=['tests','custom_components']
from harness import *
P=pathlib.Path('custom_components/heatpump_optimizer')
# 1 log (WARNING+) and raise inside one except handler, or log directly before raise in a block
hits=[]
def islog(s): return isinstance(s,ast.Expr) and isinstance(s.value,ast.Call) and isinstance(s.value.func,ast.Attribute) and s.value.func.attr in('warning','error','exception','critical') and '_LOGGER' in ast.unparse(s.value.func)
for f in sorted(P.rglob('*.py')):
    for n in ast.walk(ast.parse(f.read_text())):
        for fld in('body','orelse','finalbody'):
            b=getattr(n,fld,None)
            if isinstance(b,list):
                for i,s in enumerate(b):
                    if islog(s) and any(isinstance(x,ast.Raise) or 'raise_' in ast.unparse(x)[:60] for x in b[i+1:]): hits.append(f'{f.name}:{s.lineno}')
print('LOG_THEN_RAISE',hits)
# 2 texts
for L in ['strings.json']+[f'translations/{x}.json' for x in('en','sv','da','de','fi','nb')]:
    d=json.loads((P/L).read_text()); print(L, d['issues']['accuracy_drift_rolled_back']['description'][170:400].replace('\n',' '),'|',d['services']['apply_topology']['fields']['layout']['description'][-70:])
# 3 finite
from heatpump_optimizer import debugger, services as S
import numpy as np, enum
for n,v in {'np32':{'a':np.float32('nan')},'np64':{'a':np.float64('inf')},'arr':{'a':np.array([1.,np.nan])},'set':{'a':{1.5,float('inf')}},'bool':{'a':True,'n':3},'nankey':{float('nan'):1}}.items():
    try: print('DUMPS',n,debugger._dumps(v))
    except Exception as e: print('DUMPS',n,type(e).__name__,e)
big={'rows':[{f'k{i}':float(i) for i in range(20)} for _ in range(5000)]}
t=time.perf_counter(); json.dumps(big,default=debugger._wire); a=time.perf_counter(); debugger._dumps(big); print(f'COST 100k floats before={a-t:.3f}s after={time.perf_counter()-a:.3f}s')
# 4 topology
base={'two_zone_mode':'on','lower_floor_temp_entity':'sensor.l','mixing_valve_mode':'manual','wood_tank_top_entity':'sensor.w'}
def run(data,opts,call):
    e=types.SimpleNamespace(data=data,options=dict(opts),entry_id='e'); w=[]
    h=types.SimpleNamespace(config_entries=types.SimpleNamespace(async_update_entry=lambda x,options:w.append(options)))
    o=S._loaded_entries; S._loaded_entries=lambda *a,**k:[e]
    try: r=asyncio.run(S.handle_apply_topology(h,types.SimpleNamespace(data=S.SERVICE_SCHEMA_APPLY_TOPOLOGY(call))))
    except Exception as x: return f'{type(x).__name__}:{getattr(x,"translation_key",x)}'
    finally: S._loaded_entries=o
    return r,w
W={**base,'wood_furnace_enabled':True}
for n,a in {'positions only':(W,{},{'positions':{sorted(S.topology.POSITION_PLACES)[0]:[1,2]}}),
 'empty':(W,{},{}),'dhw on no volume':({**base,'dhw_enabled':False},{},{'dhw':True}),
 'dhw on has volume':({**base,'dhw_enabled':False,'dhw_tank_volume':300},{},{'dhw':True}),
 'layout None':(W,{},{'layout':None}),'both off':(W,{'topology_layout':'two_tank_4way'},{'dhw':False,'wood':False}),
 'stored invalid+dhw':({**base,'wood_furnace_enabled':False},{'topology_layout':'two_tank_4way'},{'dhw':True}),
 'named same as before':(W,{},{'layout':'two_tank_4way'}),
 'exchanger+dhw off':(W,{},{'dhw':False,'dhw_exchanger':sorted(map(str,['coil']))[0]})}.items(): print('TOPO',n,'->',run(*a))
