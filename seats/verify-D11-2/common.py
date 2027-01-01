"""Shared plumbing of the verify-D11-2 harnesses: private clones at the baseline, scrubbed environment, bounded runs."""
import os, re, signal, subprocess, sys, tempfile, pathlib
SHA = "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"
ROOT = pathlib.Path.cwd(); PY = sys.executable; SEAT = "tools/audit/seat"
def git(c, *a, check=True): return subprocess.run(["git", "-C", str(c), "-c", "user.name=v", "-c", "user.email=v@v", *a], capture_output=True, text=True, check=check).stdout.strip()
def clone(dst):
    subprocess.run(["git", "clone", "-q", "--no-hardlinks", str(ROOT), str(dst)], check=True, capture_output=True)
    git(dst, "checkout", "-q", "--detach", SHA); git(dst, "update-ref", "refs/remotes/origin/main", SHA); return pathlib.Path(dst)
def env(tmp, **kw):
    e = {k: v for k, v in os.environ.items() if not re.search(r"TOKEN|SECRET|CLAUDE|HPO_|FRUGAL", k)}
    h = pathlib.Path(tmp) / "home"; h.mkdir(exist_ok=True)
    e.update(HOME=str(h), TMPDIR=str(tmp), PYTHONPATH="tests/hastub", PYTHONDONTWRITEBYTECODE="1", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1",
             GIT_AUTHOR_NAME="v", GIT_AUTHOR_EMAIL="v@v", GIT_COMMITTER_NAME="v", GIT_COMMITTER_EMAIL="v@v"); e.update(kw); return e
def run(cmd, cwd, limit, **kw):
    """(rc or 'TIMEOUT', output), the whole process group ended afterwards."""
    with tempfile.TemporaryDirectory(prefix="vd11-", ignore_cleanup_errors=True) as t:
        with open(os.path.join(t, "out"), "w+") as fh:
            p = subprocess.Popen(cmd, cwd=cwd, env=env(t, **kw), stdin=subprocess.DEVNULL, stdout=fh, stderr=subprocess.STDOUT, start_new_session=True)
            try: rc = p.wait(limit)
            except subprocess.TimeoutExpired: rc = "TIMEOUT"
            try: os.killpg(p.pid, signal.SIGKILL)
            except ProcessLookupError: pass
            p.wait(); fh.seek(0); return rc, fh.read()
def shim(d, name, body):
    d = pathlib.Path(d); d.mkdir(exist_ok=True, parents=True); p = d / name; p.write_text("#!/bin/bash\n" + body); p.chmod(0o755); return d
def tail(): print(f"RESULT load1={os.getloadavg()[0]:.2f}\nRESULT thread_factor=1.0")
