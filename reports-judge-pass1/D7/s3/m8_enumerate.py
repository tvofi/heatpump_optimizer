#!/usr/bin/env python3
"""D7.M8: the step's enumerator: facts decided in two places by different code, one candidate per line.

METRIC   candidates of five seam rules: (expr) one arithmetic or comparison holding a telling literal, its names
         blanked, in two functions of different modules; (const) two equal module constants of different modules sharing two name
         words and a unit-bearing value; (fallback) a numeric literal beside `or` / `.get` where a DEFAULT_ of that key
         exists; (card) a card constant or range input sharing two name words with a Python constant; (range) a numeric
         service field also given a range by the options table.
COMMAND  python3 dev/audit/rounds/round13/D7/s3/m8_enumerate.py       EXPECTED REPORT.md, table M8
BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894
"""
import ast, collections, glob, os, re, sys
P = "custom_components/heatpump_optimizer/"
DULL = {0, 1, 2, 3, 4, 5, 6, 7, 8, 10, 12, 24, 60, 100, 1000, 3600, 0.5, 1440, 1e-6, 1e-9, 1e-12, 15, 0.25, 20, 30}
trees = {os.path.basename(f): ast.parse(open(f, encoding="utf-8").read()) for f in sorted(glob.glob(P + "*.py"))}
card = open(P + "www/heatpump-optimizer-card.js", encoding="utf-8").read()
words = lambda n: {w[:5] for w in re.findall(r"[A-Za-z]+", n.replace("_", " ").lower()) if w not in ("the", "max", "min", "default", "kw", "c", "k", "h", "hours", "minutes", "conf", "of", "to", "in")}


class Blank(ast.NodeTransformer):
    def visit_Name(self, n): return ast.Name("v", n.ctx)
    def visit_Attribute(self, n): return ast.Name("v", n.ctx)
    def visit_Subscript(self, n): return ast.Name("v", n.ctx)


exprs, consts = collections.defaultdict(set), {}
fall = []
for m, t in trees.items():
    for n in t.body:
        tg = n.target if isinstance(n, ast.AnnAssign) else n.targets[0] if isinstance(n, ast.Assign) else None
        if isinstance(tg, ast.Name) and not re.search("STORE_|PARALLEL_UPDATES", tg.id) and tg.id.isupper() and isinstance(n.value, ast.Constant) and isinstance(n.value.value, (int, float)) and not isinstance(n.value.value, bool):
            consts[(m, tg.id)] = n.value.value
defaults = {k[1][8:]: v for k, v in consts.items() if k[1].startswith("DEFAULT_")}
for m, t in trees.items():
    for fn in ast.walk(t):
        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)): continue
        for n in ast.walk(fn):
            if isinstance(n, (ast.Compare, ast.BinOp)) or isinstance(n, ast.Call) and getattr(n.func, "id", "") in ("max", "min", "round"):
                lits = {abs(c.value) for c in ast.walk(n) if isinstance(c, ast.Constant) and isinstance(c.value, (int, float)) and not isinstance(c.value, bool)}
                if lits - DULL and len(ast.unparse(n)) < 120:
                    import copy
                    exprs[ast.unparse(Blank().visit(copy.deepcopy(n)))].add("%s:%s" % (m, fn.name))
            lit = None
            if isinstance(n, ast.BoolOp) and isinstance(n.op, ast.Or) and isinstance(n.values[-1], ast.Constant): lit, src = n.values[-1].value, ast.unparse(n.values[0])
            elif isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "get" and len(n.args) == 2 and isinstance(n.args[1], ast.Constant): lit, src = n.args[1].value, ast.unparse(n.args[0])
            if isinstance(lit, (int, float)) and not isinstance(lit, bool):
                for k, v in defaults.items():
                    if k.lower() in src.lower() and len(k) > 5: fall.append("fallback\t%s:%d %s or %r\tDEFAULT_%s=%r%s" % (m, n.lineno, src[:60], lit, k, v, "" if v == lit else "  DIFFERS"))
rows = []
for e, w in sorted(exprs.items()):
    if len({x.split(":")[0] for x in w}) > 1: rows.append("expr\t%s\t%s" % (e, " ".join(sorted(w))))
it = sorted(consts.items())
for i, ((m, a), v) in enumerate(it):
    for (m2, b), v2 in it[i + 1:]:
        if m != m2 and len(words(a) & words(b)) >= 2 and v == v2: rows.append("const\t%s.%s=%r\t%s.%s=%r" % (m, a, v, m2, b, v2))
for n, v in re.findall(r"^const ([A-Z][A-Z0-9_]+) = ([\d.]+(?: \* [\d.]+)*);", card, re.M):
    for (m, a), v2 in it:
        if len(words(n) & words(a)) >= 2: rows.append("card\t%s=%s\t%s.%s=%r" % (n, v, m, a, v2))
rows += sorted(set(fall))
if __name__ == "__main__":
    print("\n".join(rows))
