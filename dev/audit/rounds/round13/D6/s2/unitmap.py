"""Map every ledger unit of seat D6-s2 to its leaf path(s). Metric: units mapped. Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s2/unitmap.py UNITS.tsv"""
import collections, hashlib, json, os, sys
sys.path.insert(0, 'tools/audit')
import text_ledger as T
S = 'custom_components/heatpump_optimizer/strings.json'
LABEL = {'title', 'name', 'data', 'menu_options', 'options', 'submit', 'state', 'sections', 'unit_of_measurement', 'initiate_flow', 'entry_type', 'step_id'}

def leaves(o, p=()):
    if isinstance(o, dict):
        for k, v in o.items():
            yield from leaves(v, p + (k,))
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from leaves(v, p + (str(i),))
    elif isinstance(o, str):
        yield p, o

def string_units(path=S):
    """[(unit id, leaf path, sentence)], ids as text_ledger derives them."""
    seen = collections.Counter(); out = []
    for p, t in leaves(json.load(open(path))):
        for s in T.sentences(t):
            n = ' '.join(s.split())
            h = hashlib.sha1(n.encode()).hexdigest()[:10]
            k = seen[h]; seen[h] += 1
            out.append((f"{path}#{h}" + (f".{k}" if k else ''), p, n))
    return out

def is_label(p):
    if p[-1] in ('description', 'error') or 'data_description' in p or p[0] in ('exceptions',) or 'error' in p[:2] or 'abort' in p[:2]:
        return False
    return True

if __name__ == '__main__':
    u = {l.split('\t')[0] for l in open(sys.argv[1])}
    m = string_units(); ids = {x[0] for x in m}
    want = {x for x in u if x.startswith(S + '#')}
    print('RESULT mapped=%d want=%d missing=%d extra=%d' % (len(ids & want), len(want), len(want - ids), len(ids - want)))
    lab = [x for x in m if is_label(x[1])]
    print('RESULT labels=%d prose=%d distinct_prose=%d' % (len(lab), len(m) - len(lab), len({x[2] for x in m if not is_label(x[1])})))
