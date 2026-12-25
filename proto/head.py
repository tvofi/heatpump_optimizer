import json,bisect,statistics as st
g=json.load(open('g.json'));own={n:r['i'] for r in g for n in r['names']}
h=sorted(g[own[l.split()[1]]]['from'] if l.split()[1]!='^' else 1 for l in open('cuts_fine.txt'))
d=[r['start']-h[bisect.bisect_right(h,r['start'])-1] for r in g if r['names']];print('distance to a heading if each cut had one: median',st.median(d),'90%',sorted(d)[int(.9*len(d))],len(h))
