import json,collections,sys
S=sys.argv[1]
t=json.load(open(f"{S}/table.json"))
seen=collections.defaultdict(set); attrseen={}; built=set()
for cell,tt in t.items():
  for c in ("c1","c2"):
    for k,r in tt[c].items():
      key=(r["platform"],r["tkey"]); built.add(key)
      st=r.get("hvac_mode") if r["platform"]=="climate" else r["state"]
      if r["platform"]=="climate" and r.get("preset_mode") is not None: attrseen.setdefault((key,"preset_mode"),set()).add(str(r["preset_mode"]))
      seen[key].add(str(st).lower() if isinstance(st,bool) else str(st))
      at=r["attrs"] if isinstance(r["attrs"],dict) else {}
      for a,v in at.items():
        attrseen.setdefault((key,a),set())
        if isinstance(v,(str,bool)) or v is None: attrseen[(key,a)].add(str(v))
lines=open("/tmp/claude-0/d8cells.txt").read().splitlines()
ok=0; nr=collections.Counter(); out=[]
for l in lines:
  lang,f=l.split(" ",1); ent,facet=f.split(" ",1); p,k=ent.split(".",1); key=(p,k)
  why=None
  if p=="datetime": why="outside seat files (datetime.py)"
  elif key not in built: why="entity not built in any cell"
  elif facet=="name": pass
  elif facet.startswith("state="):
    if facet[6:] not in seen[key]: why="state value not published in any cell/cycle"
  else:
    a=facet[5:].split(":state=")
    if (key,a[0]) not in attrseen: why="attribute not published"
    elif len(a)==2 and a[1] not in attrseen[(key,a[0])]: why="attribute state not published"
  if why: nr[why]+=1; out.append(f"{l}\t{why}")
  else: ok+=1
print(f"universe={len(lines)} examined={ok} not_reached={len(lines)-ok} {dict(nr)}")
for o in out:
  if o.startswith("en "): print(o[3:])
