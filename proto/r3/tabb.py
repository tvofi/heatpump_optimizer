import json,collections,sys,glob
by=collections.defaultdict(dict)
for f in sys.argv[1:]:
    for l in open(f):
        try: d=json.loads(l)
        except Exception: continue
        by[d["plant"],d["setup"]][d["arm"]]=d
for k,g in sorted(by.items()):
    print(f"{k[0]:6s} {k[1]:11s}| "+" | ".join(f"{a}: miss {d['miss']:.2f}/{d['need']} rooms {d['room_low']:.2f} net {d['net']:.1f} st {d['starts']} w {d['written']}" for a,d in sorted(g.items(),reverse=True)))
