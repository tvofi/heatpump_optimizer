"""claims_vs_drift.py <cap-base.json> <cap-head.json> <head claimed_drift.txt>: each claim's stated old -> new against both captures (same box, same BLAS)."""
import json, re, sys
b, h = (json.load(open(p)) for p in sys.argv[1:3]); cl = {}
for l in open(sys.argv[3]):
    if l.strip() and l[0] != '#': n, _, r = l.partition('#'); cl[n.strip()] = r.strip()
def leaves(x, p=''):
    if isinstance(x, dict):
        for k, v in x.items(): yield from leaves(v, p + '/' + str(k))
    elif isinstance(x, list):
        for i, v in enumerate(x): yield from leaves(v, p + f'/{i}')
    else: yield p, x
def val(x, k):
    for p, v in leaves(x):
        if p.endswith('/' + k) and isinstance(v, (int, float)): return v
def near(a, s): return a is not None and abs(a - float(s)) <= 0.0006
tot = {}; 
for n in sorted(set(b) | set(h)):
    lb, lh = dict(leaves(b.get(n))), dict(leaves(h.get(n))); mv = [k for k in set(lb) | set(lh) if lb.get(k) != lh.get(k)]
    big = [k for k in mv if not (isinstance(lb.get(k), (int, float)) and isinstance(lh.get(k), (int, float)) and abs(lb[k] - lh[k]) <= 1e-6 + 1e-4 * abs(lb[k]))]
    st = []
    for k, d, o, w in re.findall(r'(\w+)(?: (up|down))? \(?(-?[\d.]+) ?-> ?(-?[\d.]+)', cl.get(n, '')) + [(k, '', o, w) for k, o, w in re.findall(r'(\w+) (-?[\d.]+)->(-?[\d.]+)', cl.get(n, ''))]:
        o, w = o.rstrip('.'), w.rstrip('.'); vb, vh = val(b.get(n), k), val(h.get(n), k)
        if vb is None and vh is None: continue
        st.append(f"{k}: claim {o}->{w}, measured {vb}->{vh} {'OK' if near(vh, w) and near(vb, o) else 'END-OK' if near(vh, w) else 'WRONG'}")
    kind = 'NOT CLAIMED' if n not in cl and mv else 'CLAIMED, NOTHING MOVED' if n in cl and not mv else 'claimed' if n in cl else 'still'
    tot[kind] = tot.get(kind, 0) + 1
    if kind != 'still': print(f'{n:28s} {kind:22s} leaves moved {len(mv):4d}, past 1e-4 {len(big):4d}; ' + ' | '.join(dict.fromkeys(st)))
print(tot, 'claims for no fixture', sorted(set(cl) - set(h)))
