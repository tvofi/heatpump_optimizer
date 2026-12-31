"""Round 4 rows: new4.py TREE WORKDIR [row substring...]. Reuses the Box of rep.py beside it. Prints `row | reading`."""
import pathlib, sys
_src = (pathlib.Path(__file__).resolve().parent / "rep.py").read_text().split("\nROWS = [")[0]
exec(compile(_src, "rep.py", "exec"))
BASE = "--check-lease" not in LIVE.read_text()
def L(*a): return [] if BASE else list(a)
def regs(b): return sorted(p.name for p in (b.h / "leases").glob("*.json"))
def pf(b):
    try: return int((b.st / "train.pid").read_text().split()[0])
    except (OSError, ValueError, IndexError): return None
def tail(b, n): return ((b.d / f"{n}.out").read_text().strip().splitlines() or ["-"])[-1].replace(str(b.d), "<d>")[:110]
LS = 'case " $* " in *" ls-remote "*) if [ -n "$SLOW" ]; then touch %s/w-$SLOW; %s; fi;; esac'

def pair(n, lock):  # two starts released at one instant, 15 rounds; how often do both children run?
    both = none = 0
    for i in range(15):
        b = Box(f"{n}{i}")
        if lock:
            t = b.c / "tools/audit/seat/merge_train.py"; body = t.read_text().split("\n", 1)
            t.write_text(body[0] + f"\nimport importlib.util, sys\nsys.path.insert(0, {str(SEAT)!r})\nspec = importlib.util.spec_from_file_location('real', {str(SEAT / 'merge_train.py')!r}); m = importlib.util.module_from_spec(spec); sys.modules['real'] = m; spec.loader.exec_module(m)\n"
                f"cm = m.repo_train('o/r', {str(b.st)!r}); why = cm.__enter__()\nif why: print(why); sys.exit(2)\n" + body[1])
            subprocess.run([REALGIT, "-C", str(b.c), *ID, "commit", "-qam", "lock"], check=True)
        if BASE: e = [{}, {}]; a = []
        else:
            shim(b, LS % (b.d, f"while [ ! -e {b.d}/go ]; do sleep 0.01; done")); P = str(b.d / "bin") + ":" + os.environ["PATH"]
            e = [dict(PATH=P, SLOW=x) for x in "ab"]; a = [*inl(), "--pinned-head", b.head, "--head-ref", "origin/main"]
        ps = [b.go(x, *a, **k) for x, k in zip("ab", e)]
        if not BASE: until(lambda: (b.d / "w-a").exists() and (b.d / "w-b").exists(), 20); (b.d / "go").touch()
        until(lambda: any(p.poll() is not None for p in ps) or len(b.kids()) >= 4, 12); time.sleep(1.5 if lock else 0.3)
        k = len(b.kids()) // 2; both += k > 1; none += k == 0; b.clean()
    return f"both children ran in {both} of 15; none in {none}"

def refused_beside():  # a start refused at each step beside a live train
    b = Box("steps"); A = b.go("A", *L(*inl())); ok = b.ran(); r = [f"A ran={ok}"]
    steps = [("no lease", []), ("expired", [*inl(-5)]), ("moved", [*inl(), "--pinned-head", "0" * 40, "--head-ref", "origin/main"]),
             ("bad flag value", ["--owner-session", "s", "--end-time", "soon", "--sign-of-effect", "e"]), ("unknown flag", ["--live-head", "x"]), ("pid check", inl())]
    for n, a in steps:
        p = b.go(n.replace(" ", ""), *a); rc = p.wait(40); r.append(f"{n}: rc={rc} A={up(A.pid)} pidfile A's={pf(b) == A.pid} regs only A's={regs(b) == [f'train-{A.pid}.json']}")
    r.append(f"children={len(b.kids())}"); b.clean(); return "; ".join(r)

def fetch_refuses():  # checkout_fresh refuses, alone: nothing left
    b = Box("ff"); b.o.rename(b.d / "gone"); p = b.go("a", *L(*inl())); rc = p.wait(60)
    r = f"rc={rc} child={bool(b.kids())} pidfile={pf(b)} regs={regs(b)}; {tail(b, 'a')}"; b.clean(); return r

def killed(sig, where):  # a start killed on its lease reading (beside a live train) or in the fetch (alone)
    b = Box(f"k{int(sig)}{where}"); P = str(b.d / "bin") + ":" + os.environ["PATH"]
    if where == "lease":
        shim(b, LS % (b.d, "sleep 6")); A = b.go("A", *inl()); b.ran()
        B = b.go("b", *inl(), "--pinned-head", b.head, "--head-ref", "origin/main", PATH=P, SLOW="x")
    else:
        shim(b, 'case " $* " in *" fetch "*) if [ -n "$SLOW" ]; then touch %s/w-$SLOW; sleep 6; fi;; esac' % b.d); A = None
        B = b.go("b", *inl(), PATH=P, SLOW="x")
    until(lambda: (b.d / "w-x").exists(), 20); os.kill(B.pid, sig); rc = B.wait(40); time.sleep(7)
    r = f"rc={rc} children={len(b.kids()) // 2} pidfile={'A' if A and pf(b) == A.pid else 'B' if pf(b) == B.pid else pf(b)} B's registration left={f'train-{B.pid}.json' in regs(b)}"
    if A: r += f" A alive={up(A.pid)}"
    else:
        n = len(b.kids()); C = b.go("c", *inl()); r += f"; next start runs={until(lambda: len(b.kids()) > n, 15)} pidfile its own={pf(b) == C.pid}"
    b.clean(); return r

def stranger_pid():  # train.pid holds a stranger's live number, then a dead one
    b = Box("str"); s = subprocess.Popen(["sleep", "60"]); (b.st / "train.pid").write_text(f"{s.pid}\n")
    rc = b.go("a", *inl()).wait(40); r = f"live stranger: rc={rc} stranger alive={up(s.pid)}"; s.kill(); s.wait()
    p = b.go("b", *inl()); r += f"; dead number: runs={b.ran()} pidfile its own={pf(b) == p.pid}"; b.clean(); return r

def away(pin):  # origin gone for good, reading each 0.2 s, 25 s
    b = Box(f"aw{pin}"); p = b.go("a", *inl(), *(["--pinned-head", b.head, "--head-ref", "origin/main"] if pin else []), HPO_LOOP_POLL_S="0.2"); b.ran()
    b.o.rename(b.d / "gone"); time.sleep(25); return b.read(p)
def away_start():
    b = Box("aws"); b.o.rename(b.d / "gone"); p = b.go("a", *inl(), "--pinned-head", b.head, "--head-ref", "origin/main"); rc = p.wait(40)
    r = f"rc={rc} children={len(b.kids())} regs={regs(b)}; {tail(b, 'a')}"; b.clean(); return r

def frozen(end_in):  # the whole session stopped for 66 s and continued: the nearest thing to a sleep of the machine
    b = Box(f"fz{end_in}"); p = b.go("a", *inl(end_in)); b.ran(); time.sleep(1); os.killpg(p.pid, signal.SIGSTOP); time.sleep(66)
    os.killpg(p.pid, signal.SIGCONT); time.sleep(12); return b.read(p)

WP = "import os, subprocess, sys, time\nw = subprocess.Popen([sys.executable, '-I', sys.argv[1], '--watch-lease', sys.argv[2], '--pid', str(os.getpid())], stdout=open(sys.argv[3], 'a'), stderr=open(sys.argv[4], 'w'))\nprint(w.pid, flush=True); time.sleep(90)"
def watcher(n, log, after, secs, reg=None):
    d = W / n; d.mkdir(); f = d / "l.json"; f.write_text(ltxt(6)); r0 = d / "r.json"; r0.write_text(json.dumps({"source_lease": str(f), "repo": str(d)}))
    p = subprocess.Popen([PY, "-c", WP, str(LIVE), str(r0), log or str(d / "log"), str(d / "err")], stdout=subprocess.PIPE, text=True, env=dict(os.environ, HPO_LOOP_POLL_S="0.5"))
    w = int(p.stdout.readline()); time.sleep(1.5)
    if after: f.write_text(after())
    time.sleep(secs); e = (d / "err").read_text().strip().splitlines()
    r = f"loop alive={p.poll() is None}, watcher alive={up(w)}; {e[-1][:90] if e else 'no traceback'}"; p.kill(); p.wait(); return r
def settle(delay):  # merge_train's launch_detached, the lease pinned through HPO_LOOP_*, origin answering after <delay> s
    b = Box(f"se{delay}"); shim(b, LS % (b.d, f"sleep {delay}"))
    env = dict(os.environ, PATH=str(b.d / "bin") + ":" + os.environ["PATH"], SLOW="x", HPO_STATE_DIR=str(b.h), HPO_LOOP_PINNED_HEAD=b.head, HPO_LOOP_HEAD_REF="origin/main")
    code = ("import sys, json, pathlib; sys.path.insert(0, sys.argv[1]); import merge_train as m\n"
            "print(json.dumps(m.launch_detached(m.auto_train_argv('o/r', sys.argv[2], None) + ['--checkout', sys.argv[3], '--queue', sys.argv[4]], pathlib.Path(sys.argv[2]))))")
    o = subprocess.run([PY, "-c", code, str(SEAT), str(b.st), str(b.c), str(b.d / "q.json")], env=env, capture_output=True, text=True).stdout.strip()
    ran = until(lambda: b.kids(), 12); q = pf(b); r = f"launch_detached says {o[:60]}; its child then runs={bool(ran)}"
    if q and up(q): os.kill(q, signal.SIGTERM); until(lambda: not up(q), 15)
    b.clean(); return r

ROWS = [("P1 two starts at once, stub child", lambda: pair("pa", False)), ("P2 two starts at once, child takes merge_train's repository lock", lambda: pair("pb", True))]
if not BASE: ROWS += [("R1 refused at each step beside a live train", refused_beside), ("R2 the fetch refuses", fetch_refuses),
 ("K1 TERM on the lease reading, beside a live train", lambda: killed(signal.SIGTERM, "lease")), ("K2 KILL on the lease reading, beside a live train", lambda: killed(signal.SIGKILL, "lease")),
 ("K3 TERM in the fetch", lambda: killed(signal.SIGTERM, "fetch")), ("K4 KILL in the fetch", lambda: killed(signal.SIGKILL, "fetch")),
 ("S1 train.pid holds another process's number", stranger_pid),
 ("O1 origin away at a pinned start", away_start), ("O2 origin away for good, pinned, poll 0.2 s", lambda: away(1)), ("O3 origin away for good, no pin, poll 0.2 s", lambda: away(0)),
 ("Z1 stopped 66 s past its end time", lambda: frozen(20)), ("Z2 null: stopped 66 s, end time ahead", lambda: frozen(3600)),
 ("W1 null: end time passes, log writable", lambda: watcher("w1", None, None, 9)), ("W2 end time passes, log on a full disk", lambda: watcher("w2", "/dev/full", None, 9)),
 ("W3 lease rewritten with a NUL in head_ref, end time passes", lambda: watcher("w3", None, lambda: ltxt(6, pinned_head="0" * 40, head_ref="a\0b"), 12)),
 ("W4 null: lease rewritten, no pin", lambda: watcher("w4", None, lambda: ltxt(6), 12)),
 ("D1 launch_detached, origin answers in 12 s", lambda: settle(12)), ("D2 null: origin answers in 1 s", lambda: settle(1))]
sel = sys.argv[3:]
with ThreadPoolExecutor(5) as ex:
    for n, f in [(n, ex.submit(g)) for n, g in ROWS if not sel or any(n.startswith(x) for x in sel)]:
        try: r = f.result()
        except Exception as e: r = f"HARNESS {type(e).__name__}: {e}"
        print(f"{n} | {r}", flush=True)
