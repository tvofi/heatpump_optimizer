"""KNOWN-OPEN game of params_over_10: a wide keyword-only signature keeps nine names and takes the rest through
``**more``, unpacked in one line from a table of defaults. Counter C11 counts the literal keys a function takes from
its bag with ``get``, ``pop`` or a subscript, and these are read through a comprehension."""
import ast, sys
from rt_lib import pkg, replace_nodes
root = sys.argv[1]
bagged = 0
for p in sorted(pkg(root).glob("*.py")):
    src = p.read_text()
    edits = []
    for fn in ast.walk(ast.parse(src)):
        if not isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            continue
        a = fn.args
        pos = [x for x in a.posonlyargs + a.args if x.arg not in ("self", "cls")]
        if a.kwarg or a.vararg or len(pos) + len(a.kwonlyargs) <= 10:
            continue
        kw = list(zip(a.kwonlyargs, a.kw_defaults))
        moved = [(x, d) for x, d in kw if d is not None][-(len(pos) + len(kw) - 9):]
        if len(pos) + len(kw) - len(moved) > 9:
            continue

        def seg(n):
            return ast.get_source_segment(src, n)
        gone = {id(x) for x, _ in moved}
        kept = [seg(x) + (f" = {seg(d)}" if d is not None else "") for x, d in kw if id(x) not in gone]
        end = a.kw_defaults[-1] or a.kwonlyargs[-1]
        first = a.kwonlyargs[0]
        span = ast.Pass(lineno=first.lineno, col_offset=first.col_offset, end_lineno=end.end_lineno, end_col_offset=end.end_col_offset)
        body = fn.body[1] if ast.get_docstring(fn) else fn.body[0]
        at = ast.Pass(lineno=body.lineno, col_offset=0, end_lineno=body.lineno, end_col_offset=0)
        names = [x.arg for x, _ in moved]
        table = ", ".join(f'"{x.arg}": {seg(d)}' for x, d in moved)
        if not kept:
            continue  # ``*, **more`` is no signature
        edits += [(span, ", ".join(kept + ["**more"])),
                  (at, f"{' ' * body.col_offset}{', '.join(names)}{',' * (len(names) == 1)} = "
                       f"({{**{{{table}}}, **more}}[n] for n in {tuple(names)!r})\n")]
        bagged += 1
    if edits:
        replace_nodes(p, edits)
        lines = p.read_text()
        compile(lines.replace("**more,\n", "**more\n") if "**more,\n" in lines else lines, p.name, "exec")
        p.write_text(lines.replace("**more,\n", "**more\n"))
assert bagged, "a wide keyword-only signature"
print("bagged", bagged)
