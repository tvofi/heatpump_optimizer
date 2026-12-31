"""Digest of every house's results in one tree; each house also after four parameter edits on ONE model. argv: tree configs.json shard nshards nrandom"""
import sys,json,hashlib,random,os; from rc import *; R,C,sh,ns,nr=sys.argv[1],os.path.abspath(sys.argv[2]),*map(int,sys.argv[3:6]); load(R)
from heatpump_optimizer.thermal_model import ThermalModel as M, ThermalParameters as P
def one(tag,mk,seed):
    try:
        p=mk(); rnd=random.Random(seed); m=M(p); s=states(p,rnd); r=[walk(m,s,seed)]
        for f in ("buffer_tank_volume","slab_heat_transfer","heat_loss_coefficient"): setattr(p,f,getattr(p,f)*1.21); r.append(walk(m,s,seed,2))
        if p.internal_gains_profile is not None: p.internal_gains_profile[3:9]=[0.77]*6; r.append(walk(m,s,seed,2))
        r=repr(r)
    except Exception as e: r="EXC %s %s"%(type(e).__name__,e)
    z=("nz%d"%len(p.zone_groups) if p.zone_groups else "2z" if p.two_zone_enabled else "1z") if not r.startswith("EXC") else "exc"
    print(tag,z,hashlib.sha256(r.encode()).hexdigest()[:24], r[:120] if z=="exc" else "")
for i,(k,n,c) in enumerate(json.load(open(C))):
    if i%ns==sh: one(f"{k}/{n}".replace(" ","_"),lambda:P.from_config(c),i)
for i in range(nr):
    if i%ns==sh: one(f"random/{i}",lambda:random_params(random.Random(90000+i)),i)
