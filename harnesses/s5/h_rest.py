#!/usr/bin/env python3
"""Independent checks for D5-s5-05..14. argv[1]: tree root; argv[2]: scratch dir; argv[3] optional: git repo (read only).
Metric: one line per claim: the executed behaviour that decides the sentence."""
import ast, contextlib, io, os, re, subprocess, sys, tempfile, types, asyncio, math
from pathlib import Path
sys.dont_write_bytecode = True
root = Path(sys.argv[1]).resolve(); scr = sys.argv[2]; repo = sys.argv[3] if len(sys.argv) > 3 else None
C = root / "tools/audit/classes"; PKG = root / "custom_components/heatpump_optimizer"
sys.path[:0] = [str(root / "tests/hastub"), str(root / "custom_components"), str(root / "tools/audit"), str(C)]
os.chdir(root)
def q(mod, text): return "quote_present=%s" % (" ".join(text.split()) in " ".join((C / mod).read_text().replace("#", " ").split()))
def run(*a, cwd=root):
    r = subprocess.run([sys.executable, *a], cwd=cwd, capture_output=True, text=True, timeout=150, env=dict(os.environ, PYTHONPATH=str(root / "tests/hastub"), PYTHONDONTWRITEBYTECODE="1"))
    return r
def fresh(files):
    d = Path(tempfile.mkdtemp(dir=scr))
    for f, t in files.items():
        (d / f).parent.mkdir(parents=True, exist_ok=True); (d / f).write_text(t)
    return d
P = "custom_components/heatpump_optimizer/"
def sec(name):
    want = sys.argv[4].split(",") if len(sys.argv) > 4 else None
    return not want or name in want

if sec("05"):
    from heatpump_optimizer import inputs
    for st in (None, "unavailable", "unknown", "abc"):
        h = types.SimpleNamespace(states=types.SimpleNamespace(get=lambda e, s=st: None if s is None else types.SimpleNamespace(state=s, attributes={})))
        print("05 number_reading", st, "->", inputs.number_reading(h, "number.x"))
    print("05", q("p11_write_record.py", "`inputs.number_reading(...)` (None for a non-numeric state)"), q("p11_write_record.py", "inputs.number_reading: None for a non-numeric (unavailable) state"))
    import p11_write_record as p
    guard = "async def w(hass):\n    if number_reading(hass, 'x') is None:\n        return\n    await hass.services.async_call('a', 'b', {})\n    written['x'] = 1\n"
    for name, src in (("guarded", guard), ("unguarded", guard.replace("    if number_reading(hass, 'x') is None:\n        return\n", "")),
                      ("chain", "async def a(h):\n    await h.services.async_call('d','s',{})\n" + "".join(f"async def {n}(h):\n    await {c}(h)\n    booked['x'] = 1\n" for n, c in (("b", "a"), ("c", "b"), ("d", "c"), ("e", "d"), ("f", "e"))))):
        d = fresh({"m.py": src})
        r = run(str(C / "p11_write_record.py"), "--pkg", str(d))
        print("05", name, [l for l in r.stdout.splitlines() if "w" in l or "SEAM" in l or "RESULT" in l][:10])
    print("05", q("p11_write_record.py", "writers: fixed point over bare names"))

if sec("06"):
    import n_uncleared_issue as u
    for name, body in (("local_from_global", "    cause = CAUSES.pop(k, None)\n    if not cause:\n        return\n"), ("global_direct", "    if not CAUSES:\n        return\n")):
        fn = ast.parse("def f(hass, k):\n" + body + "    clear_issue(hass, 'x')\n").body[0]
        print("06", name, "restart_gated=", u._restart_gated(fn, fn.body[-1].value, {"CAUSES"}))
    print("06", q("n_uncleared_issue.py", "a local bound from a module global counts too (cause = G.pop(..))"), q("n_uncleared_issue.py", "(``restart_gated``: empty in a fresh process, as _clear_worker_fallback)"))
    seams, = [u.enumerate_pkg(PKG)]
    s = seams if not isinstance(seams, tuple) else seams
    r = run(str(C / "n_uncleared_issue.py"), str(PKG), "--json")
    print("06 worker_fallback rows:", [l for l in r.stdout.splitlines() if "worker_fallback" in l or "restart_gated" in l][:6], "restart_gated_count=", r.stdout.count('"restart_gated": true'), r.stdout.count("restart_gated"))

if sec("07"):
    import n_silent_zero as z
    print("07", {k: bool(z.MEAS.search(k)) for k in ("n_", "n_samples", "n_days", "n_solves", "samples_n", "solve_ms")}, q("n_silent_zero.py", "count, n_) published as the literal 0"))

if sec("08"):
    helper = "import logging\n_LOGGER = logging.getLogger(__name__)\ndef report(err):\n    _LOGGER.warning('x %s', err)\n"
    body = "async def a(store):\n    try:\n        await store.async_save({})\n    except Exception as err:\n        report(err)\n"
    import n_swallowed_failure as s
    for name, files, f, ln in (("same_file", {P + "a.py": helper + body}, "a.py", 8), ("other_module", {P + "h.py": helper, P + "a.py": "from .h import report\n" + body}, "a.py", 5)):
        d = fresh(files); s.ROOT = str(d); s.handlers = lambda f=f, ln=ln: [(P + f, ln, "broad", "a")]
        buf = io.StringIO(); old, sys.argv = sys.argv, ["x"]
        with contextlib.redirect_stdout(buf): s.main()
        sys.argv = old
        print("08", name, "seams=", sum(l.startswith("SEAM") for l in buf.getvalue().splitlines()))
    print("08", q("n_swallowed_failure.py", "one level of package helpers"))

if sec("09"):
    import p1_nonfinite_input as p1
    W = "from .inputs import plausible_c\n"
    for name, src in (("one_bound", "def f(v):\n    return PLAUSIBLE_X[0] <= v\n"),
                      ("one_bound_plus_unrelated_two", "def f(v, i):\n    lo = PLAUSIBLE_X[0] <= v\n    return lo and 0 < i < 3\n"),
                      ("delegates_no_compare", "def f(v):\n    return plausible_c(v, PLAUSIBLE_X)\n"),
                      ("subscript", "def h(raw):\n    return timedelta(hours=raw['h'])\n"),
                      ("local_name", "def h(raw):\n    x = raw['h']\n    return timedelta(hours=x)\n")):
        print("09", name, p1.scan_module("f.py", src))

if sec("10"):
    r = run("-c", "import sys,runpy;sys.path[:0]=['custom_components','tools/audit/classes'];import n_staleness as n;m=[s[1] for s in n.real()[0] if s[1] not in n.QUIET];print(len(n.real()[0]),len(m),m)")
    print("10", r.stdout.strip(), r.stderr[-200:])
    print("10", q("n_staleness.py", "extended with the keys the package has gained since"))

if sec("11") and repo:
    import n_leaf_imports_solver as L
    print("11", q("n_leaf_imports_solver.py", "leaf_seams=0 (exact) over 105 modules"), q("n_leaf_imports_solver.py", "(store.py, the original target, is imported by 22 modules at 99eb4ec1c3)"))
    for rev in ("92d38ecb", "99eb4ec1c3", "234087a510^1"):
        d = tempfile.mkdtemp(dir=scr)
        tar = subprocess.run(["git", "-C", repo, "archive", rev, "custom_components", "tests"], capture_output=True, check=True, env=dict(os.environ, GIT_OPTIONAL_LOCKS="0")).stdout
        subprocess.run(["tar", "x", "-C", d], input=tar, check=True)
        files = list((Path(d) / P).glob("*.py"))
        imp = [p.stem for p in files if p.stem != "store" and re.search(r"^\s*(from \.store import|from \. import [^\n]*\bstore\b|from \.\s*import \([^)]*\bstore\b)", p.read_text(), re.M)]
        line = "11 %s modules=%d store_importers_regex=%d" % (rev, len(files), len(imp))
        if rev == "99eb4ec1c3":
            line += " store_importers_tool=%d" % sum("store" in L._package_imports(str(p)) for p in files)
        print(line)
        if rev != "99eb4ec1c3":
            r = run(str(C / "n_leaf_imports_solver.py"), "--tree", d)
            print("11", rev, r.stdout.strip()[-1200:], r.stderr[-200:])
    d = fresh({P + "__init__.py": "", P + "optimizer.py": "X=1\n", P + "coordinator.py": "from . import optimizer\n", P + "both.py": "from . import optimizer, coordinator\n"})
    r = run(str(C / "n_leaf_imports_solver.py"), "--tree", str(d)); print("11 both_importer:", r.stdout.strip())

if sec("12"):
    r = run(str(C / "n_finally_return.py")); print("12", [l for l in r.stdout.splitlines() if l.startswith("RESULT")])
    import n_finally_return as f
    t = ast.parse(f.CLEAN); tr = [n for n in ast.walk(t) if isinstance(n, ast.Try)]
    print("12 CLEAN finally blocks:", sum(bool(x.finalbody) for x in tr), "text:", " ".join((C / "n_finally_return.py").read_text().split()).find("two that only"))
    src = (C / "n_finally_return.py").read_text()
    print("12 _async_check_a4 mentions:", [l.strip()[:90] for l in src.splitlines() if "_async_check_a4" in l or "nightly_ha" in l])

if sec("13"):
    import n_solve_recompute as n
    rows = n.seams(str(PKG))
    for f, ln, fn, h in rows:
        t = Path(f).read_text().splitlines()[ln - 1].strip()
        if "_open_meteo" in t: print("13", Path(f).name, ln, fn, h, t)
    om = (PKG / "open_meteo.py").read_text()
    print("13 open_meteo mentions of optimize/coordinator refresh:", len(re.findall(r"optimize|async_run_optimization|async_request_refresh", om)))
    d = fresh({"c.py": "class C:\n    async def f(self):\n        await self.hass.async_add_executor_job(optimize_in_process, 1)\n"})
    src = (C / "n_solve_recompute.py").read_text()
    print("13 arg case seams:", [x[1:] for x in n.seams(str(d))])
    mod = types.ModuleType("nn"); mod.__file__ = str(C / "n_solve_recompute.py")
    exec(compile(src.replace("                    pass\n                hits", "                    raise SystemExit('branch taken')\n                hits"), "nn", "exec"), mod.__dict__)
    try: print("13 name-None branch not taken for executor call:", [x[1:] for x in mod.seams(str(d))])
    except SystemExit as e: print("13", e)

if sec("14"):
    from datetime import datetime, timedelta, timezone
    from heatpump_optimizer import pump_arbiter as pa
    for gate in (True, False):
        calls = []
        async def tail(**_k): return False
        held = types.SimpleNamespace(step_cut=None, step_pending=False)
        wiring = types.SimpleNamespace(inputs=lambda: types.SimpleNamespace(entry_released=False), recut=lambda: calls.append(1), tail=tail)
        keep, pa.step_gate = pa.step_gate, (lambda *_: gate)
        t = datetime(2026, 1, 1, 12, 1, tzinfo=timezone.utc)
        for k in range(0, 46):
            asyncio.run(pa._step_writes(held, wiring, t + timedelta(minutes=k)))
        pa.step_gate = keep
        print("14 step_gate", gate, "recuts over 45 one-minute ticks:", len(calls))
    co = (PKG / "coordinator.py").read_text()
    print("14 wiring recut->_cut_action:", [l.strip() for l in co.splitlines() if "recut" in l][:5])
    import inspect
    print(inspect.getsource(pa.step_gate)[:900])
