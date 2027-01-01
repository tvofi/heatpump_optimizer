#!/usr/bin/env python3
"""Metric: for every self-testing instrument of the tree, the exit status of its own
`--self-test`, and the same with the tool's body emptied (`exit 0` first line).

Command (export root):
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D11/s1/controls.py [--jobs 3] [--only SUBSTR]
Hooks: tools/audit/seat/selftest_wiring.py:self_testing (the enumerator of tools/), plus tests/ and hooks.
Perturbation: insert `sys.exit(1)`/`exit 1` in an instrument -> its rc moves 0 -> 1.
Expected: RESULT red=<see REPORT.md>, exact. Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894.
Machine: 4-core Linux container. Every run happens in a private clone whose origin is a
throwaway bare repository, with no GitHub token, so a self-test can reach nothing live.
Resumable: a tool already in the results file is skipped.
"""
import os
for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_k, "1")
import argparse, importlib.util, json, re, subprocess, sys, tempfile, threading, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[5]
BASE = "9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"
WORK = Path(os.environ.get("TMPDIR", tempfile.gettempdir())) / "d11s1"


def _swapins():
    return next((int(l.split()[1]) for l in open("/proc/vmstat") if l.startswith("pswpin ")), 0)


_SWAP0 = _swapins()


def footer():
    """The contract's closing lines, measured: this process's CPU over its main thread's, load, swap-ins since start."""
    print(f"RESULT thread_factor={time.process_time() / max(time.thread_time(), 1e-9):.2f}\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins={_swapins() - _SWAP0}")


def clone(name):
    """A private clone of the baseline whose origin is a throwaway bare repository."""
    dst = WORK / name
    if not (dst / ".ready").exists():
        subprocess.run(["rm", "-rf", str(dst), str(dst) + ".git"], check=True)
        WORK.mkdir(parents=True, exist_ok=True)
        q = dict(check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        subprocess.run(["git", "clone", "-q", "--shared", "--no-checkout", str(ROOT), str(dst)], **q)
        subprocess.run(["git", "-C", str(dst), "checkout", "-q", "-B", "main", BASE], **q)
        subprocess.run(["git", "clone", "-q", "--bare", "--shared", str(dst), str(dst) + ".git"], **q)
        subprocess.run(["git", "-C", str(dst), "remote", "set-url", "origin", str(dst) + ".git"], **q)
        subprocess.run(["git", "-C", str(dst), "update-ref", "refs/remotes/origin/main", BASE], **q)
        subprocess.run(["git", "-C", str(dst), "config", "user.name", "x"], **q)
        subprocess.run(["git", "-C", str(dst), "config", "user.email", "x@example.invalid"], **q)
        (dst / ".git/info/exclude").open("a").write("\n.ready\n")
        (dst / ".ready").write_text("")
    return dst


def env():
    e = {k: v for k, v in os.environ.items() if k not in ("GH_TOKEN", "GITHUB_TOKEN") and not k.startswith("CLAUDE")}
    e["PYTHONPATH"] = "tests/hastub"
    e["PATH"] = str(Path.home() / "venv-ci/bin") + ":" + e["PATH"]
    return e


OWN = {  # the invocation CI or the file's own header gives, where it is not `<file> --self-test`
    "tools/audit/check_scopes.py": ["python3", "-IB", "tools/audit/check_scopes.py", "--self-test", "--repo", "."],
    "tools/audit/seat/queue_pre_flight.py": ["python3", "-B", "tools/audit/seat/queue_pre_flight.py", "--self-test"],
    "tests/closure.py": ["python3", "-B", "tests/closure.py", "selftest"],
}


def command(rel):
    if rel in OWN:
        return OWN[rel]
    if rel.startswith("tests/") and rel.endswith(".py"):
        return ["python3", "-B", rel, "--self-test"]
    if rel.endswith(".py"):
        return ["python3", "-IB", rel, "--self-test"]
    if rel.endswith(".mjs") or rel.endswith(".js"):
        return ["node", rel, "--self-test"]
    return ["bash", rel, "--self-test"]


def tools(root):
    spec = importlib.util.spec_from_file_location("sw", root / "tools/audit/seat/selftest_wiring.py")
    m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    out = ["tools/" + t for t in m.self_testing(root)]
    for d in ("tests", ".claude/hooks"):
        for p in sorted((root / d).iterdir()):
            if p.suffix in (".py", ".sh", ".mjs") and re.search(r"--self-test|self-test\)", p.read_text(errors="replace")):
                # these name other files' self-tests and have none of their own: the flag would run a whole suite
                if p.name not in ("run.sh", "entities.py", "arch_score.py"):
                    out.append(f"{d}/{p.name}")
    return out


def run(cwd, cmd, limit=3600):
    t = time.time()
    try:
        r = subprocess.run(cmd, cwd=cwd, env=env(), stdin=subprocess.DEVNULL, capture_output=True, text=True, errors="replace", timeout=limit)
        return r.returncode, time.time() - t, (r.stdout + r.stderr)
    except subprocess.TimeoutExpired:
        return 124, time.time() - t, "TIMEOUT"


def main():
    a = argparse.ArgumentParser(); a.add_argument("--jobs", type=int, default=3); a.add_argument("--only", default="")
    a.add_argument("--list", action="store_true"); a = a.parse_args()
    lst = [t for t in tools(ROOT) if a.only in t]
    if a.list:
        print("\n".join(lst)); return
    res = HERE / "controls.jsonl"
    done = {json.loads(l)["tool"] for l in res.open()} if res.exists() else set()
    lock = threading.Lock(); loc = threading.local(); n = [0]

    def one(t):
        if t in done:
            return
        if not hasattr(loc, "d"):
            with lock:
                loc.d = clone(f"c{n[0]}"); n[0] += 1
        rc, s, out = run(loc.d, command(t))
        dirty = subprocess.run(["git", "status", "--short"], cwd=loc.d, capture_output=True, text=True).stdout.strip()
        if dirty:
            subprocess.run("git checkout -q . && git clean -fdq", shell=True, cwd=loc.d)
        with lock:
            with res.open("a") as f:
                f.write(json.dumps(dict(tool=t, rc=rc, secs=round(s, 1), dirty=dirty[:200], tail=out[-300:])) + "\n")
            print(t, rc, round(s, 1), "DIRTY" if dirty else "", flush=True)
    with ThreadPoolExecutor(a.jobs) as ex:
        list(ex.map(one, lst))
    rows = [json.loads(l) for l in res.open()]
    print("RESULT controls=%d count" % len(rows))
    print("RESULT red=%d count" % sum(r["rc"] != 0 for r in rows))
    footer()


if __name__ == "__main__":
    main()
