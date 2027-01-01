"""Evidence check: each row's quoted deciding statement is live code in the named production file.
Metric: evidence rows whose quote is found in executable tokens (comments and docstrings blanked) of the file it names.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D6/s2/check.py EVIDENCE.tsv... [--unit HASH]
Expected: bad=0, exact. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: linux x86_64 cloud box.
"""
import ast, functools, os, sys
P = 'custom_components/heatpump_optimizer/'

@functools.lru_cache(None)
def live(path):
    """Whitespace-squeezed source with comments and docstrings blanked (python), raw otherwise."""
    src = open(path, encoding='utf-8').read()
    if path.endswith('.py'):
        import io, tokenize
        lines = src.splitlines(True)
        kill = []
        for t in tokenize.generate_tokens(io.StringIO(src).readline):
            if t.type == tokenize.COMMENT: kill.append((t.start, t.end))
        for n in ast.walk(ast.parse(src)):
            b = getattr(n, 'body', None)
            if isinstance(n, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)) and b and isinstance(b[0], ast.Expr) and isinstance(b[0].value, ast.Constant) and isinstance(b[0].value.value, str):
                e = b[0]
                enc = lambda ln, off: len(lines[ln - 1].encode()[:off].decode())
                kill.append(((e.lineno, enc(e.lineno, e.col_offset)), (e.end_lineno, enc(e.end_lineno, e.end_col_offset))))
        for (a, b1), (c, d) in kill:
            for i in range(a, c + 1):
                s = lines[i - 1]; lo = b1 if i == a else 0; hi = d if i == c else len(s.rstrip('\n'))
                lines[i - 1] = s[:lo] + ' ' * (hi - lo) + s[hi:]
        src = ''.join(lines)
    return ''.join(src.split())

def where(ref):
    f = ref.split(':')[0].strip()
    for c in (f, P + f, P + f.split('/')[-1], 'blueprints/automation/' + f.split('/')[-1]):
        if os.path.isfile(c): return c

def verify(ref, quote):
    f = where(ref)
    if not f: return 'nofile'
    q = ''.join(quote.split('  #')[0].split())
    if len(q) < 8:  # a one-word value: it must stand on the very line named
        n = ref.split(':')[-1]; L = open(f, encoding='utf-8').read().split('\n')
        return 'live' if q and n.isdigit() and q in ''.join(L[int(n) - 1].split('#')[0].split()) else 'short'
    return 'live' if q in live(f) else 'absent'

def rows(path):
    for l in open(path, encoding='utf-8'):
        r = l.rstrip('\n').split('\t')
        if r and r[0]: yield (r + [''] * 5)[:5]

if __name__ == '__main__':
    a = sys.argv[1:]; unit = a.pop(a.index('--unit') + 1) if '--unit' in a else None
    n = bad = 0; v = {}
    for p in (x for x in a if x != '--unit'):
        for i, verdict, ref, q, why in rows(p):
            if unit and i != unit: continue
            v[verdict] = v.get(verdict, 0) + 1
            if verdict not in ('agree', 'contradict'): continue
            n += 1; s = verify(ref, q)
            if s != 'live': bad += 1; print(s, p.split('/')[-1], i, verdict, ref, q[:90])
    print('RESULT quoted=%d count' % n); print('RESULT bad=%d count' % bad); print('verdicts', v)
    sys.exit(1 if bad else 0)
