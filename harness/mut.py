"""Reviewer's removals: mut.py ROOT WORK L|T WORKERS. One copy each; that file's own self-test must go red."""
import pathlib, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
root, work = map(pathlib.Path, sys.argv[1:3]); which, nw = sys.argv[3], int(sys.argv[4])
F = {"L": "tools/audit/seat/hooks/liveness.py", "T": "tools/audit/seat/train.sh"}[which]
L = [("null-1", "", ""), ("null-2", "", ""),
("no-repo", "    if not lease_repo:", "    if False:"),
("origin-silent-falls-to-local", 'return (sha, None) if sha else (None, f"head unreadable (origin {remote_ref})")', "if sha: return sha, None"),
("origin-ref-without-remote", "remote_ref != head_ref or (", "("),
("live-head-invalid", 'return (cand, None) if _is_sha(cand) else (None, "invalid live_head")', "return cand, None"),
("local-ref-unreadable", 'return (cand, None) if _is_sha(cand) else (None, f"head unreadable ({head_ref})")', 'return cand or "0" * 40, None'),
("pin-needs-ref", 'return None, "pinned_head requires head_ref or live_head"', 'return _single_line_text(lease.get("pinned_head")), None'),
("pin-invalid", "        if not _is_sha(pinned):", "        if False:"),
("fields-missing", "    if bad:\n        return 2,", "    if False:\n        return 2,"),
("too-far", "    if end_ts - now_ts > MAX_LEASE_SECONDS:\n        return", "    if False:\n        return"),
("load-not-object", "        if not isinstance(data, dict):\n            raise TypeError", "        if False:\n            raise TypeError"),
("value-missing", '            print(f"LEASE REFUSE {name}: {flag} needs a value", file=sys.stderr)\n            return 2', "            return 0"),
("unknown-option", '            print(f"LEASE REFUSE {name}: unknown option {flag!r}", file=sys.stderr)\n            return 2', "            pass"),
("not-both", "        if inline:  #", "        if False:  #"),
("cli-unreadable", '            print(f"LEASE REFUSE {name}: {err}", file=sys.stderr)\n            return 2', "            lease = {}"),
("register-refused-lease", "if rc == 0 and register is not None", "if register is not None"),
("register-write-fails", 'rc, line = 2, f"LEASE REFUSE {name}: could not register', '_ = 2, f"LEASE REFUSE {name}: could not register'),
("source-not-named", '            record["source_lease"] =', '            record["zz"] ='),
("pid-optional", "type=int, required=True", "type=int, default=0"),
("parent-not-compared", "while os.getppid() == pid:", "while True:"),
("parent-not-compared-at-signal", "            if os.getppid() == pid:\n", "            if True:\n"),
("no-failure-limit", "if failed >= MAX_FAILED_READINGS", "if False"),
("first-failure-ends", "if failed >= MAX_FAILED_READINGS", "if failed"),
("failures-never-reset", "failed + 1 if rc == 2 else 0", "failed + (rc == 2)"),
("moved-ignored", 'ended = line if rc == 1 else ""', 'ended = ""'),
("last-good-end-dropped", 'parse_end_time(good.get("end_time")) or math.inf', 'parse_end_time((lease or {}).get("end_time")) or math.inf'),
("no-grace", "grace_until = time.monotonic() + WAKE_GRACE_S", "grace_until = 0"),
("grace-without-end", "if time.monotonic() >= grace_until:", "if grace_until < 0:"),
("grace-while-awake", " and wall - last_wall >= SLEEP_GAP_S:", ":"),
("grace-renewed-each-pass", "if last_wall < end and wall", "if wall")]
T = [("null-1", "", ""),
("lease-refusal", '--register "$2" 2>&1) || die "$lease_note"', '--register "$2" 2>&1) || :'),
("watcher", 'python3 -I "$guard_py" --watch-lease', 'true "$guard_py" --watch-lease'),
("pin-dropped", '  [ -z "$pinned_head" ] || la+=', "  true || la+="),
("headref-dropped", '  [ -z "$head_ref" ] || la+=', "  true || la+="),
("livehead-dropped", '  [ -z "$live_head" ] || la+=', "  true || la+="),
("registration-left", '"$pidfile" "$lease_reg"\'', '"$pidfile"\'')]
def run(m):
    n, a, b = m; d = work / n; d.mkdir(parents=True)
    for r in ("tools/audit/seat", "tests/throwaway_git.py", "tests/throwaway_git.sh"):
        t = d / r; t.parent.mkdir(parents=True, exist_ok=True); (shutil.copytree if (root / r).is_dir() else shutil.copy)(root / r, t)
    p = d / F; s = p.read_text()
    if a:
        if s.count(a) != 1: return n, "NOT APPLIED", s.count(a)
        p.write_text(s.replace(a, b))
    subprocess.run(["git", "init", "-q", str(d)], check=True)
    try: r = subprocess.run((["bash"] if which == "T" else [sys.executable, "-I"]) + [str(p), "--self-test"], capture_output=True, text=True, timeout=150)
    except subprocess.TimeoutExpired: return n, "TIMEOUT", ""
    x = [l.strip()[:150].replace(str(work), "<w>") for l in (r.stdout + r.stderr).splitlines() if "FAIL" in l or "REFUSE: self-test" in l or "Error" in l]
    return n, "green" if r.returncode == 0 else "red", x[:2]
with ThreadPoolExecutor(nw) as ex:
    for n, r, x in ex.map(run, L if which == "L" else T): print(f"{n:32} {r} {x}", flush=True)
