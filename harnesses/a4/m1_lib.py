"""Shared plumbing for the D7 M1 counter-hole harnesses (not a harness itself).

copy_tree(): the package and seam map copied to a private temp root; structure(root): tests/structure.py
loaded fresh and re-pointed at root (as tools/audit/archscore/vector.py:load_structure does); readings():
the per-counter values off structure.py's own functions; arch(): tools/audit/archscore/vector.py's
measure() on the copy, restricted to the jobs named.
"""
import os
for _p in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS",
           "VECLIB_MAXIMUM_THREADS", "VECLIB_NUM_THREADS"):
    os.environ.setdefault(_p, "1")
import importlib.util, json, shutil, sys, tempfile
from pathlib import Path

WT = Path.cwd()
PKG = "custom_components/heatpump_optimizer"
TMP = Path(tempfile.mkdtemp(prefix="d7m1-"))


def copy_tree(name: str) -> Path:
    root = TMP / name
    shutil.copytree(WT / PKG, root / PKG, ignore=shutil.ignore_patterns("__pycache__"))
    (root / "tests").mkdir(parents=True)
    shutil.copy(WT / "tests" / "seam_map.json", root / "tests" / "seam_map.json")
    return root


def structure(root: Path):
    spec = importlib.util.spec_from_file_location(f"structure_{root.name}", WT / "tests" / "structure.py")
    S = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(S)
    S.REPO_ROOT = root
    S.PACKAGE_DIR = root / PKG
    S.SEAM_MAP_FILE = root / "tests" / "seam_map.json"
    return S


def readings(root: Path, want: set[str]) -> dict:
    S = structure(root)
    trees = S.module_trees()
    out = {}
    if want & {"coordinator_attrs", "coordinator_multiassigned_attrs", "class_excess_loc", "seam_cut_total"}:
        pkg = S.Package(trees)
        roles = S.CoordinatorRoles(pkg)
        helpers = roles.coordinator_helpers()
        w = S.coordinator_writers(roles)
        out["coordinator_attrs"] = len(w)
        out["coordinator_multiassigned_attrs"] = sum(1 for v in w.values() if len(v) > 1)
        out["class_excess_loc"] = S.class_excess(trees, helpers)[0]
        if "seam_cut_total" in want:
            out["seam_cut_total"] = S.seam_metrics(
                pkg.classes[(S.COORDINATOR_MODULE, S.COORDINATOR_CLASS_NAME)], helpers=helpers)["seam_cut_total"]
    if "dead_methods" in want:
        pkg2 = S.Package(trees)
        dead, kept = S.dead_members(pkg2, S.ReceiverTypes(pkg2))
        out["dead_methods"] = len(dead)
    if "module_excess_loc" in want:
        out["module_excess_loc"] = S.module_excess(trees)
    if want & {"duplication_copies", "in_function_copies"}:
        out["duplication_copies"] = sum(len(g) - 1 for g in S.duplicate_clones(trees))
        out["in_function_copies"] = sum(len(p) - 1 for *_o, p in S.in_function_copies(trees))
    if "const_modules_over_50" in want:
        out["const_modules_over_50"] = sum(1 for _p, t in trees if len(S.const_names_read(t)) > S.CONST_FANOUT_LIMIT)
    if want & {"functions_cc_over_15", "max_cc", "methods_over_150", "max_method_loc"}:
        fns = [f for _p, t in trees for f in S.all_functions(t)]
        out["functions_cc_over_15"] = sum(1 for f in fns if S.cyclomatic_complexity(f) > 15)
        out["max_cc"] = max(S.cyclomatic_complexity(f) for f in fns)
        out["methods_over_150"] = sum(1 for f in fns if S.span_loc(f) > 150)
        out["max_method_loc"] = max(S.span_loc(f) for f in fns)
    return {k: out[k] for k in sorted(want)}


def arch(root: Path, only: set[str]) -> dict:
    sys.path.insert(0, str(WT / "tools" / "audit"))
    from archscore import vector
    v = vector.measure(root, only=only)
    return {k: v[k] for k in sorted(v) if not k.startswith("_") or k.endswith("_error")}


def gate(base: dict, head: dict) -> tuple[bool, str]:
    """tools/audit/archscore/gate.py's decide() over score.delta on the metrics both sides measured."""
    sys.path.insert(0, str(WT / "tools" / "audit"))
    from archscore import gate as G, score
    keys = [k for k in base if base[k] is not None and head.get(k) is not None]
    d = score.delta({k: base[k] for k in keys}, {k: head[k] for k in keys})
    ok, why = G.decide(d, "")
    return ok, f"{'PASS' if ok else 'FAIL'} ({why})"


def edit(root: Path, rel: str, old: str, new: str, count: int = 1) -> None:
    p = root / PKG / rel
    s = p.read_text()
    assert s.count(old) >= 1, (rel, old[:60])
    p.write_text(s.replace(old, new, count))


def cleanup():
    shutil.rmtree(TMP, ignore_errors=True)


def insert_in_method(root: Path, rel: str, cls: str | None, fn: str, stmt: str) -> None:
    """Insert ``stmt`` (one logical line, no indent) as the first statement after fn's docstring."""
    import ast
    p = root / PKG / rel
    src = p.read_text()
    tree = ast.parse(src)
    scope = tree.body if cls is None else next(n for n in tree.body if isinstance(n, ast.ClassDef) and n.name == cls).body
    f = next(n for n in scope if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.name == fn)
    body = f.body
    first = body[1] if len(body) > 1 and isinstance(body[0], ast.Expr) and isinstance(getattr(body[0], "value", None), ast.Constant) else body[0]
    lines = src.splitlines(keepends=True)
    indent = " " * first.col_offset
    lines.insert(first.lineno - 1, "".join(indent + s + "\n" for s in stmt.split("\n")))
    p.write_text("".join(lines))
