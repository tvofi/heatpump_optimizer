"""Reviewer's mutants of the delta bab690e1..b5bc7cb2, each in its own clone, killed by the edited file's own self-test. argv: checkout, scratch, [slow]"""
import subprocess, sys, re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
src, tmp, slow = sys.argv[1], Path(sys.argv[2]), len(sys.argv) > 3
S = "tools/audit/seat/"
G, O, B, ST, R, H = S+"content_guard.py", S+"origin_scan.py", S+"body_push.sh", S+"state_docs.py", S+"roster_edit.py", ".claude/hooks/session-start.sh"
M = [
 ("body: published body judged over main", B, ' ${tip:+--over "$tip"}', ''),
 ("body: kept body judged over main", B, ' ${kt:+--over "$kt"}', ''),
 ("body: the new commit vouches for itself", B, '--strict ${tip:+--over "$tip"}', '--strict ${tip:+--over "$C"}'),
 ("state: judged over main", ST, 'content_guard.pushed(a.checkout, [commit], [prev] if prev else [], strict=True)', 'content_guard.refusal(a.checkout, commit, strict=True)'),
 ("state: the new commit vouches for itself", ST, '[prev] if prev else []', '[commit]'),
 ("roster: judged over main", R, 'content_guard.pushed(str(worktree), [head], [base_sha], strict=True)', 'content_guard.refusal(str(worktree), head, strict=True)'),
 ("roster: the new commit vouches for itself", R, '[head], [base_sha], strict', '[head], [head], strict'),
 ("scan: old finding kept on a judged commit", O, '        d["found"].pop(ref, None)\n        if sha in stands', '        if sha in stands'),
 ("scan: findings looked up while refs trade", O, 'if sha in stands:\n            d["found"][ref] = {**stands[sha]}', 'if (x := next((f for f in d["found"].values() if f["sha"] == sha), None)):\n            d["found"][ref] = {**x}'),
 ("guard: main's older tip does not vouch", G, 'known | ({main.stdout.strip()} if main.returncode == 0 and "refs/heads/main" in now else set())', 'known'),
 ("guard: main vouches with no main there", G, ' and "refs/heads/main" in now', ''),
 ("guard: old checkout, main's copy not used", G, '# A checkout older than the guard: main\'s own copy judges.\n', 'exit 0\n'),
 ("guard: old checkout, main's verdict swallowed", G, 'python3 -I "$d/$at/content_guard.py" --pre-push "$@"\n', 'python3 -I "$d/$at/content_guard.py" --pre-push "$@" || :\n'),
 ("session-start: self-test may install here", H, '  export HPO_SELFTEST_NO_GUARD=1\n', ''),
]
if slow:
    M = [("bus: judged over main", S+"bus.sh", '--commits "$c" --strict ${tip:+--over "$tip"}', '--commits "$c" --strict'),
         ("bus: the new commit vouches for itself", S+"bus.sh", '${tip:+--over "$tip"}', '${tip:+--over "$c"}')]
def one(i_m):
    i, (name, f, a, b) = i_m
    d = tmp / f"m{'s' if slow else ''}{i}"
    subprocess.run(["git", "clone", "-q", "--shared", "--no-checkout", src, str(d)], check=True, capture_output=True)
    head = subprocess.run(["git","-C",src,"rev-parse","HEAD"],capture_output=True,text=True).stdout.strip()
    subprocess.run(["git","-C",str(d),"checkout","-q","--detach",head],check=True)
    p = d / f; t = p.read_text()
    if t.count(a) != 1: return f"NOT-APPLIED {name}: {t.count(a)} sites"
    p.write_text(t.replace(a, b))
    r = subprocess.run((["bash"] if f.endswith(".sh") else ["python3","-I"]) + [f, "--self-test"], cwd=d, capture_output=True, text=True, stdin=subprocess.DEVNULL)
    out = (r.stdout + r.stderr).splitlines()
    red = [x.strip()[:170] for x in out if re.match(r"\s*(FAIL|not ok)\b", x)] or [x.strip()[:170] for x in out[-1:]]
    return f"{'KILLED' if r.returncode else 'SURVIVED'} {name} (rc {r.returncode})" + "".join(f"\n    {x}" for x in red if r.returncode)
with ThreadPoolExecutor(3) as ex:
    for x in ex.map(one, enumerate(M)): print(x, flush=True)
