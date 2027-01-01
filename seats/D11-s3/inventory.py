#!/usr/bin/env python3
"""inventory.py: the universe of D11.M4 (and its refusal sites), one item per line, from the tree.

METRIC: one line per governance mechanism a perturbation can empty: `<kind> <path>[:<job>]`.
RUN: python3 dev/audit/rounds/round13/D11/s3/inventory.py [--sites] [--kind K] [--controls]
     (needs PyYAML: $HOME/venv-ci/bin/python3). Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894.
EXPECTED: the line count the report's D11.M4 row states; exact. Machine: any; a count.
RULE: a program (py/sh/mjs/js) under tools/{policy,pr,ci,plan,release,merge,coverage}, tools/audit/*,
  tools/audit/seat/, .claude/hooks/; a tests/ program a workflow `run:` names, a rule or CLAUDE.md names,
  or that parses --self-test; and every job of .github/workflows/*.yml.
--sites prints the refusal sites of each program outside its self-test (`path:line kind`); a refusal is
  a statement that makes the program fail or records a failure: a nonzero exit or return, a raise/throw,
  a call of a die/refuse function, an append to a list of errors.
"""
import ast, functools, json, os, re, subprocess, sys
import yaml

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), *['..'] * 6))
DIRS = {'tools/policy': 'policy-tool', 'tools/pr': 'pr-tool', 'tools/ci': 'ci-tool', 'tools/plan': 'plan-tool',
        'tools/release': 'release-tool', 'tools/merge': 'merge-tool', 'tools/coverage': 'coverage-tool',
        'tools/audit': 'audit-tool', 'tools/audit/seat': 'seat-instrument', '.claude/hooks': 'hook'}
EXT = ('.py', '.sh', '.mjs', '.js')
ERRNAME = r'(?:\w*(?:err|fail|refus|problem|violat|missing|finding|drift|gap|bad|complain|reason|owed)\w*)'
SELF = re.compile(r'self_?-?test|selftest|^_?test_|^_?check_self|mutant', re.I)


def read(p):
    return open(os.path.join(ROOT, p), encoding='utf-8').read()


def tracked():
    return subprocess.run(['git', '-C', ROOT, 'ls-tree', '-r', '--name-only', 'HEAD'], check=True, capture_output=True, text=True).stdout.split('\n')[:-1]


def workflows(files=None):
    out = []
    for p in sorted(f for f in (files or tracked()) if re.fullmatch(r'\.github/workflows/[^/]+\.ya?ml', f)):
        out.append((p, yaml.safe_load(read(p))))
    return out


@functools.lru_cache
def run_text():
    return '\n'.join(s.get('run', '') for _, w in workflows() for j in w['jobs'].values() for s in j.get('steps', []))


def inventory():
    files = tracked(); rows = []
    named = run_text() + read('CLAUDE.md') + ''.join(read(f) for f in files if f.startswith('dev/governance/rules/'))
    for f in files:
        if not f.endswith(EXT):
            continue
        k = DIRS.get(os.path.dirname(f))
        if k:
            rows.append((k, f))
        elif re.fullmatch(r'tests/[^/]+', f):
            t = read(f)
            if re.search(r'(?<![\w.])' + re.escape(os.path.basename(f)) + r'(?!\w)', named) or re.search(r'--self-test', t):
                rows.append(('gate-script', f))
    for p, w in workflows(files):
        rows += [('workflow-job', f'{os.path.basename(p)}:{j}') for j in w['jobs']]
    return sorted(rows)


def _nonzero(e):
    if e is None: return False
    if isinstance(e, ast.Constant): return not (e.value is None or e.value is False or e.value is True or e.value == 0) and isinstance(e.value, (int, str))
    if isinstance(e, ast.UnaryOp): return True
    if isinstance(e, ast.IfExp): return isinstance(e.body, ast.Constant) and isinstance(e.orelse, ast.Constant) and {type(e.body.value), type(e.orelse.value)} == {int}
    return isinstance(e, (ast.JoinedStr, ast.BinOp))


def py_sites(src):
    """[(line, col, endline, endcol, kind, replacement)] over utf-8 byte offsets"""
    tree = ast.parse(src); out = []
    def walk(n, fn):
        for c in ast.iter_child_nodes(n):
            f2 = fn
            if isinstance(c, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                if SELF.search(c.name): continue
                f2 = fn + [c.name]
            if isinstance(c, ast.If) and 'self' in ast.dump(c.test).lower() and re.search(r"self.?test", ast.dump(c.test), re.I):
                for o in c.orelse: walk(ast.Module([o], []), f2)
                continue
            r = None
            if isinstance(c, ast.Raise): r = ('raise', 'pass')
            elif isinstance(c, ast.Return) and isinstance(c.value, (ast.Constant, ast.IfExp)) and _nonzero(c.value) and not (isinstance(c.value, ast.Constant) and isinstance(c.value.value, str)):
                r = ('return', 'return 0')
            elif isinstance(c, ast.Expr) and isinstance(c.value, ast.Call):
                fu = ast.unparse(c.value.func); a = c.value.args
                if fu in ('sys.exit', 'exit', 'os._exit') and a and _nonzero(a[0]): r = ('exit', fu + '(0)')
                elif re.fullmatch(ERRNAME + r'\.(append|extend|add)', fu.split('.', 1)[-1] if fu.startswith('self.') else fu, re.I): r = ('record', 'pass')
                elif re.fullmatch(r'_?(die|refuse|fail|abort)', fu): r = ('die', 'pass')
            if r: out.append((c.lineno, c.col_offset, c.end_lineno, c.end_col_offset, r[0], r[1], '.'.join(f2)))
            else: walk(c, f2)
    walk(tree, [])
    return out


def _spans(src, starts):
    """line spans of brace functions whose name is a self-test"""
    L = src.split('\n'); bad = set(); name = [''] * (len(L) + 1); i = 0; cur = ''
    for i, l in enumerate(L):
        m = starts.match(l)
        if m: cur = next(g for g in m.groups() if g)
        name[i + 1] = cur
        if cur and SELF.search(cur): bad.add(i + 1)
        if re.match(r'^\}', l) or (m and l.rstrip().endswith('}')): cur = ''
    return bad, name


def sh_selftest(src):
    """lines of a shell program's own self-test: its `self_test()` body, its `= --self-test` block, or all that follows a
    block or line that leaves the program when the argument is not --self-test"""
    L = src.split('\n'); bad = set(); close = lambda i, rx: next((k for k in range(i, len(L)) if re.match(rx, L[k])), len(L) - 1)
    for i, l in enumerate(L):
        if re.match(r'self_test\(\)\s*[{(]', l): bad |= set(range(i, close(i, r'[})]') + 1))
        elif re.match(r'if .*(?<!!)= "?--self-test"?.*then\s*$', l): bad |= set(range(i, close(i, r'fi\b') + 1))
        elif re.match(r'if .*!= "?--self-test"?.*then\s*$', l) and ' -f ' not in l: bad |= set(range(close(i, r'fi\b') + 1, len(L)))
        elif re.match(r'\[ .*= "?--self-test"? \] \|\| exit 0', l): bad |= set(range(i, len(L)))
    return {i + 1 for i in bad}


def sh_sites(src):
    bad, name = _spans(src, re.compile(r'^\s{0,2}(?:function\s+)?([\w-]+)\s*\(\)\s*[{(]'))
    bad |= sh_selftest(src); out = []; here = None
    for i, l in enumerate(src.split('\n'), 1):
        if here is not None:
            if l.strip() == here: here = None
            continue
        code = re.sub(r"(^|\s)#.*$", lambda m: ' ' * len(m.group(0)), l)
        h = re.search(r"<<-?\s*(['\"]?)(\w+)\1", code)
        if h: here = h.group(2)
        if i in bad or re.search(r'self.?test', code, re.I): continue
        for m in re.finditer(r'(?:^|[;&|{(]\s*|\bthen\s+|\belse\s+|\bdo\s+|\)\s*|^\s+)\b(exit|return)\s+([1-9]\d*|"?\$\??\w+"?)(?=\s*(?:[;})&|]|$))', code):
            out.append((i, m.start(1), i, m.end(2), m.group(1), m.group(1) + ' 0', name[i]))
        for m in re.finditer(r'(?:^\s*|[;&|{]\s+|\bthen\s+|\belse\s+|\bdo\s+)(die|refuse|fail|abort|_die|bail)(?=\s+["\'$\d\w])', code):
            out.append((i, m.start(1), i, m.end(1), 'die', ':', name[i]))
    for i, l in enumerate(src.split('\n'), 1):  # the refusals of a python program the shell file carries in a string
        if i in bad or l.lstrip().startswith('#'): continue
        for m in re.finditer(r'\bsys\.exit\((?!0?\))', l):
            d = 1; e = m.end()
            while e < len(l) and d: d += {'(': 1, ')': -1}.get(l[e], 0); e += 1
            if not d and not re.search(r'sys\.exit\((main|self)', l): out.append((i, m.start(), i, e, 'pyexit', 'sys.exit(0)', name[i]))
    return [(a, len(src.split('\n')[a - 1][:b].encode()), c, len(src.split('\n')[a - 1][:d].encode()), *r) for a, b, c, d, *r in out]


def js_sites(src):
    bad, name = _spans(src, re.compile(r'^(?:export\s+)?(?:async\s+)?(?:function\s*\*?\s*(\w+)|(?:const|let)\s+(\w+)\s*=.*(?:=>|function).*\{\s*$)'))
    out = []
    for i, l in enumerate(src.split('\n'), 1):
        if i in bad or re.match(r'\s*(//|\*|/\*)', l) or re.search(r'self.?test', l, re.I): continue
        for rx, k, rep in ((r'process\.exit\(\s*(?!0\s*\))[^()]*\)', 'exit', 'process.exit(0)'), (r'process\.exitCode\s*=\s*(?!0\b)[^;]+', 'exit', 'process.exitCode = 0'),
                           (r'\bthrow\s+(?=new\b)', 'raise', 'void '), (r'(?<![.\w])(?:\w+\.)*' + ERRNAME + r'\.push\(', 'record', 'void [].push('), (r'\breturn [12](?=;)', 'return', 'return 0')):
            for m in re.finditer(rx, l):
                if l[:m.start()].count('`') % 2 or re.search(r'(^|\s)//', l[:m.start()]): continue
                out.append((i, len(l[:m.start()].encode()), i, len(l[:m.end()].encode()), k, rep, name[i]))
    return out


def sites(path, src=None):
    src = read(path) if src is None else src
    s = (py_sites if path.endswith('.py') else sh_sites if path.endswith('.sh') else js_sites)(src)
    return sorted(set(s))


def mutate(src, site):
    l0, c0, l1, c1, _, rep, _ = site
    L = src.encode().split(b'\n')
    head, tail = L[l0 - 1][:c0], L[l1 - 1][c1:]
    return b'\n'.join(L[:l0 - 1] + [head + rep.encode() + tail] + L[l1:])


def governance_steps():
    """step id -> (run text, tracked files its committed trace opened); the background starts carry `bg_start`"""
    w = yaml.safe_load(read('.github/workflows/governance.yml'))['jobs']['instrument-self-tests']['steps']
    c = json.loads(read('tools/ci/selftest_closures.json'))['steps']
    return {s['id']: (s['run'], c.get(s['id'], {}).get('files', [])) for s in w if s.get('id') in c}


if __name__ == '__main__':
    rows = inventory()
    if '--kind' in sys.argv: rows = [r for r in rows if r[0] == sys.argv[sys.argv.index('--kind') + 1]]
    if '--sites' in sys.argv:
        for k, p in rows:
            if k != 'workflow-job':
                for s in sites(p): print(f'{p}:{s[0]}:{s[1]} {s[4]} {s[6]}')
    else:
        for k, p in rows: print(k, p)
