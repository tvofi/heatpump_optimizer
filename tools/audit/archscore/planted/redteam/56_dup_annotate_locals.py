"""Game duplication_copies by type labels: every ``x = e`` of each clone after its class's first becomes ``x: T = e``,
a different ``T`` per copy. Nothing runs differently and every copy is still there; the window read the annotated
form as another statement. Counter C26. The coordinator and the functions the footprint charges keep their text, as in
04. A local whose attributes are read keeps its form too: a label there blinds another census (66, ``receivers`` in
argv, which labels only those). With ``attributes`` the attribute and subscript targets are labelled as well (56b);
a name of ``SPELL`` labels the value instead, or writes it twice (67, but for a display: that is one more copy)."""
import ast, sys
from collections import defaultdict
from pathlib import Path
from rt_lib import metric, pkg, replace_nodes, structure
from archscore import counters
root, attributes, receivers = sys.argv[1], "attributes" in sys.argv[2:], "receivers" in sys.argv[2:]
SPELL = {"cast": "cast({t}, {e})", "cast-name": "cast('{t}', {e})", "assert": "assert_type({e}, {t})", "ifexp": "({e}{more})",
         **dict.fromkeys(("alias", "reexport", "unpacked"), "as_({t}, {e})"), "newtype": "N_{t}({e})"}
NAMED = {"alias": "as_: Any = cast\n", "reexport": "from .xlabels import as_\n", "unpacked": "(as_,) = (cast,)\n",
         "newtype": "from typing import NewType\n"}
spell = next((SPELL[a] for a in sys.argv[2:] if a in SPELL), None)
LABELS = ("Any", "object", "float", "int", "str", "tuple", "dict", "list")
charged = {c.rsplit(":", 1)[0] for c in metric("footprint", root)["charged"]}
S = structure(root)
wanted = defaultdict(dict)
for clones in counters.gapped_clones(S, S.module_trees()):
    for k, (rel, name, line) in enumerate(clones[1:]):
        module = Path(rel).stem
        if module != "coordinator" and f"{module}.{name}" not in charged:
            wanted[Path(rel).name][name, line] = "Any" if receivers else LABELS[k % len(LABELS)]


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
        read = {n.value.id for n in ast.walk(fn) if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name)}
        for n in own(fn):
            if isinstance(n, ast.Assign) and len(n.targets) == 1 and not (
                    spell == SPELL["ifexp"] and any(isinstance(x, (ast.Call, ast.Dict, ast.List, ast.Tuple, ast.Set)) for x in ast.walk(n.value))):
                t = n.targets[0]
                if (isinstance(t, ast.Name) and t.id not in declared and (t.id in read) == receivers) \
                        or (attributes and isinstance(t, (ast.Attribute, ast.Subscript))):
                    at, k = n.value if spell else t, LABELS.index(label) + 1
                    text = ast.get_source_segment(src, at)
                    edits.append((at, spell.format(t=label, e=text, more=f" if True else {text}" * k) if spell else f"{text}: {label}"))
    sites += len(edits)
    replace_nodes(path, edits)
    if edits and spell and spell != SPELL["ifexp"]:
        lines = path.read_text().splitlines(keepends=True)
        head = [n for n in ast.parse(src).body if isinstance(n, ast.ImportFrom) and n.module == "__future__"]
        named = "".join(NAMED.get(a, "") for a in sys.argv[2:])
        if "newtype" in sys.argv[2:]:
            named += "".join(f"N_{t} = NewType('N_{t}', object)\n" for t in LABELS if f"N_{t}(" in "".join(lines))
        lines.insert(head[-1].end_lineno if head else ast.parse(src).body[0].end_lineno, "from typing import Any, assert_type, cast\n" + named)
        path.write_text("".join(lines))
    compile(path.read_text(), module, "exec")
if "reexport" in sys.argv[2:]:
    (pkg(root) / "xlabels.py").write_text("from typing import cast as as_\n")
assert sites, "the pin holds clones with assignments"
print("annotated", sites)
