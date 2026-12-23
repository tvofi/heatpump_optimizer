#!/usr/bin/env python3
"""D5-s5: one number per finding, each a gap between what a unit of the file says and what the code under it delivers.

Metric: RESULT <name>=<count>, defined at each function below; 0 means the code does what the comment says.
Run: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s5/behaviour.py [NAME ...] [--perturb]
     leaf_figures reads history: set AUDIT_GIT_CHECKOUT to a full clone, else it prints n/a.
Expected (exact): see REPORT.md. Baseline 3b7bae2f984dbdc4b29666e326816db30af4c2ce, Linux x86_64 container.
Instrumented symbol: per function, the module function it calls; bus_* extract the shell function from bus.sh and run it in bash.
Perturbation: --perturb applies the one-line edit in EDITS to the production source in memory (exec'd copy); every number falls.
"""
import ast, contextlib, io, os, re, subprocess, sys, tempfile, time, types
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ROOT, CLASSES, SEAT, text
PERTURB = "--perturb" in sys.argv
C, S = "tools/audit/classes/", "tools/audit/seat/"
EDITS = {
    "finally_result_keys": (C + "n_finally_return.py", "RESULT runtime_swallowed_reintroduced=", "RESULT runtime_swallowed="),
    "leaf_figures": (C + "n_leaf_imports_solver.py", "over 105 modules", "over 95 modules"),
    "silent_zero_n_keys_missed": (C + "n_silent_zero.py", "|count|^n_|_n)$", r"|count|^n_\w+|_n)$"),
    "solve_recompute_not_planner": (C + "n_solve_recompute.py", '"async_request_refresh", "async_refresh", "async_refresh_now"',
                                    '"async_request_refresh", "async_refresh_now"'),
    "stale_step_recuts": ("custom_components/heatpump_optimizer/pump_arbiter.py", None, None),
    "staleness_quiet_missing": (C + "n_staleness.py", '    "CONF_POWER_ENTITY": INF,', None),
    "step_grid_modes_failed": (C + "n_step_grid.py", "'_on_step(float(value), setpoint_step(hass, entity_id), \"nearest\")'",
                               "'_on_step(float(value), step, \"nearest\")'"),
    "swallowed_cross_file_helper": (C + "n_swallowed_failure.py", "for fn in funcs[f].get(name, []):",
                                    "for fn in [x for g in PKG_FUNCS for x in g.get(name, [])]:"),
    "uncleared_local_gate_missed": (C + "n_uncleared_issue.py", "names |= {t.id for t in a.targets if isinstance(t, ast.Name)}",
                                    "names |= (src & globs) if names & {t.id for t in a.targets if isinstance(t, ast.Name)} else set()"),
    "p11_guard_misses_unavailable": ("custom_components/heatpump_optimizer/inputs.py", "    if state is None:\n        return None\n    attrs = getattr",
                                     "    if state is None or str(state.state) == 'unavailable':\n        return None\n    attrs = getattr"),
    "p1_inline_read_missed": (C + "p1_nonfinite_input.py", "if isinstance(v, ast.Name) and v.id in reads:",
                              "if isinstance(v, ast.Subscript) or isinstance(v, ast.Name) and v.id in reads:"),
    "p2_stale_control_plants": (C + "p2_fact_twice.py", '("D2-s1-01", "thermal_model.py", "return max(0.25, carnot_flow / carnot_ref)",',
                                '("D2-s1-01", "thermal_model.py", "def flow_lift_factor(",'),
    "mutant_masked_fix": (S + "mutant_run.py", "_code(old) == _code(lines[n - 1].rstrip(\"\\r\\n\"))",
                          "old.strip() == lines[n - 1].strip()"),
    "bus_refs_omitted": (S + "bus.sh", "r ~ /^(handoff|handoff-body|review|verdict)\\//",
                         "r ~ /^(handoff|handoff-body|review|verdict|design|design-verdict)\\//"),
}


def source(name):
    path, old, new = EDITS[name]
    s = text(path)
    if PERTURB and old and new:
        assert s.count(old) == 1, (name, s.count(old))
        s = s.replace(old, new)
    return s


def load(name, src=None, **extra):
    path = EDITS[name][0]
    m = types.ModuleType(Path(path).stem + "_x")
    m.__file__ = str(ROOT / path)
    m.__dict__.update(extra)
    sys.modules[m.__name__] = m
    exec(compile(src or source(name), m.__file__, "exec"), m.__dict__)
    return m


def out_of(fn, *argv):
    old, sys.argv = sys.argv, ["x", *argv]
    buf = io.StringIO()
    try:
        with contextlib.redirect_stdout(buf):
            fn()
    finally:
        sys.argv = old
    return buf.getvalue()


def finally_result_keys():
    """RESULT keys the header's `Expected:` names that main() never prints."""
    m = load("finally_result_keys")
    want = set(re.findall(r"RESULT (\w+)=", m.__doc__.split("Expected:")[1].split("Baseline:")[0]))
    return len(want - set(re.findall(r"RESULT (\w+)=", out_of(m.main))))


def leaf_figures():
    """Header figures (modules at 92d38ecb, importers of store at 99eb4ec1c3, store among the pre-#2371 seams) that differ
    from what the module's own counters return on those commits."""
    repo = os.environ.get("AUDIT_GIT_CHECKOUT")
    if not repo:
        return "n/a"
    m = load("leaf_figures")
    n = 0
    names = {}
    pkg = "custom_components/heatpump_optimizer"
    for rev in ("92d38ecb", "99eb4ec1c3", "234087a510^1"):
        d = tempfile.mkdtemp()
        tar = subprocess.run(["git", "-C", repo, "archive", rev, "custom_components", "tests"], capture_output=True, check=True).stdout
        subprocess.run(["tar", "x", "-C", d], input=tar, check=True)
        names[rev] = Path(d) / pkg
    n += int(re.search(r"over (\d+) modules", m.__doc__)[1]) != len(list(names["92d38ecb"].glob("*.py")))
    imp = sum("store" in m._package_imports(str(p)) for p in names["99eb4ec1c3"].glob("*.py"))
    n += int(re.search(r"imported by (\d+) modules", m.__doc__)[1]) != imp
    m.TREE, m.PKG = str(names["234087a510^1"].parents[1]), str(names["234087a510^1"])
    seams = re.findall(r"SEAM \S*/(\w+)\.py", out_of(m.main))
    n += bool(set(re.search(r"leaf_seams>=4 \(([^)]*)\)", m.__doc__)[1].split(", ")) - set(seams))
    return n


def silent_zero_n_keys_missed():
    """Of 3 planted `n_<noun>: 0` entries beside a failed status, how many family C1's key pattern does not match."""
    m = load("silent_zero_n_keys_missed")
    return sum(not m.MEAS.search(k) for k in ("n_samples", "n_days", "n_solves"))


def solve_recompute_not_planner():
    """Sites seams() lists whose receiver is the Open-Meteo price/solar source, which runs no planner solve."""
    m = load("solve_recompute_not_planner")
    rows = m.seams("custom_components/heatpump_optimizer")
    return sum("_open_meteo." in Path(f).read_text().splitlines()[ln - 1] for f, ln, _fn, _h in rows)


def stale_step_recuts():
    """Re-cuts of the action over two step boundaries with no solve between (the unit: "cut once per solve").
    Perturbation: step_gate answers False, the arbiter before the step tick."""
    import asyncio
    from datetime import datetime, timedelta, timezone
    sys.path.insert(0, str(ROOT / "custom_components"))
    from heatpump_optimizer import pump_arbiter as pa
    calls = []

    async def tail(**_kw):
        return False
    held = types.SimpleNamespace(step_cut=None, step_pending=False)
    inp = types.SimpleNamespace(entry_released=False)
    wiring = types.SimpleNamespace(inputs=lambda: inp, recut=lambda: calls.append(1), tail=tail)
    keep, pa.step_gate = pa.step_gate, (lambda _i, _n: not PERTURB)
    try:
        t = datetime(2026, 1, 1, 12, 1, tzinfo=timezone.utc)
        for k in (0, 15, 16):
            asyncio.run(pa._step_writes(held, wiring, t + timedelta(minutes=k)))
    finally:
        pa.step_gate = keep
    return len(calls)


def staleness_quiet_missing():
    """Package limits real() lists that QUIET, "extended with the keys the package has gained since", has no entry for."""
    sys.path.insert(0, str(ROOT / "custom_components"))
    m = load("staleness_quiet_missing")
    miss = [s[1] for s in m.real()[0] if s[1] not in m.QUIET]
    if PERTURB:
        m.QUIET[miss[0]] = m.INF
        miss = [s[1] for s in m.real()[0] if s[1] not in m.QUIET]
    return len(miss)


def step_grid_modes_failed():
    """Of the usage block's --perturb-write and --perturb-freq, how many raise before printing a count."""
    m = load("step_grid_modes_failed")
    n = 0
    for flag in ("--perturb-write", "--perturb-freq"):
        m.argv = [flag, "--no-card"]
        keep, sys.argv = sys.argv, ["x", flag]
        try:
            m.package_sources()
        except AssertionError:
            n += 1
        finally:
            sys.argv = keep
    return n


def swallowed_cross_file_helper():
    """Seams reported for a handler that calls a package helper, in another module, whose body logs at WARNING."""
    d = Path(tempfile.mkdtemp())
    pkg = d / "custom_components/heatpump_optimizer"
    pkg.mkdir(parents=True)
    (pkg / "helper.py").write_text("import logging\n_LOGGER = logging.getLogger(__name__)\ndef report(err):\n    _LOGGER.warning('x %s', err)\n")
    (pkg / "a.py").write_text("from .helper import report\nasync def a(store):\n    try:\n        await store.async_save({})\n"
                              "    except Exception as err:\n        report(err)\n")
    m = load("swallowed_cross_file_helper")
    m.PKG_FUNCS = [{n.name: [n] for n in ast.walk(ast.parse(p.read_text())) if isinstance(n, ast.FunctionDef)} for p in pkg.glob("*.py")]
    m.ROOT = str(d)
    m.handlers = lambda: [("custom_components/heatpump_optimizer/a.py", 5, "broad", "a")]
    return sum(l.startswith("SEAM") for l in out_of(m.main).splitlines())


def uncleared_local_gate_missed():
    """Of one clear behind `cause = G.pop(k); if not cause: return`, the shape the unit names, how many read as not gated."""
    m = load("uncleared_local_gate_missed")
    fn = ast.parse("def f(hass, k):\n    cause = CAUSES.pop(k, None)\n    if not cause:\n        return\n    clear_issue(hass, 'x')\n").body[0]
    return int(not m._restart_gated(fn, fn.body[-1].value, {"CAUSES"}))


def p11_guard_misses_unavailable():
    """1 when number_reading answers an unavailable state with an object, so the `is None` test the P11 rule accepts as an
    availability guard passes; 0 when it answers None, as the unit says."""
    s = source("p11_guard_misses_unavailable")
    sys.path.insert(0, str(ROOT / "custom_components"))
    import heatpump_optimizer.inputs as real
    ns = dict(real.__dict__)
    exec(compile(re.search(r"^def number_reading\(.*?(?=^async def |^def |^class )", s, re.S | re.M)[0], "inputs", "exec"), ns)
    hass = types.SimpleNamespace(states=types.SimpleNamespace(get=lambda _e: types.SimpleNamespace(state="unavailable", attributes={})))
    return int(ns["number_reading"](hass, "number.x") is not None)


def p1_inline_read_missed():
    """1 when `timedelta(hours=raw["h"])`, an expr read off a mapping, is not listed as a dyn-timedelta seam."""
    m = load("p1_inline_read_missed")
    return int(not [x for x in m.scan_module("f.py", "def h(raw):\n    return timedelta(hours=raw['h'])\n") if x[0] == "dyn-timedelta"])


def p2_stale_control_plants():
    """PLANTS rows whose anchor text is not in the package exactly once, so control() raises instead of re-planting them."""
    m = load("p2_stale_control_plants", REPO=ROOT)
    return sum((ROOT / m.PKG_REL / f).read_text().count(old) != 1 for _i, f, old, _n in m.PLANTS)


def mutant_masked_fix():
    """1:1-modified lines whose change is one string for another of the same length that draw no LINE_REVERT."""
    m = load("mutant_masked_fix")
    pairs = [('MODE = "auto"\n', 'MODE = "auto"', 'MODE = "full"\n'), ("KEY = 'in'\n", "KEY = 'in'", "KEY = 'on'\n")]
    miss = 0
    for _b, old, head in pairs:
        miss += not m._revert_mutants("x.py", head, [head], {1: old}, set(), Path(tempfile.mkdtemp()))
    assert m._revert_mutants("x.py", "N = 2\n", ["N = 2\n"], {1: "N = 1"}, set(), Path("."))  # control: a number change draws one
    return miss


def bus_refs_omitted():
    """Ref families bus.sh writes (append_commit's callers, dispatch topics) that snapshot(), "every bus ref", drops."""
    s = source("bus_refs_omitted")
    fn = re.search(r"^snapshot\(\) \{.*?^\}", s, re.S | re.M)[0]
    fams = ["handoff", "handoff-body", "review", "verdict", "design", "design-verdict"]
    refs = "".join(f"{'a' * 40}\\trefs/heads/{f}/t\\n" for f in fams)
    out = subprocess.run(["bash", "-c", f"git() {{ printf '{refs}'; }}; REMOTE=o\n{fn}\nsnapshot"], capture_output=True, text=True).stdout
    assert out.count("\n") >= 4
    return len(fams) - out.count("\n")


ALL = [finally_result_keys, leaf_figures, silent_zero_n_keys_missed, solve_recompute_not_planner, stale_step_recuts, staleness_quiet_missing,
       step_grid_modes_failed, swallowed_cross_file_helper, uncleared_local_gate_missed, p11_guard_misses_unavailable,
       p1_inline_read_missed, p2_stale_control_plants, mutant_masked_fix, bus_refs_omitted]
if __name__ == "__main__":
    want = [a for a in sys.argv[1:] if not a.startswith("--")]
    t0p, t0t = time.process_time(), time.thread_time()
    for fn in ALL:
        if not want or fn.__name__ in want:
            print(f"RESULT {fn.__name__}={fn()} count", flush=True)
    print(f"RESULT thread_factor={(time.process_time() - t0p) / max(time.thread_time() - t0t, 1e-9):.2f}")
    print("RESULT load1=" + open("/proc/loadavg").read().split()[0])
    print("RESULT swapins=" + next(l.split()[1] for l in open("/proc/vmstat") if l.startswith("pswpin")))
