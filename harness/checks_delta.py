#!/usr/bin/env python3
"""checks_delta.py OLD NEW [--repo DIR]: named test checks gone / new / changed / indirectly changed.

Reads files with `git show`; never touches the work tree. Python files by ast, .mjs/.js by a call scanner.
"""
import ast, collections, difflib, subprocess, sys

OLD, NEW = sys.argv[1], sys.argv[2]
REPO = sys.argv[sys.argv.index('--repo') + 1] if '--repo' in sys.argv else '.'
def git(*a):
    return subprocess.run(['git', '-C', REPO, *a], capture_output=True, text=True).stdout

def fname(f):
    return f.attr if isinstance(f, ast.Attribute) else f.id if isinstance(f, ast.Name) else ''

def strish(n):
    return isinstance(n, ast.JoinedStr) or (isinstance(n, ast.Constant) and isinstance(n.value, str)) or (
        isinstance(n, ast.BinOp) and (strish(n.left) or strish(n.right)))

def pyextract(src):
    tree = ast.parse(src)
    parents = {c: p for p in ast.walk(tree) for c in ast.iter_child_nodes(p)}
    defs, assigns = collections.defaultdict(list), collections.defaultdict(list)
    for n in ast.walk(tree):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            defs[n.name].append(n)
        tg = n.targets if isinstance(n, ast.Assign) else [n.target] if isinstance(n, (ast.AugAssign, ast.AnnAssign, ast.For)) else []
        for t in tg:
            for x in ast.walk(t):
                if isinstance(x, ast.Name):
                    assigns[x.id].append(n)
    def chain(n):
        while n in parents:
            n = parents[n]
            yield n
    def scope(n):
        return next((p for p in chain(n) if isinstance(p, (ast.FunctionDef, ast.AsyncFunctionDef))), None)
    out = []
    def add(name, cond, node, kind):
        loops = tuple(f'for {ast.unparse(p.target)} in {ast.unparse(p.iter)}' for p in chain(node) if isinstance(p, (ast.For, ast.AsyncFor)))
        guards = tuple(f'if {ast.unparse(p.test)}' for p in chain(node) if isinstance(p, ast.If) and ast.unparse(p.test) != "__name__ == '__main__'")
        out.append(dict(name=ast.unparse(name), cond=' | '.join(ast.unparse(c) for c in cond), line=node.lineno, node=node,
                        nodes=cond, loops=loops, guards=guards, kind=kind, scope=scope(node)))
    for n in ast.walk(tree):
        if isinstance(n, ast.Call):
            f = fname(n.func)
            if (f in ('check', 'pin_result', 'arm') or f.endswith('_check') or f.startswith('_check')) and n.args and (len(n.args) > 1 or n.keywords or strish(n.args[0])):
                if f == 'arm' and not strish(n.args[0]):
                    continue
                add(n.args[0], n.args[1:2] + [k.value for k in n.keywords if k.arg != 'detail'], n, f)
            elif f.endswith('_table'):
                for a in n.args:
                    if isinstance(a, (ast.List, ast.Tuple)):
                        for e in a.elts:
                            if isinstance(e, ast.Tuple) and e.elts and strish(e.elts[0]):
                                add(e.elts[0], e.elts[1:], e, f)
        elif isinstance(n, ast.Assign) and isinstance(n.targets[0], ast.Subscript) and strish(n.targets[0].slice):
            s = scope(n)
            if s is not None and 'pins' in s.name:
                add(n.targets[0].slice, [n.value], n, 'pinkey')
        elif isinstance(n, ast.Dict):
            s = scope(n)
            if s is not None and 'pins' in s.name:
                for k, v in zip(n.keys, n.values):
                    if k is not None and strish(k) and isinstance(k, (ast.Constant, ast.JoinedStr)) and len(ast.unparse(k)) > 25:
                        add(k, [v], v, 'pinkey')
        elif isinstance(n, ast.Assert):
            s = scope(n)
            add(ast.Constant('assert in ' + (s.name if s else '<module>')), [n.test], n, 'assert')
    return out, defs, assigns

def jsextract(src):
    out, i, n = [], 0, len(src)
    import re
    for m in re.finditer(r'(?<![\w.])(?:check|assert(?:\.\w+)?)\(', src):
        if src[max(0, m.start() - 9):m.start()] == 'function ':
            continue
        i, depth, q, args, cur = m.end(), 1, None, [], ''
        while i < n and depth:
            c = src[i]
            if q:
                if c == '\\': cur += src[i:i + 2]; i += 2; continue
                if c == q: q = None
            elif c in '"\'`': q = c
            elif src.startswith('//', i): i = src.index('\n', i); continue
            elif c in '([{': depth += 1
            elif c in ')]}': depth -= 1
            elif c == ',' and depth == 1: args.append(cur); cur = ''; i += 1; continue
            if depth: cur += c
            i += 1
        args.append(cur)
        a = [' '.join(x.split()) for x in args]
        out.append(dict(name=a[0], cond=a[1] if len(a) > 1 else '', line=src.count('\n', 0, m.start()) + 1, loops=(), guards=()))
    return out

def closure(item, defs, assigns, depth=3):
    """name -> source text of every local definition the condition reaches."""
    seen, todo = {}, [(x, item['scope'], 0) for x in item['nodes']]
    while todo:
        node, sc, d = todo.pop()
        for x in ast.walk(node):
            if not isinstance(x, ast.Name) or x.id in seen or x.id in ('R', 'rec', 'results'):
                continue
            ds = defs.get(x.id, [])
            As = assigns.get(x.id, [])
            local = [a for a in As if sc is not None and sc.lineno <= a.lineno <= sc.end_lineno]
            if local: As = [a for a in local if a.lineno <= item['line']] or local
            if len(As) > 6: As = As[-2:]
            picked = ds[:3] or As
            if not picked:
                continue
            seen[x.id] = '\n'.join(ast.unparse(p) if not isinstance(p, ast.For) else f'for {ast.unparse(p.target)} in {ast.unparse(p.iter)}' for p in picked)
            if d < depth:
                todo += [(p.iter if isinstance(p, ast.For) else p, p if isinstance(p, ast.FunctionDef) else sc, d + 1) for p in picked]
    return seen

files = git('diff', '--name-only', OLD, NEW, '--', 'tests/*.py', 'tests/*.mjs', 'tests/*.js', 'tests/*.cjs').split()
totals = collections.Counter()
for path in files:
    a, b = git('show', f'{OLD}:{path}'), git('show', f'{NEW}:{path}')
    py = path.endswith('.py')
    if py:
        A = pyextract(a) if a else ([], {}, {}); B = pyextract(b) if b else ([], {}, {})
        ao, bo = A[0], B[0]
    else:
        ao, bo = jsextract(a), jsextract(b)
    ga, gb = collections.defaultdict(list), collections.defaultdict(list)
    for x in sorted(ao, key=lambda x: x['line']): ga[x['name']].append(x)
    for x in sorted(bo, key=lambda x: x['line']): gb[x['name']].append(x)
    gone, new, changed, ctx, indirect = [], [], [], [], []
    for k in sorted(set(ga) | set(gb)):
        x, y = list(ga.get(k, [])), list(gb.get(k, []))
        # pair identical conditions first
        pairs = []
        for i in list(x):
            j = next((j for j in y if j['cond'] == i['cond'] and j['loops'] == i['loops']), None) or next((j for j in y if j['cond'] == i['cond']), None)
            if j: pairs.append((i, j)); x.remove(i); y.remove(j)
        m = min(len(x), len(y))
        changed += list(zip(x[:m], y[:m])); gone += x[m:]; new += y[m:]
        for i, j in pairs:
            if i['loops'] != j['loops'] or i['guards'] != j['guards']:
                ctx.append((i, j))
            elif py:
                ci, cj = closure(i, A[1], A[2]), closure(j, B[1], B[2])
                diff = sorted(n for n in set(ci) | set(cj) if ci.get(n) != cj.get(n))
                if diff: indirect.append((i, j, diff))
    renamed = []
    for g in list(gone):
        h = next((h for h in new if h['cond'] == g['cond'] and g['cond'] not in ('', 'ok', 'False', 'True')), None)
        if h: renamed.append((g, h)); gone.remove(g); new.remove(h)
    if not (gone or new or changed or ctx or indirect or renamed): continue
    print(f'\n## {path}: old {len(ao)} new {len(bo)}; gone {len(gone)} new {len(new)} changed {len(changed)} renamed {len(renamed)} context {len(ctx)} indirect {len(indirect)}')
    totals.update(gone=len(gone), new=len(new), changed=len(changed), renamed=len(renamed), context=len(ctx), indirect=len(indirect))
    for g in gone:
        best = max(new + [c[1] for c in changed], key=lambda h: difflib.SequenceMatcher(None, g['name'] + g['cond'], h['name'] + h['cond'], autojunk=False).quick_ratio(), default=None)
        r = difflib.SequenceMatcher(None, g['name'] + g['cond'], best['name'] + best['cond'], autojunk=False).ratio() if best else 0
        print(f"GONE {g['line']} {g['name']}\n    cond {g['cond']}" + (f"\n    near({r:.2f}) {best['line']} {best['name']}\n    ncond {best['cond']}" if r > .5 else ''))
    for i, j in changed: print(f"CHANGED {i['line']} -> {j['line']} {j['name']}\n    old {i['cond']}\n    new {j['cond']}")
    for i, j in renamed: print(f"RENAMED {i['line']} -> {j['line']} {i['name']}\n    now {j['name']}")
    for i, j in ctx: print(f"CONTEXT {i['line']} -> {j['line']} {j['name']}\n    old {i['loops']} {i['guards']}\n    new {j['loops']} {j['guards']}")
    for i, j, d in indirect: print(f"INDIRECT {i['line']} -> {j['line']} {j['name']}  via {', '.join(d)}")
    for h in new: print(f"NEW {h['line']} {h['name']}\n    cond {h['cond']}")
    if py:
        lost = sorted(set(A[1]) - set(B[1]))
        if lost: print('FUNCTIONS REMOVED:', ', '.join(lost))
print('\nTOTALS', dict(totals))
