"""mutants3.py TREE OUT [names]: the reviewer's mutants of brc3's changed product lines, each alone in a copy of TREE (tests stepped past their crashes);
a mutant is killed where a FAIL line appears that the null does not have, or a script stops."""
import sys,os,shutil,subprocess,re,json
from concurrent.futures import ThreadPoolExecutor
T,O=sys.argv[1:3]; P='custom_components/heatpump_optimizer/'
M={
'null':None,
'stood':('zone_physics.py','return tank - buffer_loss_kw(p, tank) / buffer_capacity(p) * dt','return tank'),
'shift_node':('zone_physics.py','list(node if rooms is None else rooms)','list(node)'),
'lone_first_circuit':('zone_physics.py','driven = [x0, x1, *q_list] if plant.slabs_t else [x0, *q_list]','driven = [x0, x1, q_list[0], *[0.0 for _ in q_list[1:]]] if plant.slabs_t else [x0, q_list[0], *[0.0 for _ in q_list[1:]]]'),
'curve_no_series':('valve_store.py','c.ua if c.slab is None else c.ua * c.slab.transfer / (c.ua + c.slab.transfer))','c.ua)'),
'bent_direct':('valve_store.py','if not p.nzone_active and any(b for _, b, _ in circs):','if not p.nzone_active and not p.slab_fed_direct and any(b for _, b, _ in circs):'),
'ramp_share':('thermal_model.py',' and not p.dhw_charge_below\n','\n'),
'loop_stop':('pump_arbiter.py','        highs.append(stop_c)','        pass'),
'map_stop':('pump_arbiter.py','_space_limit_c(inp) or math.inf, math.inf if stop_c is None else stop_c)','_space_limit_c(inp) or math.inf)'),
'hold_stop':('pump_arbiter.py','ceiling = min(_heat_ceiling_c(inp.config), math.inf if stop_c is None else stop_c)','ceiling = _heat_ceiling_c(inp.config)'),
'cycle_limit':('legionella.py','float(params.buffer_max_temp) if params.one_store else None)','None)'),
'sysid_split':('sysid.py','np.array([e - b for e, b in zip(every, beside)], dtype=np.float64)','np.array(every, dtype=np.float64)'),
'pump_factor':('thermal_model.py','known = delivered_heat_kw(p, cops[:, None], by_step, factor=factors)','known = delivered_heat_kw(p, cops[:, None], by_step, factor=None)'),
'forget_type':('thermal_model.py','    if kind == const.COMBI_STORE_TANK_IN_TANK:\n        out.pop','    if True:\n        out.pop'),
'clamp_ext':('thermal_model.py','humidity, max(0.0, float(external_heat_kw)), source','humidity, float(external_heat_kw), source'),
'target_shown':('published_plan.py','float(params.dhw_tank_setpoint)','float(params.dhw_setpoint)'),
'no_cycle_named':('dhw_planner.py','schedule, legionella_due, legionella_hour, legionella_step = np.zeros_like(schedule), False, None, None','schedule = np.zeros_like(schedule)'),
}
SCRIPTS=os.environ.get('SCRIPTS','guard_pins physics_metamorphic').split(); os.makedirs(O,exist_ok=True)
def one(n):
    d=f'{O}/t-{n}'; shutil.rmtree(d,ignore_errors=True); shutil.copytree(T,d,ignore=shutil.ignore_patterns('.git','__pycache__','node_modules'),symlinks=True); shutil.copy(T+'/.git',d+'/.git')
    if M[n]:
        f,a,b=M[n]; s=open(d+'/'+P+f).read(); assert s.count(a)==1,(n,s.count(a)); open(d+'/'+P+f,'w').write(s.replace(a,b))
    r={}
    for t in SCRIPTS:
        q=subprocess.run([sys.executable,f'tests/{t}.py'],cwd=d,capture_output=True,text=True); o=q.stdout+q.stderr
        r[t]=(q.returncode,sorted(set(re.findall(r'^\s*FAIL\s+(.*)$',o,re.M))),o.strip().splitlines()[-1][:160])
    shutil.rmtree(d); json.dump(r,open(f'{O}/{n}-{"+".join(SCRIPTS)}.json','w'),indent=1); return n,r
names=sys.argv[3:] or list(M)
if 'null' not in names: names=['null']+names
with ThreadPoolExecutor(int(os.environ.get('J','2'))) as ex: R=dict(ex.map(one,names))
for n in names:
    new=[f'{t}: {x[:110]}' for t in SCRIPTS for x in R[n][t][1] if x not in R['null'][t][1]]+[f'{t}: STOPS {R[n][t][2]}' for t in SCRIPTS if 'Error' in R[n][t][2] and 'Error' not in R['null'][t][2]]
    print(f"{n:20s} {'KILLED' if new else 'SURVIVES' if n!='null' else 'null: '+str({t:(R[n][t][0],len(R[n][t][1])) for t in SCRIPTS})} {len(new)} {new[:2]}",flush=True)
