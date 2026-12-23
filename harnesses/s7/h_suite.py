#!/usr/bin/env python3
"""Run tests/features.py up to a line with read-only probes; print what the suite's own fixtures deliver.
Usage: python3 h_suite.py ROOT   (env STOP=<line>, default 84240). Line numbers are the baseline's."""
import ast, os, sys
from pathlib import Path
root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve()
os.chdir(root)
sys.path[:0] = [str(root / p) for p in ("tests", "tests/hastub", "custom_components")]
os.environ["PYTHONPATH"] = str(root / "tests/hastub")
STOP = int(os.environ.get("STOP", "84240"))
path = str(root / "tests/features.py")
tree = ast.parse(Path(path).read_text())
out = sys.__stdout__
def say(*a): print("PROBE", *a, file=out, flush=True)
# every translated raise site of the integration
sites = set()
for p in (root / "custom_components/heatpump_optimizer").glob("*.py"):
    for n in ast.walk(ast.parse(p.read_text())):
        if isinstance(n, ast.Raise) and isinstance(n.exc, ast.Call) and getattr(n.exc.func, "id", getattr(n.exc.func, "attr", "")) in ("ServiceValidationError", "HomeAssistantError"):
            sites.add((str(p), n.lineno))
hit = set()
files = {f for f, _ in sites}
def on_line(code, line):
    if code.co_filename in files and (code.co_filename, line) in sites:
        hit.add((code.co_filename, line))
    return sys.monitoring.DISABLE
sys.monitoring.use_tool_id(4, "h"); sys.monitoring.register_callback(4, sys.monitoring.events.LINE, on_line)
sys.monitoring.set_events(4, sys.monitoring.events.LINE)
import harness
checks = [0]; red = []
real = next(v for v in vars(harness).values() if isinstance(v, type) and "check" in vars(v))
orig = real.check
def check(self, name, ok, *a, **k):
    checks[0] += 1
    if not ok: red.append((sys._getframe(1).f_lineno, str(name)[:150]))
    elif "epsilon is a division guard" in str(name) or "standby coefficient" in str(name): say("green", str(name)[:90])
    return orig(self, name, ok, *a, **k)
real.check = check
from heatpump_optimizer import sysid
priors = []; o = sysid._slab_ua_prior_halfwidth
def spy(x, e, g, w):
    r = o(x, e, g, w); priors.append((float(r), float(g), float(w))); return r
sysid._slab_ua_prior_halfwidth = spy
P = {
 11057: "say('slab_cap', _caps_valve['slab'], 'buffer_cap', _caps_valve['buffer'])",
 17736: "_r, _p = _coil_plan(enabled=True, wood=85.0, cop_scale=0.6)\nsay('cop06_margin_K', float(np.min(np.asarray(_r.dhw_temp_trajectory)[1:][_coil_on_window])) - _p.dhw_min_temp)",
 43150: "say('raise_sites_total', len(_sites), 'hit_by_end_of_section', len(_hit), 'ET_KEYS', len(_ET_KEYS), 'never_hit', sorted((f.rsplit('/',1)[1], l) for f, l in _sites - _hit))",
 56060: "say('prior_fn_returns', _priors[-3:], 'result_prior_hw', _d701_prior_hw, 'profile', _d701_res.ua_profile_halfwidth)",
 84240: "say('fm_beside', [s['kwargs'].get('measured_heat_kw') for s in _fm_beside], 'arms', [a[0] for a in _FM_ARMS])",
}
body = []
pending = sorted(P)
stopped = False
for st in tree.body:
    body.append(st)
    while pending and st.end_lineno >= pending[0]:
        L = pending.pop(0)
        if L > STOP: continue
        t = ast.parse(f"try:\n    exec({P[L]!r})\nexcept Exception as _e:\n    say('probe_error', {L}, repr(_e))").body[0]
        for n in ast.walk(t): n.lineno = n.end_lineno = st.end_lineno; n.col_offset = n.end_col_offset = 0
        body.append(t)
    if st.end_lineno >= STOP: break
tree.body = body
import types, io, contextlib
m = types.ModuleType("__main__"); m.__file__ = path; sys.modules["__main__"] = m
m.__dict__.update(say=say, _sites=sites, _hit=hit, _priors=priors)
sys.argv[:] = [path]
try:
    with open(os.devnull, "w") as nul, contextlib.redirect_stdout(nul):
        exec(compile(tree, path, "exec"), m.__dict__)
except SystemExit as e:
    say("systemexit", e.code)
except Exception:
    import traceback; say("died", traceback.format_exc()[-1500:])
say("checks", checks[0], "red", red)
