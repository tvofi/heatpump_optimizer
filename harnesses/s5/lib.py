"""Helpers for the D6-s5 sub-verification checks. Run from a tree root (cwd)."""
import json, os, re, subprocess, sys, tempfile, shutil, atexit
from pathlib import Path
ENV = dict(os.environ, PYTHONPATH="tests/hastub:tests:custom_components", PYTHONDONTWRITEBYTECODE="1",
           OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1", MKL_NUM_THREADS="1", NUMEXPR_NUM_THREADS="1")
def R(p): return Path(p).read_text(errors="replace")
def has(p, s): return s in R(p)
def cnt(p, rx): return len(re.findall(rx, R(p), re.M))
def lineof(p, rx):
    for i, l in enumerate(R(p).splitlines(), 1):
        if re.search(rx, l): return i
    return 0
def sh(cmd, cwd=None, env=None, t=180):
    p = subprocess.run(["bash", "-c", cmd], capture_output=True, text=True, timeout=t, cwd=cwd,
                       env=dict(ENV, **(env or {})), stdin=subprocess.DEVNULL)
    return p.returncode, p.stdout.strip(), p.stderr.strip()
def out(cmd, **k): return sh(cmd, **k)[1]
def py(code, *args, **k):
    f = tempfile.NamedTemporaryFile("w", suffix=".py", delete=False)
    f.write("import sys\nsys.path[:0]=['tests/hastub','tests','custom_components','tools/audit/seat','tools/audit','tools/plan']\n" + code); f.close()
    try:
        rc, o, e = sh(f"{sys.executable} {f.name} " + " ".join(args), **k)
        return o if rc == 0 else f"{o}\nrc={rc} {e[-300:]}".strip()
    finally: os.unlink(f.name)
def node(code): return out("node --input-type=module -e " + "'" + code.replace("'", "'\\''") + "'")
def jload(p): return json.loads(R(p))
def groups(p): return {g["group"]: g for g in jload(p)["groups"]}
_copy = None
def gitcopy():
    """A throwaway git repository holding this tree (without the audit rounds)."""
    global _copy
    if _copy is None:
        _copy = tempfile.mkdtemp()
        atexit.register(shutil.rmtree, _copy, True)
        sh(f"tar cf - --exclude=./dev/audit/rounds . | (cd {_copy} && tar xf -)")
        sh("git init -q && git add -A && git -c user.name=a -c user.email=a@b commit -qm x", cwd=_copy, t=200)
    return _copy
_lint = None
def lint():
    """group -> error lines of brief_lint over planted briefs (real CLI)."""
    global _lint
    if _lint is None:
        briefs = {"amb": "See nothing/__init__.py for the seam.", "eof": 'tools/policy/brief_lint.mjs:1-999999 "return" holds.',
                  "ink": "The probe prints min_ink_gap here.", "ink0": "The probe prints zz_probe_gap_qq here.",
                  "lit": "coordinator_loc 10394 <= 10394 is the figure.", "arrow": "VERSION 1.0.0 -> %s is the stamp." % R("VERSION").strip(),
                  "bare": "The planned zz_nonexistent_symbol_qq will appear.", "camel": "The planned `zzNonexistentThingQq` will appear."}
        d = tempfile.mkdtemp(); f = d + "/wave-x-groups.json"
        Path(f).write_text(json.dumps({"groups": [{"group": k, "brief": v, "resume": {"stage": "not-started"}} for k, v in briefs.items()]}))
        o = out(f"node tools/policy/brief_lint.mjs {f}", cwd=gitcopy())
        shutil.rmtree(d)
        assert "ERROR" in o and "lint aborted" not in o, o
        _lint = {k: [l.strip() for l in o.splitlines() if f"[{k}]" in l] for k in briefs}
    return _lint
