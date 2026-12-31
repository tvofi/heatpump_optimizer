"""The lives' JSON lines as tables, and cost differences against the seed spread. Money per day over 4 counted days, end heat counted."""
import json, glob, os, sys, collections
R = {}
for f in glob.glob(os.path.expanduser('~/out/*.json')):
    try: j = json.load(open(f))
    except Exception: continue
    n = os.path.basename(f)[:-5].split('_')
    R[(n[0], j['house'], int(j['day']), j['price'], j['seed'], int(n[-1][1]), j['tree'])] = j
V = {'head': 'FINAL', 'headb': 'FINAL again', 'v1135': 'v11.3.5', 'v1120': 'v11.2.0'}
ORD = ['head', 'headb', 'v1135', 'v1120']
def rows():
    print('| set | house | probes | out C | price | seed | version | cost a day | kWh a day | K.h tap under 45 | rooms lowest | highest | mean | K.h under 20 day | night under 19.5 | store max C | starts | longest solve s | end heat kWh |\n|' + '---|' * 19)
    for k in sorted(R, key=lambda k: (k[0], k[1], k[5], k[2], k[3], k[4], ORD.index(k[6]))):
        j = R[k]
        print(f"| {k[0]} | {k[1]} | {k[5]} | {k[2]} | {k[3]} | {k[4]} | {V[k[6]]} | {j['net']/4:.2f} | {j['kwh']/4:.1f} | {j['tap_kh']:.2f} | {j['room_min']} | {j['room_max']} | {j['room_mean']} | {j['day_under20_kh']} | {j['night_under195_kh']} | {j['store_max']} | {j['starts']:.0f} | {j['longest_s'][0]} | {j['left']} |")
def diffs():
    G = collections.defaultdict(dict)
    for (s, h, d, p, seed, pr, t), j in R.items():
        G[(s if s in ('i2',) else 'x', h, pr, d, p, seed)][t] = j
    C = collections.defaultdict(lambda: collections.defaultdict(list))
    for (s, h, pr, d, p, seed), v in G.items():
        for t, j in v.items():
            C[(h, pr, d, p)][t].append(j['net'] / 4)
    print('| house | probes | out C | price | FINAL cost a day | v11.3.5 | FINAL against v11.3.5 | v11.2.0 | FINAL against v11.2.0 | seed spread |\n|' + '---|' * 10)
    for k in sorted(C):
        v = C[k]; m = {t: sum(x) / len(x) for t, x in v.items()}
        if 'head' not in m or len(m) < 2: continue
        sp = max((max(x) - min(x)) / m[t] for t, x in v.items())
        def pct(o): return f"{100 * (m['head'] / m[o] - 1):+.1f} %" if o in m else '-'
        def val(o): return f"{m[o]:.2f}" if o in m else '-'
        print(f"| {k[0]} | {k[1]} | {k[2]} | {k[3]} | {m['head']:.2f} | {val('v1135')} | {pct('v1135')} | {val('v1120')} | {pct('v1120')} | {100*sp:.1f} % |")
{'rows': rows, 'diffs': diffs}[sys.argv[1]]()
