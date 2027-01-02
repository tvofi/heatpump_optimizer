"""Without a plan in hand: every field of the plan of my own kinds, hashed (times apart)."""
import copy,hashlib,os,sys
T=sys.argv[1]; os.chdir(T); sys.path[:0]=[os.path.expanduser("~/h"),T+"/tests/hastub",T+"/custom_components",T+"/tests"]
import golden,profiles; from houses import H
from dataclasses import fields
for k in list(H)[int(sys.argv[2])::2]:
    b=golden.make(**copy.deepcopy(H[k])); r=b["optimizer"].optimize(inputs=profiles.solve_inputs(initial_state=b["state"],prices=b["prices"],outdoor_temps=b["outdoor"],wind_speeds=b["wind"],precipitation=b["rain"],solar_radiation=b["solar"],start_time=golden.START))
    s=repr([(f.name,getattr(r,f.name) if not hasattr(getattr(r,f.name),"tolist") else getattr(r,f.name).tolist()) for f in fields(r) if f.name not in ("solve_time_ms","sure")])
    print(k,"|",hashlib.sha256(s.encode()).hexdigest()[:16],"|",len(s),"|",round(r.predicted_cost,4),flush=True)
