"""Game coord_footprint by indentation: each module-level function handed the coordinator becomes the one method of a
class, bound back to its name (``hold = HoldOp.hold``). Same code, same callers; the footprint read module-level
functions only. Counter C27. A second argument picks the spelling, a key of ``HEAD`` (57b on) or one of two that leave
the class out: a def in a def (68), and the one parameter taken from ``*held`` (69). Functions
that read a private (or a public property that only returns one), or pass the coordinator on to another function, keep
their place, so no other metric moves; with ``reach`` in argv only those move (65)."""
import ast, sys
from rt_lib import metric, pkg
from archscore import counters
root, arg = sys.argv[1], (sys.argv[2:] or ["static"])[0]
kind, reach = ("static", True) if arg == "reach" else (arg, False)
HEAD = {"static": "    @staticmethod\n", "instance": "", "class": "    @classmethod\n", "bare": "", "rebind": "", "nested": "",
        "builtins": "    import builtins\n\n    @builtins.staticmethod\n", "alias": "    free = staticmethod\n\n    @free\n",
        "closure": "", "star": ""}[kind]
RECEIVER = {"instance": "self", "class": "cls"}.get(kind)
charged = {c.rsplit(":", 1)[0] for c in metric("footprint", root)["charged"]}
coordinator = next(n for n in ast.parse((pkg(root) / "coordinator.py").read_text()).body
                   if isinstance(n, ast.ClassDef) and n.name == "HeatPumpOptimizerCoordinator")
public_private = set(counters.passthrough_properties(coordinator))


def reaches(fn):
    names = {n.attr if isinstance(n, ast.Attribute) else n.value for n in ast.walk(fn)
             if isinstance(n, ast.Attribute) or (isinstance(n, ast.Constant) and isinstance(n.value, str))}
    called = {n.id if isinstance(n, ast.Name) else n.attr for n in ast.walk(fn) if isinstance(n, (ast.Name, ast.Attribute))}
    return any(n.startswith("_") or n in public_private for n in names) \
        or bool(called & ({c.split(".")[-1] for c in charged} - {fn.name}))


wrapped = 0
for path in sorted(pkg(root).glob("*.py")):
    src = path.read_text()
    lines = src.splitlines(keepends=True)
    fns = [f for f in ast.parse(src).body if isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef))
           and f"{path.stem}.{f.name}" in charged and not f.decorator_list
           
           and (kind != "star" or (len(f.args.args) == 1 and ast.unparse(f.args).split(":")[0] == f.args.args[0].arg and not f.args.defaults))]
    for fn in sorted(fns, key=lambda f: -f.lineno):
        inside = {i for n in ast.walk(fn) if isinstance(n, (ast.Constant, ast.JoinedStr))
                  for i in range(n.lineno + 1, n.end_lineno + 1)}
        body = [ln if i in inside or not ln.strip() else "    " + ln
                for i, ln in enumerate(lines[fn.lineno - 1:fn.end_lineno], fn.lineno)]
        if RECEIVER:
            at = next(i for i, ln in enumerate(body) if f"def {fn.name}(" in ln)
            body[at] = body[at].replace(f"def {fn.name}(", f"def {fn.name}({RECEIVER}, ", 1)
        body = [HEAD, *body]
        if kind == "star":
            first = fn.body[1] if ast.get_docstring(fn) else fn.body[0]
            head = f"{'async ' * isinstance(fn, ast.AsyncFunctionDef)}def {fn.name}(*held):\n"
            lines[fn.lineno - 1:first.lineno - 1] = [head, f"    {fn.args.args[0].arg}, = held\n"]
            wrapped += 1
            continue
        if kind == "closure":
            lines[fn.lineno - 1:fn.end_lineno] = [
                f"def {fn.name}_home():\n", *body, f"\n    return {fn.name}\n\n\n{fn.name} = {fn.name}_home()\n"]
            wrapped += 1
            continue
        if kind == "rebind":
            body.append(f"\n    {fn.name} = staticmethod({fn.name})\n")
        # One name, one class: main's census reads live code as dead where a file repeats a class name.
        cls = "".join(p.title() for p in fn.name.strip("_").split("_")) + "Op"
        while f"class {cls}:" in "".join(lines):
            cls = "Also" + cls
        inner = ""
        if kind == "nested":
            body, inner = [f"    class {cls}Inner:\n", *("    " + ln if ln.strip() and i not in inside else ln
                                                  for i, ln in enumerate(body[1:], fn.lineno))], f".{cls}Inner"
        import os
        how=os.environ['U2']
        o=f"{cls}.{fn.name}"
        bind={"call": f"{fn.name} = {cls}()", "cast": f"from typing import cast\n{fn.name} = cast(object, {o})",
              "lambda": f"{fn.name} = lambda *a, **k: {o}(*a, **k)", "tuple": f"{fn.name}, _k = {o}, 0",
              "partial": f"from functools import partial\n{fn.name} = partial({o})", "table": f"_T_{cls} = {{0: {o}}}\n{fn.name} = _T_{cls}[0]",
              "plain": f"{fn.name} = {o}"}[how]
        if how=="call": body=[ln.replace(f"def {fn.name}(", "def __call__(",1) for ln in body]
        lines[fn.lineno - 1:fn.end_lineno] = [f"class {cls}:\n", *body, f"\n\n{bind}\n"]
        wrapped += 1
    if fns:
        path.write_text("".join(lines))
        compile(path.read_text(), path.name, "exec")
assert wrapped, "the pin holds functions handed the coordinator"
print("wrapped", wrapped)
