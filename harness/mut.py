"""Removals at the smaller tool: mut.py ROOT WORK L|T WORKERS (the reviewer's harness, its list re-pointed). Each file's own self-test must go red."""
import pathlib, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
root, work = (pathlib.Path(a).resolve() for a in sys.argv[1:3]); which, nw = sys.argv[3], int(sys.argv[4])
F = {"L": "tools/audit/seat/hooks/liveness.py", "T": "tools/audit/seat/train.sh"}[which]
L = [("null-1", "", ""), ("null-2", "", ""),
("no-repo", "    if not repo:  #", "    if False:  #"),
("F2-origin-silent-falls-to-local", "    if live is None:\n", '    live = live or (_git(str(_single_line_text(lease.get("repo")) or repo or "."), "rev-parse", "--verify", ref) or "").strip() or None\n    if live is None:\n'),
("other-ref-answers", "        if name == ref:", "        if True:"),
("pin-needs-ref", "    if ref is None:\n        return", "    if ref is None:\n        return \"\", \"\"\n        return"),
("pin-invalid", "    if not (7 <= len(pin)", "    if False and not (7 <= len(pin)"),
("moved-never", 'return ("" if live.startswith(pin) else', 'return ("" if True else'),
("fields-missing", "    if bad or end is None:", "    if end is None:"),
("too-far", "    if end - now > MAX_LEASE_SECONDS:", "    if False:"),
("naive-time", "            if dt.tzinfo is None:", "            if False:"),
("bool-time", "    if isinstance(val, bool) or not", "    if not"),
("not-finite", "math.isfinite(ts) and ts > 0", "ts > 0"),
("not-positive", "math.isfinite(ts) and ts > 0", "math.isfinite(ts)"),
("two-line-text", ' or "\\n" in val or "\\r" in val:', ":"),
("expiry-ignored", "head_moved(lease, repo) if end > now else", "head_moved(lease, repo) if True else"),
("load-not-object", "    if not isinstance(lease, dict):\n        return None, ", "    if False:\n        return None, "),
("F3-file-repo-wins", '{**json.loads(Path(data["source_lease"]).read_text()), "repo": data.get("repo")}', '{"repo": data.get("repo"), **json.loads(Path(data["source_lease"]).read_text())}'),
("not-both", "    if file is not None and record:", "    if False:"),
("register-write-fails", 'rc, line = 2, f"LEASE REFUSE {out.stem}: could not', 'rc, line = 0, f"LEASE REFUSE {out.stem}: could not'),
("source-not-followed", 'record = {"source_lease": str(file.resolve())}', "record = json.loads(file.read_text())"),
("pid-optional", "type=int, required=True", "type=int, default=0"),
("parent-not-compared", "while os.getppid() == pid:", "while True:"),
("parent-not-compared-at-signal", "            if os.getppid() == pid:\n", "            if True:\n"),
("no-failure-limit", "if failed >= MAX_FAILED_READINGS", "if False"),
("first-failure-ends", "if failed >= MAX_FAILED_READINGS", "if failed"),
("failures-never-reset", "failed + 1 if err else 0", "failed + bool(err)"),
("moved-ignored", "ended, err = head_moved(lease)\n", "_, err = head_moved(lease)\n"),
("last-good-end-dropped", "        if got is not None and isinstance(lease, dict):\n", "        end = math.inf\n        if got is not None and isinstance(lease, dict):\n"),
("no-grace", "grace_until = time.monotonic() + WAKE_GRACE_S", "grace_until = 0"),
("grace-without-end", "if time.monotonic() >= grace_until:", "if grace_until < 0:"),
("grace-while-awake", " and wall - last_wall >= SLEEP_GAP_S:", ":"),
("grace-anew-per-sleep", "if last_wall < end and wall", "if wall"),
("unwatched-not-said", "    print(f\"train.sh: LEASE UNWATCHED", "    str(f\"train.sh: LEASE UNWATCHED"),
("hook-silent", '            out.append("END loop "', '            str("END loop "')]
ORDER = "# After the lease, whose reading"
T = [("null-1", "", ""),
("lease-refusal", '2>&1) || die "$lease_note"', "2>&1) || :"),
("watcher", 'python3 -I "$guard_py" --watch-lease', 'true "$guard_py" --watch-lease'),
("flags-dropped", 'needs a value"; lease+=("$1" "$2"); shift 2', 'needs a value"; shift 2'),
("env-dropped", '|| lease+=("--${f#*:}" "${!v}")', "|| :"),
("registration-left", '"$pidfile" "$lease_reg"\'', '"$pidfile"\''),
("refused-registration-left", "PR_AFTER_REAP='rm -f \"$lease_reg\"'", "PR_AFTER_REAP=:"),
("pidfile-left", 'rm -f "$pidfile" "$lease_reg"', 'rm -f "$lease_reg"'),
("F1-trap-owns-pidfile-early", "PR_AFTER_REAP='rm -f \"$lease_reg\"'", "PR_AFTER_REAP='rm -f \"$pidfile\" \"$lease_reg\"'"),
("F1-pid-check-skipped", '    die "a live train holds', '    echo "a live train holds')]
def run(m):
    n, a, b = m; d = work / n; d.mkdir(parents=True)
    for r in ("tools/audit/seat", "tests/throwaway_git.py", "tests/throwaway_git.sh"):
        t = d / r; t.parent.mkdir(parents=True, exist_ok=True); (shutil.copytree if (root / r).is_dir() else shutil.copy)(root / r, t)
    p = d / F; s = p.read_text()
    if a:
        if s.count(a) != 1: return n, "NOT APPLIED", s.count(a)
        p.write_text(s.replace(a, b))
    subprocess.run(["git", "init", "-q", str(d)], check=True)
    try: r = subprocess.run((["bash"] if which == "T" else [sys.executable, "-I"]) + [str(p), "--self-test"], capture_output=True, text=True, timeout=240)
    except subprocess.TimeoutExpired: return n, "TIMEOUT", ""
    x = [l.strip()[:170].replace(str(work), "<w>") for l in (r.stdout + r.stderr).splitlines() if "FAIL" in l or "REFUSE: self-test" in l or "Error" in l]
    return n, "green" if r.returncode == 0 else "red", x[:2]
sel = sys.argv[5:]
with ThreadPoolExecutor(nw) as ex:
    for n, r, x in ex.map(run, [m for m in (L if which == "L" else T) if not sel or m[0] in sel]): print(f"{n:32} {r} {x}", flush=True)
