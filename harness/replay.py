"""The rows of the two reviews, one tree: replay.py TREE <new empty work dir>. Prints `row | reading`."""
import json
import os
import pathlib
import signal
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

tree, work = (pathlib.Path(a).resolve() for a in sys.argv[1:3])
SEAT = tree / "tools/audit/seat"
PY = sys.executable
GIT = ["-c", "user.name=t", "-c", "user.email=t@t"]
for k in [k for k in os.environ if k.startswith("HPO_")]:
    del os.environ[k]


def sh(*a, **k):
    return subprocess.run([str(x) for x in a], check=True, capture_output=True, text=True, **k).stdout.strip()


def alive(p):
    try:
        return pathlib.Path(f"/proc/{p}/stat").read_text().rsplit(")", 1)[1].split()[0] != "Z"
    except OSError:
        return False


class Fx:
    """An origin and a clone of it holding the tree's seat tools with a stub train, a state dir and a seat venv."""

    def __init__(self, nm):
        self.d = d = work / nm
        (d / "hpo/venv-ci/bin").mkdir(parents=True)
        (d / "state").mkdir()
        self.o, self.c = d / "o", d / "c"
        sh("git", "init", "-q", "-b", "main", self.o)
        s = self.o / "tools/audit/seat"
        (s / "hooks").mkdir(parents=True)
        for f in ("train.sh", "pr_args.sh", "toolchain.py", "hooks/liveness.py"):
            (s / f).write_bytes((SEAT / f).read_bytes())
        rec = next(x for x in (SEAT / "merge_train.py").read_text().splitlines() if x.startswith("RECOMMENDED = ("))
        (s / "merge_train.py").write_text(
            f"{rec}\nimport os, subprocess\np = open({str(d / 'pids')!r}, 'a')\ng = subprocess.Popen(['sleep', '100'])\n"
            "p.write(f'{os.getpid()} {g.pid}\\n'); p.close(); g.wait()\n")
        sh("git", "-C", self.o, *GIT, "add", "-A")
        sh("git", "-C", self.o, *GIT, "commit", "-qm", "c1")
        sh("git", "-C", self.o, "branch", "toolchain/stable")
        sh("git", "clone", "-q", self.o, self.c)
        self.head = sh("git", "-C", self.o, "rev-parse", "HEAD")
        v = d / "hpo/venv-ci/bin/python3"
        v.write_text(f'#!/bin/bash\nexec {PY} "$@"\n')
        v.chmod(0o755)
        (d / "q.json").write_text("[]\n")
        self.env = dict(os.environ, HPO_STATE_DIR=str(d / "hpo"))
        self.base = ["--repo", "o/r", "--state-dir", str(d / "state"), "--checkout", str(self.c), "--queue", str(d / "q.json")]

    def move(self):
        sh("git", "-C", self.o, *GIT, "commit", "-q", "--allow-empty", "-m", "c2")

    def pids(self, secs=20):
        end = time.monotonic() + secs
        while time.monotonic() < end and not (self.d / "pids").exists():
            time.sleep(0.05)
        time.sleep(0.2)
        return [int(x) for x in (self.d / "pids").read_text().split()] if (self.d / "pids").exists() else []

    def train(self, *lease):
        self.out = open(self.d / "out", "w")
        self.p = subprocess.Popen(["bash", str(SEAT / "train.sh"), *self.base, *map(str, lease)], env=self.env,
                                  stdout=self.out, stderr=self.out, start_new_session=True)
        self.all = [self.p.pid, *self.pids(8)]
        return len(self.all) == 3

    def said(self):
        t = (self.d / "out").read_text() + ((self.d / "state/train.log").read_text() if (self.d / "state/train.log").exists() else "")
        hits = [x for x in t.splitlines() if ("LEASE" in x and "LEASE OK" not in x) or "REFUSE" in x]
        return (hits[-1][:110] if hits else "nothing logged").replace(str(self.d), "<dir>")

    def reading(self):
        self.p.poll()
        r = f"{sum(map(alive, self.all))} of 3 alive; {self.said()}"
        for p in self.all[::-1]:
            if alive(p):
                os.kill(p, signal.SIGKILL)
        return r


def inline(end_in):
    return ["--owner-session", "s", "--end-time", int(time.time() + end_in), "--sign-of-effect", "e"]


def lease_text(end_in):
    return json.dumps({"owner_session": "s", "end_time": time.time() + end_in, "sign_of_effect": "e"})


def b1():
    fx = Fx("b1")
    code = ("import sys; sys.path.insert(0, sys.argv[1]); import merge_train as m, json, pathlib\n"
            "print(json.dumps(m.launch_detached(m.auto_train_argv('o/r', sys.argv[2], None) + ['--checkout', sys.argv[3], '--queue', sys.argv[4]], pathlib.Path(sys.argv[2]))))")
    pid, why = json.loads(subprocess.run([PY, "-c", code, str(SEAT), str(fx.d / "state"), str(fx.c), str(fx.d / "q.json")],
                                         env=fx.env, capture_output=True, text=True).stdout)
    kids = fx.pids()
    if pid:
        os.kill(pid, signal.SIGTERM)
    time.sleep(4)
    return f"started={bool(pid)} child ran={bool(kids)} alive after TERM={sum(map(alive, [pid, *kids]))} {why[:60]}"


def b2_end():
    fx = Fx("b2e")
    if not fx.train(*inline(8)):
        return "not started: " + fx.said()
    reg = len(list((fx.d / "hpo/leases").glob("*.json")))
    time.sleep(13)
    return f"registered={reg}; " + fx.reading()


def pinned(nm, act, secs, lease=None):
    fx = Fx(nm)
    if lease:
        (fx.d / "l.json").write_text(lease_text(3600))
    if not fx.train(*(["--lease", fx.d / "l.json"] if lease else inline(3600)), *(["--pinned-head", fx.head, "--head-ref", "origin/main"] if lease != "file" else [])):
        return "not started: " + fx.said()
    act(fx)
    time.sleep(secs)
    return fx.reading()


def away(fx):
    fx.o.rename(fx.d / "gone")
    time.sleep(7)
    (fx.d / "gone").rename(fx.o)


def half(fx):
    f = fx.d / "l.json"
    whole = f.read_text()
    f.write_text(whole[:20])
    time.sleep(6)  # longer than one reading of either head (1 s, 5 s)
    f.write_text(whole)


def rewrite(fx):
    (fx.d / "l.json").write_text(lease_text(7200))


def b3():
    d = work / "b3"
    d.mkdir()
    inner = f"import subprocess, sys; sys.path.insert(0, {str(SEAT)!r}); import hooks_setup as h; h._run_pg([sys.executable, '-c', \"import os, time; open({str(d / 'pid')!r}, 'w').write(str(os.getpid())); time.sleep(60)\"], timeout=50)"
    by = subprocess.Popen(["sleep", "60"])
    outer = f"import sys; sys.path.insert(0, {str(SEAT)!r}); import hooks_setup as h; print(h._run_pg([sys.executable, '-c', {inner!r}], timeout=3).returncode)"
    rc = subprocess.run([PY, "-c", outer], capture_output=True, text=True).stdout.strip()
    r = f"rc {rc}, child alive={alive(int((d / 'pid').read_text()))}, bystander alive={alive(by.pid)}"
    by.kill()
    by.wait()
    return r


STALE = r"""
import os, signal, sys, threading
path, mode = sys.argv[1:]
body = open(path).read().split("PR_BOUND_PY='", 1)[1].split("\npr_bounded()", 1)[0].rsplit("'", 1)[0]
me, reaped, stale, wait, kill, leave = os.getpid(), set(), [], os.waitpid, os.kill, os._exit
def waitpid(p, f):
  r = wait(p, f)
  if os.getpid() == me:
    reaped.add(p)
    if mode != "b4": kill(me, signal.SIGTERM)
  return r
def checked(p, s):
  if p in reaped: stale.append(p)
  else: kill(p, s)
def out(rc):
  if os.getpid() == me: print(f"rc {rc}, signals to a reaped number: {len(stale)}", flush=True)
  leave(rc)
os.waitpid, os.kill, os._exit, os.killpg = waitpid, checked, out, lambda p, s: checked(p, s)
if mode == "stop": threading.Timer(0.5, lambda: kill(me, signal.SIGTERM)).start()
sys.argv = ["x", "20", "bt", "bash", "-c", {"exit": "exit 0", "stop": "sleep 15", "b4": "sleep 30 & exit 3"}[mode]]
exec(body, {})
"""


def stale(mode):
    r = subprocess.run([PY, "-W", "ignore", "-I", "-c", STALE, str(SEAT / "pr_args.sh"), mode], capture_output=True, text=True)
    return r.stdout.strip() or r.stderr[-200:]


def reuse():
    """The loop is killed while its watcher is stopped, its number is taken by a stranger, then the end time passes."""
    d = work / "reuse"
    d.mkdir()
    (d / "l.json").write_text(lease_text(6))
    loop = subprocess.Popen([PY, "-c", "import os, subprocess, sys, time\nw = subprocess.Popen([sys.executable, '-I', sys.argv[1], '--watch-lease', sys.argv[2], '--pid', str(os.getpid())])\nprint(w.pid, flush=True); time.sleep(60)",
                             str(SEAT / "hooks/liveness.py"), str(d / "l.json")], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
    w = int(loop.stdout.readline())
    time.sleep(1.5)
    os.kill(w, signal.SIGSTOP)
    loop.kill()
    loop.wait()
    st = None
    for _ in range(4000):
        pathlib.Path("/proc/sys/kernel/ns_last_pid").write_text(str(loop.pid - 1))
        st = subprocess.Popen(["sleep", "60"])
        if st.pid == loop.pid:
            break
        st.kill()
        st.wait()
    else:
        return "the number could not be taken"
    time.sleep(6)
    os.kill(w, signal.SIGCONT)
    time.sleep(7)
    r = f"stranger rc={st.poll()} (None: alive)"
    st.kill()
    st.wait()
    return r


WAKE = r"""
import importlib.util, os, pathlib, sys, time
mod, reg, skew, pid = sys.argv[1:]
spec = importlib.util.spec_from_file_location("lv", mod); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
real, skew = time.time, pathlib.Path(skew)
time.time = lambda: real() + (10800 if skew.exists() else 0)
sys.exit(m.main(["--watch-lease", reg, "--pid", pid]))
"""


def wake():
    d = work / "wake"
    d.mkdir()
    (d / "l.json").write_text(lease_text(3600))
    with open(d / "out", "w") as fh:
        p = subprocess.Popen([PY, "-c", "import os, subprocess, sys, time\nsubprocess.Popen([sys.executable, '-I', '-c', *sys.argv[1:], str(os.getpid())]); time.sleep(90)",
                              WAKE, str(SEAT / "hooks/liveness.py"), str(d / "l.json"), str(d / "skew")], stdout=fh, stderr=fh)
    time.sleep(3)
    (d / "skew").touch()
    t = 0
    while p.poll() is None and t < 40:
        time.sleep(0.2)
        t += 0.2
        if "RENEW" not in (d / "out").read_text():
            t = 0 if t < 15 else t
    r = f"ended {t:.1f} s after RENEW" if p.poll() is not None else "alive 40 s after RENEW"
    p.kill()
    p.wait()
    return r + "; " + " / ".join(x[-60:] for x in (d / "out").read_text().splitlines()[:1])


ROWS = [
    ("B1 launch_detached into the real train.sh", b1),
    ("B2 5 s after the end time", b2_end),
    ("B2 12 s after origin's head moved", lambda: pinned("b2h", Fx.move, 12)),
    ("B3 child of a nested _run_pg, outer limit 3 s", b3),
    ("B4 signals after the leader is reaped", lambda: stale("b4")),
    ("N2 origin unreadable for 7 s, pinned", lambda: pinned("n2o", away, 8)),
    ("N2 --lease file half written, then whole", lambda: pinned("n2f", half, 8, "file")),
    ("N2 null: pinned, undisturbed 18 s", lambda: pinned("n2n", lambda fx: None, 18)),
    ("N2 null: --lease file rewritten whole", lambda: pinned("n2r", rewrite, 8, "file")),
    ("N3 pin beside --lease FILE, origin moved, 12 s", lambda: pinned("n3", Fx.move, 12, "both")),
    ("N4 TERM after the watchdog was reaped (exit)", lambda: stale("exit")),
    ("N4 second TERM during stop()", lambda: stale("stop")),
    ("N4 loop killed, its number taken, end time passes", reuse),
    ("S5 wake past the end time", wake),
]
with ThreadPoolExecutor(5) as ex:
    for nm, f in [(n, ex.submit(g)) for n, g in ROWS]:
        try:
            got = f.result()
        except Exception as e:  # a row that breaks says so
            got = f"HARNESS ERROR {type(e).__name__}: {e}"
        print(f"{nm} | {got}", flush=True)
