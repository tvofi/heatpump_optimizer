"""Compare two house3380.py files: totals, writes that differ by minute, first differences. usage: cmp3380.py <base.json> <head.json>"""
import json,sys
a,b=(json.load(open(p)) for p in sys.argv[1:3]); t=lambda m:f"d{m//1440+1} {(8+m//60)%24:02d}:{m%60:02d}"
print("step|mild|hysteresis read|events")
for k in a:
    x,y=a[k],b[k]; f=lambda r:(r["kwh"],r["starts"],len(r["writes"]),r["hi"])
    dx,dy={w[0]:w for w in x["writes"]},{w[0]:w for w in y["writes"]}
    d=[m for m in sorted(dx.keys()|dy.keys()) if dx.get(m,(0,None))[1]!=dy.get(m,(0,None))[1]]
    print(k,"plan",x["plan"],"| kWh, starts, writes, highest: base",f(x),"head",f(y),"differing minutes",len(d),"low_stop",y["low_stop"])
    for m in d[:4]: print("    ",t(m),"base",dx.get(m,("-",)*4)[1:],"head",dy.get(m,("-",)*4)[1:])
