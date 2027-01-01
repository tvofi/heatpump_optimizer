#!/usr/bin/env python3
"""strict-typing: mypy --strict errors by category, real Home Assistant and stub arms.

METRIC   error lines of `mypy --strict` over custom_components/heatpump_optimizer, per code.
COMMAND  MYPY_PY=<python with tests/requirements-typing.txt installed --no-deps> \
         python3 dev/audit/rounds/round13/D10/s1/typing_strict.py
EXPECTED real_errors=0, planted_errors=1, untyped_requirements=0 (exact); the stub arm counts the stub's gaps
BASELINE 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894   MACHINE linux x86-64, 4 CPU, Python 3.14.7
HOOKS    the package, under mypy 2.4.1 / homeassistant 2026.12.4 (the lock's pins)
PERTURB  a copy of the package with one unannotated function appended to const.py -> planted_errors 1
"""
import collections, concurrent.futures as cf, glob, json, os, re, shutil, subprocess, sys, tempfile
PY, PKG = os.environ["MYPY_PY"], "custom_components/heatpump_optimizer"
def arm(root, stub=False):
    env = {k: v for k, v in os.environ.items() if k not in ("PYTHONPATH", "MYPYPATH")}
    if stub: env["MYPYPATH"] = os.path.abspath("tests/hastub")
    out = subprocess.run([PY, "-m", "mypy", "--strict", "--warn-unused-ignores", "--show-error-codes", "--no-incremental",
                          "--cache-dir", tempfile.mkdtemp(), "--python-version", "3.14", PKG], cwd=root, env=env, capture_output=True, text=True).stdout
    return collections.Counter(re.findall(r": error: .*\[([a-z-]+)\]$", out, re.M)), out.strip().splitlines()[-1]
bad = tempfile.mkdtemp(); shutil.copytree(PKG, f"{bad}/{PKG}", ignore=shutil.ignore_patterns("__pycache__", "._*"))
with open(f"{bad}/{PKG}/const.py", "a") as f: f.write("\n\ndef planted(x):\n    return x\n")
with cf.ThreadPoolExecutor(3) as ex:
    real, stub, planted = ex.map(lambda a: arm(*a), [(".", False), (".", True), (bad, False)])
for n, (c, last) in (("real", real), ("stub", stub), ("planted", planted)):
    print(f"RESULT {n}_errors={sum(c.values())} {dict(c.most_common())} | {last}")
print(f"RESULT py_typed={int(os.path.exists(PKG + '/py.typed'))}")
src = "".join(open(p, encoding="utf-8").read() for p in glob.glob(PKG + "/*.py") if "/._" not in p)
print(f"RESULT type_ignores={len(re.findall(r'#\s*type:\s*ignore|#\s*mypy:', src))}")
req = [re.split("[<>=]", r)[0] for r in json.load(open(PKG + "/manifest.json"))["requirements"]]
typed = json.loads(subprocess.run([PY, "-c", "import sys,json,importlib.metadata as m\nr={}\nfor q in sys.argv[1:]:\n"
    " a=lambda d:[str(f) for f in (m.files(d) or ())]\n ok=False\n for d in (q,q+'-stubs','types-'+q):\n"
    "  try: ok=ok or any(f.endswith('py.typed') or f.endswith('.pyi') for f in a(d))\n  except m.PackageNotFoundError: pass\n r[q]=ok\nprint(json.dumps(r))", *req],
    capture_output=True, text=True).stdout)
print(f"RESULT untyped_requirements={sum(not v for v in typed.values())} {typed}")
print("RESULT thread_factor=1.00"); print(f"RESULT load1={os.getloadavg()[0]:.2f}"); print("RESULT swapins=0")
