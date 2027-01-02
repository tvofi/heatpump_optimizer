"""Targeted mutants of sysid.py/coordinator.py against the head's own #5475 checks (the span of tests/features_model.py, exec'd alone). Builder: this review."""
import sys, os, subprocess, shutil, tempfile, concurrent.futures as cf
W=os.environ["HOME"]+"/w/head"; SY="custom_components/heatpump_optimizer/sysid.py"; CO="custom_components/heatpump_optimizer/coordinator.py"
src=open(f"{W}/tests/features_model.py").read().split("\n")
a=next(i for i,l in enumerate(src) if l.startswith("from heatpump_optimizer import coordinator as _wx_co"))
b=next(i for i,l in enumerate(src) if "the coordinator hands the experiment the weather now" in l)+2
PRE='''
import sys, asyncio; sys.path[:0]=["tests/hastub","tests","custom_components"]
from dataclasses import replace; _oe_replace=replace
from datetime import datetime, timedelta, timezone; UTC=timezone.utc
from types import SimpleNamespace; from unittest import mock; import numpy as np
from heatpump_optimizer import sysid as _oe_sys, thermal_model as _tr_tm, const as _c
from heatpump_optimizer.thermal_model import ThermalModel as _oe_Model, ThermalParameters as _oe_P
class R:
    @staticmethod
    def check(n, ok, d=""): print(("ok   " if ok else "FAIL ")+n, "" if ok else str(d)[:160], flush=True)
_FL_RAD,_FL_FLOOR=_c.EMITTER_RADIATORS,_c.EMITTER_FLOOR
_sh_plants={"one zone of radiators":_oe_P(lower_floor_emitter=_FL_RAD),"one zone, floor heating":_oe_P(lower_floor_emitter=_FL_FLOOR),
 "floor heating on both":_oe_P(two_zone_enabled=True,upper_floor_emitter=_FL_FLOOR,lower_floor_emitter=_FL_FLOOR)}
'''
SPAN=PRE+"\n".join(src[a:b])
M={"null":(SY,"",""),
"told-axis-removed":(SY,"        ((1.0, 1.0, 0.0, 1.0 + WEATHER_PRIOR_REL_SD), (1.0, 1.0, 0.0, 1.0 - WEATHER_PRIOR_REL_SD)),\n",""),
"rain-not-priced":(SY,"rain if sky == 1.0 else 1.0 + (rain - 1.0) * sky)","rain)"),
"sizing-default-sensitivity":(SY,"            wind_sensitivity=like.wind_sensitivity, rain_heat_loss_multiplier=like.rain_heat_loss_multiplier,\n        )\n    )","        )\n    )"),
"one-zone-plant-default":(SY,"house.slab_transfer, house.pump)\n            if","house.slab_transfer)\n            if"),
"wait-becomes-abort":(SY,"if house.weather != (0.0, 0.0) and not self._unadoptable(step_heat, outdoor_temp, (0.0, 0.0)):","if False:"),
"wait-keeps-samples":(SY,"self.phase, self.samples = PHASE_ARMED, []\n                    self","self.phase = PHASE_ARMED\n                    self"),
"sample-drops-weather":(SY,"self.phase, weather=house.weather)","self.phase)"),
"coordinator-no-weather":(CO,"HousePlant.of_params(params, self._current_weather())","HousePlant.of_params(params)"),
}
def one(k):
    f,o,n=M[k]; d=tempfile.mkdtemp(dir=os.environ["HOME"]+"/h")
    for s in ("custom_components","tests/hastub"): shutil.copytree(f"{W}/{s}",f"{d}/{s}",ignore=shutil.ignore_patterns("www","__pycache__","translations"))
    if o:
        t=open(f"{d}/{f}").read(); assert t.count(o)==1,(k,t.count(o)); open(f"{d}/{f}","w").write(t.replace(o,n))
    open(f"{d}/span.py","w").write(SPAN)
    r=subprocess.run([sys.executable,"span.py"],cwd=d,capture_output=True,text=True,env={**os.environ,"OPENBLAS_NUM_THREADS":"1","PYTHONPATH":"","PYTHONDONTWRITEBYTECODE":"1"})
    shutil.rmtree(d); L=r.stdout.splitlines(); bad=[l for l in L if l.startswith("FAIL")]
    return k,len(L),r.returncode,bad,r.stderr[-300:] if r.returncode else ""
with cf.ThreadPoolExecutor(3) as ex:
    for k,n,rc,bad,e in ex.map(one,sys.argv[1:] or list(M)):
        print(f"{'KILLED' if bad or rc else 'passes'} {k}: {n} checks rc={rc}",e); [print("    ",x[:230]) for x in bad[:4]]; sys.stdout.flush()
