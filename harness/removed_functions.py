"""removed_functions.py <base> <head>: every product function/method gone from its module, moved or not, with its base callers and tests."""
import ast, sys, pathlib, re, collections
b, h = map(pathlib.Path, sys.argv[1:3]); P = 'custom_components/heatpump_optimizer'
def defs(root):
    out = {}
    for f in sorted((root/P).glob('*.py')):
        def walk(n, pre):
            for c in ast.iter_child_nodes(n):
                if isinstance(c, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                    q = pre + c.name; out[(f.name, q)] = (type(c).__name__, c.end_lineno - c.lineno + 1, c.lineno); walk(c, q + '.')
                else: walk(c, pre)
        walk(ast.parse(f.read_text()), '')
    return out
B, H = defs(b), defs(h); hn = collections.defaultdict(list)
for (f, q) in H: hn[q.split('.')[-1]].append(f + ':' + q)
def uses(root, name, sub):
    n = 0; rx = re.compile(r'(?<![\w])' + re.escape(name) + r'(?!\w)'); fs = set()
    for f in sorted((root/sub).glob('*.py')):
        for l in f.read_text().splitlines():
            if rx.search(l.split('#')[0]) and not re.match(r'\s*(async )?def ' + re.escape(name) + r'\b|\s*class ' + re.escape(name) + r'\b', l): n += 1; fs.add(f.name)
    return n, sorted(fs)
gone = [k for k in B if k not in H]; print(len(gone), 'definitions gone;', sum(B[k][1] for k in gone if B[k][0] != 'ClassDef'), 'lines;', len([k for k in H if k not in B]), 'new')
for (f, q) in gone:
    n = q.split('.')[-1]; pc, pf = uses(b, n, P); tc, tf = uses(b, n, 'tests')
    now = [x for x in hn.get(n, [])]; dangling, df = uses(h, n, P) if not now else (0, []); td, tdf = uses(h, n, 'tests') if not now else (0, [])
    print(f"{f}:{B[(f,q)][2]} {q} ({B[(f,q)][1]}) base-uses={pc} {pf[:4]} tests={tc} {tf[:4]} now={now or '-'}" + (f" STILL-NAMED prod={dangling}{df} tests={td}{tdf}" if dangling or td else ''))
print('NEW'); [print(' ', f, q, H[(f, q)][1]) for (f, q) in H if (f, q) not in B]
