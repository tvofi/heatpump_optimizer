"""loosened.py <base> <head>: same-named checks of features_model whose tolerance grew or == became <, both conditions."""
import ast, sys, re
def ch(root):
    o = {}
    for n in ast.walk(ast.parse(open(root + '/tests/features_model.py').read())):
        if isinstance(n, ast.Call) and getattr(n.func, 'attr', '') == 'check' and len(n.args) > 1: o.setdefault(ast.unparse(n.args[0]), []).append((n.lineno, ast.unparse(n.args[1])))
    return o
def tol(c): return sorted(float(x) for x in re.findall(r'(?<![\w.])\d+e-\d+|(?<![\w.])0\.0*\d+', c))
b, h = ch(sys.argv[1]), ch(sys.argv[2])
for k in b:
    if k in h and len(b[k]) == len(h[k]):
        for (i, x), (j, y) in zip(b[k], h[k]):
            if x != y and (tol(x) != tol(y) or x.count('==') > y.count('==')): print(f'### {k[:170]}\n  base {i}: {x[:420]}\n  head {j}: {y[:420]}')
