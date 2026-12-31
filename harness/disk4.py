"""The train's log on a disk that is full, through the real train.sh: disk4.py TREE WORKDIR (root: mounts a 256 kB tmpfs per row)."""
import pathlib
_p = pathlib.Path(__file__).resolve().parent
exec(compile((_p / "new4.py").read_text().replace("pathlib.Path(__file__).resolve().parent", repr(_p).replace("PosixPath", "pathlib.Path")).split("\nROWS = [")[0], "new4.py", "exec"))
def fill(b):  # the log first padded to its page end: a last page with room left would still take the watcher's line
    g = b.st / "train.log"
    with open(g, "ab", 0) as f: f.write(b"\n" * (-g.stat().st_size % 4096))
    with open(b.st / "ballast", "wb", 0) as f:
        for n in (4096, 1):
            try:
                while True: f.write(b"x" * n)
            except OSError: pass
def hook(b):
    (b.h / "orch-checkout").write_text(str(b.c) + "\n")
    r = subprocess.run([PY, "-I", str(LIVE), "--state", str(b.h)], input='{"hook_event_name": "SessionStart"}', capture_output=True, text=True)
    return [l.replace(str(b.d), "<d>")[:110] for l in r.stdout.splitlines() if " loop train" in l or "UNREADABLE liveness" in l] or "no line for the loop"
def row(n, mode, talk=False):
    b = Box(n); subprocess.run(["mount", "-t", "tmpfs", "-o", "size=256k", "none", str(b.st)], check=True)
    try:
        if talk:
            t = b.c / "tools/audit/seat/merge_train.py"; t.write_text(t.read_text().replace("k.wait()", "import time\nwhile True: print('tick', flush=True); time.sleep(0.5)"))
            subprocess.run([REALGIT, "-C", str(b.c), *ID, "commit", "-qam", "talk"], check=True)
        f = b.d / "l.json"; f.write_text(ltxt(16)); end = time.time() + 16
        p = b.go("a", "--lease", f, HPO_LOOP_POLL_S="0.5"); ok = b.ran(); w = [x for x in subprocess.run(["pgrep", "-P", str(p.pid), "-f", "watch-lease"], capture_output=True, text=True).stdout.split()]
        if mode in ("moment", "momentok"):  # one failed reading; the disk is full only for "moment"
            if mode == "moment": fill(b)
            t = f.read_text(); f.write_text(t[:20]); time.sleep(1.5); f.write_text(t)
            if mode == "moment": (b.st / "ballast").unlink()
        elif mode == "full": fill(b)
        full = []
        if mode == "full":
            try: open(b.st / "train.log", "ab", 0).write(b"x"); full.append(False)
            except OSError: full.append(True)
        time.sleep(1); early = p.poll() is None; wl = [up(int(x)) for x in w]
        time.sleep(max(0, end + 8 - time.time())); late = p.poll() is None; kids = sum(map(up, b.kids()))
        r = f"ran={ok}; log refused a byte={full[0] if full else None}; before the end time: train alive={early}, watcher alive={wl}; 8 s after it: train alive={late}, its processes alive={kids}; hook: {hook(b) if late else '-'}"
        b.clean(); time.sleep(0.5); return r
    finally: subprocess.run(["umount", "-l", str(b.st)])
ROWS = [("E1 disk full at the end time", lambda: row("e1", "full")), ("E2 disk full for 1.5 s, during one failed reading", lambda: row("e2", "moment")),
        ("E3 null: the same failed reading, disk free", lambda: row("e3", "momentok")), ("E4 null: disk free, nothing done", lambda: row("e4", "none")),
        ("E5 disk full, a child that prints", lambda: row("e5", "full", True))]
with ThreadPoolExecutor(5) as ex:
    for n, f in [(n, ex.submit(g)) for n, g in ROWS]:
        try: r = f.result()
        except Exception as e: r = f"HARNESS {type(e).__name__}: {e}"
        print(f"{n} | {r}", flush=True)
