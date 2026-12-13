import numpy as np, random
def gaps(requirement, temps):
    req, planned = np.asarray(requirement, dtype=float), np.asarray(temps, dtype=float)
    planned = planned[1:] if planned.size > req.size else planned
    steps = min(planned.size, req.size)
    return req[:steps] - planned[:steps]
def old(requirement, trajectory):
    if requirement is None or trajectory is None or len(trajectory) == 0:
        return 0.0
    req, planned = np.asarray(requirement, dtype=float), np.asarray(trajectory, dtype=float)
    planned = planned[1:] if planned.size > req.size else planned
    steps = min(planned.size, req.size)
    return float(np.max(np.clip(req[:steps] - planned[:steps], 0.0, None))) if steps > 0 else 0.0
def new(requirement, trajectory):
    return 0.0 if requirement is None or trajectory is None else float(np.max(gaps(requirement, trajectory), initial=0.0))
rng=random.Random(1); n=0; bad=0
for _ in range(200000):
    a=[rng.choice([rng.uniform(30,60),float('nan'),float('inf'),-float('inf')]) if rng.random()<0.02 else rng.uniform(30,60) for _ in range(rng.randint(0,8))]
    b=[rng.choice([rng.uniform(30,60),float('nan')]) if rng.random()<0.02 else rng.uniform(30,60) for _ in range(rng.randint(0,9))]
    for r,t in ((a,b),(None,b),(a,None),(a,[]),([],b)):
        x,y=old(r,t),new(r,t); n+=1
        if not (x==y or (np.isnan(x) and np.isnan(y))): bad+=1; print(r,t,x,y) if bad<5 else None
print("cases",n,"mismatch",bad)
