"""A damaged but valid head_ref under a running watcher: uni5.py TREE WORKDIR. One reading with the bad ref, then the file as it was, then its end time."""
import json, os, pathlib, subprocess, sys, tempfile, time
live = pathlib.Path(sys.argv[1]).resolve() / "tools/audit/seat/hooks/liveness.py"; W = pathlib.Path(sys.argv[2]).resolve(); W.mkdir(parents=True, exist_ok=True)
WRAP = "import subprocess,sys,time\np=subprocess.Popen([sys.executable,'-I',sys.argv[1],'--watch-lease',sys.argv[2],'--pid',str(__import__('os').getpid())])\nprint('W',flush=True)\ntime.sleep(60)"
def row(name, ref, env):
    f = W / f"{name}.json"; log = W / f"{name}.log"
    good = {"owner_session": "s", "end_time": time.time() + 9, "sign_of_effect": "e"}
    f.write_text(json.dumps(good)); t0 = time.time()
    with open(log, "w") as fh:
        p = subprocess.Popen([sys.executable, "-c", WRAP, str(live), str(f)], stdout=fh, stderr=fh, env=dict(os.environ, HPO_LOOP_POLL_S="0.5", **env))
    time.sleep(2)
    if ref is not None: f.write_text(json.dumps({**good, "pinned_head": "a" * 40, "head_ref": ref, "repo": "."}))
    time.sleep(1.6); f.write_text(json.dumps(good)); time.sleep(0.8)
    n = subprocess.run(["pgrep", "-P", str(p.pid), "-f", "watch-lease"], capture_output=True, text=True).stdout.split()
    time.sleep(max(0, t0 + 13 - time.time())); rc = p.poll(); p.kill()
    last = [l for l in log.read_text(errors="replace").splitlines() if "Error" in l][-1:]
    print(f"{name} | watchers after the reading={len(n)}; loop 4 s after its end time: {'ended rc ' + str(rc) if rc is not None else 'ALIVE'} {last}", flush=True)
row("null", None, {}); row("nul", "main\0", {}); row("surrogate", "main\ud800", {}); row("accent-latin1", "ma\u4e2d", {"PYTHONIOENCODING": "latin-1"})
