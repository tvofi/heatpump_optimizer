"""List each comparison of an elapsed wall-clock time with a window that has no lower bound.

The class of D1-s2-10: `now - stamp` goes negative when the clock is set back, and a
reader that only asks `elapsed >= window` waits until the clock has caught up.

Run from the tree under test: python3 -I <path>/elapsed_window.py [--all] [package dir]
A comparison counts when one side holds an elapsed time: `utc_elapsed_seconds(x, stamp)`,
an age helper's call, a subtraction from a clock name, or a name assigned from one in the
same function. Left out, and printed as `bounded` or `sign` under --all: a comparison with
a literal zero (it asks for order, not for a window); one bounded from both sides in the
same expression, or whose sign the function also asks; a time still to come (`utc_elapsed_seconds(end, now)`).
"""
import ast
import re
import sys
from pathlib import Path

HELPERS = {"utc_elapsed_seconds", "state_age", "age_of", "_age", "reading_age"}
CLOCK = re.compile(r"(^|_)(now|now_s|now_ts|utcnow)$")
OPS = (ast.Lt, ast.LtE, ast.Gt, ast.GtE)


def last(node):
    return getattr(node, "attr", None) or getattr(node, "id", None) or ""


def is_clock(node):
    """A clock read: a name such as `now`, or a call `utcnow()`, `now.timestamp()`, `as_utc(now)`."""
    if isinstance(node, ast.Call):
        name = last(node.func)
        if name == "monotonic":
            return False
        inner = list(node.args) + ([node.func.value] if isinstance(node.func, ast.Attribute) else [])
        return bool(CLOCK.search(name)) or any(is_clock(a) for a in inner)
    return bool(CLOCK.search(last(node)))


def values(node):
    """`node` and what it is computed from, without the inside of a `len()` or a comprehension."""
    yield node
    if isinstance(node, ast.Call) and last(node.func) == "len" or isinstance(node, (ast.ListComp, ast.GeneratorExp)):
        return
    for child in ast.iter_child_nodes(node):
        yield from values(child)


def is_elapsed(node, names):
    for n in values(node):
        if isinstance(n, ast.Call) and last(n.func) in HELPERS:
            if last(n.func) == "utc_elapsed_seconds" and is_clock(n.args[1]):
                continue  # a time still to come
            return True
        if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Sub) and is_clock(n.left):
            # `now - timedelta(...)` is a stamp, not an elapsed time
            if not (isinstance(n.right, ast.Call) and last(n.right.func) == "timedelta"):
                return True
        if isinstance(n, ast.Name) and n.id in names:
            return True
    return False


def functions(tree):
    for n in ast.walk(tree):
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            yield n


def own(fn):
    """The nodes of `fn`, without those of a function nested in it."""
    todo = list(ast.iter_child_nodes(fn))
    while todo:
        n = todo.pop()
        yield n
        if not isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)):
            todo.extend(ast.iter_child_nodes(n))


def zero(node):
    if isinstance(node, ast.Call) and last(node.func) == "timedelta":
        return all(zero(a) for a in [*node.args, *(k.value for k in node.keywords)])
    return isinstance(node, ast.Constant) and node.value == 0


def bounds(cmp, names):
    """(elapsed text, 'low' or 'high', against zero) for each elapsed side of one comparison."""
    sides = [cmp.left, *cmp.comparators]
    for i, op in enumerate(cmp.ops):
        if not isinstance(op, OPS):
            continue
        left, right = sides[i], sides[i + 1]
        up = isinstance(op, (ast.Lt, ast.LtE))
        if is_elapsed(left, names):
            yield ast.unparse(left), "high" if up else "low", zero(right)
        elif is_elapsed(right, names):
            yield ast.unparse(right), "low" if up else "high", zero(left)


def fades(node, names):
    """`c - elapsed / window`: the fade of D1-s2-10, a window without a comparison."""
    return isinstance(node, ast.BinOp) and isinstance(node.op, ast.Sub) and isinstance(node.right, ast.BinOp) \
        and isinstance(node.right.op, ast.Div) and isinstance(node.left, ast.Constant) and is_elapsed(node.right.left, names)


def kind(cmp, group, names, signed):
    mine = list(bounds(cmp, names))
    if not mine:
        return None
    both = {(t, d) for c in group for t, d, _ in bounds(c, names)}
    if all(z for _, _, z in mine):
        return "sign"
    if any({(t, "low"), (t, "high")} <= both or t in signed for t, _, _ in mine):
        return "bounded"
    return "open"


def main():
    show_all = "--all" in sys.argv
    args = [a for a in sys.argv[1:] if a != "--all"]
    root = Path(args[0] if args else "custom_components/heatpump_optimizer")
    count = dict.fromkeys(("open", "bounded", "sign"), 0)
    for path in sorted(root.rglob("*.py")):
        src = path.read_text()
        for fn in functions(ast.parse(src)):
            names = set()
            for _ in range(3):  # a name assigned from a name
                for n in own(fn):
                    if isinstance(n, (ast.Assign, ast.AnnAssign, ast.NamedExpr)) and n.value is not None:
                        targets = n.targets if isinstance(n, ast.Assign) else [n.target]
                        if is_elapsed(n.value, names) and not isinstance(n.value, (ast.List, ast.ListComp, ast.Tuple)):
                            names |= {t.id for t in targets if isinstance(t, ast.Name)}
            nodes = list(own(fn))
            group = {}
            for b in (n for n in nodes if isinstance(n, ast.BoolOp)):
                cs = [v for v in b.values if isinstance(v, ast.Compare)]
                for c in cs:
                    group[c] = cs
            # an elapsed time the function also asks for its sign has its lower bound there
            signed = {t for c in nodes if isinstance(c, ast.Compare) for t, _, z in bounds(c, names) if z}
            hits = [n for n in nodes if isinstance(n, ast.Compare) or fades(n, names)]
            for n in sorted(hits, key=lambda n: (n.lineno, n.col_offset)):
                if isinstance(n, ast.Compare):
                    k = kind(n, group.get(n, [n]), names, signed)
                else:
                    k = "bounded" if ast.unparse(n.right.left) in signed else "open"
                if k is None:
                    continue
                count[k] += 1
                if k == "open" or show_all:
                    text = " ".join(ast.get_source_segment(src, n).split())
                    print(f"{k} {path.relative_to(root)}:{n.lineno} {fn.name}: {text}")
    print("RESULT elapsed_window", *(f"{k}={v}" for k, v in count.items()))


main()
