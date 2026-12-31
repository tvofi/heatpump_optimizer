"""What the session hook prints for a registration left standing, and what _say does over a long full disk: hook5.py TREE WORKDIR (root: a tmpfs)."""
import json, pathlib, subprocess, sys, time
T, W = (pathlib.Path(a).resolve() for a in sys.argv[1:3]); W.mkdir(parents=True); live = T / "tools/audit/seat/hooks/liveness.py"
(W / "leases").mkdir(); (W / "orch-checkout").write_text(str(T) + "\n")
g = {"owner_session": "s", "end_time": time.time() + 3600, "sign_of_effect": "e"}
for n, t in (("ok", json.dumps(g)), ("expired", json.dumps({**g, "end_time": time.time() - 9})), ("half", "{"), ("list", "[1]"),
             ("nul", json.dumps({**g, "pinned_head": "a" * 40, "head_ref": "main\0"})), ("last", "{")): (W / f"leases/train-{n}.json").write_text(t)
r = subprocess.run([sys.executable, "-I", str(live), "--state", str(W)], input='{"hook_event_name": "SessionStart"}', capture_output=True, text=True)
print("hook rc", r.returncode, [l[:90].replace("\0", "<NUL>") for l in r.stdout.splitlines() if " loop train" in l], [l[:120] for l in r.stderr.splitlines() if "Error" in l])
if "def _say" in live.read_text():
    m = W / "m"; m.mkdir(); subprocess.run(["mount", "-t", "tmpfs", "-o", "size=64k", "none", str(m)], check=True)
    try:
        code = f"""import importlib.util, os, pathlib
s = importlib.util.spec_from_file_location('l', {str(live)!r}); l = importlib.util.module_from_spec(s); s.loader.exec_module(l)
b = pathlib.Path({str(m / 'ballast')!r})
with open(b, 'wb', 0) as f:
    for n in (4096, 1):
        try:
            while True: f.write(b'x' * n)
        except OSError: pass
for i in range(300): l._say(f'line {{i}} ' + 'y' * 90)
b.unlink(); l._say('after')"""
        r = subprocess.run([sys.executable, "-c", code], stdout=open(m / "log", "w"), stderr=subprocess.PIPE, text=True)
        x = (m / "log").read_text().splitlines(); print(f"_say, 300 lines over a full disk, then free: rc {r.returncode}, {len(x)} lines kept, first {x[0][:9]!r}, last {x[-1][:9]!r}", r.stderr[-200:])
    finally: subprocess.run(["umount", "-l", str(m)])
