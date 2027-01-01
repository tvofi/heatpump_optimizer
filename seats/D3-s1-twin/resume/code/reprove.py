#!/usr/bin/env python3
"""Re-drive the stopped finder's D3 mutants on the real tree (audit round 13, D3 twin).

Metric: per mutant, every closure script (cheapest first, `env_drift.py --all` included) up to the
  first behavioural one that prints a FAIL line its clean run does not. A kill by a static driver
  (STATIC) is recorded and the run goes on: it says nothing about the behaviour.
Command: from a worktree at the baseline, PYTHONPATH=tests/hastub <python> reprove.py --work DIR K N
  (worker K of N; rows go to DIR/reprove.jsonl; done (mutant, script) pairs are skipped).
Expected: a finding that holds reads survived on every script; its null is the clean run (base.jsonl).
Baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894. Machine: 16-core Linux x86_64, shared.
Perturbation: each mutant is itself the edit under test; --null runs the same line with a comment.
"""
import json, os, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import d3_runner as R

P = "custom_components/heatpump_optimizer/"
STATIC = {"tests/structure.py", "tests/typing_ruler.py", "tests/harness_headers.py", "tests/class_ratchet.py",
          "tests/arch_score.py", "tests/arch_score_head.py", "tests/doc_claims.py"}
F = "if False:"          # the whole `if` line, indent kept
M = [  # id, file, line, old, new
    ("s1-71", "optimizer.py", 1459, None, F),
    ("s1-72", "sysid.py", 1125, None, F),
    ("s1-73", "sysid.py", 1137, None, F),
    ("s1-74", "sysid.py", 1061, None, F),
    ("s2-71", "ledger.py", 1203, "except Exception", "except ()"),
    ("s2-72", "accuracy.py", 235, None, F),
    ("s2-73a", "accuracy.py", 575, "steps < 1", "steps <= 1"),
    ("s2-73b", "accuracy.py", 575, None, F),
    ("s2-74a", "accuracy.py", 611, "start < s.when", "start <= s.when"),
    ("s2-74b", "accuracy.py", 611, "s.when <= end", "s.when < end"),
    ("s2-75a", "ledger.py", 1157, "<= 0.05", "< 0.05"),
    ("s2-75b", "ledger.py", 1158, "<= 0.05", "< 0.05"),
    ("s2-76", "accuracy.py", 664, "(TypeError, ValueError, KeyError, OverflowError)", "()"),
    ("s2-77", "__init__.py", 165, "(AttributeError, TypeError)", "()"),
    ("s2-78", "store.py", 134, None, F),
    ("s4-71", "setup_check.py", 172, "max(0, i - 2)", "(0)"),
    ("s4-72", "valve_store.py", 789, "max(dt, 1e-6)", "(dt)"),
    ("s4-73", "runs.py", 282, "max(float(np.max(np.abs(price))), 1e-6)", "(float(np.max(np.abs(price))))"),
]


def mutate(path, line, old, new):
    p = Path(path)
    orig = p.read_text()
    lines = orig.splitlines(True)
    cur = lines[line - 1]
    if old is None:
        s = cur.strip()
        assert s.startswith("if ") and s.endswith(":"), (path, line, s)
        lines[line - 1] = cur.replace(s, new)
    else:
        assert cur.count(old) == 1, (path, line, old, cur)
        lines[line - 1] = cur.replace(old, new)

    def put(t):
        p.write_text(t)
        for c in (p.parent / "__pycache__").glob(p.stem + ".*.pyc"):
            c.unlink(missing_ok=True)
    put("".join(lines))
    return lambda: put(orig), cur.strip(), lines[line - 1].strip()


def main():
    work, k, n = sys.argv[2], int(sys.argv[3]), int(sys.argv[4])
    clo = R.closures()
    base = {r["script"]: r for r in R.rows_of(f"{work}/base.jsonl")}
    sys.path.insert(0, "tests")
    import mutation_table as mt
    rec = mt.recorded_seconds()
    sec = lambda s: base[s]["secs"] if s in base else rec.get(s, 600.0)
    skip = {"tests/golden.py", "tests/stress.py", "tests/backtest.py"}
    for mid, f, line, old, new in M[k::n]:
        path = P + f
        done = {r["script"]: r for r in R.rows_of(f"{work}/reprove.jsonl") if r["id"] == mid}
        if any(r["status"] == "killed" and r["script"] not in STATIC for r in done.values()):
            continue
        scripts = sorted((s for s in clo if s.endswith(".py") and s not in skip
                          and (path in clo[s] or s == "tests/env_drift.py")), key=sec)
        for s in scripts:
            if s in done:
                continue
            b = base.get(s)
            if b is None:
                t = Path(work) / "trace" / (Path(s).stem + ".json")
                if not t.exists():
                    continue          # no clean run yet: a later pass takes it
                d = json.loads(t.read_text())
                b = {"fails": d["fails"], "failed": d["failed"]}
            restore, was, now = mutate(path, line, old, new)
            try:
                d = R.disk_run(s, 30000, set(b["fails"]))
            finally:
                restore()
            st, check = R.verdict(d, b)
            R.append(f"{work}/reprove.jsonl", dict(id=mid, file=path, line=line, was=was, now=now, script=s,
                                                   status=st, check=check[:200], secs=d["secs"], load=R.load1(),
                                                   rc=d["rc"], of=len(scripts)))
            if st == "killed" and s not in STATIC:
                break
        print(mid, "done", flush=True)


if __name__ == "__main__":
    main()
