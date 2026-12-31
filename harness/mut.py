"""Each removal in a copy of the seat tree; the file's own self-test must go red.
usage: mut.py ROOT <new empty work dir> [L] [T] [name...]"""
import pathlib
import shutil
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

root, work = map(pathlib.Path, sys.argv[1:3])
sel = sys.argv[3:]
L = "tools/audit/seat/hooks/liveness.py"
T = "tools/audit/seat/train.sh"
M = [
    ("null-L", L, None, None),
    ("no-repo", L, "    if not lease_repo:", "    if False:"),
    ("origin-fallback", L, 'return (sha, None) if sha else (None, f"head unreadable (origin {remote_ref})")', "if sha: return sha, None"),
    ("origin-remote-map", L, "remote_ref != head_ref or (", "False or ("),
    ("both", L, "        if inline:  #", "        if False:  #"),
    ("cli-unreadable", L, "        if lease is None:\n            print(", "        if False:\n            print("),
    ("reg-write", L, 'rc, line = 2, f"LEASE REFUSE {name}: could not register', '_ = 2, f"LEASE REFUSE {name}: could not register'),
    ("reg-refused", L, "if rc == 0 and register is not None", "if register is not None"),
    ("reg-source", L, '            record["source_lease"] =', '            record["x"] ='),
    ("too-far", L, "    if end_ts - now_ts > MAX_LEASE_SECONDS:\n        return", "    if False:\n        return"),
    ("pid-required", L, "type=int, required=True", "type=int, default=0"),
    ("parent-compare", L, "while os.getppid() == pid:", "while True:"),
    ("parent-before-kill", L, "            if os.getppid() == pid:\n", "            if True:\n"),
    ("fail-limit", L, "if failed >= MAX_FAILED_READINGS", "if False"),
    ("fail-reset", L, "failed + 1 if rc == 2 else 0", "failed + (rc == 2)"),
    ("fail-at-once", L, "if failed >= MAX_FAILED_READINGS", "if failed"),
    ("moved", L, 'ended = line if rc == 1 else ""', 'ended = ""'),
    ("last-good-dropped", L, 'end = parse_end_time(good.get("end_time")) or math.inf', 'end = parse_end_time((lease or {}).get("end_time")) or math.inf'),
    ("no-grace", L, "grace_until = time.monotonic() + WAKE_GRACE_S", "grace_until = 0"),
    ("grace-forever", L, "if time.monotonic() >= grace_until:", "if grace_until < 0:"),
    ("grace-awake", L, " and wall - last_wall >= SLEEP_GAP_S:", ":"),
    ("null-T", T, None, None),
    ("T-refuse", T, '--register "$2" 2>&1) || die "$lease_note"', '--register "$2" 2>&1) || :'),
    ("T-watcher", T, 'python3 -I "$guard_py" --watch-lease', 'true "$guard_py" --watch-lease'),
    ("T-pin-dropped", T, '  [ -z "$pinned_head" ] || la+=', "  true || la+="),
    ("T-headref-dropped", T, '  [ -z "$head_ref" ] || la+=', "  true || la+="),
    ("T-live-dropped", T, '  [ -z "$live_head" ] || la+=', "  true || la+="),
    ("T-reg-left", T, '"$pidfile" "$lease_reg"\'', '"$pidfile"\''),
]


def run(m):
    n, f, a, b = m
    d = work / n
    d.mkdir(parents=True)
    for rel in ("tools/audit/seat", "tests/throwaway_git.py", "tests/throwaway_git.sh"):
        s, t = root / rel, d / rel
        t.parent.mkdir(parents=True, exist_ok=True)
        shutil.copytree(s, t) if s.is_dir() else shutil.copy(s, t)
    p = d / f
    s = p.read_text()
    if a:
        assert s.count(a) == 1, (n, s.count(a))
        p.write_text(s.replace(a, b))
    subprocess.run(["git", "init", "-q", str(d)], check=True)
    r = subprocess.run((["bash"] if f == T else ["python3", "-I"]) + [str(p), "--self-test"], capture_output=True, text=True)
    out = [x.strip()[:170] for x in (r.stdout + r.stderr).splitlines() if "FAIL" in x or "REFUSE: self-test" in x or "Error" in x]
    return n, r.returncode, out[:3]


todo = [m for m in M if m[0] in sel or ("L" in sel and m[1] == L) or ("T" in sel and m[1] == T)]
with ThreadPoolExecutor(4) as ex:
    for n, rc, out in ex.map(run, todo):
        print(f"{n:20} rc={rc} {'green' if rc == 0 else 'red'} {out}", flush=True)
