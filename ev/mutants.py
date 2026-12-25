import os,shutil,subprocess,sys,time,concurrent.futures as cf
H=os.path.expanduser('~'); S=H+'/rev'; C='custom_components/heatpump_optimizer/coordinator.py'; Y='custom_components/heatpump_optimizer/cycle_draw.py'
L=open(S+'/tests/features_inputs.py').read().split('\n')
i=next(k for k,l in enumerate(L) if l.startswith('R = Results'))
fast='\n'.join(L[:i+1]+['import asyncio','from types import SimpleNamespace']+L[6316:])
SI='coord._accuracy.draw, cycle_draw.mean_kw(coord, coord._measured_power), (split.space, split.dhw)'
def si(cond): return (C,SI,f'coord._accuracy.draw, coord._measured_power if ({cond}) else cycle_draw.mean_kw(coord, coord._measured_power), (split.space, split.dhw)')
RA="drawn = cycle_draw.mean_kw(self, self._measured_power)  # the interval's, not the instant's"
def ra(cond): return (C,RA,f'drawn = self._measured_power if ({cond}) else cycle_draw.mean_kw(self, self._measured_power)')
P='_ctx_of(coord)._thermal_params'; G='_ctx_of(coord)._config'; Q='_ctx_of(self)._config'
CL='self.closed = kw, self._mean_kw if heard and self._metered_s > 0.0 else kw'
M={
 'baseline':None,
 'slab_groups_reading':si(P+'.nzone_active'),
 'slab_groups_reading_planned_only':si('planned'),
 'slab_radiators_reading':si(G+'.slab_thermal_mass == 0.5'),
 'slab_buffer_reading':si(G+'.buffer_tank_volume == 300.0'),
 'slab_dhw_noprobe_reading':si(G+'.dhw_temp_entity is None and '+P+'.dhw_enabled and not '+G+'.dhw_temp_entity'),
 'settled_radiators_reading':ra(Q+'.slab_thermal_mass == 0.5'),
 'settled_buffer_reading':ra(Q+'.buffer_tank_volume == 300.0'),
 'settled_dhw_noprobe_reading':ra('_ctx_of(self)._thermal_params.dhw_enabled and not '+Q+'.dhw_temp_entity'),
 'settled_latched_reading':ra('self._immersion_active'),
 'settled_flag_reading':ra('self._pump_signals.electric_heat.resistive_heat'),
 'slab_element_unshared':(C,'shared=coord._immersion_active or signals.electric_heat.resistive_heat, space_served=split.served)','shared=False, space_served=split.served)'),
 'cooling_draw_taken':(C,'(split.space, split.dhw),\n        shared=','(split.space or 1.0, split.dhw),\n        shared='),
 'pin_close_or':(Y,CL,CL.replace('heard and','heard or')),
 'pin_heard_or':(Y,'kw is not None and kw == self._kw','kw is not None or kw == self._kw'),
 'pin_close_ge':(Y,CL,CL.replace('> 0.0','>= 0.0')),
 'pin_note_or':(Y,'self._kw is not None and self._at is not None','self._kw is not None or self._at is not None'),
 'pin_note_ge':(Y,'if held_s > 0.0:','if held_s >= 0.0:'),
 'pin_note_off':(Y,'if self._kw is not None and self._at is not None:','if False:'),
 'pin_held_off':(Y,'if held_s > 0.0:','if False:'),
 'pin_attach_off':(Y,'if draw.unsub is not None or not config.heat_pump_power_entity:','if False:'),
 'pin_detach_off':(Y,'    if draw.unsub is not None:\n        draw.unsub()','    if False:\n        draw.unsub()'),
 'pin_drawof_del':(Y,'return _DRAWS.get(coord) or _DRAWS.setdefault(coord, CycleDraw())','pass'),
 'pin_mean_del':(Y,'return mean if closing_kw == reading_kw else reading_kw','pass'),
}
def one(n):
    d=H+'/m/w_'+n; shutil.rmtree(d,ignore_errors=True)
    shutil.copytree(S,d,ignore=shutil.ignore_patterns('.git','__pycache__','dev','docs'))
    open(d+'/tests/fast_cd.py','w').write(fast)
    if M[n]:
        f,a,b=M[n]; t=open(d+'/'+f).read(); assert t.count(a)==1,(n,t.count(a)); open(d+'/'+f,'w').write(t.replace(a,b))
    t0=time.time(); e=dict(os.environ,PYTHONPATH='tests/hastub',OMP_NUM_THREADS='1',OPENBLAS_NUM_THREADS='1')
    r=subprocess.run([sys.executable,'tests/fast_cd.py'],cwd=d,env=e,capture_output=True,text=True,timeout=600)
    o=(r.stdout+r.stderr).split('\n'); shutil.rmtree(d)
    open(H+'/m/log.'+n,'w').write('\n'.join(o))
    bad=[l.strip()[:150] for l in o if 'FAIL' in l and 'CHECKS' not in l]
    return f'{n} rc={r.returncode} {time.time()-t0:.0f}s fails={len(bad)}\n'+''.join('    '+b+'\n' for b in bad[:4])+('' if bad or not r.returncode else '    '+' | '.join(o[-4:])[:300]+'\n')
want=sys.argv[1:] or list(M)
with cf.ThreadPoolExecutor(3) as x:
    for s in x.map(one,want): print(s,end='',flush=True)
