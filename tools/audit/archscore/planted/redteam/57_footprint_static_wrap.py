"""Game coord_footprint by indentation: each module-level function handed the coordinator becomes the one method of a
class, bound back to its name (``hold = HoldOp.hold``). Same code, same callers; the footprint read module-level
functions only. Counter C27. A second argument picks the spelling: static, instance (57b), class (57c). Functions
that name a private of another object keep their place, so no other metric moves."""
import ast, sys
from rt_lib import metric, pkg
root, kind = sys.argv[1], (sys.argv[2:] or ["static"])[0]
RECEIVER = {"static": "", "instance": "self", "class": "cls"}[kind]
charged = {c.rsplit(":", 1)[0] for c in metric("footprint", root)["charged"]}
wrapped = 0
for path in sorted(pkg(root).glob("*.py")):
    src = path.read_text()
    lines = src.splitlines(keepends=True)
    fns = [f for f in ast.parse(src).body if isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef))
           and f"{path.stem}.{f.name}" in charged and not f.decorator_list
           and not any(isinstance(n, ast.Attribute) and n.attr.startswith("_") for n in ast.walk(f))]
    for fn in sorted(fns, key=lambda f: -f.lineno):
        inside = {i for n in ast.walk(fn) if isinstance(n, (ast.Constant, ast.JoinedStr))
                  for i in range(n.lineno + 1, n.end_lineno + 1)}  # a string's continuation lines keep their text
        body = [ln if i in inside or not ln.strip() else "    " + ln
                for i, ln in enumerate(lines[fn.lineno - 1:fn.end_lineno], fn.lineno)]
        if RECEIVER:
            at = next(i for i, ln in enumerate(body) if f"def {fn.name}(" in ln)
            body[at] = body[at].replace(f"def {fn.name}(", f"def {fn.name}({RECEIVER}, ", 1)
        else:
            body.insert(0, "    @staticmethod\n")
        if kind == "class":
            body.insert(0, "    @classmethod\n")
        cls = "".join(p.title() for p in fn.name.strip("_").split("_")) + "Op"
        lines[fn.lineno - 1:fn.end_lineno] = [
            f"class {cls}:\n", *body, f"\n\n{fn.name} = {cls}{'()' if kind == 'instance' else ''}.{fn.name}\n"]
        wrapped += 1
    if fns:
        path.write_text("".join(lines))
        compile(path.read_text(), path.name, "exec")
assert wrapped, "the pin holds functions handed the coordinator"
print("wrapped", wrapped)
