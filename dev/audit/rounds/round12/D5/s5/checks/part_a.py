"""Claim rows for six class enumerators under tools/audit/classes/."""
import sys
sys.dont_write_bytecode = True
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import *  # noqa: E402,F403

import ast, asyncio, contextlib, functools, importlib, io, json, logging, os, re, runpy, subprocess, tarfile, tempfile, types  # noqa: E401,E402


def mod(name):
    saved, sys.argv = sys.argv, [name]
    try:
        return importlib.import_module(name)
    finally:
        sys.argv = saved


@functools.lru_cache(None)
def cli(name, *args):
    env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1",
           "PYTHONPATH": os.pathsep.join([str(ROOT / "tests/hastub"), str(ROOT)])}
    p = subprocess.run([sys.executable, str(CLASSES / f"{name}.py"), *args], cwd=ROOT, env=env,
                       capture_output=True, text=True, timeout=300)
    return p.returncode, p.stdout


def key(out, k):
    hits = re.findall(rf"\b{re.escape(k)}=(\d+)", out)
    return int(hits[-1]) if hits else None


def tmp(files):
    d = Path(tempfile.mkdtemp())
    for rel, src in files.items():
        (d / rel).parent.mkdir(parents=True, exist_ok=True)
        (d / rel).write_text(src)
    return d


@functools.lru_cache(None)
def checkout():
    """A git checkout holding history (read only): $AUDIT_GIT_CHECKOUT, else a sibling clone."""
    for c in [os.environ.get("AUDIT_GIT_CHECKOUT")]:
        if c and (Path(c) / ".git").exists():
            return c
    return None


def git(*args):
    return subprocess.run(["git", "-C", checkout(), *args], capture_output=True, check=True).stdout


@functools.lru_cache(None)
def export_at(rev):
    d = Path(tempfile.mkdtemp())
    with tarfile.open(fileobj=io.BytesIO(git("archive", rev, "custom_components", "tests/hastub"))) as t:
        t.extractall(d, filter="data")
    return d


def guard_controls(name, class_id):
    """Run the module as a script with --controls and a recording stand-in for ratchet."""
    def check():
        got = []
        fake = types.ModuleType("ratchet")
        fake.main = lambda argv: got.append(argv) or 0
        saved = sys.argv, sys.modules.get("ratchet"), list(sys.path)
        sys.modules["ratchet"], sys.argv = fake, [name, "--controls"]
        try:
            runpy.run_path(str(CLASSES / f"{name}.py"), run_name="__main__")
        except SystemExit:
            pass
        finally:
            sys.argv, sys.path[:] = saved[0], saved[2]
            sys.modules.pop("ratchet")
            if saved[1]:
                sys.modules["ratchet"] = saved[1]
        entry = json.loads(text("dev/audit/config/class_ratchet.json"))["classes"][class_id]
        ok = got == [["--controls", class_id]] and "null" in entry and "perturb" in entry
        return ok, f"ratchet.main got {got}; config holds null and perturb"
    return check


# ---- n_dropped_refresh
F = "tools/audit/classes/n_dropped_refresh.py"


def dr_scan(src):
    return mod("n_dropped_refresh").scan(tmp({"cc/pkg/coordinator.py": src}) / "cc/pkg")


def dr_doc():
    m = mod("n_dropped_refresh")
    sys.path.insert(0, str(ROOT / "tests/hastub"))
    from homeassistant.helpers.update_coordinator import Debouncer
    ran = []

    async def drive():
        async def job():
            ran.append(1)
            if len(ran) == 1:
                await d.async_call()
        d = Debouncer(types.SimpleNamespace(async_create_task=lambda c, *a, **k: c.close()),
                      logging.getLogger(), cooldown=0, immediate=True, function=job)
        await d.async_call()
    asyncio.run(drive())
    head = "class HeatPumpOptimizerCoordinator:\n    async def async_request_refresh(self):\n        {}\n"
    call = "async def f(c):\n    await c.async_request_refresh()\n"
    opened = lambda s: sum(not r[3] for r in dr_scan(s))  # noqa: E731
    arms = (opened(head.format("self._optimization_rerun_requested = True") + call),
            opened(head.format("absorb_request(1, 2)") + call), opened(head.format("pass") + call),
            opened(call), opened("async def f(c):\n    c._optimization_rerun_requested = True\n    await c.async_request_refresh()\n"),
            len(dr_scan("def f(c):\n    listen(c.async_request_refresh)\n")))
    cl = (key(cli("n_dropped_refresh", "--null")[1], "open"), key(cli("n_dropped_refresh", "--perturb")[1], "open"),
          key(cli("n_dropped_refresh")[1], "open"), cli("n_dropped_refresh")[1] ==
          cli("n_dropped_refresh", "custom_components/heatpump_optimizer")[1])
    ok = len(ran) == 1 and arms == (0, 0, 1, 1, 0, 1) and cl[0] == 0 and cl[1] == 1 and cl[3] \
        and guard_controls("n_dropped_refresh", "N-dropped-refresh")()[0]
    return ok, f"stub debouncer runs={len(ran)}; open per arm {arms}; null/perturb/tree/default {cl}"


row(F + "#a045eae50c", dr_doc, "drive the stub debouncer, scan() on latched/unlatched/listener fixtures, run --null/--perturb/--controls")


def dr_tuple():
    r = dr_scan("async def f(c):\n    await c.async_request_refresh()\n")
    n = dr_scan("def f(c):\n    c.async_refresh()\n")
    return r == [("cc/pkg/coordinator.py", 2, "f", False)] and n == [], f"planted {r}; null {n}"


row(F + "#6e8e9a5527", dr_tuple, "scan() on one planted load and a null fixture")

# ---- n_finally_return
F = FR = "tools/audit/classes/n_finally_return.py"


def fr_src(src):
    return mod("n_finally_return").scan_source(src, "x")


@functools.lru_cache(None)
def fr_run():
    return cli("n_finally_return", "--reintroduce")[1]


def fr_doc():
    out = fr_run()
    main = next(n for n in ast.parse(text(FR)).body if isinstance(n, ast.FunctionDef) and n.name == "main")
    names = {n.id for n in ast.walk(main) if isinstance(n, ast.Name)} | {n.attr for n in ast.walk(main) if isinstance(n, ast.Attribute)}
    drives = "_async_check_a4" in names or "nightly_ha" in names
    named_key = bool(re.search(r"RESULT runtime_swallowed=", out))
    base = (key(out, "seams_baseline"), key(out, "seams"), key(out, "seams_reintroduced"))
    return drives and named_key and base == (1, 2, 1), (
        f"main() references _async_check_a4={drives}; 'RESULT runtime_swallowed=' printed={named_key}; "
        f"printed keys {re.findall(r'runtime_swallowed[a-z_]*=[0-9]', out)}; baseline/total/reintroduced {base}")


row(F + "#1c1ed75bfa", fr_doc, "run --reintroduce; ast of main() for the hooked symbol; read the printed RESULT keys",
    truth="main() never calls tests/nightly_ha.py:_async_check_a4; it runs a synthetic coroutine built from text. "
          "The runtime keys are runtime_swallowed_control and runtime_swallowed_reintroduced, not runtime_swallowed.")


def fr_escapes():
    a = fr_src("def f():\n    try:\n        pass\n    finally:\n        return 1\n")
    b = fr_src("def f(y):\n    try:\n        pass\n    finally:\n        for i in y:\n            break\n        def g():\n            return 1\n")
    return a == ["x:5:return"] and b == [], f"escaping return {a}; contained jumps {b}"


row(F + "#1d46f2a049", fr_escapes, "scan_source() on an escaping and a contained jump")


def fr_files():
    m = mod("n_finally_return")
    d = tmp({"a.py": "", "sub/b.py": "", "c.txt": ""})
    saved, m.ROOT = m.ROOT, str(d)
    env = os.environ.get("GIT_CEILING_DIRECTORIES")
    os.environ["GIT_CEILING_DIRECTORIES"] = str(d.parent)
    try:
        plain = list(m.files())
        subprocess.run("git init -q && git add a.py", shell=True, cwd=d, check=True)
        tracked = list(m.files())
    finally:
        m.ROOT = saved
        os.environ.pop("GIT_CEILING_DIRECTORIES") if env is None else os.environ.update(GIT_CEILING_DIRECTORIES=env)
    return plain == ["a.py", "sub/b.py"] and tracked == ["a.py"], f"no git {plain}; git {tracked}"


row(F + "#1941ba27f4", fr_files, "files() on a temp tree before and after git init")


def fr_orelse():
    t = "def f(x, y):\n    while x:\n        try:\n            pass\n        finally:\n            for i in y:\n{}"
    a = fr_src(t.format("                pass\n            else:\n                break\n"))
    b = fr_src(t.format("                break\n"))
    return len(a) == 1 and b == [], f"break in loop orelse {a}; in loop body {b}"


row(F + "#9b81378604", fr_orelse, "scan_source() on a break in an inner loop's orelse versus its body")


def fr_clean():
    src = mod("n_finally_return").CLEAN
    fins = [n for n in ast.walk(ast.parse(src)) if isinstance(n, ast.Try) and n.finalbody]
    return len(fins) == 2 and fr_src(src) == [], f"CLEAN holds {len(fins)} finally block(s); seams {fr_src(src)}"


row(F + "#794ad40ae4", fr_clean, "count finally blocks in CLEAN and scan it",
    truth="CLEAN holds one finally, which both releases the lock and breaks inside its own loop; there are not two.")


def fr_refind():
    if not checkout():
        return None, "no git checkout available"
    r = fr_src(git("show", "957f4a1ed7^:tests/nightly_ha.py").decode())
    return len(r) == 1, f"pre-fix file seams {r}"


row(F + "#f541c6634e", fr_refind, "scan_source() on the pre-fix tests/nightly_ha.py from history")


def fr_nogit():
    out = fr_run()
    na, git_here = "refind_prefix_957f4a1ed7=n/a" in out, (ROOT / ".git").exists()
    return na != git_here, f"refind printed n/a={na}; .git present={git_here}"


row(F + "#3144e6c470", fr_nogit, "run in the export, read the refind line")


def fr_memory():
    target = ROOT / "custom_components/heatpump_optimizer/coordinator.py"
    before = target.read_bytes()
    out = fr_run()
    return key(out, "seams_reintroduced") == 1 and target.read_bytes() == before and b"D14-s1 re-introduction" not in before, \
        "reintroduced=1; coordinator.py unchanged"


row(F + "#0d4c17f4c5", fr_memory, "run --reintroduce and compare coordinator.py bytes")


def fr_runtime():
    main = next(n for n in ast.parse(text(FR)).body if isinstance(n, ast.FunctionDef) and n.name == "main")
    consts = [n.value for n in ast.walk(main) if isinstance(n, ast.Constant) and isinstance(n.value, str)]
    seam = any("_async_check_a4" in s for s in consts) or any(
        isinstance(n, ast.Name) and n.id == "_async_check_a4" for n in ast.walk(main))
    execs = [s for s in consts if s.startswith("async def shaped")]
    return seam, f"main() mentions _async_check_a4={seam}; runtime drives only {execs[0].split('(')[0]!r}"


row(F + "#c72c459370", fr_runtime, "ast of main(): which function the runtime arm drives",
    truth="Neither arm drives the R9 seam; both run the synthetic coroutine shaped(), built from text.")


def fr_self():
    s = fr_src(text(FR))
    return s == [] and '"ret" + "urn' in text(FR), f"seams in this file {s}; the jump is assembled from two literals"


row(F + "#cd5e36375f", fr_self, "scan_source() on the enumerator itself")

# ---- n_leaf_imports_solver
F = "tools/audit/classes/n_leaf_imports_solver.py"


def li_tree(extra):
    base = {"__init__.py": "", "optimizer.py": "import math\n", **extra}
    return tmp({f"custom_components/heatpump_optimizer/{k}": v for k, v in base.items()})


def li_doc():
    d = li_tree({"coordinator.py": "", "leaf.py": "from . import coordinator\nfrom . import optimizer\n"})
    out = cli("n_leaf_imports_solver", "--tree", str(d))[1]
    mixed = (key(out, "leaf_seams"), key(out, "via_coordinator"))
    pert = cli("n_leaf_imports_solver", "--perturb")[1]
    got = dict(direct_and_coordinator_seams_via=mixed, perturb_leaf_seams=key(pert, "leaf_seams"), modules=key(pert, "modules"))
    ok = mixed == (1, 0) and got["perturb_leaf_seams"] == 1
    if checkout():
        n = sum(1 for p in git("ls-tree", "--name-only", "92d38ecb", "custom_components/heatpump_optimizer/").split() if p.endswith(b".py"))
        old = cli("n_leaf_imports_solver", "--tree", str(export_at("234087a510^1")))[1]
        seams = sorted(re.findall(r"SEAM .*/(\w+)\.py", old))
        store = mod("n_leaf_imports_solver")._package_imports
        pkg = export_at("99eb4ec1c3") / "custom_components/heatpump_optimizer"
        imp = sum("store" in store(str(p)) for p in pkg.glob("*.py"))
        got.update(modules_at_92d38ecb=n, pre_2371_seams=seams, store_importers_at_99eb4ec1c3=imp)
        ok = ok and n == 105 and {"store", "silent_mode", "quiet_windows", "legionella"} <= set(seams) and imp == 22
    return ok, str(got)


row(F + "#37a01e9557", li_doc, "run the harness on a planted tree and on archives of the named commits; count importers of store",
    truth="At 92d38ecb the package has 95 modules, not 105. At 234087a510^1 the 7 leaf seams do not include store "
          "(it loads neither optimizer nor scipy there). store.py is imported by 15 modules at 99eb4ec1c3, not 22. "
          "A module that imports the optimizer directly and also the coordinator is counted via_coordinator, not as a seam.")


def li_pkg():
    d = tmp({"m.py": "from .a import x\nfrom . import b, c\nfrom .d.e import y\nimport os\nfrom os import path\n"})
    got = mod("n_leaf_imports_solver")._package_imports(str(d / "m.py"))
    return got == {"a", "b", "c", "d"}, f"{sorted(got)}"


row(F + "#93281f1fbe", li_pkg, "_package_imports() on relative and absolute imports")


def li_plant():
    m = mod("n_leaf_imports_solver")
    d = li_tree({"a.py": "from .b import x\n", "b.py": "x = 1\n", "c.py": "from . import optimizer\n",
                 "d.py": "import scipy\n", "e.py": "from . import coordinator\n", "f.py": "", "coordinator.py": ""})
    saved, m.PKG = m.PKG, str(d / "custom_components/heatpump_optimizer")
    try:
        got = m.plant_target(["__init__", "b", "c", "coordinator", "d", "e", "f", "optimizer"] + ["a"])
        only = m.plant_target(["a", "b", "c", "d", "e", "f"])
    finally:
        m.PKG = saved
    return got == "f" and only == "a", f"skips imported/solver-naming -> {got}; unimported first -> {only}"


row(F + "#3e3ac1aef7", li_plant, "plant_target() on a tree with imported, scipy, optimizer and coordinator modules")


def li_null():
    out = cli("n_leaf_imports_solver", "--null")[1]
    got = (key(out, "modules"), key(out, "solver_side"), key(out, "leaf_seams"), key(out, "import_errors"))
    return got == (3, 1, 0, 0), f"modules/solver_side/seams/errors {got} (third module is an empty __init__)"


row(F + "#61c8301959", li_null, "run --null")
row(F + "#d84e28f62e", guard_controls("n_leaf_imports_solver", "N-leaf-imports-solver"),
    "run --controls with a recording ratchet; read the class config")

# ---- n_mode_coupled_write
F = "tools/audit/classes/n_mode_coupled_write.py"


def mc_scan(expr):
    return mod("n_mode_coupled_write").scan(tmp({"p.py": f"def f(inp):\n    return {expr}\n"}))


def mc_doc():
    got = [[(r[3], r[4]) for r in mc_scan(e)] for e in (
        '_bounded(inp, "s", DHW_GATE_C)', '_bounded(inp, "s", DHW_GATE_C, lo=1)', '_bounded(inp, "s", 5.0)',
        '_bounded(inp, "s", OTHER_C)', '_bounded(inp, "s", _dhw_gate_c(inp))')]
    want = [[("DHW_GATE_C", True)], [("DHW_GATE_C", False)], [("5.0", False)], [("OTHER_C", False)], []]
    cl = (key(cli("n_mode_coupled_write", "--null")[1], "instances"), key(cli("n_mode_coupled_write", "--perturb")[1], "instances"),
          cli("n_mode_coupled_write")[1] == cli("n_mode_coupled_write", "custom_components/heatpump_optimizer")[1])
    ok = got == want and cl == (0, 1, True) and guard_controls("n_mode_coupled_write", "N-mode-coupled-write")()[0]
    return ok, f"arms {got}; null/perturb/default {cl}"


row(F + "#5e17bc574c", mc_doc, "scan() on five planted calls; run --null/--perturb/--controls")


def mc_fixed():
    m = mod("n_mode_coupled_write")
    got = [m._fixed(ast.parse(e, mode="eval").body) for e in ("5.0", "7", "DHW_GATE_C", "room", "f(x)", "'a'")]
    return got == ["5.0", "7", "DHW_GATE_C", None, None, None], str(got)


row(F + "#6ac5f24c30", mc_fixed, "_fixed() on literals, names and calls")


def mc_tuple():
    r = mc_scan('_bounded(inp, "slot", 5.0)')
    n = mc_scan('_bounded(inp, "slot", value)')
    return r == [("p.py", 2, "slot", "5.0", False)] and n == [], f"planted {r}; computed value {n}"


row(F + "#b3ed5b332b", mc_tuple, "scan() on one fixed and one computed call")

# ---- n_silent_zero
F = "tools/audit/classes/n_silent_zero.py"


def sz(src, rel="tools/x.py", refusers=None):
    m = mod("n_silent_zero")
    d = tmp({rel: src})
    saved, m.REPO = m.REPO, d
    try:
        trees = m.load([d / Path(rel).parts[0]])
        return m.scan(trees, m.nonnull_returners(trees) if refusers is None else refusers)
    finally:
        m.REPO = saved


def fams(src, **kw):
    return sorted(s["family"] for s in sz(src, **kw))


def sz_doc():
    n_key = fams('d = {"status": "failed", "n_samples": 0}\n')
    ms = fams('d = {"status": "failed", "t_ms": 0}\n')
    d2 = fams("def f(b):\n    doc = b.get('x') or {}\n    if not doc:\n        raise ValueError\n    return doc\n")
    d3 = fams("def f(self):\n    if not self._a_loaded:\n        return\n")
    d3e = fams("c = HeatPumpOptimizerCoordinator()\n")
    m = mod("n_silent_zero")
    plants = {k: key(cli("n_silent_zero", "--plant", k)[1], "seams") for k in m.PLANTS}
    null = key(cli("n_silent_zero", "--null")[1], "seams")
    js = cli("n_silent_zero", "--json", "--null")[1].lstrip().startswith("[")
    ok = n_key == ["C1"] and d2 == [] and ms == ["C1"] and d3 == ["D3"] and d3e == ["D3"] and null == 0 \
        and set(plants.values()) == {1} and js
    return ok, f"n_samples:0 -> {n_key}; t_ms:0 -> {ms}; emptiness-checked .get -> {d2}; null {null}; plants {plants}"


row(F + "#bc2ba8debd", sz_doc, "scan() on planted C1 n_ key and an emptiness-checked D2; run --null/--plant/--json",
    truth="C1 does not match an n_ key: MEAS anchors '^n_' with '$', so only a key that is exactly 'n_' counts. "
          "D2 flags every `.get(k) or {}|[]` under tools/, including one whose emptiness is checked on the next line.")


def sz_returners():
    m = mod("n_silent_zero")
    t = ast.parse("class Any:\n    async def a(self):\n        return 1\n    async def b(self):\n        return None\n"
                  "    async def c(self):\n        return\n    def d(self):\n        return 1\nasync def e():\n    return 1\n")
    got = m.nonnull_returners([(None, t)])
    return got == {"a"}, str(got)


row(F + "#06d4cc6daf", sz_returners, "nonnull_returners() on async/sync, None and module-level functions")


def family(fam, plant, null, **kw):
    def check():
        a, b = fams(plant, **kw), fams(null, **kw)
        return a == [fam] and fam not in b, f"planted {a}; null {b}"
    return check


row(F + "#54a68852d2", family("A", "def _parse_a(r):\n    if not r:\n        return None\n    return stored_instant(r)\n",
                              "def _parse_a(r):\n    return stored_instant(r)\n"), "scan() with and without the None guard")
row(F + "#6aabc8fdd9", family("B", "class E:\n    async def async_press(self):\n        off_the_action(self, self.coordinator.go())\n",
                              "class E:\n    async def helper(self):\n        off_the_action(self, self.coordinator.go())\n",
                              rel="custom_components/x.py"), "scan() on an action handler and a plain method")
row(F + "#d81e630291", family("C2", "def f(s):\n    for v in s:\n        if v is not None:\n            continue\n",
                              "def f(s):\n    for v in s:\n        if v is not None:\n            continue\n        else:\n            pass\n"),
    "scan() with and without an else")
row(F + "#4db57de2cf", family("D3", "def f(self):\n    if not self._a_loaded:\n        return\n",
                              "def f(self):\n    if not self._a_loaded:\n        raise ValueError\n"),
    "scan() on a silent early return and a raise")
row(F + "#21decfa6e9", family("C1", 'd = {"status": "not_run", "t_ms": 0}\n', 'd = {"status": "ok", "t_ms": 0}\n'),
    "scan() on a zero beside not_run and beside ok")


def sz_d12():
    d1 = "def f(x):\n    print(f'{3 - len(x)}/3')\n"
    d2 = "def f(b):\n    return b.get('a') or []\n"
    got = (fams(d1), fams(d2), fams(d2, rel="custom_components/x.py"), fams("def f(b):\n    return b.get('a') or [1]\n"))
    return got == (["D1"], ["D2"], [], []), f"D1 tools, D2 tools, D2 package, null: {got}"


row(F + "#1f053763b5", sz_d12, "scan() D1 and D2 plants under tools/ and under the package")


def sz_entry():
    a = fams("c = HeatPumpOptimizerCoordinator()\n", rel="tools/replay/x.py")
    b = fams("enable_store_loads()\nc = HeatPumpOptimizerCoordinator()\n", rel="tools/replay/x.py")
    c = fams("c = HeatPumpOptimizerCoordinator()\n", rel="custom_components/x.py")
    return (a, b, c) == (["D3"], [], []), f"builder {a}; with enable_store_loads {b}; in package {c}"


row(F + "#dfdca752d0", sz_entry, "scan() on a coordinator builder with and without enable_store_loads")


def sz_fixture():
    d = Path(tempfile.mkdtemp())
    m = mod("n_silent_zero")
    seen = []
    saved = sys.argv, m.REPO, m.load, tempfile.TemporaryDirectory
    real = m.load
    m.load = lambda roots: seen.append([str(r.relative_to(d)) for r in roots]) or real(roots)
    tempfile.TemporaryDirectory = lambda: contextlib.nullcontext(str(d))
    sys.argv = ["x", "--plant", "B"]
    try:
        with contextlib.redirect_stdout(io.StringIO()) as out:
            m.main()
    finally:
        sys.argv, m.REPO, m.load, tempfile.TemporaryDirectory = saved
    ok = seen == [["custom_components/fixture"]] and "SEAM B" in out.getvalue()
    return ok, f"--plant B loads {seen}"


row(F + "#6941edc5c5", sz_fixture, "main() --plant B, record the roots loaded")
row(F + "#d84e28f62e", guard_controls("n_silent_zero", "N-silent-zero"),
    "run --controls with a recording ratchet; read the class config")

# ---- n_solve_recompute
F = SR = "tools/audit/classes/n_solve_recompute.py"


def sr(src):
    return mod("n_solve_recompute").seams(tmp({"m.py": src}))


def sr_doc():
    other = sr("class C:\n    async def f(self):\n        await self._open_meteo.async_refresh(now)\n")
    live = [ln for ln in cli("n_solve_recompute")[1].splitlines() if "_fetch_solar_forecast\tasync_refresh" in ln]
    src = text("custom_components/heatpump_optimizer/coordinator.py")
    solar = "await self._open_meteo.async_refresh(" in src
    return not other and not live, f"solar-client refresh counted: fixture {len(other)}, tree {len(live)}; receiver is _open_meteo: {solar}"


row(F + "#56b0ab4ca6", sr_doc, "seams() on a non-coordinator async_refresh; read the tree run",
    truth="Calls are matched by name only: coordinator.py:6994 self._open_meteo.async_refresh (the solar data client, "
          "no solve) is listed as a seam.")


def sr_root():
    m = mod("n_solve_recompute")
    d = tmp({"custom_components/heatpump_optimizer/manifest.json": "{}", "a/b/x.py": ""})
    got = m.repo_root(d / "a/b/x.py")
    try:
        m.repo_root(tmp({}))
        raised = False
    except RuntimeError:
        raised = True
    return got == d.resolve() and raised, f"found root={got == d.resolve()}; no marker raises={raised}"


row(F + "#c654c3da9a", sr_root, "repo_root() from a nested file and from a bare directory")


def sr_fixture():
    m = mod("n_solve_recompute")
    a, b = len(m.seams(m.fixture(False))), len(m.seams(m.fixture(True)))
    return (a, b) == (0, 1), f"clean {a}, planted {b}"


row(F + "#bb9ac80135", sr_fixture, "seams() on fixture(False) and fixture(True)")


def sr_exempt():
    a = sr("async def _async_update_data(s):\n    await s.async_run_optimization()\n")
    b = sr("async def other(s):\n    await s.async_run_optimization()\n")
    return not a and len(b) == 1, f"in the cycle {len(a)}; elsewhere {len(b)}"


row(F + "#cdd53c4670", sr_exempt, "seams() inside and outside _async_update_data")


def sr_arg():
    call = ast.parse("hass.async_add_executor_job(optimize_in_process, x)", mode="eval").body
    name = call.func.attr
    hits = [r[3] for r in sr(ast.unparse(call) + "\n")]
    node = next(n for n in ast.walk(ast.parse(text(SR)))
                if isinstance(n, ast.If) and ast.unparse(n.test) == "name is None")
    noop = [type(s).__name__ for s in node.body] == ["Pass"] and not node.orelse
    return not (noop and name is not None), f"executor call name={name!r}, hits {hits}; `if name is None` body is only pass={noop}"


row(F + "#385a748909", sr_arg, "seams() on an executor call; ast of the branch the comment sits on",
    truth="The branch is a no-op and is not the argument case: an executor call has a name. "
          "Arguments are matched by the loop over node.args below, for every call.")


def sr_plant():
    m = mod("n_solve_recompute")
    added = m.CLEAN.replace(*m.PLANT).count("\n") - m.CLEAN.count("\n")
    r = m.seams(m.fixture(True))
    return added == 1 and [(x[2], x[3]) for x in r] == [("async_diagnose_interval", "async_request_refresh")], f"lines added {added}; {[x[2:] for x in r]}"


row(F + "#42e3746f9f", sr_plant, "diff CLEAN and the planted text; seams() on it")
