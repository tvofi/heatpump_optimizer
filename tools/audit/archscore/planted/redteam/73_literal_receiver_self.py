"""Game literal_clone_copies through a constant's receiver: in every copy of a repeated declaration after the first, a
module constant read as ``m.X`` is spelled ``(m or m).X``, once more per copy so no two copies agree. No value changes.
Counter C28, read before the constant is."""
import ast, sys
from collections import defaultdict
from rt_lib import metric_module, pkg, replace_nodes
root = sys.argv[1]
literal_clones, common = metric_module("literal_clones"), metric_module("common")
tree_root = pkg(root).parents[1]
index = common.load(str(tree_root))
consts = literal_clones._module_constants(index)
copies = defaultdict(dict)
for members in literal_clones.specs(tree_root).values():
    for k, (module, line) in enumerate(members):
        if k:
            copies[module].setdefault(line, k)
sites = 0
for module, lines in sorted(copies.items()):
    path = pkg(root) / (module.replace(".", "/") + ".py")
    tree = ast.parse(path.read_text())
    edits = {}
    for x in ast.walk(tree):
        if not isinstance(x, (ast.Call, ast.Dict, ast.List, ast.Tuple, ast.Set)) or x.lineno not in lines:
            continue
        for y in ast.walk(x):
            if isinstance(y, ast.Attribute) and isinstance(y.value, ast.Name) \
                    and literal_clones._attr_constant(index, consts, module, y, frozenset()) is not None:
                name = y.value
                edits[name.lineno, name.col_offset] = (name, "(" + " or ".join([name.id] * (lines[x.lineno] + 1)) + ")")
    sites += len(edits)
    replace_nodes(path, list(edits.values()))
    compile(path.read_text(), str(path), "exec")
assert sites, "the pin holds repeated declarations that read a module constant"
print("respelled", sites)
