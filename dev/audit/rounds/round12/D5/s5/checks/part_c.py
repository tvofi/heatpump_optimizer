"""D5-s5 part c: p11_write_record, p1_nonfinite_input, p2_fact_twice, ratchet, nightly_ha_local.sh."""
import ast
import contextlib
import functools
import io
import json
import os
import re
import runpy
import shutil
import subprocess
import sys
import tempfile
import types
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import *  # noqa: E402,F403

import p11_write_record as p11  # noqa: E402
import p1_nonfinite_input as p1  # noqa: E402
import p2_fact_twice as p2  # noqa: E402
import ratchet  # noqa: E402

PKG = ROOT / "custom_components/heatpump_optimizer"
SH = SEAT / "nightly_ha_local.sh"
A = "tools/audit/classes/p11_write_record.py#"
B = "tools/audit/classes/p1_nonfinite_input.py#"
C = "tools/audit/classes/p2_fact_twice.py#"
D = "tools/audit/classes/ratchet.py#"
E = "tools/audit/seat/nightly_ha_local.sh#"

# Speed only: ast.get_source_segment re-splits the whole source on every call.
_split = getattr(ast, "_splitlines_no_ff", None)
if _split:
    _full = functools.lru_cache(maxsize=256)(lambda s: _split(s))
    ast._splitlines_no_ff = lambda source, maxlines=None: _full(source)


def quiet(fn, *a, **k):
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        ret = fn(*a, **k)
    return ret, buf.getvalue()


def pkgdir(files):
    root = Path(tempfile.mkdtemp())
    pkg = root / "custom_components/heatpump_optimizer"
    pkg.mkdir(parents=True)
    for name, src in files.items():
        (pkg / name).write_text(src)
    return root, pkg


# ---------------------------------------------------------------- P11
def p11_scan(src):
    return p11.scan(pkgdir({"f.py": src})[1])


def c_number_reading():
    sys.path.insert(0, str(ROOT / "custom_components"))
    from heatpump_optimizer.inputs import number_reading
    st = types.SimpleNamespace(state="unavailable", attributes={})
    hass = types.SimpleNamespace(states=types.SimpleNamespace(get=lambda e: st if e == "number.x" else None))
    got, none = number_reading(hass, "number.x"), number_reading(hass, "number.missing")
    return got is None, f"unavailable state -> {got!r}; missing entity -> {none!r}"


T_NUM = ("number_reading returns None only when there is no state object; an unavailable or non-numeric "
         "state returns NumberReading(value=None, ...)")


def c_p11_doc():
    ok_reader, msg = c_number_reading()
    _, null = quiet(run_main, p11.main, ["--null"])
    _, pert = quiet(run_main, p11.main, ["--perturb"])
    return (ok_reader and "flagged=0" in null and "flagged=1" in pert,
            f"controls 0/1 hold={'flagged=0' in null and 'flagged=1' in pert}; {msg}")


def run_main(main, args):
    old = sys.argv
    sys.argv = ["x", *args]
    try:
        return main()
    finally:
        sys.argv = old


def c_docstring_guard():
    body = "async def w(hass, held, v):\n    {}await hass.services.async_call('number', 'set_value', v)\n    held.x = v\n"
    a = p11_scan(body.format('"""Skips unavailable."""\n    '))
    b = p11_scan(body.format('if v == "unavailable":\n        return\n    '))
    return a[0][4] is True and b[0][4] is False, f"docstring-only flagged={a[0][4]}, code test flagged={b[0][4]}"


def chain(depth):
    src = "async def w0(hass):\n    await hass.services.async_call('a', 'b')\n"
    for i in range(1, depth):
        src += f"async def w{i}(hass):\n    await w{i - 1}(hass)\n"
    src += f"async def rec(hass, held):\n    await w{depth - 1}(hass)\n    held.x = 1\n"
    return [s[1] for s in p11_scan(src)]


def c_fixed_point():
    got = {d: "rec" in chain(d) for d in (1, 3, 4, 6)}
    return all(got.values()), f"recorder behind a wrapper chain of depth d listed: {got}"


def c_two_levels():
    got3, got4 = "rec" in chain(3), "rec" in chain(4)
    calls = {}
    for f in ("inputs.py", "coordinator.py"):
        for n in ast.walk(ast.parse((PKG / f).read_text())):
            if isinstance(n, ast.AsyncFunctionDef) and n.name in ("write_setpoint", "write_setpoint_c", "_valve_write_problem"):
                calls[n.name] = {p11.name_of(c) for c in ast.walk(n) if isinstance(c, ast.Call)}
    real = ("async_call" in calls["write_setpoint"] and "write_setpoint" in calls["write_setpoint_c"]
            and "write_setpoint_c" in calls["_valve_write_problem"])
    return got3 and not got4 and real, f"depth3 listed={got3}, depth4={got4}, named chain exists={real}"


def c_controls(mod, cid):
    def check():
        seen = []
        old, argv = sys.modules.get("ratchet"), sys.argv
        sys.modules["ratchet"] = types.SimpleNamespace(main=lambda a: seen.append(a) or 0)
        sys.argv = [mod.__file__, "--controls"]
        try:
            runpy.run_path(mod.__file__, run_name="__main__")
        except SystemExit:
            pass
        finally:
            sys.argv = argv
            sys.modules["ratchet"] = old
        e = ratchet.load()[cid]
        ok = seen == [["--controls", cid]] and "null" in e and "perturb" in e
        return ok, f"ratchet.main got {seen}; entry has null and perturb"
    return check


row(A + "6db2ff78aa", c_p11_doc, "number_reading on an unavailable state; --null and --perturb runs", truth=T_NUM)
row(A + "c0ed08f244", c_number_reading, "number_reading on unavailable and missing entities", truth=T_NUM)
row(A + "7fb8e53239", c_docstring_guard, "scan a recorder whose only 'unavailable' is in its docstring")
row(A + "affd742694", c_fixed_point, "scan recorders behind wrapper chains of depth 1..6",
    truth="three passes (range(3)), not a fixed point: a wrapper chain of depth 4 or more is not a writer")
row(A + "47908b85ee", c_two_levels, "chain depth 3 vs 4; calls inside the three named functions")
row(A + "d84e28f62e", c_controls(p11, "P11"), "run as __main__ with --controls against a stub ratchet")


# ---------------------------------------------------------------- P1
def p1_seams(src):
    return p1.scan_module("f.py", src)


def c_p1_doc():
    one_sided = ("def f(v, n):\n    lo, hi = PLAUSIBLE['t']\n    if n > 0 and n < 9:\n        pass\n    return v >= lo\n")
    none = "def g():\n    return PLAUSIBLE['t']\n"
    w1 = [s for s in p1_seams(one_sided) if s[0] == "window"]
    w0 = [s for s in p1_seams(none) if s[0] == "window"]
    direct = [s for s in p1_seams("def h(raw):\n    return timedelta(hours=raw['h'])\n") if s[0] == "dyn-timedelta"]
    tree = [s for s in p1.scan_module("grid_fee.py", (PKG / "grid_fee.py").read_text())
            if s[0] == "window" and s[2] == "fee_bound"]
    ok = w1[0][3] and not w0[0][3] and len(direct) == 1
    return ok, (f"one window bound + unrelated compares flagged={w1[0][3]}; no compare flagged={w0[0][3]} "
                f"(grid_fee.fee_bound flagged={tree[0][3]}); timedelta(hours=raw['h']) listed={len(direct)}")


row(B + "b6720a6b37", c_p1_doc, "scan_module on planted window and timedelta shapes",
    truth="window: FLAG unless some name anywhere in the function is compared with two operands, related to the "
          "window or not, and a function comparing nothing is flagged; dyn-timedelta: only a bare name assigned "
          "from .get()/['k'] is a seam")


def c_own_nodes():
    fn = ast.parse("def f():\n    a = 1\n    def g():\n        b = 2\n").body[0]
    ids = {n.id for n in p1._own_nodes(fn) if isinstance(n, ast.Name)}
    return ids == {"a"}, f"names seen: {sorted(ids)}"


row(B + "f900c944e1", c_own_nodes, "_own_nodes on a function with a nested function")
for u in ("06481bb999", "b2cad4be87", "dac61feb4c", "d60825c033", "0426ed63f2", "f9ee8e525c", "d24520cff8"):
    noclaim(B + u, "family banner inside scan_module")


def c_judged():
    bad = []
    for k, (fam, loc) in p1.JUDGED.items():
        path, qual = loc.split("::")
        node = ast.parse((ROOT / path).read_text())
        for part in qual.split("."):
            node = next((n for n in node.body if getattr(n, "name", None) == part), None)
            if node is None:
                break
        if not (re.fullmatch(r"D\d+-s\d+-\d+", k) and fam in p1.FAMILIES and node is not None):
            bad.append(k)
    return not bad, f"{len(p1.JUDGED)} entries, {len(bad)} malformed or unresolved {bad}"


row(B + "8b1f72490e", c_judged, "resolve every JUDGED family and file::qualname")
row(B + "d84e28f62e", c_controls(p1, "P1"), "run as __main__ with --controls against a stub ratchet")


# ---------------------------------------------------------------- P2
def p2_T(files):
    return list(p2._trees(pkgdir(files)[1]))


@functools.lru_cache(None)
def p2_perturb():
    """perturb() over the four families the module calls void."""
    _, out = quiet(p2.perturb, ROOT, list(p2.VOID_FAMILIES))
    return out


@functools.lru_cache(None)
def p2_control():
    try:
        missed, _ = quiet(p2.control, ROOT)
        return f"missed={missed}"
    except AssertionError as exc:
        return f"AssertionError: {exc}"


def c_p2_doc():
    f13 = p2.f13(p2_T({"s.py": "async def h(c):\n    await c.async_request_refresh()\n    await c.async_run_optimization()\n"}))
    ctl = p2_control()
    stale = [ln.split()[1] for ln in p2_perturb().splitlines() if "STALE" in ln or "NOT +1" in ln]
    ok = f13[0]["bad"] and ctl == "missed=0" and not stale
    return ok, f"--control: {ctl}; --perturb not +1: {stale}; refresh only BEFORE the run is a seam={f13[0]['bad']}"


row(C + "b44ae11f36", c_p2_doc, "control(), perturb() and f13 on a refresh-before-run plant",
    truth="--control dies on a stale plant anchor; --perturb is not +1 for F02, F03, F04, F13; F13 accepts a "
          "refresh anywhere in the function, before the run included")


def c_fn():
    tree = ast.parse("class K:\n    def a(self):\n        def b():\n            x()\n")
    par = {c: p for p in ast.walk(tree) for c in ast.iter_child_nodes(p)}
    call = next(n for n in ast.walk(tree) if isinstance(n, ast.Call))
    fn, q = p2._fn(call, par)
    return fn.name == "b" and q == "K.a.b", f"({fn.name}, {q})"


row(C + "b660b81eae", c_fn, "_fn on a call nested in class/def/def")
TWIN_FILES = {k: p2.CLEAN[k] for k in ("thermal_model.py", "mixing_valve.py", "tariff.py")}


def twins(file=None, old=None, new=None):
    files = dict(TWIN_FILES)
    if file:
        assert old in files[file]
        files[file] = files[file].replace(old, new, 1)
    return {s["symbol"]: s["bad"] for s in p2.f15(p2_T(files))}


def twin_check(prefix, file, old, new):
    def check():
        a, b = twins(), twins(file, old, new)
        ka = next(k for k in a if prefix in k)
        return (not a[ka]) and b[ka], f"{ka}: clean bad={a[ka]}, planted bad={b[ka]}"
    return check


def c_f15_doc():
    a = twins()
    return len(a) == 3 and not any(a.values()), f"f15 compares {len(a)} scalar/batch pairs, clean bad={sum(a.values())}"


row(C + "fa93d58b46", c_f15_doc, "f15 on matching twins")
noclaim(C + "321ae09ed6", "section banner")


def c_await_wait():
    s = p2.f01(p2_T({"a.py": "async def f(e, w):\n    await e.wait()\n    w.wait()\n"}))
    return len(s) == 1 and s[0]["line"] == 3 and s[0]["bad"], f"sites at lines {[x['line'] for x in s]}"


row(C + "097cd49ba2", c_await_wait, "f01 on an awaited and a plain .wait()")


def owner(op):
    src = ("class P:\n    def from_config(cls, c):\n        v = {}\n        m = c.get('m')\n"
           f"        if m {op} const.TWO_ZONE_MODE_{'ON' if op == '==' else 'OFF'}:\n"
           "            v['two_zone_enabled'] = True\n")
    return [s["bad"] for s in p2.f04(p2_T({"thermal_model.py": src}))]


def c_f04a():
    a, b = owner("=="), owner("!=")
    return a == [False] and b == [True], f"'== ON' bad={a}; '!= OFF' bad={b}"


row(C + "93d0c281fb", c_f04a, "f04 on two planted from_config owners")


def c_f04b():
    src = "def f(m):\n    return m == const.TWO_ZONE_MODE_ON\n"
    a, b = p2.f04(p2_T({"a.py": src})), p2.f04(p2_T({"thermal_model.py": src}))
    return [s["bad"] for s in a] == [True] and b == [], f"elsewhere sites={len(a)}, thermal_model sites={len(b)}"


row(C + "5c346767ac", c_f04b, "f04 on a raw mode compare inside and outside thermal_model")


def c_f04c():
    res = {}
    for key in sorted(p2.HOUSE_ONLY | p2.ZONE_ONLY):
        res[key] = len(p2.f04(p2_T({"config_flow.py": f"X = _F('p', {key}, 1)\n"})))
    missed = [k for k, n in res.items() if not n]
    return not missed, f"ungated rows listed {len(res) - len(missed)}/{len(res)}; missed {missed}"


row(C + "3f667de7af", c_f04c, "f04 on an ungated _F row for each mode-dependent key",
    truth="only the two HOUSE_ONLY keys are examined; ZONE_ONLY is defined and never read")


def c_f04d():
    src = "_THERMAL_PARAM_FIELDS = {'house_thermal_mass': 'a', 'upper_floor_thermal_mass': 'b', 'window_area': 'c'}\n"
    s = p2.f04(p2_T({"coordinator.py": src}))
    got = sorted(x["symbol"].split(".")[1] for x in s)
    return got == ["house_thermal_mass", "upper_floor_thermal_mass"], f"sites {got}"


row(C + "239bfebe39", c_f04d, "f04 on a planted service field map")


def c_f04e():
    src = "def f(r{}):\n    return r.upper_temp_trajectory\n"
    a = p2.f04(p2_T({"a.py": src.format("")}))
    b = p2.f04(p2_T({"a.py": "def f(r, m):\n    return m.two_zone_enabled and r.upper_temp_trajectory\n"}))
    return a[0]["bad"] and not b[0]["bad"], f"trajectory only bad={a[0]['bad']}; with model mode bad={b[0]['bad']}"


row(C + "f4d4af18eb", c_f04e, "f04 on zone columns with and without two_zone_enabled")


def c_f05_row():
    a = p2.f05(p2_T({"a.py": "def f():\n    return _F('p', CONF_COMPRESSOR_MODULATION, 1)\n"}))
    b = p2.f05(p2_T({"a.py": "def f(c):\n    return c.get(CONF_COMPRESSOR_MODULATION)\n"}))
    return a == [] and len(b) == 1, f"_F row sites={len(a)}, plain read sites={len(b)}"


row(C + "282b6580a3", c_f05_row, "f05 on an options row and a plain read")


def c_f07():
    src = ("def a(s):\n    if not admitted('k', s):\n        return None\n    return s\n"
           "def b(rows):\n    for s in rows:\n        if not admitted('k', s):\n            continue\n"
           "def c(s, out):\n    if not admitted('k', s):\n        out['x'] = None\n    return out\n")
    got = {s["symbol"]: s["bad"] for s in p2.f07(p2_T({"a.py": src}))}
    return got == {"a": True, "b": True, "c": False}, f"return/continue/assign bad={got}"


row(C + "4e8a3e1f49", c_f07, "f07 on three refusal shapes")


def c_f09():
    src = "def f(x, *, boosted):\n    if boosted:\n        if x:\n            return 1\n    return 2\n"
    s = p2.f09(p2_T({"a.py": src}))
    got = {x["line"]: x["bad"] for x in s}
    return got == {4: False, 5: True}, f"bad by line {got}"


row(C + "9e8663c23f", c_f09, "f09 on a return inside and outside the boost branch")
row(C + "04fec1d38b", twin_check("flow_lift", "thermal_model.py", "return max(0.25, carnot_flow / carnot_ref)",
                                 "return max(0.25, carnot_ref / carnot_flow)"), "f15 with the scalar ratio inverted")
row(C + "037ec1fe30", twin_check("emitter_delivery", "mixing_valve.py", "return max(0.0, ua * (mix_temp - zone_temp))",
                                 "return ua * (mix_temp - zone_temp)"), "f15 with the scalar floor removed")
row(C + "18820dae7e", twin_check("topk", "tariff.py", "return float(np.sum(np.sort(excess)[-k:]))",
                                 "return float(np.sum(np.sort(excess)[:k]))"), "f15 with the scalar slice reversed")


def c_water():
    a = p2.f16(p2_T({"a.py": "def h(l):\n    return l * 4.186\n"}))
    b = p2.f16(p2_T({"const.py": "def h(l):\n    return l * 4.186\n"}))
    return len(a) == 1 and a[0]["bad"] and not b, f"a.py sites={len(a)}, const.py sites={len(b)}"


row(C + "0af0361026", c_water, "f16 on a water literal inside and outside const.py")


def c_naive():
    src = ("def own(t):\n    if t.tzinfo is None:\n        return t.replace(tzinfo=timezone.utc)\n    return t\n"
           "def local(t):\n    if t.tzinfo is None:\n        return t.astimezone()\n    return t\n")
    got = {s["symbol"]: s["bad"] for s in p2.f16(p2_T({"a.py": src}))}
    return got == {"own:naive->UTC": False, "local:naive->host-local": True}, f"{got}"


row(C + "0aff83c137", c_naive, "f16 on a UTC and a host-local naive conversion")


def c_predicate():
    a = p2.f16(p2_T({"a.py": "def _as_float(x):\n    return float(x)\n"}))
    b = p2.f16(p2_T({"a.py": "def _number(x):\n    return NumberSelector(x)\n"}))
    return len(a) == 1 and a[0]["bad"] and not b, f"parser sites={len(a)}, selector builder sites={len(b)}"


row(C + "ee57021a78", c_predicate, "f16 on a parser and a selector builder")


def c_positive():
    shape = all(len(j) == 4 and j[1].startswith("F") and j[2].endswith(".py") for j in p2.JUDGED)
    ctl = p2_control()
    return shape and ctl == "missed=0", f"tuple shape={shape}; control: {ctl}"


row(C + "777406b332", c_positive, "check JUDGED shape, run control()",
    truth="control() raises on a stale plant anchor instead of re-planting")


def c_plants():
    ids = {j[0] for j in p2.JUDGED}
    one = [o.count("\n") == 0 and n.count("\n") == 0 and i in ids for i, _, o, n in p2.PLANTS]
    return all(one), f"{sum(one)}/{len(one)} PLANTS are one-line pairs for a JUDGED finding"


row(C + "87d1a4c59c", c_plants, "shape of PLANTS against JUDGED")
noclaim(C + "e9caf27b9f", "section banner")


def c_one_each():
    fams = {s["family"] for s in p2.enumerate_all(pkgdir(p2.CLEAN)[0])}
    names = {f.__name__.upper() for f in p2.FAMILIES}
    keys = {k.split("_")[0] for k in p2.PERTURB}
    return keys == names and len(p2.PERTURB) == len(p2.FAMILIES), f"{len(p2.PERTURB)} entries for {len(names)} families"


row(C + "c1ed89a12b", c_one_each, "PERTURB keys against FAMILIES")


def c_void():
    out = p2_perturb()
    lines = {ln.split()[1]: ln for ln in out.splitlines() if ln.startswith("PERTURB")}
    stale = all("STALE" in lines[f] for f in ("F02_reader_settings", "F03_data_shadow", "F13_run_publish"))
    f4 = "6->6" in lines["F04_zone_fact"]
    fake = [{"family": "F02_reader_settings", "bad": True, "file": "f", "line": 1, "symbol": "s", "why": "w"},
            {"family": "F01_unbounded_reap", "bad": True, "file": "f", "line": 1, "symbol": "s", "why": "w"}]
    seen = []
    old_e, old_p = p2.enumerate_all, p2.perturb
    p2.enumerate_all, p2.perturb = (lambda r: fake), (lambda r, o: seen.append(o) or 0)
    try:
        _, txt = quiet(p2.main, [])
        quiet(p2.main, ["--perturb", "--live"])
    finally:
        p2.enumerate_all, p2.perturb = old_e, old_p
    live = "seams_live=1" in txt and not set(seen[0]) & set(p2.VOID_FAMILIES)
    return stale and f4 and live, f"F02/F03/F13 stale={stale}, F04 6->6={f4}, excluded from live={live}"


row(C + "a178f036b4", c_void, "perturb() on the void families; main() with stubbed seams")


def c_stale_said():
    old = p2._apply_perturb

    def boom(*a):
        raise AssertionError("gone")

    p2._apply_perturb = boom
    keep = p2.enumerate_all
    p2.enumerate_all = lambda r: []
    try:
        bad, out = quiet(p2.perturb, ROOT, ["F01_unbounded_reap"])
    finally:
        p2._apply_perturb, p2.enumerate_all = old, keep
    return bad == 1 and "STALE plant: gone" in out, f"bad={bad}; {out.splitlines()[0]}"


row(C + "cf052e6207", c_stale_said, "perturb() with a plant that raises AssertionError")


def c_ext_reader():
    n = (PKG / "coordinator.py").read_text().count("InputReader(\n            self.hass,\n            ctx._config,")
    tmp = p2._copy(ROOT)
    try:
        p2._apply_perturb(tmp, "F02_reader_settings", p2.PERTURB["F02_reader_settings"])
        applied = True
    except AssertionError:
        applied = False
    finally:
        shutil.rmtree(tmp)
    return applied, f"anchor occurrences in coordinator.py={n}; plant applies={applied}"


row(C + "93da69511f", c_ext_reader, "apply the F02 plant to a copy of the package",
    truth="coordinator.py holds no such InputReader(...) call, so the plant asserts and removes nothing; "
          "'5204's shape -> 9178's' resolves to nothing in the tree")
row(C + "d84e28f62e", c_controls(p2, "P2"), "run as __main__ with --controls against a stub ratchet")


# ---------------------------------------------------------------- ratchet
def fake_run(reads):
    def run(entry, args):
        return f"SEAM a\nRESULT n={reads[' '.join(args)]}\n", 0
    return run


def self_test(reads, perturb, count=5):
    entry = {"enumerator": "x.py", "key": "n", "seam": "^SEAM (.+)$", "args": [], "count": count,
             "null": {"args": ["--null"]}, "perturb": perturb}
    old = ratchet.run
    ratchet.run = fake_run(reads)
    try:
        return ratchet.self_test("X", entry)[1]
    finally:
        ratchet.run = old


def c_ratchet_doc():
    cls = ratchet.load()
    ids = set(json.loads((ROOT / "dev/audit/config/bugclasses.json").read_text()))
    bc = json.loads((ROOT / "dev/audit/config/bugclasses.json").read_text())
    ids |= {c.get("id") for c in bc.get("classes", []) if isinstance(c, dict)}
    shape = all(k in ids and (ROOT / e["enumerator"]).parent == CLASSES and (ROOT / e["enumerator"]).is_file()
                and {"args", "key", "seam", "null", "perturb"} <= set(e) for k, e in cls.items())
    good = self_test({"--null": 0, "": 3, "--p": 4}, {"args": ["--p"]})
    void = self_test({"--null": 0, "": 3, "--p": 3}, {"args": ["--p"]})
    exp = self_test({"--null": 0, "--p": 0}, {"args": ["--p"], "expect": 0})
    old, olds = ratchet.run, []
    ratchet.run = lambda e, a: (olds.append(e["enumerator"]) or f"{e['key']}=0", 0)
    try:
        quiet(ratchet.main, ["--class", "P1"])
    finally:
        ratchet.run = old
    cg = runpy.run_path(str(ROOT / "tests/class_ratchet.py"), run_name="cr")
    refused = cg["judge_count"]("X", {"key": "n", "count": 1, "issue": 0}, 2)[0]
    ok = shape and not good and bool(void) and not exp and olds == [cls["P1"]["enumerator"]] and refused is False
    return ok, (f"entries well-formed={shape}; +1 fails={len(good)}; unmoved fails={len(void)}; expect fails={len(exp)}; "
                f"--class P1 ran {len(olds)}; above recorded ok={refused}")


row(D + "d17609d23f", c_ratchet_doc, "self_test on fake reads, main --class, tests/class_ratchet.py verdict")


def c_load():
    got = ratchet.load()
    return "P1" in got and not set(got) & set(ratchet.void()) and all("count" in e for e in got.values()), f"{len(got)} entries"


row(D + "32ebe2a43c", c_load, "load()")


def c_void_entries():
    v = ratchet.void()
    ok = bool(v) and all(e.get("reading") and "count" not in e for e in v.values())
    return ok, f"{len(v)} void ids, each with a reading and no count"


row(D + "e2b63a544a", c_void_entries, "void()")


def c_read_key():
    a, b = ratchet.read_key("n=1\nx (n=7)\n", "n"), ratchet.read_key("an=3\n", "n")
    return a == 7 and b is None, f"last={a}, none={b}"


row(D + "7ec5f97445", c_read_key, "read_key on two texts")


def c_self_test():
    bad0 = self_test({"--null": 0, "": 3, "--p": 4}, {"args": ["--p"]})
    entry = {"enumerator": "x.py", "key": "n", "seam": "^SEAM (.+)$", "null": {"args": ["--null"]}, "perturb": {"args": ["--p"]}}
    old = ratchet.run
    ratchet.run = fake_run({"--null": 0, "--p": 10})
    try:
        lines, bad = ratchet.self_test("X", entry, tree=9)
    finally:
        ratchet.run = old
    return bad0 == [] and bad == [] and len(lines) == 2, f"{len(lines)} lines, failures {bad}; tree=9 wants 10"


row(D + "dd49661e85", c_self_test, "self_test with and without a caller-supplied tree count")


# ---------------------------------------------------------------- nightly_ha_local.sh
def stub(path, body):
    path.write_text("#!/bin/bash\n" + body)
    path.chmod(0o755)


def shim_text():
    return SH.read_text().split("<<'SHIM'\n", 1)[1].split("\nSHIM\n", 1)[0] + "\n"


def run_shim(argv, work, capture=True):
    stub(work / "docker", shim_text().split("\n", 1)[1])
    env = {**os.environ, "TMPDIR": str(work), "NIGHTLY_HA_LOCAL_PY": str(work / "py")}
    if capture:
        stub(work / "unshare", 'printf "%s\\0" "$@"\n')
        env["PATH"] = f"{work}:{env['PATH']}"
    return subprocess.run([str(work / "docker"), *argv], env=env, capture_output=True, text=True, timeout=30)


def docker_argv(config, driver):
    sys.path.insert(0, str(ROOT / "tests"))
    src = (ROOT / "tests/nightly_ha.py").read_text()
    fn = next(n for n in ast.parse(src).body if getattr(n, "name", "") == "docker_command")
    ns = {"Path": Path, "TIBBER_HOST": "h.example", "IN_CONFIG": str(config[1]), "IN_DRIVER_DIR": str(driver[1])}
    exec(compile("from __future__ import annotations\n" + ast.unparse(fn), "dc", "exec"), ns)
    return ns["docker_command"]("img", config[0], driver[0], 5.0, caps=("SYS_PTRACE",))


def c_shim_image():
    w = Path(tempfile.mkdtemp())
    argv = docker_argv((w / "c", w / "C"), (w / "d", w / "D"))
    out = run_shim(argv[1:], w).stdout.split("\0")
    tail = out[out.index("_") + 1:-1]
    want = argv[argv.index("img") + 1:]
    return tail == want, f"args handed on start with {tail[:2]}; 'img' dropped={'img' not in tail}"


row(E + "0427f89ee8", c_shim_image, "shim on docker_command's argv with a stubbed unshare")


@functools.lru_cache(None)
def whole_script():
    """The script with git, uv, python3 and the venv interpreter stubbed."""
    w = Path(tempfile.mkdtemp())
    (w / "bin").mkdir()
    (w / "venv/bin").mkdir(parents=True)
    (w / "repo/custom_components/heatpump_optimizer").mkdir(parents=True)
    log = w / "log"
    stub(w / "bin/git", f'echo "{w}/repo"\n')
    stub(w / "bin/uv", f'echo "uv $*" >> "{log}"\n')
    stub(w / "bin/python3", f'if [ "$1" = -c ]; then echo somereq; else echo "py3 $* docker=$(command -v docker)" >> "{log}"; fi\n')
    n = w / "n"
    stub(w / "venv/bin/python",
         f'if [[ "$2" == *__version__* ]]; then [ -e "{n}" ] && exit 0; exit 1; fi\n'
         'if [ "$1" = - ]; then cat >/dev/null; exit 0; fi\n'
         'if [[ "$2" == *package_constraints* ]]; then echo /c.txt; fi\n')
    env = {**os.environ, "PATH": f"{w}/bin:{os.environ['PATH']}", "HPO_NIGHTLY_HA_VENV": str(w / "venv"), "TMPDIR": str(w)}
    p = subprocess.run(["bash", str(SH), "2026.1.0", "--x"], env=env, capture_output=True, text=True, timeout=30)
    none = subprocess.run(["bash", str(SH)], env=env, capture_output=True, text=True, timeout=30)
    stub(w / "bin/id", "echo 1000\n")
    user = subprocess.run(["bash", str(SH), "2026.1.0"], env=env, capture_output=True, text=True, timeout=30)
    return p, log.read_text().replace(str(w), "$W"), none, user


def c_header():
    p, log, none, user = whole_script()
    w = Path(tempfile.mkdtemp())
    for d in ("c", "d"):
        (w / d).mkdir()
    out = run_shim(docker_argv((w / "c", w / "C"), (w / "d", w / "D"))[1:], w).stdout.split("\0")
    script = out[out.index("-c") + 1]
    checks = {
        "usage": none.returncode == 2 and none.stdout.startswith("# usage:"),
        "root": user.returncode == 2 and "REFUSE" in user.stderr,
        "venv": "uv venv -q -p python3.13 $W/venv" in log and "homeassistant==2026.1.0" in log and "-c /c.txt somereq" in log,
        "driver": "tests/nightly_ha.py --image local-2026.1.0 --x" in log and "docker=$W/" in log,
        "shim": "env -i" in script and "TZ=Europe/Stockholm" in script and "/etc/hosts" in script
                and script.count("mount --bind") >= 3 and "SYS_PTRACE" not in " ".join(out),
    }
    names = (ROOT / "tests/nightly_ha.py").read_text()
    checks["names"] = all(s in names for s in ('"a3:finite"', '"plan:no_solve_repair"', '"hb:positive_control"', "certifi.where()"))
    bad = [k for k, v in checks.items() if not v]
    return not bad, f"{len(checks) - len(bad)}/{len(checks)} of usage, root refusal, venv, driver, shim, check names; failed {bad}"


row(E + "37621da9b2", c_header, "whole script and its shim with stubbed git, uv, python, id, unshare")
noclaim(E + "9fe633ddfe", "shellcheck directive")
noclaim(E + "9fe633ddfe.1", "shellcheck directive")


def c_pycares():
    code = re.search(r"^\"\$py\" -c '(import inspect, aiodns.*)' \\$", SH.read_text(), re.M).group(1)
    got = []
    for dns, cares in (("ares_query_a_result", ""), ("ares_query_a_result", "ares_query_a_result = 1"), ("", "")):
        w = Path(tempfile.mkdtemp())
        (w / "aiodns.py").write_text(f"# {dns}\n")
        (w / "pycares.py").write_text(cares + "\n")
        got.append(subprocess.run([sys.executable, "-c", code], cwd=w, env={**os.environ, "PYTHONPATH": str(w)},
                                  capture_output=True, timeout=30).returncode)
    return got == [1, 0, 0], f"exit for (old aiodns,new pycares), matched pair, new aiodns: {got}"


row(E + "5e64bd209f", c_pycares, "the guard one-liner with stub aiodns and pycares modules")


def c_boot():
    code = SH.read_text().split("<<'PY'\n", 1)[1].split("\nPY\n", 1)[0]
    w = Path(tempfile.mkdtemp())
    h = w / "homeassistant"
    (h / "auth/mfa_modules").mkdir(parents=True)
    for f in ("__init__.py", "auth/__init__.py", "auth/mfa_modules/__init__.py"):
        (h / f).write_text("")
    (h / "bootstrap.py").write_text("CORE = {'one'}\n")
    (h / "auth/mfa_modules/notify.py").write_text("REQUIREMENTS = ['zz-notify==1']\n")
    (h / "auth/mfa_modules/totp.py").write_text("REQUIREMENTS = ['zz-totp==1']\n")
    for dom, man in (("one", {"requirements": ["zz-one==1"], "dependencies": ["two"]}),
                     ("two", {"requirements": ["zz-two==1"], "after_dependencies": ["three"]}),
                     ("three", {"requirements": ["zz-three==1", "pip"]}),
                     ("four", {"requirements": ["zz-four==1"]})):
        (h / "components" / dom).mkdir(parents=True)
        (h / "components" / dom / "manifest.json").write_text(json.dumps(man))
    (w / "own.json").write_text("{}")
    out = subprocess.run([sys.executable, "-", str(w / "own.json")], input=code, cwd=w, text=True, timeout=30,
                         env={**os.environ, "PYTHONPATH": str(w)}, capture_output=True).stdout.split()
    want = [f"zz-{n}==1" for n in ("notify", "one", "three", "totp", "two")]
    return out == want, f"printed {out}"


row(E + "dffe27a9c8", c_boot, "the embedded resolver against a stub homeassistant package")


def c_merge():
    w = Path(tempfile.mkdtemp())
    for d in ("src", "dst"):
        (w / d).mkdir()
    (w / "src/both").write_text("mount")
    (w / "dst/both").write_text("host")
    (w / "dst/keep").write_text("host")
    (w / "src/new").write_text("mount")
    stub(w / "py", f'cd "{w}/dst" && for f in *; do echo "$f=$(cat "$f")"; done\n')
    p = run_shim(["run", "-v", f"{w}/src:{w}/dst", "img"], w, capture=False)
    if p.returncode:
        return None, f"cannot mount here: {p.stderr[:120]}"
    got = p.stdout.split()
    return got == ["both=mount", "keep=host", "new=mount"], f"inside the namespace: {got}"


row(E + "e6cdec3395", c_merge, "the shim for real on temporary directories in a private mount namespace",
    truth="needs root and unshare to execute")
