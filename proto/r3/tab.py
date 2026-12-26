import json,sys,collections
by=collections.defaultdict(dict)
for f in sys.argv[1:]:
    for l in open(f): d=json.loads(l); by[d["house"],d["tree"]+" "+d["arm"]][d["start"],d["seed"]]=d
for (h,a),g in sorted(by.items()):
    b=[r for (s,k),r in sorted(g.items()) if not k]
    if not b: continue
    S=lambda k:sum(x[k] for x in b)
    null=max((abs(r["even"]-g[s,0]["even"]) for (s,k),r in g.items() if k and (s,0) in g),default=0)
    print(f"{h:28s}| {a:15s}| n={len(b)} even={S('even'):.1f} under={S('under'):.2f} short={S('short_kwh'):.2f}/{S('need_kwh'):.1f} tapmin={min(x['tap_min'] for x in b)} written={b[-1]['written']} cut={S('cut_kwh'):.1f} hot={S('kwh_hot'):.1f} starts={S('starts'):.0f} gap={b[0]['gap']} null={null:.2f}  "+" ".join(f"{x['start']}:{x['even']:.1f}/{x['short_kwh']:.2f}" for x in b))
