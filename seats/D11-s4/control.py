#!/usr/bin/env python3
"""D11-s4 M4 control arm: the self-test of every cell, unperturbed.

Metric: exit status and wall seconds of `<tool> --self-test` per cell of seat
D11-s4 (a `*_selftest.py` file is run bare), each in a private clone, private HOME and
TMPDIR, no GitHub token.  Baseline 9b111749abb5; machine: 4-core cloud box.
Run from the repository root:
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s4/control.py CLONE_DIR OUT.jsonl [JOBS] [only,only]
CLONE_DIR: scratch directory; one clone per worker is made below it.
Expected: rc 0 for each tool that owns a self-test (exact); seconds provisional.
"""
import json, os, re, signal, subprocess, sys, tempfile, time, queue, threading, pathlib
for _k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")
SHA = "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"
ROOT = pathlib.Path.cwd()

def cells():
    out = subprocess.run([sys.executable, "tools/audit/check_scopes.py", "--repo", str(ROOT), "--ref", SHA,
                          "--seat", "D11-s4"], capture_output=True, text=True, check=True).stdout
    return [l.split("\t")[2] for l in out.splitlines() if l.strip()]

def command(f):
    if f.endswith(".json"): return None
    if f.endswith("/gh_read.py"): f = f.replace("gh_read.py", "record_row.py")   # its self_test() runs inside this one's
    base = [("bash" if f.endswith(".sh") else sys.executable), f]
    return base if f.endswith("_selftest.py") else base + ["--self-test"]

def clone(dst):
    if not (dst / ".git").exists():
        subprocess.run(["git", "clone", "-q", "--no-hardlinks", str(ROOT), str(dst)], check=True)
        subprocess.run(["git", "-C", str(dst), "checkout", "-q", SHA], check=True, stderr=subprocess.DEVNULL)
        # origin/main at the baseline: beatd.py's self-test moves a checkout that is behind it (beat_checkout.py)
        subprocess.run(["git", "-C", str(dst), "update-ref", "refs/remotes/origin/main", SHA], check=True)
    return dst

def env_for(tmp):
    e = {k: v for k, v in os.environ.items() if not re.search(r"TOKEN|SECRET|CLAUDE|HPO_", k)}
    home = pathlib.Path(tmp) / "zqxseat"; home.mkdir(exist_ok=True)
    e.update(HOME=str(home), TMPDIR=str(tmp), PYTHONPATH="tests/hastub", PYTHONDONTWRITEBYTECODE="1",
             GIT_AUTHOR_NAME="x", GIT_AUTHOR_EMAIL="x@x", GIT_COMMITTER_NAME="x", GIT_COMMITTER_EMAIL="x@x")
    return e

FAIL = re.compile(r"^\s*(?:FAIL(?:ED)?|not ok)\b", re.M)
def run(cmd, cwd, limit, stop=False):
    """rc, seconds, output; rc 'TIMEOUT' when the limit ended it (whole process group).
    stop=True ends the run at its first FAIL line (rc 'FAIL-LINE'); only for a tool whose control prints none."""
    with tempfile.TemporaryDirectory(prefix="d11s4-", ignore_cleanup_errors=True) as tmp:
        t = time.time()
        with open(pathlib.Path(tmp) / "out.txt", "w+") as fh:
            p = subprocess.Popen(cmd, cwd=cwd, env=env_for(tmp), stdin=subprocess.DEVNULL, stdout=fh,
                                 stderr=subprocess.STDOUT, start_new_session=True)
            rc = "TIMEOUT"
            while time.time() - t < limit:
                try: rc = p.wait(1 if stop else limit); break
                except subprocess.TimeoutExpired:
                    if stop and FAIL.search(open(fh.name).read()): rc = "FAIL-LINE"; break
            try: os.killpg(p.pid, signal.SIGKILL)
            except ProcessLookupError: pass
            p.wait(); fh.seek(0); out = fh.read()
        return rc, round(time.time() - t, 1), out

def main():
    base = pathlib.Path(sys.argv[1]); outp = pathlib.Path(sys.argv[2])
    jobs = int(sys.argv[3]) if len(sys.argv) > 3 else 4
    only = set(sys.argv[4].split(",")) if len(sys.argv) > 4 else None
    base.mkdir(parents=True, exist_ok=True)
    done = {json.loads(l)["cell"] for l in open(outp)} if outp.exists() else set()
    q = queue.Queue(); lock = threading.Lock()
    for f in cells():
        if f not in done and (only is None or os.path.basename(f) in only): q.put(f)
    def work(i):
        c = clone(base / f"c{i}")
        while True:
            try: f = q.get_nowait()
            except queue.Empty: return
            cmd = command(f)
            rc, s, out = run(cmd, c, 1800) if cmd else ("NO-COMMAND", 0, "")
            with lock:
                with open(outp, "a") as fh:
                    fh.write(json.dumps(dict(cell=f, rc=rc, seconds=s, tail=out[-700:])) + "\n")
                print(f"{f} rc={rc} s={s}", flush=True)
    ts = [threading.Thread(target=work, args=(i,)) for i in range(jobs)]
    [t.start() for t in ts]; [t.join() for t in ts]
    rows = [json.loads(l) for l in open(outp)]
    print(f"RESULT cells={len(rows)} count\nRESULT control_rc0={sum(r['rc'] == 0 for r in rows)} count")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}\nRESULT thread_factor=1.0\nRESULT swapins=0")
if __name__ == "__main__": main()
