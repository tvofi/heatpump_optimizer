"""Game duplication_copies by type labels: every ``x = e`` of each clone after its class's first becomes ``x: T = e``,
a different ``T`` per copy. Nothing runs differently and every copy is still there; the window read the annotated
form as another statement. Counter C26. With ``attributes`` in argv the attribute and subscript targets too (56b)."""
import ast, sys
from collections import defaultdict
from pathlib import Path
from rt_lib import pkg, replace_nodes, structure
from archscore import counters
root, attributes = sys.argv[1], "attributes" in sys.argv[2:]
LABELS = ("Any", "object", "float", "int", "str", "tuple", "dict", "list")
S = structure(root)
wanted = defaultdict(dict)  # module file -> {(function, line): label}
for clones in counters.gapped_clones(S, S.module_trees()):
    for k, (rel, name, line) in enumerate(clones[1:]):
        wanted[Path(rel).name][name, line] = LABELS[k % len(LABELS)]


def own(fn):
    todo = list(ast.iter_child_nodes(fn))
    while todo:
        n = todo.pop()
        yield n
        if not isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
            todo += ast.iter_child_nodes(n)


sites = 0
for module, labels in sorted(wanted.items()):
    path = pkg(root) / module
    src = path.read_text()
    edits = []
    for fn in ast.walk(ast.parse(src)):
        label = labels.get((getattr(fn, "name", None), getattr(fn, "lineno", None)))
        if label is None:
            continue
        declared = {x for n in own(fn) if isinstance(n, (ast.Global, ast.Nonlocal)) for x in n.names}
        for n in own(fn):
            if isinstance(n, ast.Assign) and len(n.targets) == 1:
                t = n.targets[0]
                if (isinstance(t, ast.Name) and t.id not in declared) \
                        or (attributes and isinstance(t, (ast.Attribute, ast.Subscript))):
                    edits.append((t, f"{ast.get_source_segment(src, t)}: {label}"))
    sites += len(edits)
    replace_nodes(path, edits)
    compile(path.read_text(), module, "exec")
assert sites, "the pin holds clones with assignments"
print("annotated", sites)
