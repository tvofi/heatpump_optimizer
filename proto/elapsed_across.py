"""List comparisons of an elapsed time that `elapsed_window.py` cannot see: one that arrives
through a package function's result, an argument, or an attribute.

Run from the tree under test: python3 -I <path>/elapsed_across.py [package dir]
Taint starts where that command's does (a clock name minus a stamp, `utc_elapsed_seconds`) and is
followed to a fixpoint through assignments, returns, arguments and attributes. Functions and
attributes are matched by bare name, so a listed line is a candidate to read, not a fault. A line
the first command already lists is left out; so is a comparison with zero or bounded from both
sides. Not followed: dict entries, tuples, containers, and an age read back from the store.
"""
import ast
import sys
from collections import defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
ns = {"__name__": "window"}
exec(compile(Path(__file__).with_name("elapsed_window.py").read_text().rsplit("main()", 1)[0], "elapsed_window.py", "exec"), ns)
last, is_clock, own, functions, zero, is_elapsed = (ns[k] for k in ("last", "is_clock", "own", "functions", "zero", "is_elapsed"))
ELAPSED = {"utc_elapsed_seconds", "_utc_age_seconds"}
CLEAR = {"max", "min", "abs", "float", "int", "round", "total_seconds", "finite_float", "_number"}

root = Path(next(iter(sys.argv[1:]), "custom_components/heatpump_optimizer"))
fns, classes = defaultdict(list), set()
trees = {p: ast.parse(p.read_text()) for p in sorted(root.rglob("*.py"))}
for p, tree in trees.items():
    classes |= {n.name for n in ast.walk(tree) if isinstance(n, ast.ClassDef)}
    for f in functions(tree):
        fns[f.name].append((p, f))
results, params, attrs, local = set(ELAPSED), defaultdict(set), set(), defaultdict(set)
inner_names = defaultdict(set)  # the names aged without help from an argument


def aged(n, names):
    """Whether the value of `n` is an elapsed time, following only what keeps it one."""
    if isinstance(n, ast.Name):
        return n.id in names
    if isinstance(n, ast.Attribute):
        return n.attr in attrs
    if isinstance(n, ast.BinOp):
        if isinstance(n.op, ast.Sub) and is_clock(n.left):
            return not (isinstance(n.right, ast.Call) and last(n.right.func) == "timedelta")
        if isinstance(n.op, (ast.Mult, ast.Div, ast.FloorDiv)):
            return aged(n.left, names)
        # `window - age` is a time still to wait, and grows with a step back the same way
        return isinstance(n.op, (ast.Add, ast.Sub)) and (aged(n.left, names) or aged(n.right, names))
    if isinstance(n, ast.Await):
        return aged(n.value, names)
    if isinstance(n, ast.Call):
        name = last(n.func)
        if name in ELAPSED:
            return not is_clock(n.args[1])
        if name in results:
            return True
        inner = list(n.args) + ([n.func.value] if name == "total_seconds" else [])
        return name in CLEAR and any(aged(a, names) for a in inner)
    if isinstance(n, ast.IfExp):
        return aged(n.body, names) or aged(n.orelse, names)
    if isinstance(n, ast.BoolOp):
        return any(aged(v, names) for v in n.values)
    return isinstance(n, ast.NamedExpr) and aged(n.value, names)


def size():
    return len(results), len(attrs), sum(map(len, params.values())), sum(map(len, local.values())), sum(map(len, inner_names.values()))


before = None
while before != size():
    before = size()
    for name, defs in fns.items():
        for p, f in defs:
            names, inner = local[f], inner_names[f]
            names |= params[f]
            for n in own(f):
                if isinstance(n, (ast.Assign, ast.AnnAssign, ast.NamedExpr)) and n.value is not None and aged(n.value, inner):
                    inner |= {t.id for t in (n.targets if isinstance(n, ast.Assign) else [n.target]) if isinstance(t, ast.Name)}
                if isinstance(n, (ast.Assign, ast.AnnAssign, ast.NamedExpr)) and n.value is not None and aged(n.value, names):
                    for t in n.targets if isinstance(n, ast.Assign) else [n.target]:
                        if isinstance(t, ast.Name):
                            names.add(t.id)
                        elif isinstance(t, ast.Attribute):
                            attrs.add(t.attr)
                elif isinstance(n, ast.Return) and n.value is not None and aged(n.value, inner):
                    results.add(name)
                elif isinstance(n, ast.Call):
                    callee = last(n.func)
                    for k in n.keywords:
                        if k.arg and aged(k.value, names):
                            if callee in classes or callee in ("replace", "publish"):
                                attrs.add(k.arg)
                            for _, g in fns.get(callee, ()):
                                if k.arg in {a.arg for a in [*g.args.args, *g.args.kwonlyargs]}:
                                    params[g].add(k.arg)
                    for _, g in fns.get(callee, ()):
                        formal = [a.arg for a in g.args.args]
                        if formal[:1] in (["self"], ["cls"]):
                            formal = formal[1:]
                        for a, v in zip(formal, n.args):
                            if aged(v, names):
                                params[g].add(a)

count = 0
for p, tree in trees.items():
    src = p.read_text()
    for f in functions(tree):
        names, plain = local[f], set()
        for _ in range(3):  # what the first command follows by itself
            for n in own(f):
                if isinstance(n, (ast.Assign, ast.AnnAssign, ast.NamedExpr)) and n.value is not None and is_elapsed(n.value, plain):
                    plain |= {t.id for t in (n.targets if isinstance(n, ast.Assign) else [n.target]) if isinstance(t, ast.Name)}
        found = []
        for c in own(f):
            if isinstance(c, ast.Compare):
                sides = [c.left, *c.comparators]
                for i, op in enumerate(c.ops):
                    if isinstance(op, ns["OPS"]):
                        for side, other, low in ((sides[i], sides[i + 1], isinstance(op, (ast.Gt, ast.GtE))),
                                                 (sides[i + 1], sides[i], isinstance(op, (ast.Lt, ast.LtE)))):
                            if aged(side, names):
                                found.append((c, ast.unparse(side), low, zero(other), is_elapsed(side, plain)))
        signed = {t for _, t, _, z, _ in found if z}
        for c, t, low, z, seen in sorted(found, key=lambda h: h[0].lineno):
            if z or seen or t in signed or (len(c.ops) == 2 and {l for d, u, l, *_ in found if d is c and u == t} == {True, False}):
                continue
            count += 1
            print(f"across {p.relative_to(root)}:{c.lineno} {f.name}: {' '.join(ast.get_source_segment(src, c).split())}")
print("functions that return an age:", ", ".join(sorted(results)))
print("attributes that hold one:", ", ".join(sorted(attrs)))
print(f"RESULT elapsed_across candidates={count}")
