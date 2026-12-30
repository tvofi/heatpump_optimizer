import sys,subprocess,os,shutil
P='custom_components/heatpump_optimizer/'
M={1:('thermal_model.py','d_temp = (heat_in_kw - draw - store.ua_kw_per_c * (temp - ambient_temp)) / capacity',
      'd_temp = (min(heat_in_kw, max(0.0, store.rating_max_temp - temp) * capacity / max(dt_hours, 1e-6)) - draw - store.ua_kw_per_c * (temp - ambient_temp)) / capacity'),
 2:('coordinator.py','**dhw_bands},','},'),
 3:('coordinator.py','"dhw_ready_margin_c": self._immersion_dhw_margin(now),','"dhw_ready_margin_c": 0.0,'),
 4:('dhw_planner.py','self._dhw_extend_temps(base, slot, plan, outdoor_temps, draw_rates, dt, humidity)\n        repaired','pass\n        repaired'),
 5:('coordinator.py','        dhw_bands: dict[str, float | None] = {}\n',''),
 6:('zone_physics.py','first = int(changed[0]) if changed.size else len(space)','first = int(changed[0]) + 1 if changed.size else len(space)'),
 7:('optimizer.py','and space_pins is None\n            and dhw_pins is None\n','and space_pins is None\n            and dhw_pins is None\n            and not self.model.params.dhw_enabled\n')}
for n,(f,a,b) in M.items():
    d=os.path.expanduser(f'~/mut/{n}')
    subprocess.run(['git','worktree','add','-q','--detach',d,'HEAD'],check=True)
    for t in ('tests/features_dhw.py','tests/features_plan.py'): shutil.copy(t,f'{d}/{t}')
    p=f'{d}/{P}{f}'; s=open(p).read(); assert s.count(a)==1,(n,s.count(a)); open(p,'w').write(s.replace(a,b))
    print(n,'ok')
