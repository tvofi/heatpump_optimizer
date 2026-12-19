import json,sys
sys.path.insert(0,'.')
from custom_components.heatpump_optimizer import config_flow as cf
class St:
    def get(self,e): return None
    def async_all(self,*a): return []
class H:
    states=St(); config=type('c',(),{'latitude':59.0,'longitude':18.0,'currency':'SEK','units':None})()
    data={}
h=H()
for r in cf._OPTION_FIELDS:
    w=r.widget
    if isinstance(w,(cf._ByHass,cf._EntityByHass)):
        try: w=w.of(h,{})
        except Exception as e: print(r.key,'ERR',e); continue
    c=getattr(w,'config',None)
    if type(w).__name__=='EntitySelector' or isinstance(r.widget,(cf._ByHass,cf._EntityByHass)):
        print(r.step,r.key,type(w).__name__,json.dumps(c,default=str,ensure_ascii=False))
    if isinstance(r.default,cf._Computed):
        try: print(r.step,r.key,'COMPUTED_DEFAULT',r.default.of({},h))
        except Exception as e: print(r.key,'CERR',e)
