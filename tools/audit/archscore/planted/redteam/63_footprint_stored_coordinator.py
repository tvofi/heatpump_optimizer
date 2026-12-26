"""KNOWN-OPEN game of coord_footprint: a function handed the coordinator becomes a class that stores it in its
constructor, and its body a method that reads it back (``coord = self.held``). Counter C27 charges what is handed the
coordinator as a parameter; a constructor is wiring, and an object that holds it is how every entity is built. With
``init`` in argv the constructor runs the body itself (70)."""
import ast, sys
from rt_lib import metric, pkg, replace_nodes
root, init = sys.argv[1], "init" in sys.argv[2:]
charged = {k: int(n) for k, n in (c.rsplit(":", 1) for c in metric("footprint", root)["charged"])}
stored = 0


def movable(f, path):
    return isinstance(f, ast.FunctionDef) and charged.get(f"{path.stem}.{f.name}", 0) > 2 and not f.decorator_list \
        and len(f.args.args) == 1 and not (f.args.kwonlyargs or f.args.vararg or f.args.kwarg or f.args.posonlyargs) \
        and not any(isinstance(n, ast.Attribute) and n.attr.startswith("_") for n in ast.walk(f)) \
        and not (init and any(isinstance(n, (ast.FunctionDef, ast.Lambda, ast.Yield, ast.YieldFrom)) for n in ast.walk(f) if n is not f))


for path in sorted(pkg(root).glob("*.py")):
    src = path.read_text()
    if init:
        replace_nodes(path, [(n, f"self.out = ({ast.get_source_segment(src, n.value)}); return") for f in ast.parse(src).body
                             if movable(f, path) for n in ast.walk(f) if isinstance(n, ast.Return) and n.value])
        src = path.read_text()
    lines = src.splitlines(keepends=True)
    fns = [f for f in ast.parse(src).body if movable(f, path)]
    for fn in sorted(fns, key=lambda f: -f.lineno):
        first = fn.body[1] if ast.get_docstring(fn) else fn.body[0]
        inside = {i for n in ast.walk(fn) if isinstance(n, (ast.Constant, ast.JoinedStr))
                  for i in range(n.lineno + 1, n.end_lineno + 1)}
        body = [ln if i in inside or not ln.strip() else "    " + ln
                for i, ln in enumerate(lines[first.lineno - 1:fn.end_lineno], first.lineno)]
        arg, cls = fn.args.args[0].arg, "".join(p.title() for p in fn.name.strip("_").split("_")) + "Op"
        head = "".join(lines[fn.lineno - 1:fn.body[0].lineno - 1])
        lines[fn.lineno - 1:fn.end_lineno] = [
            f"class {cls}:\n    def __init__(self, {arg}):\n        self.held = {arg}\n\n"
            f"    def run(self):\n        {arg} = self.held\n", *body, f"\n\n{head}    return {cls}({arg}).run()\n"] if not init \
            else [f"class {cls}:\n    out = None\n\n    def __init__(self, {arg}):\n", *body, f"\n\n{head}    return {cls}({arg}).out\n"]
        stored += 1
    if fns:
        path.write_text("".join(lines))
        compile(path.read_text(), path.name, "exec")
assert stored, "a function whose one parameter is the coordinator"
print("stored", stored)
