"""Map chunk unit ids of de.json to key paths and the en.json leaf at the same path; dump JSON."""
import json, sys, hashlib, re
sys.path.insert(0, 'tools/audit')
from text_ledger import sentences
SP = '/tmp/claude-0/-home-user-heatpump-optimizer/ed959517-1161-575d-9126-fa658abe91b9/scratchpad/'
P = 'custom_components/heatpump_optimizer/translations/'
def leaves(v, path=()):
    if isinstance(v, dict):
        for k, x in v.items(): yield from leaves(x, path + (k,))
    elif isinstance(v, list):
        for i, x in enumerate(v): yield from leaves(x, path + (i,))
    elif isinstance(v, str): yield path, v
de = json.load(open(P + 'de.json')); en = json.load(open(P + 'en.json'))
def get(d, p):
    for k in p:
        try: d = d[k]
        except (KeyError, IndexError, TypeError): return None
    return d
seen = {}; idmap = {}
for path, s in leaves(de):
    for i, t in enumerate(sentences(s)):
        h = hashlib.sha1(" ".join(t.split()).encode()).hexdigest()[:10]
        k = seen.get(h, 0); seen[h] = k + 1
        uid = P + 'de.json#' + h + (f'.{k}' if k else '')
        idmap[uid] = dict(path='/'.join(map(str, path)), idx=i, de_leaf=s, en_leaf=get(en, path), text=t)
out = []
for line in open(SP + 'ledger/c_de_01'):
    uid, ln, kind, text = line.rstrip('\n').split('\t', 3)
    m = idmap.get(uid); out.append(dict(uid=uid, line=ln, kind=kind, **(m or {'path': None})))
json.dump(out, open(SP + 'tmp_c_de_01/map.json', 'w'), ensure_ascii=False)
print('units', len(out), 'unmapped', sum(1 for o in out if o['path'] is None), 'no_en', sum(1 for o in out if o.get('en_leaf') is None))
