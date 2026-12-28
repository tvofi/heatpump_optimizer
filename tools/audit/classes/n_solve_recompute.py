"""N-solve-recompute sweep enumerator (round 11, SW2).

Seam: a call or argument matched by name alone against TRIGGERS
(async_request_refresh, async_refresh, async_refresh_now,
async_run_optimization, _await_optimize, optimize_in_process) outside
_async_update_data. Name-only matching also lists non-planner calls
such as self._open_meteo.async_refresh. Each
seam is one trigger of a full solve; the sweep then asks whether the
trigger's purpose needs the solve it buys (D9-s1-01: a diagnose press
re-solves to publish an analysis that needs none).

Usage:  python3 n_solve_recompute.py [ROOT]   (default custom_components/heatpump_optimizer)
        python3 n_solve_recompute.py --null | --perturb | --controls
"""
import ast
import pathlib
import sys
import tempfile

TRIGGERS = {"async_request_refresh", "async_refresh", "async_refresh_now",
            "async_run_optimization", "_await_optimize", "optimize_in_process"}
EXEMPT_FUNCS = {"_async_update_data"}  # the cycle itself is the solve, not a trigger of it


def repo_root(start):
    """The directory holding custom_components/heatpump_optimizer/manifest.json."""
    from pathlib import Path
    here = Path(start).resolve()
    if here.is_file():
        here = here.parent
    marker = Path("custom_components") / "heatpump_optimizer" / "manifest.json"
    for cand in (here, *here.parents):
        if (cand / marker).is_file():
            return cand
    raise RuntimeError(f"no repository root above {start}")


def seams(root):
    out = []
    for path in sorted(pathlib.Path(root).rglob("*.py")):
        tree = ast.parse(path.read_text(), filename=str(path))
        stack = []

        def visit(node):
            is_fn = isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
            if is_fn:
                stack.append(node.name)
            if isinstance(node, ast.Call):
                f = node.func
                name = f.attr if isinstance(f, ast.Attribute) else f.id if isinstance(f, ast.Name) else None
                if name is None:  # non-name callable; node.args is matched below for every call
                    pass
                hits = [name] if name in TRIGGERS else []
                for a in node.args:
                    an = a.attr if isinstance(a, ast.Attribute) else a.id if isinstance(a, ast.Name) else None
                    if an in TRIGGERS and an != name:
                        hits.append(an)
                fn = "<module>" if not stack else ".".join(stack)
                if hits and not (set(stack) & EXEMPT_FUNCS):
                    for h in hits:
                        out.append((str(path), node.lineno, fn, h))
            for child in ast.iter_child_nodes(node):
                visit(child)
            if is_fn:
                stack.pop()

        visit(tree)
    return out


CLEAN = (
    "class C:\n"
    "    async def async_diagnose_interval(self):\n"
    "        report = await self._diagnose()\n"
    "        self.data = self._build_data_dict()\n"
    "        self.async_update_listeners()\n"
    "        return report\n"
    "    async def _async_update_data(self):\n"
    "        return await self.async_run_optimization()\n"
)
# The one-line re-introduction: the diagnose press re-solves (D9-s1-01's shape).
PLANT = ("        return report\n", "        await self.async_request_refresh()\n        return report\n")


def fixture(perturb):
    """A clean fixture package (--null), or it with the one planted trigger (--perturb)."""
    d = tempfile.mkdtemp(prefix="solve-recompute-")
    (pathlib.Path(d) / "m.py").write_text(CLEAN.replace(*PLANT) if perturb else CLEAN)
    return d


if __name__ == "__main__":
    if "--controls" in sys.argv:
        sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
        import ratchet
        sys.exit(ratchet.main(["--controls", "N-solve-recompute"]))
    if "--null" in sys.argv or "--perturb" in sys.argv:
        root = fixture("--perturb" in sys.argv)
    else:
        root = sys.argv[1] if len(sys.argv) > 1 else "custom_components/heatpump_optimizer"
    rows = seams(root)
    for f, ln, fn, h in rows:
        print(f"{f}:{ln}\t{fn}\t{h}")
    print(f"seams={len(rows)}")
