import subprocess,json,os,sys
from concurrent.futures import ThreadPoolExecutor
H=os.environ["HOME"]
def go(j):
    house,seq=j; d=f"{H}/h/d_{house.replace(' ','')}_{'-'.join(seq)}.json"; out=[]
    if os.path.exists(d): os.remove(d)
    for i,t in enumerate(seq):
        r=subprocess.run([sys.executable,f"{H}/h/updown.py",house,d,str(4*i)],cwd=f"{H}/w-{t}",capture_output=True,text=True)
        out.append(f"   {t:4} {(r.stdout.strip().splitlines() or [r.stderr[-400:]])[-1]}\n        {[l for l in r.stderr.splitlines() if l.startswith('loaded')]}")
        if i==0:
            x=json.load(open(d)); k="heatpump_optimizer_test_entry_thermal_learning"; s=json.loads(x["disk"][k]); s.update(house_heat_loss_scale=1.2,house_heat_loss_samples=200)
            if s.get("zone_loss_ratios"): s["zone_loss_ratios"]["z1"]=1.3; s["zone_loss_samples"]["z1"]=80; s["house_heat_loss_anchor"]+=.3*s["zone_loss_anchors"]["z1"]
            else: s.update(lower_floor_loss_ratio=1.35,lower_floor_loss_samples=40,house_heat_loss_anchor=s['house_heat_loss_anchor']+(1.35-s['lower_floor_loss_ratio'])*(s.get('lower_floor_loss_anchor') or 0))
            x["disk"][k]=json.dumps(s); json.dump(x,open(d,"w"))
    return "\n".join([f"{house}: {seq}"]+out)
jobs=[(h,s) for h in("groups","bare groups","two floors","night under minimum")[:3] for s in(("v12","v12","v12"),("v12","head","v12"))]
with ThreadPoolExecutor(4) as ex:
    for r in ex.map(go,jobs): print(r,flush=True)
