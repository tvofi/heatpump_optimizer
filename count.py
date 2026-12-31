"""count.py: tokens per change. Each response counted once per (message id, request id), four fields apart, as token_ledger.py does,
but the workflow's transcripts are read one level deeper. Lead: every response from the one that made the first action to the accepted body."""
import json, glob, os, sys, re, datetime as dt
P = 'SESSION-FOLDER'  # the client's folder of this session, without .jsonl
S = os.path.dirname(os.path.abspath(__file__))
F = ('input_tokens', 'cache_creation_input_tokens', 'cache_read_input_tokens', 'output_tokens')
def read(path):
    r = {}
    for l in open(path):
        try: o = json.loads(l)
        except ValueError: continue
        m = o.get('message') or {}
        if o.get('type') != 'assistant' or not m.get('usage'): continue
        k = (m.get('id'), o.get('requestId')); u = m['usage']
        t0 = r[k][0] if k in r else o['timestamp']
        # the last line of a response carries its final usage
        r[k] = (t0, m.get('model'), [max(u.get(f) or 0, r[k][2][i] if k in r else 0) for i, f in enumerate(F)])
    return sorted(r.values())
def add(rs): return [sum(x[2][i] for x in rs) for i in range(4)]
times = {}
for l in open(S + '/times.txt'):
    i, what, t = l.split(); times.setdefault(i, {}).setdefault(what, t)
main = read(P + '.jsonl')
print('change\tagent\tmodel\tresponses\tinput\tcache_written\tcache_read\toutput\tsum')
def row(i, name, model, n, v): print(i, name, model, n, *v, sum(v), sep='\t')
for i, t in times.items():
    a, b = t['first-action'], t.get('body-accepted', '9')
    tot = [0] * 4; n = 0
    for run in glob.glob(P + '/subagents/workflows/*'):
        fs = sorted(glob.glob(run + '/agent-*.jsonl'), key=lambda f: open(f).readline() and json.loads(open(f).readline())['timestamp'])
        for f in fs:
            first = open(f).readline()
            if not re.search(r'trial\.py \w[\w-]* ' + re.escape(i) + r' ', first): continue
            r = read(f); role = 'reviewer' if 'adversarially' in first else 'check' if 'Run this one command' in first else 'fixer'
            v = add(r); row(i, role, r[-1][1] if r else '?', len(r), v); tot = [x + y for x, y in zip(tot, v)]; n += len(r)
    before = [x for x in main if x[0] < a]; span = before[-1:] + [x for x in main if a <= x[0] <= b]
    v = add(span); row(i, 'lead', span[-1][1], len(span), v)
    row(i, 'all', '-', n + len(span), [x + y for x, y in zip(tot, v)])
