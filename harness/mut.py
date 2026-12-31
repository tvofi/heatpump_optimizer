"""mut.py <tag>: one planted fault in a tree of its own at 916d001f88, one test script, exit status and failed lines"""
import subprocess,sys,os,time,re
HEAD='916d001f883c750203efa0544b2308fc3037f07e';C='custom_components/heatpump_optimizer/';R=os.path.expanduser('~')
M={
'null':('guard_pins',[]),
'list_slot':('guard_pins',[('coordinator.py','self.hass.states.get(eid) if isinstance(eid := ctx._config.get(key), str) else None for key in LIVE_KEYS','self.hass.states.get(ctx._config.get(key) or "") for key in LIVE_KEYS')]),
'no_softplus':('guard_pins',[('optimizer.py','DESCENT_HINGE_KW if descent else None','None')]),
'hold_tol_1K':('guard_pins',[('dhw_charges.py','left <= least_short + SHORTFALL_K','left <= least_short + 1.0')]),
'hold_adds_up':('guard_pins',[('dhw_charges.py','np.minimum(least_short, left)','left')]),
'target_user':('guard_pins',[('published_plan.py','float(params.dhw_tank_setpoint)','float(params.dhw_setpoint)')]),
'settled_no_bend':('guard_pins',[('valve_store.py','bent(u, max(w - n, 0.1), c.bend) for u, w, n, c in zip(ua, water, node, circuits)','u for u, w, n, c in zip(ua, water, node, circuits)')]),
'rating_cap':('guard_pins',[('thermal_model.py','store.rating_max_temp - temp)','store.rating_max_temp + 5.0 - temp)')]),
'step_limit':('guard_pins',[('thermal_model.py','else (target, params.dhw_hard_max_temp)','else (target, 99.0)')]),
'night_clamp':('guard_pins',[('sysid.py','hold = max(q_hold, 0.0)','hold = q_hold')]),
'live_probes':('guard_pins',[('coordinator.py','tp.one_store, tp.combi_read_lower_probe))','tp.one_store, True))')]),
'away_solve':('features_dhw',[('coordinator.py','**dhw_bands}','}')]),
'hold_old_tol':('features_model',[('dhw_charges.py','left <= least_short + SHORTFALL_K','left <= least_short + 1e-3')]),
'no_softplus_plan':('features_plan',[('optimizer.py','DESCENT_HINGE_KW if descent else None','None')]),
}
tag=sys.argv[1];script,subs=M[tag];d=f'{R}/mut_{tag}'
subprocess.run(['git','-C','REPO','worktree','add','-q','--detach',d,HEAD],check=True)
n=0
for f,a,b in subs:
    s=open(d+'/'+C+f).read();k=s.count(a);n+=k
    if not k:open(f'{R}/d/m_{tag}.rc','w').write(f'{tag} NOT PLANTED {f}\n');open(f'{R}/done-m_{tag}','w');sys.exit()
    open(d+'/'+C+f,'w').write(s.replace(a,b))
t=time.time();p=subprocess.run([sys.executable,f'tests/{script}.py'],cwd=d,env={**os.environ,'PYTHONPATH':'tests/hastub','OPENBLAS_NUM_THREADS':'1'},capture_output=True,text=True)
o=p.stdout+p.stderr;open(f'{R}/d/m_{tag}.log','w').write(o)
bad=[l[:230] for l in o.splitlines() if re.match(r'\s*(FAIL|BAD|not ok)',l)]
open(f'{R}/d/m_{tag}.rc','w').write(f'{tag} | {script} | sites {n} | rc={p.returncode} | {time.time()-t:.0f}s | failed {len(bad)}\n'+''.join('    '+b+'\n' for b in bad[:4])+('' if bad else '    '+o.strip().splitlines()[-1][:200]+'\n'))
open(f'{R}/done-m_{tag}','w')
