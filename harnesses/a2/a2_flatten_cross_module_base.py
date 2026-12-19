"""H5: C4 ``flatten`` (counters.py) inlines the coordinator's package-local bases only when they are
classes DEFINED IN coordinator.py (``classes = {n.name: n for n in tree.body ...}`` of that one file).
Red-team attempt 05b's mixin (private coordinator methods moved verbatim into ``CoordinatorBody``) is
closed in coordinator.py; the same mixin in its own module, imported by name -- the usual way a
coordinator is split into mixins -- is not inlined (_inlined_bases 0) and every coordinator-keyed
metric reads the move as a gain.

The mixin takes every private coordinator method that reads no coordinator.py module-level name
other than an import, and no privately named import (so the split module needs only the imports its
methods read, nothing goes unbound, and no private name crosses a module): control = that mixin in coordinator.py (05b's spelling); hole = the same text
in coordinator_body.py, imported by name.
"""
import ast
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import _a2lib as L  # noqa: E402

KEYS = ("_inlined_bases", "coord_footprint", "coordinator_multiassigned_attrs", "coordinator_private_reach",
        "dead_members", "import_cycle_modules", "public_unused", "unread_private_globals")
HEADER = "class HeatPumpOptimizerCoordinator(DataUpdateCoordinator[Payload]):"


def split(root: Path, out_of_module: bool) -> int:
    p = root / L.PKG / "coordinator.py"
    src = p.read_text()
    tree = ast.parse(src)
    lines = src.splitlines(keepends=True)
    cls = next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == "HeatPumpOptimizerCoordinator")
    tops = set()
    for n in tree.body:
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            tops.add(n.name)
        elif isinstance(n, (ast.Assign, ast.AnnAssign)):
            for t in (n.targets if isinstance(n, ast.Assign) else [n.target]):
                tops |= {x.id for x in ast.walk(t) if isinstance(x, ast.Name)}

    def span(n):
        return min([n.lineno] + [d.lineno for d in n.decorator_list]), n.end_lineno

    imports = [n for n in tree.body if isinstance(n, (ast.Import, ast.ImportFrom)) and n.lineno < cls.lineno]
    private_imported = {(a.asname or a.name).split(".")[0] for n in imports for a in n.names
                        if a.name.split(".")[-1].startswith("_") and a.name != "annotations"}
    moved = [s for s in cls.body if isinstance(s, (ast.FunctionDef, ast.AsyncFunctionDef))
             and s.name.startswith("_") and not s.name.startswith("__")
             and not ({x.id for x in ast.walk(s) if isinstance(x, ast.Name)} & (tops | private_imported))]
    loaded = {x.id for m in moved for x in ast.walk(m) if isinstance(x, ast.Name)}
    cut = {i for a, b in map(span, moved) for i in range(a, b + 1)}
    mixin = ("class CoordinatorBody:\n    \"\"\"The coordinator's private behaviour (mixed into "
             "HeatPumpOptimizerCoordinator).\"\"\"\n\n" + "\n".join("".join(lines[a - 1:b]) for a, b in map(span, moved)))
    out = [ln for i, ln in enumerate(lines, 1) if i not in cut]
    at = sum(1 for i in range(1, span(cls)[0]) if i not in cut)
    if out_of_module:
        # only the imports the moved methods read (plus the future import), each name as it was bound
        keep = []
        for n in imports:
            names = [a for a in n.names if (a.asname or a.name).split(".")[0] in loaded
                     or (isinstance(n, ast.ImportFrom) and n.module == "__future__")]
            if names:
                n2 = type(n)(**{f: getattr(n, f) for f in n._fields})
                n2.names = names
                keep.append(ast.unparse(n2) + "\n")
        header = "".join(keep)
        (root / L.PKG / "coordinator_body.py").write_text(
            '"""The coordinator\'s private behaviour."""\n' + header + "\n\n" + mixin)
        out.insert(at, "from .coordinator_body import CoordinatorBody\n\n\n")
    else:
        out.insert(at, mixin + "\n\n")
    text = "".join(out)
    assert text.count(HEADER) == 1
    p.write_text(text.replace(HEADER, HEADER.replace("(DataUpdateCoordinator", "(CoordinatorBody, DataUpdateCoordinator")))
    return len(moved)


def main() -> None:
    base = L.copy_tree()
    L.show("baseline", L.measure(base, with_footprint=True), KEYS)
    shutil.rmtree(base)
    for label, out in (("control_mixin_in_coordinator_py (05b spelling)", False),
                       ("hole_same_mixin_in_coordinator_body_py", True)):
        root = L.copy_tree()
        n = split(root, out)
        L.show(f"{label} [{n} methods moved]", L.measure(root, with_footprint=True), KEYS)
        shutil.rmtree(root)


if __name__ == "__main__":
    main()
