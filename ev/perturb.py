import asyncio, json, os, sys, unittest.mock as mock
root=os.path.abspath(sys.argv[1]); sys.path[:0]=[root+"/tests/hastub",root+"/tests",root+"/custom_components"]; os.chdir(root)
import numpy as np
from homeassistant.util import dt
import plants
from heatpump_optimizer import coordinator as cm, const
for hz in (24,12):
    dt.freeze(plants._R9F13_NOW); _,_,c=plants._r9f13_make(f"p{hz}",{"dhw_enabled":True}); c._opt_config.horizon_hours=hz
    with mock.patch.object(cm,"_await_optimize",plants._r9f13_inline): asyncio.run(c.async_run_optimization())
    d=c._build_data_dict(); J=lambda v:len(json.dumps(v,separators=(",",":"),default=lambda o:o.tolist() if isinstance(o,(np.generic,np.ndarray)) else str(o)))
    t=json.dumps([d.get(k) if not isinstance(d.get(k),dict) else {a:b for a,b in d[k].items() if a!="slots"} for k in ("schedule","dhw_schedule","space_plan","dhw_plan","horizon")],default=str)
    print(root.split("/")[-1],"horizon",hz,"steps",len(c._optimization_result.timestamps),"bytes",J(d),"times each step stands",{t.count(f'"{x.isoformat()}"') for x in c._optimization_result.timestamps})
