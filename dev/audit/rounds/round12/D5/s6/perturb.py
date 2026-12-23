"""The per-file false counts of run_ledger.py move under a one-line production edit, in a temporary copy of the tree.

Metric: `false` of run_ledger.py for one file, before and after the edit named for it.
Key: the same unit ids; the edit changes code, never the unit's text, so the id stays and only the code's behaviour moves.
Run:  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s6/perturb.py [--file SUBSTR]
Expected: each `after` below its `before`, by at least 1; exact.
Baseline 3b7bae2f984dbdc4b29666e326816db30af4c2ce; linux x86_64, 4 cores.
"""
import concurrent.futures as cf, re, shutil, subprocess, sys, tempfile, time, os
from pathlib import Path

EDITS = {
    "tools/audit/carry_audit.py": ('FRICTION_OPENS = re.compile(r"^(?!Carry:)(?:[-*+]\\s|`?[A-Za-z0-9_./#-]+`?', 'FRICTION_OPENS = re.compile(r"^(?!Carry:)(?:[-*+]\\s|`?[A-Za-z0-9_./#*-]+`?'),
    "tools/audit/check_scopes.py": ('if b["files"] != "rest" and (d["mode"] == "files" or set(b["steps"]) & set(steps)):',
                                    'if b["files"] != "rest" and set(b["steps"]) & set(steps):'),
    "tools/audit/seat/plan_page.py": ('  <h2>Swimlanes</h2>', '</section>{{phases}}<section>\n  <h2>Swimlanes</h2>'),
    "tools/audit/seat/plan_phases.py": ('                                if a < t0 else "") + "</g>")',
                                        '                                if a < t0 else "") + (f\'<text x="{W - 90}" y="{by + 16}" class="barlab">until {_when(r["finished"])} ▸</text>\' if r.get("finished") and b > t_end else "") + "</g>")'),
    "tools/audit/seat/roster_lib.py": ('return {t.strip(".-") for t in', 'return {t.rstrip(".-") for t in'),
    "tools/ci/shards.py": ('return {"n": len(lanes),', 'return {"n": n,'),
    "tools/merge/ledger_merge.py": ('so = dict(sb, coordinator_loc=9170, recorded_at="B")',
                                    'so = dict(sb, coordinator_loc=9170, dead_methods=1, recorded_at="B")'),
}
SELF = "dev/audit/rounds/round12/D5/s6/run_ledger.py"


def count(root, f):
    r = subprocess.run([sys.executable, SELF, "--file", f], cwd=root, capture_output=True, text=True,
                       env=dict(os.environ, PYTHONPATH="tests/hastub"))
    get = lambda k: int(re.search(rf"RESULT {k}=(\d+) units", r.stdout).group(1))
    false = {l.split()[1] for l in r.stdout.splitlines() if l.startswith("FALSE ")}
    return get("false"), get("error"), false


def one(f):
    old, new = EDITS[f]
    with tempfile.TemporaryDirectory() as td:
        root = Path(td) / "t"
        shutil.copytree(Path.cwd(), root, symlinks=True, ignore=shutil.ignore_patterns("__pycache__"))
        p = root / f; s = p.read_text()
        assert old in s, f"{f}: edit site gone"
        p.write_text(s.replace(old, new, 1))
        with cf.ThreadPoolExecutor(2) as ex:
            b, a = ex.map(lambda r: count(r, f), (Path.cwd(), root))
    return f, b, a


def main():
    t0 = time.process_time(), time.thread_time()
    want = [f for f in EDITS if (sys.argv[2] if sys.argv[1:2] == ["--file"] else "") in f]
    with cf.ThreadPoolExecutor(2) as ex:
        for f, (b, be, bs), (a, ae, as_) in ex.map(one, want):
            print(f"RESULT {f} before={b} after={a} units (errors {be}->{ae}); turned true: {sorted(x.split('#')[1] for x in bs - as_)}; turned false: {sorted(x.split('#')[1] for x in as_ - bs)}")
    p, t = time.process_time() - t0[0], time.thread_time() - t0[1]
    print(f"RESULT thread_factor={p / max(t, 1e-9):.3f} (threads only wait on child processes)"); print(f"RESULT load1={os.getloadavg()[0]:.2f}")
    print(f"RESULT swapins={dict(l.split() for l in open('/proc/vmstat')).get('pswpin')}")


main()
