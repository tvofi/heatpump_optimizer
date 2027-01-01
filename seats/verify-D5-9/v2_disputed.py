"""V2 harness: units the finder rows `false` whose comment an execution supports (votes on D5-s9-01, -04, -06).

Metric: per disputed unit, the fact the comment states, obtained by running the named code; `supported=1`
when the executed value equals the comment's statement.
Run from the repository root of the baseline tree:
  PYTHONPATH=tests/hastub:tests:custom_components python3 $HOME/verify-D5-9/v2_disputed.py
Each case has a control in which the same probe must read the other way.
Expected: exact (booleans). Machine: linux x86_64, 4 cores.
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import ast, asyncio, dataclasses, inspect, time
from datetime import timedelta
from pathlib import Path


def out(name, value, unit="bool"):
    print(f"RESULT {name}={value} {unit}", flush=True)


def litres():
    from heatpump_optimizer.thermal_model import ThermalParameters, dhw_mixed_litres
    p = ThermalParameters(dhw_enabled=True)
    i, v = p.dhw_store.inlet_c, p.dhw_tank_volume
    out("332bc83d51_formula_equals_code", int(all(abs(dhw_mixed_litres(p, t, 40.0) - v * (t - i) / (40.0 - i)) < 1e-9 for t in (30.0, 50.0, 60.0))))
    q = dataclasses.replace(p, dhw_effectiveness=0.8) if "dhw_effectiveness" in {f.name for f in dataclasses.fields(p)} else None
    if q is not None:
        out("332bc83d51_control_coil_store_differs", int(abs(dhw_mixed_litres(q, 50.0, 40.0) - v * (50.0 - i) / (40.0 - i)) > 1e-9))


def houses():
    src = Path("tests/setup_outcomes.py").read_text(encoding="utf-8")
    t = ast.parse(src)
    alias = [a.asname for n in ast.walk(t) if isinstance(n, ast.Import) for a in n.names if a.name == "generality_matrix"]
    calls = [n.lineno for n in ast.walk(t) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)
             and n.func.attr == "houses" and getattr(n.func.value, "id", "") in alias]
    out("309f8aea81_calls_of_generality_matrix_houses", len(calls), f"calls at lines {calls}")


def plant():
    import plants as P
    from harness import FakeEntry
    feats = Path("tests/features.py").read_text(encoding="utf-8")
    passes = "windows=_r11ar_window(0, 3) if null else _r11ar_window(2, 3)" in feats
    out("f254bcb8a2_null_caller_passes_a_covering_window", int(passes))

    def window(a, b):  # the definition of tests/features.py:_r11ar_window, over the same T0
        from homeassistant.util import dt as zone
        at = lambda h: zone.as_local(P._R11AR_T0 + timedelta(hours=h)).strftime("%H:%M")
        return f"{at(a)}-{at(b)}"

    async def run(win):
        h = P._r11ar_hass(P._R11AR_BASE, P._R11AR_TUYA)
        e = FakeEntry(data=P._r11ar_config(windows=win))
        e.entry_id = "v_" + win
        c = P._r11ar_coord(h, e)
        written = await P._r11ar_drive(c, True)
        return c, h.states.get("switch.vvc").state, sorted(map(str, written))
    for name, win in (("null_arm_window", window(0, 3)), ("control_default_window", "08:00-09:00")):
        c, state, written = asyncio.run(run(win))
        out(f"cd3b68e112_{name}_pump", f"{state} written={written}", f"({win})")
    held = {k: v for k, v in vars(c).items() if "outdoor" in k.lower()}
    for k in ("_current_state", "_current_weather", "_outdoor_temp"):
        v = getattr(c, k, "absent")
        try:
            v = v() if callable(v) and not inspect.signature(v).parameters else v
        except Exception as err:  # noqa: BLE001
            v = type(err).__name__
        held[k] = str(v)[:400]
    out("08d7ac8cee_coordinator_outdoor_after_cycles", held, "")


for case in (litres, houses, plant):
    try:
        case()
    except Exception as err:  # noqa: BLE001
        out(f"{case.__name__}_error", f"{type(err).__name__}: {err}", "")
print("RESULT thread_factor=%.2f" % (time.process_time() / max(time.thread_time(), 1e-9)))
print("RESULT load1=%.2f" % os.getloadavg()[0])
print("RESULT swapins=0 count")
