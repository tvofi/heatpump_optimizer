# reviewer's own: mean against closing reading per pump mode, on the block's rig; "Heating" is the positive control
import sys,os
src=open('tests/fast_cd.py').read(); src=src[:src.index('for _cd_name, _cd_draw in (("rests at every read"')]
a=open('tests/features_inputs.py').read(); i=a.index('_cd_reading = _cd_coordinator.cycle_draw'); j=a.index('_cd_with, _cd_base') if '_cd_with, _cd_base' in a else a.index('R.check',i)
exec(src+'\n'+a[i:j].rsplit('\n\n',1)[0] if False else src+'\n'+a[i:a.index('    finally:\n        _cd_coordinator.cycle_draw = _cd_reading',i)]+'    finally:\n        _cd_coordinator.cycle_draw = _cd_reading\n')
for draw,dn in ((_cd_rests,'rests'),(_cd_rises,'runs')):
  for mode in ('Heating','Cooling'):
    got,was=_cd_solved(draw,config={_cd_const.CONF_HEAT_PUMP_MODE_ENTITY:'select.mode'},states={'select.mode':(mode,None,{'options':['Heating','Cooling','DHW']})})
    print(dn,mode,'cooling flag',got.coord._pump_signals.mode.cooling,'plan same',got.plan==was.plan,'slab same',got.slabs==was.slabs,got.slabs,was.slabs,'settled',got.drawn,was.drawn,'powers',got.powers,was.powers,'kwh',got.kwh,was.kwh,'solves', len(got.plan[0]) if got.plan else None)
