"""D10 platinum / strict-typing: manifest requirements that ship no type information.

Metric: number of manifest.json `requirements` whose installed import package
carries neither a `py.typed` marker (PEP 561) nor a `<pkg>-stubs` / `types-<pkg>`
distribution reachable on sys.path. Count key: what the interpreter that runs
the integration can resolve, which an honest fix (a typed release, or a stub
requirement) changes.
Command: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D10/req_typed.py
Expected at baseline: RESULT untyped_requirements=2 (scipy, threadpoolctl); exact.
Baseline: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674; machine: CCR linux container (venv-ci, python 3.14).
Perturbation: put a directory holding an empty `scipy-stubs/` package on
PYTHONPATH -> count 1. Null control: numpy (ships py.typed) never counts.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS",
           "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import importlib.util, json, pathlib, re, sys

print("thread_factor=1 (pinned)")
man = json.loads(pathlib.Path("custom_components/heatpump_optimizer/manifest.json").read_text())
bad = []
for req in man["requirements"]:
    name = re.split(r"[<>=!~\[ ]", req, maxsplit=1)[0].strip().lower().replace("-", "_")
    spec = importlib.util.find_spec(name)
    if spec is None or spec.origin is None:
        print("REQ", name, "not installed"); bad.append(name); continue
    root = pathlib.Path(spec.origin).parent
    marker = spec.submodule_search_locations is not None and (root / "py.typed").exists()
    stubs = any((pathlib.Path(p) / d).is_dir() for p in sys.path if p
                for d in (f"{name}-stubs", f"{name}_stubs", f"types_{name}"))
    print("REQ", name, f"py.typed={marker}", f"stubs={stubs}", spec.origin)
    if not (marker or stubs):
        bad.append(name)
print("UNTYPED", ",".join(bad))
print(f"RESULT untyped_requirements={len(bad)}")
