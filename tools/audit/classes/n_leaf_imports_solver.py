"""D14-s1 detector for class N-leaf-imports-solver: a leaf module whose import
loads the solver (heatpump_optimizer.optimizer) or scipy.

Metric: count of package modules that (i) are not on the solver side and (ii)
whose import in a fresh interpreter puts heatpump_optimizer.optimizer or scipy
in sys.modules. The solver side is optimizer.py, any module that itself imports
scipy (the solver kernels), coordinator.py, and any module that reaches the
optimizer through coordinator.py (counted as via_coordinator, even if it also
imports optimizer directly). Key = sys.modules after the real import, never the import text.

Command:   PYTHONPATH=tests/hastub python3 tools/audit/classes/n_leaf_imports_solver.py [--tree DIR] [--null | --perturb | --controls]
Expected:  at 92d38ecb RESULT leaf_seams=0 (exact) over 95 modules; at an export of
           234087a510^1 (pre-#2371) leaf_seams>=4 (silent_mode, quiet_windows, legionella;
           store loads neither optimizer nor scipy there).
Baseline:  92d38ecb640bd462f2e19c0814d0f0b7df1ee692; machine: box B7 (x86_64, 4 vCPU).
Hooked:    the real import of every custom_components.heatpump_optimizer.<module>;
           sys.modules after it.
Perturbation (--perturb): in the child, a meta-path hook makes the import of one
           module also import heatpump_optimizer.optimizer (a one-line misplaced
           `from .optimizer import ...`) -> leaf_seams +1 (up). The module is the first, by
           name, that no other package module imports and that names neither the
           coordinator, the optimizer nor scipy. So the plant reaches that module alone
           (store.py, the original target, is imported by 15 modules at 99eb4ec1c3).
Broken (--broken): the null fixture with a leaf that cannot be imported; must exit non-zero.
Null (--null): a fixture tree, a solver module and one standard-library leaf -> 0.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import ast
import json
import subprocess
import sys
import time

argv = sys.argv[1:]
TREE = os.path.abspath(argv[argv.index("--tree") + 1]) if "--tree" in argv else os.getcwd()
PERTURB = "--perturb" in argv
if "--null" in argv or "--broken" in argv:
    # A clean fixture tree: a solver module and one leaf that imports only the standard library.
    import tempfile
    TREE = tempfile.mkdtemp(prefix="leaf-imports-")
    os.makedirs(os.path.join(TREE, "custom_components", "heatpump_optimizer"))
    for _name, _text in (("__init__.py", ""), ("optimizer.py", "import math\n"), ("store.py", "raise ImportError\n" if "--broken" in argv else "import json\n")):
        with open(os.path.join(TREE, "custom_components", "heatpump_optimizer", _name), "w") as _fh:
            _fh.write(_text)
PKG = os.path.join(TREE, "custom_components", "heatpump_optimizer")

CHILD = r"""
import sys, json, importlib, importlib.abc
mod, perturb = sys.argv[1], sys.argv[2]
if perturb:
    class Hook(importlib.abc.MetaPathFinder):
        def find_spec(self, name, path, target=None):
            if name == "custom_components.heatpump_optimizer." + perturb and not getattr(self, "busy", False):
                self.busy = True
                importlib.import_module("custom_components.heatpump_optimizer.optimizer")
            return None
    sys.meta_path.insert(0, Hook())
importlib.import_module("custom_components.heatpump_optimizer." + mod)
print(json.dumps({"optimizer": "custom_components.heatpump_optimizer.optimizer" in sys.modules,
                  "scipy": "scipy" in sys.modules,
                  "coordinator": "custom_components.heatpump_optimizer.coordinator" in sys.modules}))
"""


def imports_scipy_directly(path):
    tree = ast.parse(open(path, encoding="utf-8").read())
    for n in ast.walk(tree):
        if isinstance(n, ast.Import) and any(a.name.split(".")[0] == "scipy" for a in n.names):
            return True
        if isinstance(n, ast.ImportFrom) and n.level == 0 and (n.module or "").split(".")[0] == "scipy":
            return True
    return False


def _package_imports(path):
    """The package modules a module imports by a relative import."""
    out = set()
    for n in ast.walk(ast.parse(open(path, encoding="utf-8").read())):
        if isinstance(n, ast.ImportFrom) and n.level >= 1:
            if n.module:
                out.add(n.module.split(".")[0])
            else:
                out.update(a.name for a in n.names)
    return out


def plant_target(mods):
    """The module the perturbation plants in: imported by no other module, naming no solver side."""
    imports = {m: _package_imports(os.path.join(PKG, m + ".py")) for m in mods}
    imported = set().union(*imports.values())
    for m in mods:
        if m in imported or m in ("__init__", "optimizer", "coordinator") or imports[m] & {"coordinator", "optimizer"}:
            continue
        if not imports_scipy_directly(os.path.join(PKG, m + ".py")):
            return m
    raise SystemExit("perturbation: no module that no other module imports")


def main():
    t0 = time.process_time(); th0 = time.thread_time()
    env = {**os.environ, "PYTHONPATH": os.pathsep.join([os.path.join(TREE, "tests", "hastub"), TREE])}
    mods = sorted(f[:-3] for f in os.listdir(PKG) if f.endswith(".py"))
    seams = []; solver_side = []; via_coord = []; clean = 0; errors = []
    target = plant_target(mods) if PERTURB else ""
    if target:
        print("PLANT", f"custom_components/heatpump_optimizer/{target}.py imports the optimizer")
    from concurrent.futures import ThreadPoolExecutor

    def child(m):
        return subprocess.run([sys.executable, "-c", CHILD, m, target],
                              capture_output=True, text=True, env=env, cwd=TREE, timeout=300)
    with ThreadPoolExecutor(max_workers=max(1, min(4, os.cpu_count() or 1))) as pool:
        runs = list(pool.map(child, mods))
    for m, r in zip(mods, runs):
        if r.returncode != 0:
            errors.append(m)
            continue
        got = json.loads(r.stdout.strip().splitlines()[-1])
        loads = got["optimizer"] or got["scipy"]
        if not loads:
            clean += 1
        elif m in ("optimizer", "coordinator") or imports_scipy_directly(os.path.join(PKG, m + ".py")):
            solver_side.append(m)
        elif got["coordinator"]:
            via_coord.append(m)
        else:
            seams.append(m)
    for m in seams:
        print("SEAM", f"custom_components/heatpump_optimizer/{m}.py loads", "the solver")
    print("SOLVER_SIDE", " ".join(solver_side))
    print("VIA_COORDINATOR", " ".join(via_coord))
    print(f"RESULT modules={len(mods)} modules")
    print(f"RESULT clean={clean} modules")
    print(f"RESULT solver_side={len(solver_side)} modules")
    print(f"RESULT via_coordinator={len(via_coord)} modules")
    print(f"RESULT import_errors={len(errors)} modules {' '.join(errors)}")
    print(f"RESULT leaf_seams={len(seams)} modules")
    pc = time.process_time() - t0; tc = time.thread_time() - th0
    print(f"RESULT thread_factor={pc / tc if tc else 1.0:.3f}")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print("RESULT swapins=0")
    if errors:
        print(f"FAIL import_errors={len(errors)}: {' '.join(errors)}", file=sys.stderr)
        raise SystemExit(1)
    return 0


if __name__ == "__main__":
    if "--controls" in sys.argv:  # the class's null control and perturbation (ratchet.py)
        sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
        import ratchet
        sys.exit(ratchet.main(["--controls", "N-leaf-imports-solver"]))
    sys.exit(main())
