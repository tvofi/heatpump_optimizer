"""Facts from production: option registry rows (_OPTION_FIELDS) and EntryConfig defaults, keyed by field."""
import dataclasses, json
from custom_components.heatpump_optimizer import config_flow as cf, entry_config as ec
from homeassistant.helpers import selector
E=ec.EntryConfig.from_mapping({})
EDEF={f.name:getattr(E,f.name) for f in dataclasses.fields(E) if f.name!='raw'}
def rowfacts():
    out={}
    for r in cf._OPTION_FIELDS:
        w=r.widget; cfg=getattr(w,'config',{}) or {}
        d=r.default
        out.setdefault(r.key,[]).append(dict(step=r.step,required=r.required,default=d if isinstance(d,(int,float,str,bool)) else type(d).__name__,
            min=cfg.get('min'),max=cfg.get('max'),unit=cfg.get('unit_of_measurement'),options=[o if isinstance(o,str) else o.get('value') for o in cfg.get('options',[])] if isinstance(cfg.get('options'),list) else None,widget=type(w).__name__))
    return out
ROWS=rowfacts()
if __name__=='__main__':
    import sys
    for k in sys.argv[1:]: print(k, ROWS.get(k), 'EntryConfig:',EDEF.get(k,'<none>'))
