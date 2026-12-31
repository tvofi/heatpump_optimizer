"""Reviewer 4: does compiling run a new release's code? usage: compile_src.py <tree> <uv> <scratch>
Real uv, live PyPI for the real lock; the new releases come from a local folder (UV_FIND_LINKS).
A source release's setup.py writes a marker file when it is run."""
import importlib.util, io, json, os, re, sys, tarfile, zipfile, concurrent.futures as cf
from pathlib import Path
T, UV, W = Path(sys.argv[1]).resolve(), sys.argv[2], Path(sys.argv[3]).resolve()
s = importlib.util.spec_from_file_location("h", T / "tools/ci/ha_typing_bump.py")
h = importlib.util.module_from_spec(s); s.loader.exec_module(h)
V = "2099.1.0"
def wheel(d, n, v, req):
    m = n.replace("-", "_"); di = f"{m}-{v}.dist-info"
    with zipfile.ZipFile(d / f"{m}-{v}-py3-none-any.whl", "w") as z:
        z.writestr(f"{di}/METADATA", f"Metadata-Version: 2.1\nName: {n}\nVersion: {v}\n" + "".join(f"Requires-Dist: {r}\n" for r in req))
        z.writestr(f"{di}/WHEEL", "Wheel-Version: 1.0\nGenerator: x\nRoot-Is-Purelib: true\nTag: py3-none-any\n"); z.writestr(f"{di}/RECORD", "")
def sdist(d, n, v, mark, req=()):
    code = f"open({str(mark)!r}, 'w').write('ran')\nfrom setuptools import setup\nsetup(name={n!r}, version={v!r}, install_requires={list(req)!r})\n".encode()
    with tarfile.open(d / f"{n}-{v}.tar.gz", "w:gz") as t:
        i = tarfile.TarInfo(f"{n}-{v}/setup.py"); i.size = len(code); t.addfile(i, io.BytesIO(code))
def row(name):
    d = W / name; (d / "l").mkdir(parents=True); mark = d / "RAN"
    if name == "wheel": wheel(d / "l", "homeassistant", V, ["zzq-review-four"]); wheel(d / "l", "zzq-review-four", "1.0", [])
    if name == "new-dependency-source-only": wheel(d / "l", "homeassistant", V, ["zzq-review-four"]); sdist(d / "l", "zzq-review-four", "1.0", mark)
    if name == "target-source-only": sdist(d / "l", "homeassistant", V, mark)
    if name == "mains-source-pin-newer": # main's source-only pin publishes a new source release
        wheel(d / "l", "homeassistant", V, ["pyric>=99"]); sdist(d / "l", "pyric", "99.0", mark)
    code = ("import importlib.util,sys;from pathlib import Path;s=importlib.util.spec_from_file_location('h',sys.argv[1]);"
            "h=importlib.util.module_from_spec(s);s.loader.exec_module(h);T=Path(sys.argv[2]);"
            "h.compile_lock(T/h.LOCK_REL,T/'tests/typing_budgets.json',sys.argv[3],sys.argv[4],Path(sys.argv[5]))")
    import subprocess
    p = subprocess.run([sys.executable, "-I", "-c", code, str(T / "tools/ci/ha_typing_bump.py"), str(T), V, UV, str(d / "out")],
                       env={**os.environ, "UV_FIND_LINKS": str(d / "l"), "UV_CACHE_DIR": str(d / "c")}, capture_output=True, text=True)
    diff = []
    if p.returncode == 0:
        o, n = h.lock_stanzas((T / h.LOCK_REL).read_text()), h.lock_stanzas((d / "out").read_text())
        diff = sorted(f"{k}=={n[k][0]}" for k in n if k not in o or o[k][0] != n[k][0]) + sorted(f"-{k}" for k in o if k not in n)
    err = [re.sub(r"\s+", " ", l.replace(str(W), "<scratch>"))[:230] for l in p.stderr.splitlines() if re.search(r"zzq|pyric|homeassistant|RuntimeError|binary|build", l)]
    return f"{name}: rc={p.returncode} new release's code ran={mark.exists()} changed={diff}" + "".join(f"\n    {e}" for e in err[:5])
with cf.ThreadPoolExecutor(4) as ex:
    for r in ex.map(row, ["wheel", "new-dependency-source-only", "target-source-only", "mains-source-pin-newer"]): print(r, flush=True)
