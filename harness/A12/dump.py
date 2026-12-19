import sys, json
sys.path.insert(0, 'tools/audit')
import text_ledger as tl
items = [l.split('\t') for l in open(sys.argv[1]).read().splitlines() if l]
files = sorted({i[0].split('#')[0] for i in items})
want = {i[0] for i in items}
out = {}
for f in files:
    text = open(f).read()
    lines = text.splitlines()
    for uid, line, kind, t in tl.units_of(f, text, 'D5'):
        if uid in want:
            nl = t.count('\n') + 1
            ctx = lines[line - 1 + nl: line - 1 + nl + 6] if kind == 'comment' else lines[line: line + 4]
            out[uid] = dict(line=line, kind=kind, text=t, ctx=ctx)
missing = want - set(out)
print('missing', len(missing), file=sys.stderr)
json.dump(out, open(sys.argv[2], 'w'))
