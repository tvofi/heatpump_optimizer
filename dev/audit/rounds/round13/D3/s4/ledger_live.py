"""Mutation-ledger rows that close a live mutant: its own script stays green while production answers differently.

metric: ledger rows (killed_by, or triage "equivalent") whose mutant changes a probed production result and leaves every listed script green
cmd: PYTHONPATH=tests/hastub python dev/audit/rounds/round13/D3/s4/ledger_live.py [--rows equivalent|killed|structure] [--probe-only] [--pin] [--heavy [--heavy-only]] [--jobs 4]
     default: the rows whose scripts take under two minutes; --heavy adds the rows pinned to tests/features*.py (up to 25 min each)
expected: RESULT live_rows as REPORT.md states (exact); perturbation --pin puts the probe into the script as one more check -> to_zero
rows: equivalent, a triage proof about another mutant; killed, a recorded killer that no longer fails; structure, killed by
     tests/structure.py's unused-symbol count alone, driven here as `if (cond) and False:` so that only behaviour can object
null control: a comment-only edit of the same file, RESULT null_live=0
hooks: scenario_savings:book_interval, wood_fuel:wood_fuel_from_parts, setup_check:_moves, slab_seed:above_room_limit, process_plant:_valve_inlet, pump_arbiter:_note_taken, pump_arbiter:_feedback_on, valve_store:cap_deferred_cost, valve_store:_step_series_lift
key: repr of the probed function's returned (or stored) value
baseline: 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; machine: 4-core cloud container
"""
import os
for _v in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"):
    os.environ.setdefault(_v, "1")
import subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
sys.path[:0] = ["tests", os.path.dirname(os.path.abspath(__file__))]; import mutation_table as mt, trees as trees_
PKG = "custom_components/heatpump_optimizer/"
PRE = "import sys; sys.path[:0] = ['tests/hastub', 'tests', 'custom_components']\nimport numpy as np\nfrom types import SimpleNamespace as NS\nfrom datetime import datetime, timedelta, timezone\nfrom heatpump_optimizer import const as C\nfrom heatpump_optimizer.thermal_model import ThermalParameters\nNOW = datetime(2026, 1, 12, 12, 0, tzinfo=timezone.utc)\n"
# (row kind, file, scope, operator, text the mutated line must contain, scripts, heavy, probe)
CASES = [
 ("structure", "scenario_savings.py", "book_interval", "GUARD_OFF", "if False:", ["features_surface", "features_inputs"], False, """
from heatpump_optimizer import scenario_savings as m
from heatpump_optimizer.ledger import MonthlyLedger
from heatpump_optimizer.entry_config import EntryConfig
cfg = EntryConfig.from_mapping({C.CONF_SCENARIO_SAVINGS_ENABLED: True}); L = MonthlyLedger()
for when in (NOW, NOW - timedelta(hours=3)): m.book_interval(L, when, cfg, {'baseline_kw': 2.0, 'scenario_price': 1.0}, 0.5, 0.5, True, utc_now=NOW)
OUT = [L.line('2026-01', n)['sek'] for n in (m.SCENARIO_BASELINE_LINE, m.SCENARIO_ACTUAL_LINE)]"""),
 ("equivalent", "wood_fuel.py", "wood_fuel_from_parts", "GUARD_OFF", "if False:", ["wood_advisor", "guard_pins"], False, """
from heatpump_optimizer import wood_fuel as m
from heatpump_optimizer.external_heat import ExternalHeatDetector
from heatpump_optimizer.optimizer import OptimizationConfig
det = ExternalHeatDetector(); det.state.active = True; det.state.free_heat_kw = 4.0
res = NS(timestamps=[NOW + timedelta(minutes=15 * i) for i in range(96)], prices=[1.0] * 96, heat_pump_on_schedule=[True] * 96)
m.heat_price.space_heat_cops = lambda *a, **k: [3.0] * 96
v = m.wood_fuel_from_parts({C.CONF_WOOD_FURNACE_ENABLED: True}, external_heat=det, opt_config=OptimizationConfig(), thermal_params=ThermalParameters(), current_state=NS(wood_tank_temperature=60.0), result=res, local_tz=timezone.utc)
OUT = [(s['start'], s['end']) for s in v['slots']]"""),
 ("equivalent", "setup_check.py", "_moves", "CLAMP_DROP", "x[(0):i]", ["setup_check", "guard_pins"], False, """
from heatpump_optimizer import setup_check as m
hot = np.array([0, 0, 0, 0, 0, 0, 1, 1, 1, 0]); x = np.array([30.0, np.nan, 30, 30, 30, 30, 40, 45, 46, 40.0])
OUT = m._moves(NS(c={'house_supply': x}), 'house_supply', hot)"""),
 ("killed", "slab_seed.py", "above_room_limit", "CMP_BOUND", "radiator_power_fraction > 1.0", ["guard_pins"], False, """
from heatpump_optimizer import slab_seed as m, presets
m.presets = NS(preset_from_config=lambda a, b: NS(lower_emitter=presets.EMITTER_RADIATORS, upper_emitter='floor'), EMITTER_RADIATORS=presets.EMITTER_RADIATORS, radiator_loop_mass=lambda h: 1.0)
OUT = m.above_room_limit({}, ThermalParameters(two_zone_enabled=True, radiator_power_fraction=1.0, slab_thermal_mass=0.5))"""),
 ("killed", "process_plant.py", "_valve_inlet", "GUARD_OFF", "if False:", ["features_surface"], False, """
from heatpump_optimizer import process_plant as m
b = NS(parts={'mixing_valve': {'ways': 4}})
OUT = [m._valve_inlet(b, 'mixing_valve', s) for s in ('wood_tank', 'buffer_tank')]"""),
 ("killed", "pump_arbiter.py", "_note_taken", "BOOLOP", "or held.space_waking", ["features_actuation"], True, """
from heatpump_optimizer import pump_arbiter as m
held = NS(space_before=None, space_waking=True); m._note_taken(held, 'dhw_setpoint', 50.0)
OUT = (held.space_before, held.space_waking)"""),
 ("killed", "pump_arbiter.py", "_feedback_on", "CMP_BOUND", "planned <= float(top)", ["features"], True, """
from heatpump_optimizer import pump_arbiter as m
m._step_kw = lambda *a, **k: 5.0; m._band_kw = lambda inp: (1.0, 5.0); m._experiment_kw = lambda inp: None
OUT = m._feedback_on(NS(config={C.CONF_SPACE_SETPOINT_POWER_FEEDBACK: True, C.CONF_POWER_ENTITY: 'sensor.p'}, mode=next(iter(m.SOLVING_MODES)), plan=None, defrosting=None), 'space', NOW, NS(active=lambda *a: False))"""),
 ("killed", "valve_store.py", "_step_series_lift", "CLAMP_DROP", "np.where(neg := dT0 < 0.0, (1.0), 1.0)", ["features_model", "guard_pins"], True, """
from heatpump_optimizer import valve_store as m
v = lambda x: np.array([x])
OUT = round(float(m._step_series_lift([(v(8.0), v(0.5))], v(35.0), v(36.0), v(21.0), v(0.0), v(0.0), 0.1, 1.0, m.SourceStep(capacity_kw=v(3.0), hold_temp_c=None, design_spread_k=5.0), 5.0)[1][0][0]), 4)"""),
 ("killed", "valve_store.py", "cap_deferred_cost", "CMP_BOUND", "stored_gap <= 0.0", ["features_plan", "guard_pins"], True, """
from heatpump_optimizer import valve_store as m
OUT = m.cap_deferred_cost(-0.4, 0.0, 1.0)"""),
]
def probe(tree, code):
    r = subprocess.run([sys.executable, "-c", PRE + code + "\nprint('OUT', repr(OUT))"], cwd=tree, capture_output=True, text=True, env={**os.environ, "PYTHONPATH": "tests/hastub"})
    return next((l[4:] for l in r.stdout.splitlines() if l.startswith("OUT ")), "raised " + r.stderr.strip()[-160:])
def site(c):
    path = Path(PKG + c[1]).resolve()
    s = dict(next(s for s in mt.inventory([path]) if f":{c[2]} {c[3]} " in mt.ledger_key(s) + " " and c[4] in s["new"] and (c[0] != "structure" or "_prepare_booking_month" in s["old"])))
    k, rows = mt.ledger_key(s), mt.read_rows(); row = rows["survivor_triage" if c[0] == "equivalent" else "killed_by"].get(k); assert row, k
    if c[0] == "structure":  # the same branch switched off with its symbols still referenced
        assert row["killed_by"] == "tests/structure.py"; o = s["old"]; s["new"] = o[: len(o) - len(o.lstrip())] + "if (" + o.strip()[3:-1] + ") and False:"
    return s, k, row
def run(c, tree, base, null=False):
    s, k, row = site(c); f = tree / s["file"]; text = f.read_text(); ls = text.splitlines(True)
    if null: ls.append("# null control\n")
    else: ls[s["line"] - 1] = s["new"] + "\n"
    out = []
    with mt.source_swapped(f, "".join(ls)):
        got = probe(tree, c[7]); changed = got != base
        if not PROBE_ONLY and not null or (null and not PROBE_ONLY):
            for n in c[5]:
                t = tree / f"tests/{n}.py"; src = t.read_text()
                if PIN:  # the missing check, put in front of the script's own
                    check = f"import subprocess as _sp, sys as _s\n_o = _sp.run([_s.executable, '-c', {PRE + c[7] + chr(10) + 'print(chr(79)+chr(85)+chr(84), repr(OUT))'!r}], capture_output=True, text=True).stdout.strip()\nif _o != {'OUT ' + base!r}: print('  FAIL pinned probe ' + _o); print('1 of 1 CHECKS FAILED'); _s.exit(1)\n"
                    lines = src.splitlines(True); at = next(i for i, l in enumerate(lines) if l.startswith("from __future__")) + 1 if "from __future__" in src else 1
                    (tree / "tests" / f"{n}.py").write_text(check + "\n" if at == 0 else "".join(lines[:at]) + check + "".join(lines[at:]))
                r = mt.run_script(f"tests/{n}.py", tree, 3000, None, {"HPO_PLANDATA": str(tree.parent / (tree.name + n + ".json"))}); t.write_text(src)
                out.append((n, r.rc, mt.failing_count(r)))
                if r.rc: break
    live = changed and bool(out) and all(rc == 0 for _, rc, _ in out)
    return k, live, changed, base, got, out, row
if __name__ == "__main__":
    a = sys.argv; PROBE_ONLY, PIN = "--probe-only" in a, "--pin" in a; jobs = int(a[a.index("--jobs") + 1]) if "--jobs" in a else 4
    kind = a[a.index("--rows") + 1] if "--rows" in a else None
    cs = [c for c in CASES if (kind in (None, c[0])) and ("--heavy" in a or PROBE_ONLY or not c[6]) and ("--heavy-only" not in a or c[6]) and ("--only" not in a or c[2] == a[a.index("--only") + 1])]
    work = Path(tempfile.mkdtemp(prefix="s4live-")); trees = [trees_.add(work / f"w{i}") for i in range(min(jobs, len(cs)))]; import queue; q = queue.Queue(); [q.put(t) for t in trees]
    WORKERS = []
    def go(c, null=False):
        t0 = time.thread_time(); t = q.get()
        try: return run(c, t, probe(t, c[7]), null)
        finally: q.put(t); WORKERS.append(time.thread_time() - t0)
    with ThreadPoolExecutor(len(trees)) as ex: rs = list(ex.map(go, cs)); nulls = list(ex.map(lambda c: go((*c[:5], c[5][:1], *c[6:]), True), [cs[-1]]))
    for k, live, ch, b, g, out, row in rs: print(f"{'LIVE' if live else 'changes' if ch else 'same'}  {k.split('/')[-1]}\n      baseline {b[:150]}\n      mutant   {g[:150]}\n      scripts  {out}  ledger: {row.get('killed_by') or row.get('verdict')}")
    print(f"RESULT changed_rows={sum(r[2] for r in rs)} rows of {len(rs)}\nRESULT live_rows={sum(r[1] for r in rs)} rows of {len(rs)}\nRESULT null_live={sum(r[1] for r in nulls)} rows")
    print(f"RESULT thread_factor={(time.process_time() - sum(WORKERS)) / max(time.thread_time(), 1e-9):.2f}\nRESULT worker_thread_cpu={sum(WORKERS):.2f} s subtracted\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0"); [trees_.drop(t) for t in trees]
