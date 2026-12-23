"""Reviewer's re-check of the restore-race findings. argv[1]: head tree; run at 6ca319baea0f518493b35bff689ccec5170bcead."""
import ast, pathlib, re, shutil, subprocess, sys, tempfile
root = pathlib.Path(sys.argv[1]); en = root / "tools/audit/classes/n_restore_race.py"
pkg = root / "custom_components/heatpump_optimizer"
def run(p):
    r = subprocess.run([sys.executable, "-B", str(en), "--pkg", str(p)], text=True, capture_output=True)
    return r.returncode, r.stdout, r.stderr[-300:]
rc, out, err = run(pkg)
print("tree rc", rc, [l for l in out.splitlines() if "RESULT" in l], err)
print("listed _async_load_*:", sorted(set(re.findall(r"_async_load_\w+", out))))
src = (pkg / "coordinator.py").read_text()
for n in ast.walk(ast.parse(src)):
    if isinstance(n, ast.AsyncFunctionDef) and n.name in ("_async_load_price_model",):
        print("\n".join(f"{i}: {l}" for i, l in enumerate(src.splitlines()[n.lineno-1:n.end_lineno], n.lineno)))
s = (pkg / "debugger.py").read_text()
for n in ast.walk(ast.parse(s)):
    if isinstance(n, ast.FunctionDef) and n.name == "_store": print(ast.get_source_segment(s, n))
d = pathlib.Path(tempfile.mkdtemp())
for name, body in {"built-per-call": "    return QuarantiningStore(coord.hass, 1, 'k')\n",
                   "same, plus an attribute nothing reads": "    s = QuarantiningStore(coord.hass, 1, 'k')\n    coord.last_store = s\n    return s\n"}.items():
    shutil.rmtree(d); d.mkdir(); (d / "fixture.py").write_text("def _store(coord):\n" + body)
    rc, out, err = run(d); print(name, "rc", rc, [l for l in out.splitlines() if "RESULT" in l], err)
