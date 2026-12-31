"""Reviewer's replay of N1..N5 rows and three new rows: rep.py TREE WORKDIR. Prints `row | reading`."""
import json, os, pathlib, signal, subprocess, sys, textwrap, time
from concurrent.futures import ThreadPoolExecutor
TREE, W = (pathlib.Path(a).resolve() for a in sys.argv[1:3]); W.mkdir(parents=True)
SEAT = TREE / "tools/audit/seat"; LIVE = SEAT / "hooks/liveness.py"; PY = sys.executable
for k in list(os.environ):
    if k.startswith("HPO_"): del os.environ[k]
ID = ["-c", "user.name=t", "-c", "user.email=t@t"]
REALGIT = subprocess.run(["bash", "-c", "command -v git"], capture_output=True, text=True).stdout.strip()
def git(d, *a): return subprocess.run([REALGIT, "-C", str(d), *ID, *a], check=True, capture_output=True, text=True).stdout.strip()
def up(p):
    try: return open(f"/proc/{p}/stat").read().rsplit(")", 1)[1].split()[0] != "Z"
    except OSError: return False
def until(f, secs):
    end = time.monotonic() + secs
    while time.monotonic() < end:
        if f(): return True
        time.sleep(0.05)
    return bool(f())

class Box:
    def __init__(s, n):
        s.d = W / n; s.d.mkdir(); s.o = s.d / "o"; s.c = s.d / "c"; s.h = s.d / "h"; s.st = s.d / "st"; s.st.mkdir()
        (s.h / "venv-ci/bin").mkdir(parents=True); s.o.mkdir(); git(s.o, "init", "-q", "-b", "main")
        t = s.o / "tools/audit/seat"; (t / "hooks").mkdir(parents=True)
        for f in ("train.sh", "pr_args.sh", "toolchain.py", "hooks/liveness.py"): (t / f).write_bytes((SEAT / f).read_bytes())
        rec = [x for x in (SEAT / "merge_train.py").read_text().splitlines() if x.startswith("RECOMMENDED = ")][0]
        (t / "merge_train.py").write_text(rec + "\nimport os, subprocess, pathlib\nk = subprocess.Popen(['sleep', '400'])\n"
            f"open({str(s.d / 'pids')!r}, 'a').write(f'{{os.getpid()}} {{k.pid}}\\n')\nk.wait()\n")
        git(s.o, "add", "-A"); git(s.o, "commit", "-qm", "1"); git(s.o, "branch", "toolchain/stable")
        subprocess.run([REALGIT, "clone", "-q", str(s.o), str(s.c)], check=True)
        s.head = git(s.o, "rev-parse", "HEAD"); v = s.h / "venv-ci/bin/python3"
        v.write_text(f'#!/bin/bash\nexec {PY} "$@"\n'); v.chmod(0o755); (s.d / "q.json").write_text("[]"); s.ps = []
    def go(s, n, *lease, **env):
        fh = open(s.d / f"{n}.out", "w")
        p = subprocess.Popen(["bash", str(SEAT / "train.sh"), "--queue", str(s.d / "q.json"), "--repo", "o/r", "--state-dir", str(s.st),
            "--checkout", str(s.c), *map(str, lease)], env=dict(os.environ, HPO_STATE_DIR=str(s.h), **env), stdout=fh, stderr=fh, start_new_session=True)
        s.ps.append(p.pid); return p
    def kids(s): return [int(x) for x in (s.d / "pids").read_text().split()] if (s.d / "pids").exists() else []
    def ran(s, n=2): return until(lambda: len(s.kids()) >= n, 25)
    def log(s): return (s.st / "train.log").read_text() if (s.st / "train.log").exists() else ""
    def last(s, n="a"):
        x = [l for l in ((s.d / f"{n}.out").read_text() + s.log()).splitlines() if "LEASE" in l and "LEASE OK" not in l]
        return x[-1].replace(str(s.d), "<d>")[:150] if x else "no lease line"
    def read(s, p):
        p.poll(); r = f"{sum(map(up, [p.pid, *s.kids()]))} of {1 + len(s.kids())} alive; {s.last()}"; s.clean(); return r
    def clean(s):
        for p in s.kids() + s.ps:
            if up(p): os.kill(p, signal.SIGKILL)
def inl(sec=3600): return ["--owner-session", "s", "--end-time", int(time.time() + sec), "--sign-of-effect", "e"]
def ltxt(sec=3600, **m): return json.dumps({"owner_session": "s", "end_time": time.time() + sec, "sign_of_effect": "e", **m})

def pinned(n, act, wait, ref="origin/main", file=None, env={}, pre=None):
    b = Box(n); f = b.d / "l.json"; e = {k: str(v).replace("@D", str(b.d)) for k, v in env.items()}
    if pre: pre(b)
    pin = ["--pinned-head", b.head, "--head-ref", ref]
    if file: f.write_text(ltxt(**({"pinned_head": b.head, "head_ref": ref, **file} if isinstance(file, dict) else {})))
    args = [*(["--lease", f] if file else inl()), *([] if file and file != "both" else pin)]
    p = b.go("a", *args, **e)
    if not b.ran(): p.poll(); r = f"not started rc={p.returncode}; {b.last()}"; b.clean(); return r
    act(b); time.sleep(wait); return b.read(p)
def out7(b): b.o.rename(b.d / "x"); time.sleep(7); (b.d / "x").rename(b.o)
def half(b): f = b.d / "l.json"; t = f.read_text(); f.write_text(t[:20]); time.sleep(6); f.write_text(t)
def move(b): git(b.o, "commit", "-q", "--allow-empty", "-m", "2")

def n1():
    src = (SEAT / "merge_train.py").read_text(); i = src.index("    # B1: drive real launch_detached")
    arm = textwrap.dedent(src[i:src.index("    tmp.cleanup()", i)])
    code = f"import sys; sys.path.insert(0, {str(SEAT)!r})\nimport merge_train as m\nns = dict(vars(m), loop_env_keys=('HPO_LOOP_LEASE','HPO_LOOP_OWNER','HPO_LOOP_END_TIME','HPO_LOOP_EFFECT','HPO_LOOP_PINNED_HEAD','HPO_LOOP_HEAD_REF','HPO_LOOP_LIVE_HEAD','HPO_STATE_DIR'), check=lambda n, ok: print('pass' if ok else 'FAIL', end=' '))\nfor _ in range(4): exec({arm!r}, ns)\n"
    r = subprocess.run([PY, "-c", code], capture_output=True, text=True); return r.stdout or r.stderr[-300:]

TAKE = '''
def take(n, m):  # a stranger under the freed number n
  import subprocess
  for _ in range(5000):
    open("/proc/sys/kernel/ns_last_pid", "w").write(str(n - 1))
    s = subprocess.Popen(["sleep", "50"], start_new_session=True)
    if s.pid == n: return s
    s.kill(); s.wait()
  raise SystemExit("number not taken")
'''
BOUND = TAKE + r'''
import os, signal, sys, threading, time
body = open(sys.argv[1]).read().split("PR_BOUND_PY='", 1)[1].split("\npr_bounded()", 1)[0].rsplit("'", 1)[0]
mode = sys.argv[2]; me = os.getpid(); w0 = os.waitpid; e0 = os._exit; st = []
def wp(p, f):
  r = w0(p, f)
  if os.getpid() == me and not st:
    os.waitpid = w0; st.append(0); st[0] = take(p, 0); os.waitpid = wp; os.kill(me, signal.SIGTERM); time.sleep(0.1)
  return r
def ex(rc):
  if os.getpid() == me:
    time.sleep(0.2); f = "/proc/%d/stat" % st[0].pid; alive = os.path.exists(f) and open(f).read().rsplit(")", 1)[1].split()[0] != "Z"
    print("rc", rc, "stranger alive" if alive else "stranger KILLED", flush=True); os.waitpid = w0; st[0].kill()
  e0(rc)
os.waitpid = wp; os._exit = ex
if mode == "stop": threading.Timer(0.6, lambda: os.kill(me, signal.SIGTERM)).start()
sys.argv = ["x", "20", "bt", "sleep", "0.3" if mode == "exit" else "15"]
exec(body, globals())
'''
def bound(mode):
    r = subprocess.run([PY, "-W", "ignore", "-I", "-c", BOUND, str(SEAT / "pr_args.sh"), mode], capture_output=True, text=True, timeout=60)
    return r.stdout.strip() or r.stderr[-300:]
def reuse():
    f = W / "reuse.json"; f.write_text(ltxt(7))
    lp = subprocess.Popen([PY, "-c", f"import os, subprocess, time\nw = subprocess.Popen([{PY!r}, '-I', {str(LIVE)!r}, '--watch-lease', {str(f)!r}, '--pid', str(os.getpid())])\nprint(w.pid, flush=True); time.sleep(90)"], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
    w = int(lp.stdout.readline()); time.sleep(2); os.kill(w, signal.SIGSTOP); lp.kill(); lp.wait()
    ns = {}; exec(TAKE, ns); s = ns["take"](lp.pid, 0); time.sleep(7); os.kill(w, signal.SIGCONT); time.sleep(7)
    r = f"stranger rc={s.poll()} (None is alive), watcher alive={up(w)}"; s.kill(); s.wait(); return r

SHIM = '#!/bin/bash\n%s\nexec ' + REALGIT + ' "$@"\n'
def shim(b, text):
    d = b.d / "bin"; d.mkdir(); (d / "git").write_text(SHIM % text); (d / "git").chmod(0o755)
def stale_local(fault):
    """refs/heads/main pinned at origin's head; the clone's own main is one commit behind; `git remote get-url` fails once."""
    def pre(b):
        git(b.o, "commit", "-q", "--allow-empty", "-m", "2"); b.head = git(b.o, "rev-parse", "HEAD")
        shim(b, f'case " $* " in *" remote get-url "*) if [ -e {b.d}/fault ]; then rm {b.d}/fault; {fault}; fi;; esac')
    return pre
def race():
    """B passes the pid check and waits on origin; A starts; B is refused. Is A's train.pid still there, and does C start?"""
    b = Box("race"); mv = "0" * 39 + "1"
    shim(b, f'case " $* " in *" ls-remote "*) if [ -n "$SLOW" ]; then touch {b.d}/waits; sleep 4; fi;; esac')
    P = str(b.d / "bin") + ":" + os.environ["PATH"]
    B = b.go("b", *inl(), "--pinned-head", mv, "--head-ref", "origin/main", PATH=P, SLOW="1")
    if not until(lambda: (b.d / "waits").exists(), 15): b.clean(); return "B never asked origin"
    A = b.go("a", *inl()); ok = b.ran()
    aheld = (b.st / "train.pid").exists(); rcb = B.wait(30); held = (b.st / "train.pid").exists()
    n = len(b.kids()); C = b.go("c", *inl()); until(lambda: len(b.kids()) > n or C.poll() is not None, 15); C.poll()
    r = f"A ran={ok} pidfile={aheld}; B rc={rcb}; A alive={up(A.pid)}, its train.pid there={held}; third start: {'RUNS beside A' if up(C.pid) and len(b.kids()) > n else f'refused rc={C.returncode}'}"
    b.clean(); return r
def with_path(n, pre, act, wait, **k):
    return pinned(n, act, wait, pre=pre, env={"PATH": "@D/bin:" + os.environ["PATH"]}, **k)
def fault(b): (b.d / "fault").touch()

ROWS = [("N1 arm alone x4", n1),
 ("N2 origin away 7 s", lambda: pinned("a1", out7, 7)), ("N2 lease file half written 6 s", lambda: pinned("a2", half, 7, file=True)),
 ("N2 null pinned 18 s", lambda: pinned("a3", lambda b: None, 18)), ("N3 pin beside --lease, origin moved 12 s", lambda: pinned("a4", move, 12, file="both")),
 ("N3 null: pin inside the file, origin moved 12 s", lambda: pinned("a5", move, 12, file={"x": 1})),
 ("N4 TERM after watchdog reaped, at exit", lambda: bound("exit")), ("N4 second TERM inside stop()", lambda: bound("stop")),
 ("N4 loop killed, number reused", reuse),
 ("NEW race: refused start and a live train's pidfile", race),
 ("NEW get-url fails once, local main behind", lambda: with_path("g1", stale_local("exit 128"), fault, 13, ref="refs/heads/main")),
 ("NEW get-url hangs 8 s once, local main behind", lambda: with_path("g2", stale_local("exec sleep 8"), fault, 20, ref="refs/heads/main")),
 ("NEW null: no fault, local main behind", lambda: with_path("g3", stale_local("exit 128"), lambda b: None, 13, ref="refs/heads/main")),
 ("NEW lease file with repo null, poll 0.2 s", lambda: pinned("r1", lambda b: None, 28, file={"repo": None}, env={"HPO_LOOP_POLL_S": "0.2", "HPO_LOOP_HEAD_POLL_S": "0.2"})),
 ("NEW null: no repo field, poll 0.2 s", lambda: pinned("r2", lambda b: None, 28, file={"x": 1}, env={"HPO_LOOP_POLL_S": "0.2", "HPO_LOOP_HEAD_POLL_S": "0.2"}))]
sel = sys.argv[3:]
with ThreadPoolExecutor(6) as ex:
    for n, f in [(n, ex.submit(g)) for n, g in ROWS if not sel or any(x in n for x in sel)]:
        try: r = f.result()
        except Exception as e: r = f"HARNESS {type(e).__name__}: {e}"
        print(f"{n} | {r}", flush=True)
