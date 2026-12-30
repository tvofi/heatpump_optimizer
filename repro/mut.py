"""Targeted mutants of the five repairs. Each in its own copy, judged by the five new pins alone."""
import os, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
W = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.join(W, "head"); P = "custom_components/heatpump_optimizer/"
M = [
 ("33 stop never applies", "pump_arbiter.py", 'if not getattr(inp.params, "combi_store_limited", False):', "if True:"),
 ("33 not in the level map", "pump_arbiter.py", "math.inf if stop_c is None else stop_c)", "math.inf)"),
 ("33 not in the hold", "pump_arbiter.py", "ceiling = _heat_ceiling_c(inp.config) if stop_c is None else min(_heat_ceiling_c(inp.config), stop_c)", "ceiling = _heat_ceiling_c(inp.config)"),
 ("33 return offset dropped", "pump_arbiter.py", "return None if stop is None else _as_target(inp.config, stop)", "return stop"),
 ("39 live reads dropped", "coordinator.py", "st = replace(st, **live) if live else st", "st = st"),
 ("39 outdoor dropped", "coordinator.py", ', ("outdoor_temperature", CONF_OUTDOOR_TEMP_ENTITY)) if (v', ") if (v"),
 ("39 no usability test", "coordinator.py", "rdr.read(k).ok_value) is not None}", "rdr.read(k).value) is not None}"),
 ("51 save condition reverted", "off_restore.py", "if changed | (held.armed != before):", "if held.armed != before:"),
 ("54 full step credit", "wood_fuel.py", "out[i] += rate * max(0.0, overlap) / step_s", "out[i] += rate if overlap > 0 else 0.0"),
 ("60 no bounds on series", "scenario_offer.py", " or (lim is not None and not lim[0] <= v <= lim[1])", ""),
 ("60 no bound on scenario price", "scenario_offer.py", " or abs(p := float(val) * scale_p) > _MAX_LTS_PRICE", " or (p := float(val) * scale_p) is None"),
 ("60 no bound on raw price", "scenario_offer.py", "if abs(p := raw_v * scale_r * ctx.vat + ctx.surcharge) <= _MAX_LTS_PRICE:", "if (p := raw_v * scale_r * ctx.vat + ctx.surcharge) is not None:"),
 ("NULL: no mutation", None, "", ""),
]
RUN = ("import sys;sys.path[:0]=['tests/hastub','tests','custom_components'];import guard_pins as g\n"
       "try:\n r=g._r12_safety_s0_pins();print('RED '+'; '.join(k.split()[1] for k,v in r.items() if not v) if not all(r.values()) else 'GREEN')\n"
       "except Exception as e: print('RED raised',type(e).__name__)")
def one(i):
    name, f, a, b = M[i]; d = os.path.join(W, "m", str(i)); shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    for x in ("tests", "custom_components"): shutil.copytree(os.path.join(SRC, x), os.path.join(d, x), ignore=shutil.ignore_patterns("mutation_ledger", "__pycache__"))
    if f:
        p = os.path.join(d, P + f); s = open(p).read()
        if s.count(a) != 1: return name, f"NOT APPLIED ({s.count(a)} matches)"
        open(p, "w").write(s.replace(a, b))
    r = subprocess.run([sys.executable, "-c", RUN], cwd=d, capture_output=True, text=True, timeout=200)
    out = (r.stdout.strip().splitlines() or [r.stderr[-300:]])[-1]; shutil.rmtree(d); return name, f"{out} rc={r.returncode}"
with ThreadPoolExecutor(3) as ex:
    for n, r in ex.map(one, range(len(M))): print(f"{n:34s} {r}", flush=True)
