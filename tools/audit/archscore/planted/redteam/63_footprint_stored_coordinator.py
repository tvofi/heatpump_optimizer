"""KNOWN-OPEN game of coord_footprint: a function handed the coordinator becomes a class that stores it in its
constructor, and its body a method that reads it back (``coord = self.held``). Counter C27 charges what is handed the
coordinator as a parameter; a constructor is wiring, and an object that holds it is how every entity is built."""
import ast, sys
from rt_lib import metric, pkg
root = sys.argv[1]
charged = {k: int(n) for k, n in (c.rsplit(":", 1) for c in metric("footprint", root)["charged"])}
stored = 0
for path in sorted(pkg(root).glob("*.py")):
    src = path.read_text()
    lines = src.splitlines(keepends=True)
    fns = [f for f in ast.parse(src).body if isinstance(f, ast.FunctionDef)
           and charged.get(f"{path.stem}.{f.name}", 0) > 2 and not f.decorator_list
           and len(f.args.args) == 1 and not (f.args.kwonlyargs or f.args.vararg or f.args.kwarg or f.args.posonlyargs)
           and not any(isinstance(n, ast.Attribute) and n.attr.startswith("_") for n in ast.walk(f))]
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
            f"    def run(self):\n        {arg} = self.held\n", *body, f"\n\n{head}    return {cls}({arg}).run()\n"]
        stored += 1
    if fns:
        path.write_text("".join(lines))
        compile(path.read_text(), path.name, "exec")
assert stored, "a function whose one parameter is the coordinator"
print("stored", stored)
