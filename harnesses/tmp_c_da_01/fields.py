import json,sys
from dataclasses import fields
from custom_components.heatpump_optimizer import config_flow as c
from custom_components.heatpump_optimizer.entry_config import EntryConfig
ec={f.name:f.default for f in fields(EntryConfig)}
out={}
for f in c._OPTION_FIELDS:
    w=f.widget; cfg=getattr(w,'config',None)
    if not isinstance(cfg,dict): cfg={}
    d=f.default
    if not isinstance(d,(int,float,str,bool,type(None),list)): d=repr(d)
    e=ec.get(f.key)
    if not isinstance(e,(int,float,str,bool,type(None),list)): e=repr(e)
    out.setdefault(f.key,[]).append(dict(step=f.step,default=d,ecdefault=e,min=cfg.get('min'),max=cfg.get('max'),unit=cfg.get('unit_of_measurement'),options=[o if isinstance(o,str) else o.get('value') for o in cfg.get('options',[])] if cfg.get('options') else None,required=f.required,group=f.group,wtype=type(w).__name__))
json.dump(out,open(sys.argv[1],'w'),default=str,indent=0)
print(len(out))
