"""Map every sv.json unit id to its JSON leaf path(s); write the distinct-sentence work list.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s8/worklist.py UNITS OUTDIR"""
import json, sys, collections
sys.path.insert(0, "tools/audit")
import text_ledger as tl
SV = "custom_components/heatpump_optimizer/translations/sv.json"
def leaves(o, p=()):
    if isinstance(o, dict):
        for k, v in o.items(): yield from leaves(v, p + (k,))
    elif isinstance(o, list):
        for i, v in enumerate(o): yield from leaves(v, p + (str(i),))
    elif isinstance(o, str): yield "/".join(p), o
def main(units, out):
    sv = json.load(open(SV)); en = dict(leaves(json.load(open(SV.replace("sv.json", "en.json")))))
    ids = [l.rstrip("\n").split("\t", 3) for l in open(units) if "/sv.json#" in l]
    seq = [(p, s) for p, t in leaves(sv) for s in tl.sentences(t)]
    assert len(seq) == len(ids)
    bad = [(s, x[3]) for (_, s), x in zip(seq, ids) if s[:60] != x[3][:60]]
    assert not bad, bad[:3]
    by = collections.OrderedDict()
    for (p, s), x in zip(seq, ids): by.setdefault(s, []).append((x[0].split("#")[1], p))
    rows = [dict(n=i, sv=s, ids=[a for a, _ in v], paths=[b for _, b in v], en=en.get(v[0][1], "")) for i, (s, v) in enumerate(by.items())]
    json.dump(rows, open(out + "/sv_work.json", "w"), ensure_ascii=False, indent=0)
    return rows
if __name__ == "__main__":
    r = main(*sys.argv[1:3]); print(len(r))
    c = collections.Counter("/".join(x["paths"][0].split("/")[:3]) for x in r)
    for k, v in c.most_common(70): print(v, k)
