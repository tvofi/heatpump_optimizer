"""Dump the options-flow field registry: step key default required group widget-config."""
import sys
from custom_components.heatpump_optimizer import config_flow as cf
steps=set(sys.argv[1:])
for r in cf._OPTION_FIELDS:
    if steps and r.step not in steps: continue
    w=r.widget
    cfg=getattr(w,'config',None)
    if cfg is not None:
        cfg={k:v for k,v in dict(cfg).items() if k in('min','max','step','unit_of_measurement','mode','options','domain','device_class','multiple','translation_key')}
        ws=type(w).__name__+str(cfg)
    else: ws=repr(w)[:80]
    d=r.default
    ds=repr(d) if not hasattr(d,'of') else 'computed'
    print(r.step, r.key, ds, 'REQ' if r.required else 'opt', r.group or '-', 'when' if r.when else '', ws, sep=' | ')
