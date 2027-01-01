"""verify-D14-2 / D14-s3-02, 03, 04, 76, 77, 78 (own harness), all through tests/replay.py on the first 12 h of synthetic-dhw-only.json.
Run: cd <audit tree>; PYTHONPATH=tests/hastub python3 $HOME/verify-D14-2/v_replay.py
(V_FX=install-away V_HOURS=2 runs the same on the recorded install; its replay is heavier.)
02 metric: readings any reader marks stale, as shipped minus with the reader's fallback clock set to the replay's (no age computed here).
03 metric: cycles whose closed mean (cycle_draw) differs from my own integral of the recorded meter by >0.01 kW, and listener calls.
78 metric: Store loads and saves that ran in the replay, and spawns FakeHass closed.
04/76/77: truth tables on the pure invariants, built here."""
import os
for v in ("OMP_NUM", "OPENBLAS_NUM", "MKL_NUM", "NUMEXPR_NUM", "VECLIB_MAXIMUM"): os.environ.setdefault(v + "_THREADS", "1")
import sys, json, pathlib, subprocess, tempfile, collections, logging, io, contextlib
from datetime import timedelta
R = pathlib.Path.cwd(); sys.path[:0] = [str(R / x) for x in ("tests/hastub", "tests", "custom_components")] + [str(R)]
FX, HRS = os.environ.get("V_FX", "synthetic-dhw-only"), float(os.environ.get("V_HOURS", "12"))
def child(arm):
    os.environ["HPO_PLANDATA"] = tempfile.mkdtemp(); logging.disable(logging.CRITICAL)
    with contextlib.redirect_stdout(io.StringIO()): import stress, replay  # noqa
    import harness
    from homeassistant.util import dt as du
    from homeassistant.helpers import storage
    from heatpump_optimizer import inputs, cycle_draw
    C = collections.Counter(); who = collections.Counter()
    ru = inputs.InputReader._utcnow
    def utcnow(s):
        if not callable(s._now):
            C["fallback_clock_reads"] += 1
            if arm == "frozen": return du.utcnow()
        return ru(s)
    inputs.InputReader._utcnow = utcnow
    rg = inputs.InputReader._age_gate
    def gate(s, r, st):
        rg(s, r, st)
        if r.problem == "stale":
            C["stale"] += 1; f = sys._getframe(1)
            while f.f_code.co_filename.endswith("inputs.py"): f = f.f_back
            who[pathlib.Path(f.f_code.co_filename).stem] += 1
    inputs.InputReader._age_gate = gate
    fx = json.loads((R / f"tests/replay/{FX}.json").read_text()); a = replay._ts(fx["window"]["start"]); fx["window"]["end"] = (a + timedelta(hours=HRS)).isoformat()
    ent = {**fx["entry"]["data"], **fx["entry"]["options"]}.get("heat_pump_power_entity"); rows = [(replay._ts(r[0]), replay._num(r[1])) for r in fx["states"].get(ent, [])]
    def mean(x, y):
        n = d = 0.0
        for i, (t, v) in enumerate(rows):
            s, e = max(x, t), min(y, rows[i + 1][0] if i + 1 < len(rows) else y)
            if e > s and v is not None: n += v * (e - s).total_seconds(); d += (e - s).total_seconds()
        return n / d if d else None
    rc = cycle_draw.CycleDraw.close; last = [None]
    def close(s, at, kw):
        rc(s, at, kw)
        if last[0] is not None and last[0] < at:
            m = mean(last[0], at); C["closed"] += 1; C["closed_wrong"] += m is not None and s.closed is not None and abs(m - s.closed) > .01
        last[0] = at
    cycle_draw.CycleDraw.close = close
    for n in ("async_load", "async_save"):
        r = getattr(storage.Store, n)
        def w(s, *a, _r=r, _n=n, **k): C["store_" + _n] += 1; return _r(s, *a, **k)
        setattr(storage.Store, n, w)
    rt = harness.FakeHass.async_create_task
    def task(s, coro, *a, **k): C["closed_spawns"] += 1; return rt(s, coro, *a, **k)
    harness.FakeHass.async_create_task = task
    p = pathlib.Path(tempfile.mkdtemp()) / f"{FX}.json"; p.write_text(json.dumps(fx))
    with contextlib.redirect_stdout(io.StringIO()): res = replay.run_fixture(p, None)
    print(f"RESULT {arm} {dict(C)} stale_by={dict(who)} offenders={ {k: v for k, v in res['counts'].items() if v and k != 'cycle_cost'} }")
if __name__ == "__main__":
    if sys.argv[1:]: child(sys.argv[1]); sys.exit()
    ps = [subprocess.Popen([sys.executable, __file__, a], env=dict(os.environ, HASTUB_TZ="Europe/Stockholm"), stderr=subprocess.PIPE, text=True) for a in ("shipped", "frozen")]
    for p in ps:
        e = p.communicate()[1]
        if p.returncode: print("CHILD FAILED", e[-1500:])
    with contextlib.redirect_stdout(io.StringIO()): import stress, replay  # noqa
    from heatpump_optimizer.const import HEAT_PUMP_ACTION_STATES as HS
    rec = lambda **k: dict(dict(entity_id="sensor.x", available=True, state=None, attributes={}, device_class=None, state_class=None, unit=None, options=None), **k)
    D = replay.thermal_defaults()
    miss = [d for d in D if replay.inv_no_default([rec(device_class="temperature", state=d)], D, [d * 1.8 + 32])]; ok = [d for d in D if replay.inv_no_default([rec(device_class="temperature", state=d)], D, [d])]
    print(f"RESULT 04 defaults={D}: read in degF and flagged={len(miss)}; read in degC and flagged={len(ok)}")
    T = {s: len(replay.inv_agreement([rec(entity_id="sensor.h", key="heat_pump_action", state=s)], True)) for s in ("off", "idle")}
    T |= {"climate_" + s: len(replay.inv_agreement([rec(entity_id="climate.x", state="heat", attributes={"hvac_action": s})], True)) for s in ("off", "idle")}
    print(f"RESULT 76 flagged while the plan draws: {T}; idle a published state={'idle' in HS}")
    T["power_zero"] = len(replay.inv_agreement([rec(entity_id="sensor.h", key="heat_pump_action", state="idle", attributes={"power_kw": 0.0})], True, 2.0))
    print(f"RESULT 76 idle with power_kw 0 while the plan draws 2 kW, flagged={T['power_zero']} (the sibling power check)")
    U = replay.units_table(); print("RESULT 77 flagged by unit:", {u: len(replay.inv_unit([rec(device_class="monetary", unit=u, state=1.0)], U)) for u in ("SEK", "EUR", "XYZ", "kWh", "EU", None)})
    print(f"RESULT load1={os.getloadavg()[0]:.2f}\nRESULT thread_factor=1.0 (counts only)")
