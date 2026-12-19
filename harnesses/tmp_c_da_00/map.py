"""Map every da.json unit to its JSON key path, sentence index, and the en.json leaf at the same path."""
import json, sys, hashlib
sys.path.insert(0, "tools/audit")
import text_ledger as tl
P = "custom_components/heatpump_optimizer/translations/"
def leaves(d, path=()):
    if isinstance(d, dict):
        for k, v in d.items(): yield from leaves(v, path + (k,))
    elif isinstance(d, list):
        for i, v in enumerate(d): yield from leaves(v, path + (str(i),))
    elif isinstance(d, str):
        yield path, d
def get(d, path):
    for k in path:
        if isinstance(d, list): k = int(k)
        if isinstance(d, dict) and k not in d: return None
        if isinstance(d, list) and k >= len(d): return None
        d = d[k]
    return d
da = json.load(open(P + "da.json")); en = json.load(open(P + "en.json"))
seen = {}; out = []
for path, s in leaves(da):
    for i, sent in enumerate(tl.sentences(s)):
        h = hashlib.sha1(" ".join(sent.split()).encode()).hexdigest()[:10]
        k = seen.get(h, 0); seen[h] = k + 1
        uid = f"{P}da.json#{h}" + (f".{k}" if k else "")
        out.append({"unit": uid, "path": "/".join(path), "i": i, "sent": sent, "da_leaf": s, "en_leaf": get(en, path)})
json.dump(out, open(sys.argv[1], "w"), ensure_ascii=False)
print(len(out))
