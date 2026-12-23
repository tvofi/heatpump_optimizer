"""Claim rows for n_stale_step_actuation, n_staleness, n_step_grid, n_swallowed_failure and n_uncleared_issue."""
import ast
import asyncio
import contextlib
import io
import json
import math
import os
import pathlib
import re
import subprocess
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from functools import lru_cache
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import *  # noqa: E402,F401,F403

sys.dont_write_bytecode = True
for _p in (ROOT / "custom_components", ROOT / "tests" / "hastub"):
    if str(_p) not in sys.path:
        sys.path.append(str(_p))

PKG = ROOT / "custom_components" / "heatpump_optimizer"
STALE = "tools/audit/classes/n_stale_step_actuation.py"
STAL = "tools/audit/classes/n_staleness.py"
GRID = "tools/audit/classes/n_step_grid.py"
SWAL = "tools/audit/classes/n_swallowed_failure.py"
UNC = "tools/audit/classes/n_uncleared_issue.py"


def mod(name):
    """Import an enumerator or a package module without letting it read the caller's argv."""
    import importlib
    old = sys.argv
    sys.argv = ["x"]
    try:
        return importlib.import_module(name)
    finally:
        sys.argv = old


@lru_cache(maxsize=None)
def run(script, *args):
    env = dict(os.environ, PYTHONDONTWRITEBYTECODE="1",
               PYTHONPATH=os.pathsep.join([str(ROOT / "tests" / "hastub"), str(ROOT / "custom_components")]))
    p = subprocess.run([sys.executable, str(ROOT / script), *args], cwd=ROOT, env=env,
                       capture_output=True, text=True, timeout=120)
    return p.returncode, p.stdout, p.stderr


def key(out, name):
    hits = re.findall(r"(?:^|\s)" + name + r"=(\d+)\b", out, re.M)
    return int(hits[-1]) if hits else None


def tmpfile(src, name="m.py"):
    d = Path(tempfile.mkdtemp(prefix="d5-"))
    (d / name).write_text(src)
    return d


# ---------------------------------------------------------------- stale step actuation
W = "        await self.hass.services.async_call('a', 'b', {})\n"


def scan(src):
    return mod("n_stale_step_actuation").scan(tmpfile(src))


def seam_names(src):
    return sorted(r[2] for r in scan(src))


def stale_module_doc():
    pa = mod("heatpump_optimizer.pump_arbiter")
    calls = []

    async def tail(**kw):
        return False

    class Held:
        step_cut = None
        step_pending = False

    class Inp:
        entry_released = False

    wiring = type("W", (), {"inputs": lambda s: Inp(), "recut": lambda s: calls.append(1), "tail": staticmethod(tail)})()
    gate = pa.step_gate
    pa.step_gate = lambda inp, now: True
    try:
        t = datetime(2026, 1, 1, 12, 1, tzinfo=timezone.utc)
        held = Held()
        for now in (t, t + timedelta(minutes=15), t + timedelta(minutes=16)):
            asyncio.run(pa._step_writes(held, wiring, now))
    finally:
        pa.step_gate = gate
    wired = "self._cut_action, functools.partial(self._async_step_tail" in (PKG / "coordinator.py").read_text()
    keyed = scan("class A:\n    async def t(self):\n        _step_index(1, 2)\n        self._current_action\n" + W)[0][3]
    once = not (len(calls) == 2 and wired)
    return once and keyed == 1, (f"step tick re-cut the action {len(calls)} times over 2 step boundaries, "
                                 f"wired to coordinator._cut_action={wired}; step_keyed={keyed}")


row(f"{STALE}#91a6333c34", stale_module_doc,
    "drive pump_arbiter._step_writes over two step boundaries with a recording recut; scan a step-keyed fixture",
    truth="The action is not cut once per solve: the arbiter's one-minute step tick calls coordinator._cut_action again "
          "at each new plan step where step_gate holds (pump_arbiter.py:2136-2193, coordinator.py:7631-7636), so a "
          "later write reading _current_action carries the covering step's value, not the last solve's cut")


def c_repo_root():
    m = mod("n_stale_step_actuation")
    got = m.repo_root(PKG / "const.py")
    try:
        m.repo_root(tempfile.mkdtemp())
        null = False
    except RuntimeError:
        null = True
    return got == ROOT and null, f"from const.py -> root={got == ROOT}; from an empty dir raises={null}"


row(f"{STALE}#c654c3da9a", c_repo_root, "repo_root on a package file and on an empty directory")


def c_fixture():
    a = run(STALE, "--null")[1]
    b = run(STALE, "--perturb")[1]
    return key(a, "seams") == 0 and key(b, "seams") == 1, f"--null seams={key(a, 'seams')}, --perturb seams={key(b, 'seams')}"


row(f"{STALE}#a5573e4fe8", c_fixture, "run --null and --perturb")


def c_prims():
    m = mod("n_stale_step_actuation")
    hit = [p for p in sorted(m.WRITE_PRIMS) if seam_names(
        f"class A:\n    def f(self):\n        self._current_action\n        x.{p}(1)\n") == ["f"]]
    none = seam_names("class A:\n    def f(self):\n        self._current_action\n        x.append(1)\n")
    return len(hit) == len(m.WRITE_PRIMS) and not none, f"{len(hit)}/{len(m.WRITE_PRIMS)} primitives make a seam; append -> {none}"


row(f"{STALE}#803400a33a", c_prims, "scan one fixture per WRITE_PRIMS name and a non-write control")


def c_records():
    rows = scan("class A:\n    def f(self):\n        self._current_action\n" + "        turn_on()\n"
                "class B:\n    def f(self):\n        self._current_action\n        turn_off()\n")
    return len(rows) == 2, f"two defs named f give {len(rows)} records"


row(f"{STALE}#318b937924", c_records, "scan two same-named methods")


def c_fixed():
    src = ("def c():\n    turn_on()\n"
           "def b():\n    pass\nclass Z:\n    def b(self):\n        c()\n"
           "def a(s):\n    s._current_action\n    b()\n"
           "def n(s):\n    s._current_action\n    zz()\n")
    got = seam_names(src)
    return got == ["a"], f"transitive chain seams={got}"


row(f"{STALE}#639ca3391d", c_fixed, "scan a three-deep write chain through one of two definitions, plus a non-writer")


def c_getter():
    got = seam_names("class A:\n    def get(self):\n        return self._current_action\n"
                     "    def cmd(self):\n        self.get()\n        turn_on()\n")
    return got == ["cmd"], f"getter's caller seams={got}"


row(f"{STALE}#a7fadf746f", c_getter, "scan a cut getter and its writing caller")


def c_getter2():
    got = seam_names("class A:\n    def g1(self):\n        return self._current_action\n"
                     "    def g2(self):\n        return self.g1()\n"
                     "    def cmd(self):\n        self.g2()\n        turn_on()\n")
    tree = ast.parse((PKG / "coordinator.py").read_text())
    f = {n.name: ast.unparse(n) for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)}
    real = "self._commanded_split()" in f["_commanded_power"] and "self._current_action" in f["_commanded_split"]
    return got == ["cmd"] and real, f"two-deep getter seams={got}; named pair exists={real}"


row(f"{STALE}#61c2c2c022", c_getter2, "scan a two-deep getter; check the named pair in coordinator")


def c_plant():
    m = mod("n_stale_step_actuation")
    changed = m.CLEAN.replace(*m.PLANT)
    n0, n1 = len(scan(m.CLEAN)), len(scan(changed))
    diff = sum(a != b for a, b in zip(m.CLEAN.splitlines(), changed.splitlines()))
    return (n0, n1, diff) == (0, 1, 1), f"clean={n0}, planted={n1}, lines changed={diff}"


row(f"{STALE}#3ee5e1b0de", c_plant, "scan CLEAN with and without PLANT")


# ---------------------------------------------------------------- staleness
def c_stal_doc():
    m = mod("n_staleness")
    inputs, const = mod("heatpump_optimizer.inputs"), mod("heatpump_optimizer.const")
    state = type("S", (), {"last_reported": None, "last_updated": None})()
    k = const.CONF_POWER_ENTITY
    quiet_lim = inputs.age_limit_for(None, k, "sensor.p", state)
    seams, _n, _c = m.real()
    rows = m.judge(seams)
    unknown = [r[1] for r in rows if r[3] == "unknown"]
    want = const.INPUT_ON_CHANGE_MAX_AGE_MINUTES[k]
    ok = quiet_lim == (None if math.isinf(want) else want) and not unknown
    return ok, (f"never re-reported power source limit={quiet_lim}; seams={len(rows)}, without a QUIET entry="
                f"{len(unknown)}, e.g. {unknown[:3]}")


row(f"{STAL}#42f90f55ef", c_stal_doc, "age_limit_for on a change-only source; judge the real seams and count unknown keys",
    truth="QUIET has not been extended with every key the package has gained: many seams have no entry and are flagged "
          "'unknown' whatever their limit (including unbounded ones)")


def c_table():
    m = mod("n_staleness")
    got = m.table_seams({"a": 1, "b": 2}, {"a": "CONF_A"})
    return got == [("const.py", "CONF_A", 1.0), ("const.py", "b", 2.0)], f"{got}"


row(f"{STAL}#568e1d8a2c", c_table, "table_seams on a two-key planted table")


def c_http():
    src = (PKG / "open_meteo.py").read_text()
    tree = ast.parse(src)
    fetches = "session.get(" in src or "async_get_clientsession" in src
    uses = [n.name for n in ast.walk(tree) if isinstance(n, ast.FunctionDef)
            and "OPEN_METEO_OBSERVED_MAX_AGE_MINUTES" in ast.unparse(n)]
    reads_state = any("states.get" in ast.unparse(n) for n in ast.walk(tree)
                      if isinstance(n, ast.FunctionDef) and n.name in uses)
    q = mod("n_staleness").QUIET["OPEN_METEO_OBSERVED_MAX_AGE_MINUTES"]
    return fetches and bool(uses) and not reads_state and q is None, f"used in {uses}; HTTP client={fetches}; entity read={reads_state}"


row(f"{STAL}#e96573325c", c_http, "find the constant's reader in open_meteo and whether it reads an entity")


def c_excluded():
    m = mod("n_staleness")
    d = tmpfile("QUIET_STORE_MAX_AGE_MINUTES = 1\nINPUT_MAX_AGE_MINUTES = {}\n"
                "INPUT_ON_CHANGE_MAX_AGE_MINUTES = {}\nX_MAX_AGE_MINUTES = 2\n")
    got = [s[1] for s in m.constant_seams(d)]
    c = mod("heatpump_optimizer.const")
    merged = set(c.INPUT_MAX_AGE_MINUTES) <= set(c.INPUT_ON_CHANGE_MAX_AGE_MINUTES)
    return got == ["X_MAX_AGE_MINUTES"] and merged, f"constant seams={got}; polling keys all in on-change table={merged}"


row(f"{STAL}#cde1c51373", c_excluded, "constant_seams on a planted module; table key inclusion")


def c_nonlit():
    m = mod("n_staleness")
    seams = m.constant_seams(tmpfile("X_MAX_AGE_MINUTES = OTHER * 2\n"))
    got = m.judge(seams)
    return got[0][2] is None and got[0][4], f"{got}"


row(f"{STAL}#1d0eb774cd", c_nonlit, "constant_seams and judge on a non-literal limit")


def c_clean():
    m = mod("n_staleness")
    rows = m.judge(m.table_seams(m.CLEAN, m.CLEAN_NAMES))
    return all(r[2] >= r[3] for r in rows) and not any(r[4] for r in rows), f"{[(r[2], r[3]) for r in rows]}"


row(f"{STAL}#2a92169f83", c_clean, "judge the CLEAN table")


def c_perturb():
    c = mod("heatpump_optimizer.const")
    was = c.INPUT_MAX_AGE_MINUTES[c.CONF_POWER_ENTITY]
    n = key(run(STAL, "--perturb")[1], "flagged")
    return was == 30.0 and n == 1, f"polling power limit={was}; --perturb flagged={n}"


row(f"{STAL}#d3860b850a", c_perturb, "run --perturb; compare its planted limit with the polling-table power limit")


# ---------------------------------------------------------------- step grid
def grid(*args):
    return run(GRID, "--no-card", *args)


def c_grid_doc():
    base = key(grid()[1], "seams_writes")
    res = {}
    for flag in ("--perturb", "--perturb-write", "--perturb-freq"):
        rc, out, _ = grid(flag)
        res[flag] = (rc, key(out, "seams_writes"))
    ok = (res["--perturb"] == (0, base + 1) and res["--perturb-write"] == (0, base + 1)
          and res["--perturb-freq"] == (0, base - 1))
    return ok, f"base write seams={base}; (exit, write seams): {res}"


row(f"{GRID}#53f763b596", c_grid_doc, "run the tree and each of the three --perturb flags",
    truth="--perturb-write and --perturb-freq both die with AssertionError (exit 1, no counts): the source text they "
          "replace is no longer in inputs.py or coordinator.py (n_step_grid.py:233-242); only --perturb moves the count")

CARD = {"type": "range", "min": "16", "max": "24", "step": "0.5", "line": 1, "cls": "wi-temp"}


@lru_cache(maxsize=None)
def probe(off_max=False):
    m = mod("n_step_grid")
    inputs = [dict(CARD), {**CARD, "cls": "sp-setpoint", "type": "number", "min": "0", "max": "30", "step": "0.5"}]
    return json.dumps(m.probe_card(inputs))


def c_probe_doc():
    got = {s["symbol"]: s["evidence"] for s in json.loads(probe())}
    a = any("sanitises" in e for e in got.get("input.wi-temp", []))
    b = any("stepMismatch" in e for e in got.get("input.sp-setpoint", []))
    return a and b, f"{got}"


row(f"{GRID}#da175870e6", c_probe_doc, "probe_card in Chromium on an off-grid range and number input")

noclaim(f"{GRID}#bcdfc5eafb", "section banner")


def c_bindings():
    m = mod("n_step_grid")
    s = mod("heatpump_optimizer.services")
    js = (PKG / "www" / "heatpump-optimizer-card.js").read_text()
    classes = {i["cls"] for i in m.card_inputs(js)}
    s._COMFORT_TEMP_C(m.CARD_BINDINGS["wi-temp"][0])
    s._COMFORT_TEMP_C(m.CARD_BINDINGS["sp-setpoint"][0])
    s._DHW_MIN_TEMP_C(m.CARD_BINDINGS["wi-dhw-min"][0])
    ok = classes == set(m.CARD_BINDINGS) and 0.0 <= m.CARD_BINDINGS["wi-quiet-frac"][0] <= 1.0
    return ok, f"card input classes={sorted(classes)}; bound={sorted(m.CARD_BINDINGS)}; stored values accepted"


row(f"{GRID}#b9531216ab", c_bindings, "compare card_inputs of the card with CARD_BINDINGS; feed values to the validators")


def c_ceiling():
    got = mod("heatpump_optimizer.sensor")._dhw_min_ceiling(55.3)
    want = mod("n_step_grid").CARD_MAX_OVERRIDE["wi-dhw-min"]
    return got == want, f"_dhw_min_ceiling(55.3)={got}, override={want}"


row(f"{GRID}#24ed60055a", c_ceiling, "sensor._dhw_min_ceiling(55.3)")


def c_nullfix():
    out = subprocess.run([sys.executable, "-c",
                          "import sys; sys.argv=['x','--null']; sys.path.insert(0,'tools/audit/classes');"
                          "import n_step_grid as m; print(len(m.probe_card([])))"],
                         cwd=ROOT, capture_output=True, text=True, env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"))
    return out.stdout.strip() == "0", f"--null probe seams={out.stdout.strip()!r}"


row(f"{GRID}#94c13cdc4e", c_nullfix, "probe_card under --null in Chromium")


def c_sanitised():
    ev = [e for s in json.loads(probe()) if s["symbol"] == "input.wi-temp" for e in s["evidence"]]
    return "range sanitises stored 21.3 to 21.5" in ev, f"{ev}"


row(f"{GRID}#0bba9ada64", c_sanitised, "probe_card reports the page's value apart from the stored one")

noclaim(f"{GRID}#1f2933f160", "section banner")


def c_grid_plant():
    base, got = key(grid()[1], "seams_writes"), grid("--perturb")[1]
    n = key(got, "seams_writes")
    return n == base + 1 and "_planted_off_grid" in got, f"write seams {base} -> {n}"


row(f"{GRID}#348ca8fd39", c_grid_plant, "run --perturb and find the planted function among the seams")


def c_controls():
    rc, out, _ = run(GRID, "--controls")
    return rc == 0 and "failed=0" in out and out.count("CONTROL N-step-grid") == 2, out.strip().replace("\n", " | ")


row(f"{GRID}#d84e28f62e", c_controls, "run --controls")


# ---------------------------------------------------------------- swallowed failure
def swal_on(files):
    """Seam ids of main() over a planted package: files is {name: source}."""
    m = mod("n_swallowed_failure")
    d = Path(tempfile.mkdtemp(prefix="d5-"))
    rows = []
    for name, src in files.items():
        (d / name).write_text(src)
        rows += [(name, n.lineno, "broad", "f") for n in ast.walk(ast.parse(src)) if isinstance(n, ast.ExceptHandler)]
    old = (m.ROOT, m.handlers, m.D1, sys.argv)
    m.ROOT, m.handlers, m.D1, sys.argv = str(d), lambda: rows, str(d / "none"), ["x"]
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            m.main()
    finally:
        m.ROOT, m.handlers, m.D1, sys.argv = old
    return key(buf.getvalue(), "seams")


HELPER = "def report():\n    _LOGGER.warning('x')\n"
USER = "def f():\n    try:\n        g()\n    except Exception:\n        report()\n"


@lru_cache(maxsize=None)
def helpers():
    return swal_on({"a.py": HELPER + USER}), swal_on({"b.py": HELPER, "a.py": "from .b import report\n" + USER})


def c_swal_doc():
    base = run(SWAL)[1]
    pert = run(SWAL, "--perturb")[1]
    null = run(SWAL, "--null")[1]
    names = ("handlers", "seams", "seams_broad", "seams_persist", "seams_not_carried_not_narrow_parse")
    deltas = [key(pert, n) - key(base, n) for n in names]
    same, other = helpers()
    ok = deltas == [1] * 5 and key(null, "seams_not_carried_not_narrow_parse") == 0 and (same, other) == (0, 0)
    return ok, (f"perturb deltas={deltas}; null={key(null, 'seams_not_carried_not_narrow_parse')}; seams when a "
                f"WARNING helper is in the same file={same}, in another package file={other}")


row(f"{SWAL}#edff5776f2", c_swal_doc, "run tree, --null, --perturb; plant a WARNING helper in the same and another file",
    truth="Only helpers defined in the handler's own file count (n_swallowed_failure.py:201-203 looks in funcs[f]); a "
          "handler calling a WARNING-logging helper from another package module is still listed as a seam")


def c_planted_root():
    m = mod("n_swallowed_failure")
    root = Path(m.planted_root())
    new = (root / "custom_components/heatpump_optimizer/coordinator.py").read_text()
    ok = new == (PKG / "coordinator.py").read_text() + m.PLANT and (root / "custom_components/heatpump_optimizer/const.py").exists()
    return ok, f"copy equals coordinator.py + PLANT={ok}"


row(f"{SWAL}#3757ad0537", c_planted_root, "call planted_root and compare the copy")


def c_ranks():
    m = mod("n_swallowed_failure")
    a = m._rank_keys([("f.py:30", "g"), ("f.py:10", "g"), ("f.py:50", "h")])
    b = m._rank_keys([("f.py:37", "g"), ("f.py:17", "g"), ("f.py:57", "h")])
    ok = sorted(a.values()) == sorted(b.values()) and a["f.py:30"] == ("f.py", "g", 1)
    return ok, f"{a}; unchanged after a 7-line shift={sorted(a.values()) == sorted(b.values())}"


row(f"{SWAL}#a9b060a19e", c_ranks, "_rank_keys on two line-shifted handler sets")


def c_plant_sw():
    m = mod("n_swallowed_failure")
    h = next(n for n in ast.walk(ast.parse(m.PLANT)) if isinstance(n, ast.ExceptHandler))
    broad = getattr(h.type, "id", "") == "Exception"
    lv = m.log_level(h.body)
    raises = any(isinstance(n, ast.Raise) for n in ast.walk(h))
    return broad and lv == 10 and not raises, f"broad={broad}, record level={lv}, raises={raises}"


row(f"{SWAL}#300b1c9dd4", c_plant_sw, "parse PLANT and read its handler")


def c_helpers():
    same, other = helpers()
    return (same, other) == (0, 0), f"seams with the WARNING helper in the same file={same}, another package file={other}"


row(f"{SWAL}#82165ac89f", c_helpers, "plant a WARNING helper in the same and in another package file",
    truth="The lookup covers one level of functions in the handler's own file only, not package helpers "
          "(n_swallowed_failure.py:202 funcs[f].get(name))")


# ---------------------------------------------------------------- uncleared issue
def enum(src):
    return mod("n_uncleared_issue").enumerate_pkg(tmpfile(src))


HEAD = "DOMAIN = 'x'\n"


def c_unc_doc():
    issues, seams = mod("n_uncleared_issue").enumerate_pkg(PKG)
    missing = [i for i in ("grid_fee_sign", "grid_fee_magnitude", "comfort_band_contradiction",
                           "lower_floor_modelled", "valve_target_above_comfort") if i not in issues]
    _, gated = enum(HEAD + "G = {}\ndef r(h):\n    ir.async_create_issue(h, DOMAIN, 'i')\n"
                    "def c(h):\n    if not G:\n        return\n    ir.async_delete_issue(h, DOMAIN, 'i')\n")
    fallback = next(s for s in seams if s["issue_id"] == "solve_worker_fallback")
    ex_gated = [c["restart_gated"] for c in fallback["clears"]]
    ok = not missing and [s["issue_id"] for s in gated] == ["i"] and ex_gated == [True]
    return ok, (f"ids absent from the listing={missing}; non-persistent gated-only clear seams={len(gated)}; "
                f"_clear_worker_fallback restart_gated={ex_gated}")


row(f"{UNC}#350a8fb7ad", c_unc_doc,
    "enumerate the package for notices.report ids; plant a non-persistent gated clear; read the named example",
    truth="Ids raised through SetpointNotices.report are folded into one '$issue_id' entry, not listed; restart_gated "
          "is reported only for persistent issues (n_uncleared_issue.py:172), so it is no seam condition of its own; "
          "and _clear_worker_fallback, the given example, is not restart_gated at this tree")


def c_fresh():
    m = mod("n_uncleared_issue")
    src = ("class A:\n    def __init__(self):\n        self.a = 0\n        self.b = None\n        self.c = False\n"
           "        self.d = {}\n        self.e = []\n        self.f = ''\n        self.g = 1\n"
           "    def _init_x(self):\n        self.h: int = 0\n    def other(self):\n        self.i = 0\n")
    got = m._fresh_attrs({"m": ast.parse(src)})
    return got == set("abcdefh"), f"{sorted(got)}"


row(f"{UNC}#1711d5ab4f", c_fresh, "_fresh_attrs on a planted class")


def c_gated():
    m = mod("n_uncleared_issue")

    def flag(src, fresh=()):
        t = ast.parse(src)
        f = t.body[-1]
        call = next(n for n in ast.walk(f) if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "clear")
        m.FRESH.clear()
        m.FRESH.update(fresh)
        return m._restart_gated(f, call, m._module_globals(t))

    a = flag("G = {}\ndef f():\n    if not G:\n        return\n    clear()\n")
    b = flag("def f(s):\n    if s.latch:\n        clear()\n", ["latch"])
    n = flag("def f(s):\n    if s.other:\n        clear()\n", ["latch"])
    return a and b and not n, f"global return={a}, fresh attribute={b}, other attribute={n}"


row(f"{UNC}#fddd0fdc13", c_gated, "_restart_gated on the two described shapes and a control")


def c_scratch():
    m = mod("n_uncleared_issue")
    a = m.scratch_pkg(False)
    b = m.scratch_pkg(True)
    ok = (a / "a.py").read_text() == m.CLEAN and (b / "coordinator.py").read_text().endswith(m.PLANT)
    return ok, f"null fixture and planted copy as described={ok}"


row(f"{UNC}#6acc603b64", c_scratch, "scratch_pkg(False) and scratch_pkg(True)")


def c_local():
    _, seams = enum(HEAD + "G = {}\ndef r(h):\n    ir.async_create_issue(h, DOMAIN, 'i', is_persistent=True)\n"
                    "def c(h):\n    cause = G.pop('a', None)\n    if cause is None:\n        return\n"
                    "    ir.async_delete_issue(h, DOMAIN, 'i')\n")
    got = seams[0]["reasons"]
    return "restart_gated" in got, f"{got}"


row(f"{UNC}#4ea73757d2", c_local, "plant an early return on a local bound from a module global",
    truth="Such a local does not count: it is added to `names`, but the test is `names & globs` and the local is not a "
          "module global, so the clear is not marked restart_gated (n_uncleared_issue.py:97-104)")


def c_writer():
    tree = ast.parse((PKG / "issues.py").read_text())
    lit = [(f.name, c.args[1].value) for f in tree.body if isinstance(f, ast.FunctionDef)
           for c in ast.walk(f) if isinstance(c, ast.Call)
           and getattr(c.func, "id", getattr(c.func, "attr", "")) in ("set_issue", "create_issue", "async_create_issue")
           and len(c.args) > 2 and isinstance(c.args[1], ast.Constant)]
    return lit == [("note_price_outage", "price_feed_stale")], f"literal raises in issues.py={lit}"


row(f"{UNC}#c937018256", c_writer, "list literal-id raises in issues.py")


def c_inner():
    issues, _ = enum(HEAD + "def outer(h):\n    def inner():\n        ir.async_create_issue(h, DOMAIN, 'i')\n")
    got = issues["i"]["raises"]
    return got[0].endswith(":inner"), f"{got}"


row(f"{UNC}#d934bf06dd", c_inner, "enumerate a nested raise")


def c_args():
    issues, _ = enum(HEAD + "def f(h):\n    ir.async_create_issue(h, DOMAIN, 'three')\n    clear_issue(h, 'two')\n"
                     "    ir.async_delete_issue(h, DOMAIN, 'three')\n")
    got = sorted(issues)
    return got == ["three", "two"], f"ids={got}"


row(f"{UNC}#ba63064546", c_args, "enumerate both argument shapes")


def c_unc_null():
    out = run(UNC, "--null")[1]
    m = mod("n_uncleared_issue")
    issues, seams = enum(m.CLEAN)
    e = issues["thing_bad"]
    ok = (len(e["raises"]), len(e["clears"]), e["clears"][0]["restart_gated"], seams) == (1, 1, False, [])
    return ok and key(out, "seams") == 0, f"raises={len(e['raises'])}, clears={len(e['clears'])}, seams={key(out, 'seams')}"


row(f"{UNC}#9bbf771bbf", c_unc_null, "run --null and enumerate CLEAN")


def c_unc_plant():
    out = run(UNC, "--perturb")[1]
    line = next((x for x in out.splitlines() if "planted_uncleared" in x), "")
    return "no_clear" in line and "clears=[]" in line, line


row(f"{UNC}#c1d73cb8f3", c_unc_plant, "run --perturb and read the planted seam")
