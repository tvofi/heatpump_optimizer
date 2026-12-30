"""leaves.py <a.json> <b.json> <fixture> [key filter]: moved leaves."""
import json, sys
a, b = (json.load(open(p)) for p in sys.argv[1:3]); n = sys.argv[3]; f = sys.argv[4] if len(sys.argv) > 4 else ''
def L(x, p=''):
    if isinstance(x, dict):
        for k, v in x.items(): yield from L(v, p + '/' + str(k))
    elif isinstance(x, list):
        for i, v in enumerate(x): yield from L(v, p + f'/{i}')
    else: yield p, x
x, y = dict(L(a[n])), dict(L(b[n]))
for k in sorted(set(x) | set(y)):
    if x.get(k) != y.get(k) and f in k: print(n, k, '|', str(x.get(k, '<absent>'))[:150], '|', str(y.get(k, '<absent>'))[:150])
