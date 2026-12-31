import json, os
P = os.path.expanduser('~/w/out/loop_')
T = ('v5', 'base', 'cum')
print("cold day, two zones; per start: v11.3.5 / batch before the cure / with it")
for k in ('separate', 'layered', 'tit'):
    rows = {}
    for t in T:
        for s in range(4):
            f = f"{P}{t}.{k}{s}"
            if os.path.exists(f):
                for x in open(f):
                    if x[:1] == '{':
                        rows[t, s] = json.loads(x)
    S = [s for s in range(4) if all((t, s) in rows for t in T)]
    for m in ('tap_Kh', 'cold_Kh', 'cost_adj', 'kwh'):
        v = {t: [float(rows[t, s][m]) for s in S] for t in T}
        print(f"{k:9s} {m:9s}", ' | '.join(f"{t} {' '.join(f'{x:6.2f}' for x in v[t])}  mean {sum(v[t]) / max(len(S), 1):6.2f}" for t in T))
