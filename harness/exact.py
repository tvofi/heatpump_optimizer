"""Unread cases: is every row the same? usage: exact.py <base> <head> ; jsonl files"""
import json,sys
a,b=[dict(json.loads(l) for l in open(p)) for p in sys.argv[1:3]]; K=[k for k in a if k in b and (" unread" in k or k.startswith("reporting"))]
F=("kwh","starts_at","by_hour","top","writes","low_water"); w=[k for k in K if any(a[k][f]!=b[k][f] for f in F)]
print(len(K),"unread cases, differing",len(w)); [print("  ",k,*((d[k]["kwh"],d[k]["starts"],d[k]["top"],d[k]["writes"]) for d in(a,b))) for k in w[:8]]
