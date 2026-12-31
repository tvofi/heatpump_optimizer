"""In process: the log is full at the wake after a sleep past the end time (RENEW), then free: does the watcher still end the loop? And a printed `name` the hook cannot encode. renew5.py TREE WORKDIR"""
import contextlib, importlib.util, io, json, os, pathlib, subprocess, sys, time
T, W = (pathlib.Path(a).resolve() for a in sys.argv[1:3]); W.mkdir(parents=True); live = T / "tools/audit/seat/hooks/liveness.py"
s = importlib.util.spec_from_file_location("l", live); l = importlib.util.module_from_spec(s); s.loader.exec_module(l)
for full in (True, False):
    f = W / "w.json"; t = [1000.0]; f.write_text(json.dumps({"owner_session": "s", "end_time": 1100.0, "sign_of_effect": "e"})); sent = []; o = io.StringIO()
    def bad(_): raise OSError(28, "full")
    real = time.time, time.monotonic, time.sleep, os.getppid, os.kill; n = [0]
    def nap(x):
        n[0] += 1; t[0] += 5000 if n[0] == 1 else 100
        if full: o.write = bad if n[0] == 1 else len
    time.time = time.monotonic = lambda: t[0]; time.sleep = nap; os.getppid = lambda: 77; os.kill = lambda *a: sent.append(a[0])
    try:
        with contextlib.redirect_stdout(o): r = l.watch_lease(f, 77, 1)
    except OSError as e: r = f"the watcher raised {type(e).__name__}"
    finally: time.time, time.monotonic, time.sleep, os.getppid, os.kill = real
    print(f"R1 {'log full at the wake' if full else 'null: log free'} | loop signalled={sent == [77]}; {r}")
for n, x in (("null", "a"), ("surrogate in name", "a\ud800")):
    h = W / n.split()[0]; (h / "leases").mkdir(parents=True); (h / "orch-checkout").write_text(str(T))
    g = {"owner_session": "s", "end_time": time.time() - 9, "sign_of_effect": "e"}
    (h / "leases/train-1.json").write_text(json.dumps(g)); (h / "leases/train-2.json").write_text(json.dumps({**g, "name": x}))
    r = subprocess.run([sys.executable, "-I", str(live), "--state", str(h)], input='{"hook_event_name": "SessionStart"}', capture_output=True, text=True)
    print(f"R2 {n} | hook rc {r.returncode}, loop lines {sum(' loop ' in y for y in r.stdout.splitlines())} of 2")
