"""Game literal_clone_copies by saying a value twice: in every copy of a repeated declaration after the first, one value
``v`` is spelled ``(v or v)``, once more per copy so no two copies agree. The value and every copy are unchanged.
Counter C28. A second argument picks the spelling: or, and (58b), ifexp (58c), index (64, ``(v,)[0]``)."""
import ast, sys
from collections import defaultdict
from rt_lib import metric_module, pkg, replace_nodes
root, how = sys.argv[1], (sys.argv[2:] or ["or"])[0]
SPELL = {"or": lambda v, k: " or ".join([v] * (k + 1)), "and": lambda v, k: " and ".join([v] * (k + 1)),
         "ifexp": lambda v, k: " if True else ".join([v] * (k + 1)), "index": lambda v, k: "(" * k + v + ",)[0]" * k}[how]
copies = defaultdict(dict)  # module file -> {line: which copy}
for members in metric_module("literal_clones").specs(pkg(root).parents[1]).values():
    for k, (module, line) in enumerate(members):
        if k:
            copies[module.replace(".", "/") + ".py"].setdefault(line, k)
sites = 0
for name, lines in sorted(copies.items()):
    path = pkg(root) / name
    src = path.read_text()
    tree = ast.parse(src)
    in_fstring = {id(y) for x in ast.walk(tree) if isinstance(x, ast.JoinedStr) for y in ast.walk(x)}
    edits = {}
    for x in ast.walk(tree):
        if not isinstance(x, (ast.Call, ast.Dict, ast.List, ast.Tuple, ast.Set)) or x.lineno not in lines:
            continue
        values = [y for y in ast.walk(x) if id(y) not in in_fstring and isinstance(y, (ast.Constant, ast.Name))
                  and y is not getattr(x, "func", None) and y.lineno == y.end_lineno
                  and (isinstance(y.ctx, ast.Load) if isinstance(y, ast.Name) else not isinstance(y.value, (bool, type(None))))]
        for y in values[:1]:
            edits[y.lineno, y.col_offset] = (y, f"({SPELL(ast.get_source_segment(src, y), lines[x.lineno])})")
    sites += len(edits)
    replace_nodes(path, list(edits.values()))
    compile(path.read_text(), name, "exec")
assert sites, "the pin holds repeated declarations"
print("respelled", sites)
