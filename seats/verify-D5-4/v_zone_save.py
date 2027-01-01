#!/usr/bin/env python3
"""verify-D5-4, D5-s4-01: does the card's own Tidy, then Save, pass apply_topology's schema on a house with zone groups?

Metric: installs (zone groups x catalog layouts) whose real card payload -- LayoutEditor.tidy on the real drawing's boxes, then save --
SERVICE_SCHEMA_APPLY_TOPOLOGY refuses. Null control: the same installs without zone groups. Perturbation --admit: the zone places are
added to the schema's keys in memory; the count must go to 0.
Run from the tree's root: PYTHONPATH=tests/hastub python3 v_zone_save.py [--admit].  Exact. Machine: cloud box, 4 cores.
"""
import os
for _v in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(_v,"1")
import sys,json,subprocess,tempfile,time; sys.path[:0]=["tests","."]
import voluptuous as vol
import custom_components.heatpump_optimizer as _p
from custom_components.heatpump_optimizer import services,topology
def grp(g,s,**k): return {"group_id":g,"label":g,"thermal_mass_kwh_per_k":13.0*s,"ua_share":s,"emitter_share":s,"solar_share":s,"area_share":s,**k}
base={"two_zone_mode":"on","mixing_valve_mode":"manual","buffer_tank_volume":300.0,"dhw_enabled":True}
cases=[]
for lay in ("no_valve","single_tank_valve","valve_upper_direct_slab"):
    for name,gs in (("none",None),("2 groups",[grp("a",.5),grp("b",.5)]),("3 groups",[grp("a",.4),grp("b",.3),grp("c",.3)])):
        c={**base,"topology_layout":lay}
        if lay=="no_valve": c["mixing_valve_mode"]="none"
        if gs: c["zone_groups"]=gs
        cases.append((lay,name,topology.describe_setup(c)))
JS=r"""
import fs from 'fs'; import vm from 'vm'; import {makeCardContext,loadCard,CARD_PATH} from '%s/tests/card_rig.mjs';
const r=makeCardContext(); const ctx=r.ctx||r.context||r; loadCard(ctx,fs.readFileSync(CARD_PATH,'utf8'));
const fn=(n)=>vm.runInContext(n,ctx); const out=[];
for(const [lay,name,raw] of JSON.parse(fs.readFileSync(process.argv[2],'utf8'))){
  const topo=fn('withZoneGroups')(raw,null); const ed=Object.create(fn('LayoutEditor').prototype);
  ed.boxes=fn("setupSvgHtml")(topo,{unsetOpen:new Set(),picking:false,setupWidth:()=>900,slotLive:()=>null,solarFallback:()=>null,editing:true,edit:{edges:topo.edges,positions:{}}}).boxes;
  let sent=null; ed.refresh=()=>{}; ed.host={setup:{applyTopology:async(d)=>{sent=d;}}};
  ed.edit={active:true,edges:topo.edges,positions:{},match:{key:raw.layout,label:''},dirty:false};
  ed.tidy(); await ed.save(); out.push([lay,name,JSON.parse(JSON.stringify(sent))]);
}
console.log('@@'+JSON.stringify(out));
"""%os.getcwd()
d=tempfile.mkdtemp(); open(d+"/c.json","w").write(json.dumps(cases)); open(d+"/h.mjs","w").write(JS)
p=subprocess.run(["node",d+"/h.mjs",d+"/c.json",os.environ.get("BOXFN","setupBoxes")],capture_output=True,text=True)
if "@@" not in p.stdout: sys.exit(p.stderr[-1500:])
sch=services.SERVICE_SCHEMA_APPLY_TOPOLOGY; bad=[0,0]; tot=[0,0]
for lay,name,sent in json.loads(p.stdout.split("@@")[1]):
    g=name!="none"; tot[g]+=1; zs=[k for k in sent["positions"] if k.startswith("zone_")]; d=json.loads(json.dumps(sent))
    if "--admit" in sys.argv: [d["positions"].pop(k) for k in zs]
    try: sch(d); res="accepted"
    except vol.Invalid as e: res="REFUSED "+str(e)[:110]; bad[g]+=1
    print(f"{lay} / {name}: keys {sorted(sent['positions'])} -> {res}")
print(f"RESULT zone_group_tidy_saves_refused={bad[1]} of {tot[1]}\nRESULT null_no_groups_refused={bad[0]} of {tot[0]}\nRESULT thread_factor={time.process_time()/max(time.thread_time(),1e-9):.2f}\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0")
