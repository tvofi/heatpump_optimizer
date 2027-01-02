"""Reviewer's mutants, one or more per moved rule, against the change's own checks (the pins function and the model section), run from a copied tree."""
import os,sys,subprocess,shutil,tempfile,re
from concurrent.futures import ThreadPoolExecutor
H=os.environ["HOME"]; T=f"{H}/w-head"; P="custom_components/heatpump_optimizer/"
M=[
("zero loss keeps its confidence","zone_groups.py","[b * (loss > 0) for b, loss in zip(confidence[1], zones_now)]","list(confidence[1])"),
("night floor for the zones worked out too","zone_solver.py","if zone.min_c is None or zone.from_house else","if zone.min_c is None else"),
("night floor twice as deep","zone_solver.py","else bottom - config.night_min_offset","else bottom - 2 * config.night_min_offset"),
("day target may go under the minimum","zone_solver.py","(zone.day_c, bottom, _DAY_TARGETS)","(zone.day_c, night_bottom, _DAY_TARGETS)"),
("stored night held to the minimum again","zone_groups.py","group.comfort_min_c - NIGHT_MIN_OFFSET_MAX","group.comfort_min_c"),
("unknown empty key dropped","zone_groups.py"," or key not in _KEYS",""),
("off row says nothing","learner_progress.py","_why_off(frozen)","None"),
("off row says any freeze","learner_progress.py",'if frozen is not None and frozen[0].startswith("no_sensor:") else None',"if frozen is not None else None"),
("no thermometer not said","learner_progress.py","bare.get(key, held)","held"),
("emitter loss without the floors","emitter_learning.py","configured_loss_kw_per_k=float(loss)","configured_loss_kw_per_k=float(p.heat_loss_coefficient * g.ua_share / sum(x.ua_share for x in groups))"),
("battery: the room's mass","battery.py","sum(zone.thermal_mass_kwh_per_k for zone in params.zones)","params.room_thermal_mass"),
("battery: the unlearned loss","battery.py","params.house_heat_loss_base * loss_scale","sum(params.zone_loss_bases) * loss_scale"),
("tank stand-in by floors","tank_memory.py","params.several_zones, params","params.two_zone_enabled, params"),
("flow cap: one slab around is enough","valve_store.py","not all(around) if around","not any(around) if around"),
("flow cap: the told floor ignored","valve_store.py","p.nzone_active and names_floor_heating(p)","False"),
("flow cap: told floor by the lower alone","emitters.py","(p.upper_floor_emitter, p.lower_floor_emitter, *(one.kind","(p.lower_floor_emitter, *(one.kind"),
("first day: air alone","work.py","params.envelope_thermal_mass * (config.target_temp","sum(z.thermal_mass_kwh_per_k for z in params.zones) * (config.target_temp"),
("floor return offered to groups","flow_meter.py","None if params.several_zones else cfg.get(const.CONF_FLOOR_RETURN","None if params.two_zone_enabled else cfg.get(const.CONF_FLOOR_RETURN"),
("quarter rule: the slab zone's air read for its draw","valve_store.py","np.where(on_slab, slab[zone], air[zone])","air[zone]"),
("quarter rule: a half","zone_learning.py","QUARTER_EMITTER_SHARE = 0.25","QUARTER_EMITTER_SHARE = 0.5"),
("quarter rule: without the learned level","zone_learning.py"," * params.house_heat_loss_scale * ("," * ("),
("valve draw: a circuit around held to the curve","valve_store.py","math.inf if around else float(flow_c)","float(flow_c)"),
("carried slab of the house left","zone_learning.py",", slab_temperature=end.slab_temperature,",","),
("upper slab above not the house's","zone_groups.py","return upper, upper if lower is None else lower","return upper, lower"),
("weather copied","thermal_model.py","= vars(weather).values()","= __import__('dataclasses').astuple(weather)"),
("separable: held group free","zone_learning.py","(key not in held for key in split_keys(params))","(True for key in split_keys(params))"),
]
RUN=r'''
import sys,re,os
sys.path[:0]=["tests/hastub","tests","custom_components"]; bad=[]
import guard_pins as g
try: bad+=["pin: "+k for k,v in g._r13_one_engine_pins().items() if not v]
except Exception as e: bad.append(f"pin: {type(e).__name__} {e}")
s=open("tests/features_model.py").read(); i=s.index('R.section("R13-ONE-ENGINE-END'); body=s[i:s.rindex("sys.exit(")]
class Rr:
    def section(self,*a): pass
    def check(self,n,ok,d=""): 
        if not ok: bad.append("model: "+n)
from dataclasses import replace; from datetime import datetime,timezone; from types import SimpleNamespace; import numpy as np
from heatpump_optimizer.thermal_model import *
import heatpump_optimizer.thermal_model as tm
ns=dict(vars(tm)); ns.update(R=Rr(),replace=replace,datetime=datetime,UTC=timezone.utc,SimpleNamespace=SimpleNamespace,np=np,sys=sys)
for part in re.split(r"\n(?=R\.check\()",body):
    pass
try: exec(compile(body,"model","exec"),ns)
except Exception as e: bad.append(f"model: {type(e).__name__} {e}")
print("KILLED" if bad else "ALIVE",len(bad),(bad or [""])[0][:110])
'''
def go(m):
    name,f,a,b=m; d=tempfile.mkdtemp(dir=f"{H}/h")
    for x in ("custom_components","tests"): shutil.copytree(f"{T}/{x}",f"{d}/{x}",symlinks=True,ignore=shutil.ignore_patterns("mutation_ledger","golden","__pycache__"))
    q=f"{d}/{P}{f}"; s=open(q).read()
    if a is not None:
        if s.count(a)!=1: shutil.rmtree(d); return f"BAD {s.count(a)} {name}"
        open(q,"w").write(s.replace(a,b))
    r=subprocess.run([sys.executable,"-c",RUN],cwd=d,capture_output=True,text=True); shutil.rmtree(d)
    return f"{(r.stdout.strip().splitlines() or ['CRASH '+r.stderr[-200:]])[-1]} <- {name}"
with ThreadPoolExecutor(3) as ex:
    for r in ex.map(go,[("no mutant","const.py",None,None)]+M): print(r,flush=True)
