#!/usr/bin/env python3
"""Drive the code each listed comment unit of tests/features.py sits on, and read the claim off it.

Metric: rows of claims.tsv (unit, probe line, expression, expected) whose expression, evaluated in the
        suite's own namespace right after the statement at the probe line, does not give the expected truth.
Run:    PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s7/claims.py [--set NAME=VALUE] [--out TSV] [--shards N] [--only HASH,...]
        About ten minutes: the suite is one namespace, so shards overlap and N > 1 saves little.
        Runs the spans the units sit in plus the spans those need
        (case_select.static_needs, a name-binding closure). --set edits a constant of heatpump_optimizer (module.NAME=value)
        in memory before the suite's header runs: the perturbation arm.
Also logs, per unit, the first R.check that starts at or after the unit in the same span, and its verdict.
Baseline: 3b7bae2f984dbdc4b29666e326816db30af4c2ce. Truth values only; load does not move them.
"""
import os, sys
for v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(v, "1")
import builtins, contextlib, io, json, subprocess, tempfile, time, types
from pathlib import Path
HERE = Path(__file__).resolve().parent
F = "tests/features.py"
A = sys.argv[1:]
sys.path[:0] = ["tests", "custom_components", "tools/audit"]
import case_select, text_ledger  # noqa: E402

def rows():
    out = []
    for l in (HERE / "claims.tsv").read_text().splitlines():
        if l and not l.startswith("##"):
            unit, at, expr = l.split("\t")
            if "--only" not in A or unit.endswith(tuple(A[A.index("--only") + 1].split(","))):
                out.append((unit, int(at), expr))
    return out

def plan(n):
    src = Path(F).read_text()
    header, _, spans, tail = case_select.split(src)
    line = {u.split("#")[1]: ln for u, ln, _, _ in text_ledger.units_of(F, src, "D5")}
    tab = json.loads(Path("tests/case_closures.json").read_text())["scripts"][F]["spans"]
    import ast
    need = case_select.static_needs(spans, header, case_select._aliases(ast.parse(src)))
    lo = [(s.stmts[0].lineno if s.stmts else 0, s.id) for s in spans]
    owner = lambda ln: [i for a, i in lo if a <= ln][-1] if ln >= lo[0][0] else "header"
    by = {}
    for r in rows():
        by.setdefault(owner(r[1]), []).append(r)
    star = {s: case_select._closure_star({s}, need) for s in by if s != "header"}
    cost = lambda ids: sum(tab.get(i, {}).get("seconds", 1) for i in ids)
    shards = [(set(), []) for _ in range(n)]
    for s in sorted(star, key=lambda s: -cost(star[s])):
        k = min(shards, key=lambda q: cost(q[0] | star[s]))
        k[0].update(star[s]); k[1].extend(by[s])
    shards[0][1].extend(by.get("header", []))
    return shards, line

def _probe_started(hass):
    """Has a coroutine handed to hass.async_create_task run before the loop is next yielded to?"""
    import asyncio
    async def main():
        ran = []
        async def job(): ran.append(1)
        task = hass.async_create_task(job()); now = bool(ran)
        await task
        return now
    return asyncio.run(main())

def _probe_raises(fn):
    try: fn()
    except Exception as e: return type(e).__name__
    return ""

def shard(i, n, dest):
    shards, line = plan(n)
    ids, mine = shards[i]
    src = Path(F).read_text()
    header, _, spans, _ = case_select.split(src)
    for s in (A[k + 1] for k, a in enumerate(A) if a == "--set"):
        import importlib
        name, val = s.split("=", 1); mod, attr = name.rsplit(".", 1)
        setattr(importlib.import_module("heatpump_optimizer." + mod), attr, eval(val))
    path = os.path.abspath(F)
    m = types.ModuleType("__main__"); m.__file__ = path; m.__builtins__ = builtins
    sys.modules["__main__"] = m; ns = m.__dict__; ns.update(_probe_started=_probe_started, _probe_raises=_probe_raises); sys.argv[:] = [path]
    flags = case_select._flags(header); checks = []; out = []
    probes = sorted(mine, key=lambda r: r[1])
    def go(stmts):
        for st in stmts:
            exec(case_select._code([st], path, flags), ns)
            while probes and probes[0][1] <= st.end_lineno:
                u, at, ex = probes.pop(0)
                try:
                    v = eval(ex, ns)
                    ok, val = v if isinstance(v, tuple) else (v, v)
                except Exception as e:
                    ok, val = None, repr(e)
                out.append([u, line.get(u.split("#")[1]), at, ok if ok is None else bool(ok), repr(val)[:300]])
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        go(header)
        R = ns["R"]; real = R.check
        def check(name, ok, *a, **k):
            f = sys._getframe(1)
            checks.append((f.f_lineno, bool(ok), str(name)[:160]))
            return real(name, ok, *a, **k)
        R.check = check
        for s in spans:
            if s.id in ids:
                here = [p for p in probes]
                hi = max((x.end_lineno for x in s.stmts), default=0)
                keep = [p for p in probes if p[1] > hi]
                probes[:] = [p for p in probes if p[1] <= hi]
                go(s.stmts); probes[:] = keep
    for r in out:
        near = sorted(c for c in checks if c[0] >= (r[1] or r[2]) - 4)[:1]
        r.extend([near[0][0], near[0][1], near[0][2]] if near and near[0][0] - r[2] < 80 else [None, None, ""])
    cut = [r[0] for r in mine if r[0] not in {o[0] for o in out}]
    Path(dest).write_text(json.dumps({"rows": out, "unrun": cut, "checks": len(checks), "red": [c for c in checks if not c[1]]}))

def main():
    if "--shard" in A:
        i = A.index("--shard"); shard(int(A[i + 1]), int(A[i + 2]), A[i + 3]); return 0
    n, t0 = int(A[A.index("--shards") + 1]) if "--shards" in A else 1, time.time()
    with tempfile.TemporaryDirectory() as tmp:
        ps = []
        for i in range(n):
            d = f"{tmp}/{i}.json"
            ps.append((d, subprocess.Popen([sys.executable, __file__, *A, "--shard", str(i), str(n), d], stderr=subprocess.PIPE, text=True,
                                          env={**os.environ, "HPO_PLANDATA": f"{tmp}/plan{i}", "PYTHONPATH": "tests/hastub"})))
        got = []
        for d, p in ps:
            err = p.communicate()[1]
            if not Path(d).exists():
                print("SHARD FAILED", err[-1500:]); return 1
            got.append(json.loads(Path(d).read_text()))
    rs = sorted((r for g in got for r in g["rows"]), key=lambda r: r[2])
    for r in rs:
        print("\t".join(str(x) for x in (("true" if r[3] else "ERROR" if r[3] is None else "FALSE"), *r)))
    if "--out" in A:
        Path(A[A.index("--out") + 1]).write_text("".join("\t".join(map(str, r)) + "\n" for r in rs))
    print(f"RESULT claims={len(rs)} count")
    print(f"RESULT claims_false={sum(r[3] is False for r in rs)} count")
    print(f"RESULT claims_error={sum(r[3] is None for r in rs) + sum(len(g['unrun']) for g in got)} count")
    print(f"RESULT adjacent_checks_red={sum(len(g['red']) for g in got)} count")
    print(f"RESULT suite_checks_run={sum(g['checks'] for g in got)} count")
    print(f"RESULT load1={os.getloadavg()[0]:.2f} load")
    print(f"RESULT wall={time.time() - t0:.0f} s")
    return 0

if __name__ == "__main__":
    sys.exit(main())
