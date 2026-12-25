"""miss.py ERR: per run, the steps with missed hot water, grouped: when, plan's top vs real top, and what was needed"""
import sys,re,collections
g=collections.defaultdict(list)
for l in open(sys.argv[1]):
    m=re.match(r"(\S+) (\S+) (\S+) h([\d.]+) day (\d+) top ([\d.]+) plan ([\d.]+) low ([\d.]+) tap ([\d.]+) miss ([\d.]+) need ([\d.]+) setp ([\d.]+) min ([\d.]+)",l)
    if m: g[m.group(3),m.group(2),m.group(1)].append([float(x) for x in m.groups()[3:]])
for k,v in sorted(g.items()):
    print(*k,"sum %.2f"%sum(r[6] for r in v),"steps",len(v),"setp %.1f min %.1f"%(v[0][8],v[0][9]))
    for r in v[:6]: print("   h%.2f top %.1f plan %.1f low %.1f tap %.1f miss %.3f"%(r[0],r[2],r[3],r[4],r[5],r[6]))
