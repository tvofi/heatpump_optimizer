import json,glob,os,numpy as np
R=[json.loads(l) for f in glob.glob(os.environ["HOME"]+"/r/jan_*.jsonl") for l in open(f)]
print(len(R),"runs",len({r['preset'] for r in R}),"houses")
for passive in (True,False):
  for w in ("gothenburg_2025","malmo_2025","umea_2024"):
    for m,sd in (("none",0),("base",0),("wait",.5),("wait",.35),("wait",.25)):
        g=[r for r in R if r['passive']==passive and r['wx']==w and r['mode']==m and r['sd']==sd]
        ad=[r for r in g if r['adopt']]
        f=lambda k:round(float(np.mean([r[k] for r in g])),3)
        print("learner on " if passive else "learner off",w[:6],m,sd,f"n={len(g)} adopted={len(ad)} spent={sum(r['spent'] for r in g)} never={sum(r['day'] is None for r in g)}",
          "day med/max",(np.median([r['day'] for r in ad]),max(r['day'] for r in ad)) if ad else None,"worst fit",min((r['adopt'][0] for r in ad),default=None),"wt",round(float(np.median([r['adopt'][1] for r in ad])),2) if ad else None,
          "err d1-3/1-7/8-31",f('err_d1_3'),f('err_d1_7'),f('err_d8_31'),"days to 10%",np.median([99 if r['days_to_10pct'] is None else r['days_to_10pct'] for r in g]))
