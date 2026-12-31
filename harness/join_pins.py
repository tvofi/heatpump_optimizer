"""join_pins.py: each side's pins on the joined tree, whole and with that side's meaning taken out. cwd = the joined tree; edits only a copy of it."""
import concurrent.futures as cf, json, os, shutil, subprocess, sys, tempfile
P = "custom_components/heatpump_optimizer/"
FN = ["_r12_late4997_buffer_pins", "_r12_i2_over_batche_pins", "_brc_over_main_pins", "_r12_late_repairs_pins", "_r12_safety_s0_pins", "_r12_brc_engine_fix_pins",
      "_r12_slow_device_exact4_pins", "_r12_slow_device_last17_pins"]
M = [("null", "", "", ""),
     ("batch: hold bound back to 0.001 K", "dhw_charges.py", "left <= least_short + SHORTFALL_K", "left <= least_short + 1e-3"),
     ("batch: losses may add up", "dhw_charges.py", "left <= least_short + SHORTFALL_K", "left <= short + SHORTFALL_K"),
     ("batch: settled house without the bend", "valve_store.py", "bent(u, max(w - n, 0.1), c.bend) for u, w, n, c in zip(ua, water, node, circuits)", "u for u, w, n, c in zip(ua, water, node, circuits)"),
     ("batch: no combi heat stop in the arbiter", "pump_arbiter.py", "return None if inp.params is None or (stop", "return None if True or (stop"),
     ("batch: one store not counted as mixed", "emitter_learning.py", "(served.dhw > 0.0 and params.one_store) or", ""),
     ("late: frozen store reading not refused", "emitter_learning.py", " or cooling or store_frozen)", " or cooling)"),
     ("late: admission test not passed on", "thermal_learning.py", "            not self._store_admitted(split, since, CONF_BUFFER_TANK_TEMP_ENTITY),\n", "            False,\n"),
     ("late: live read off", "coordinator.py", "        if st is not None:\n            tp, seen", "        if False:\n            tp, seen"),
     ("late: list slot looked up", "coordinator.py", "if isinstance(eid := ctx._config.get(key), str) else None for key in LIVE_KEYS", "if (eid := ctx._config.get(key)) else None for key in LIVE_KEYS"),
     ("join: both levels from one probe", "arbiter_record.py", "    dhw, buffer = probe_readings(one_store, dhw, buffer, read_lower)\n", "    dhw = buffer = (buffer if buffer.ok_value is not None else dhw) if one_store else dhw\n"),
     ("join: no probe rule at all", "arbiter_record.py", "    dhw, buffer = probe_readings(one_store, dhw, buffer, read_lower)\n", ""),
     ("join: store kind out of the key", "coordinator.py", "dict(vars(st)), tp.one_store, tp.combi_read_lower_probe, seen)", "dict(vars(st)), tp.combi_read_lower_probe, seen)"),
     ("join: read_lower out of the key", "coordinator.py", "dict(vars(st)), tp.one_store, tp.combi_read_lower_probe, seen)", "dict(vars(st)), tp.one_store, seen)")]
RUN = ("import sys,json;sys.path[:0]=['tests/hastub','tests'];import guard_pins as g\nr={}\nfor f in %r:\n try: r.update(getattr(g,f)())\n except Exception as e: r[f+' raised '+type(e).__name__+': '+str(e)[:80]]=False\n"
       "print('@@'+json.dumps({'n':len(r),'bad':[k for k,v in r.items() if not v]}))") % FN
def go(m):
    name, f, a, b = m; d = tempfile.mkdtemp()
    try:
        for x in ("custom_components", "tests"): shutil.copytree(x, f"{d}/{x}", ignore=shutil.ignore_patterns("__pycache__", "golden", "mutation_ledger"))
        if f:
            t = open(f"{d}/{P}{f}").read()
            if t.count(a) != 1: return name, f"NOT APPLIED ({t.count(a)} sites)"
            open(f"{d}/{P}{f}", "w").write(t.replace(a, b))
        o = subprocess.run([sys.executable, "-c", RUN], cwd=d, capture_output=True, text=True, timeout=500, env={**os.environ, "OPENBLAS_NUM_THREADS": "1"})
        z = [x for x in o.stdout.splitlines() if x[:2] == "@@"]
        if not z: return name, "NO RESULT " + o.stderr[-200:]
        r = json.loads(z[0][2:]); return name, f"{r['n']} pins, {len(r['bad'])} fail" + "".join("\n      " + k for k in r["bad"])
    finally: shutil.rmtree(d)
with cf.ThreadPoolExecutor(3) as ex:
    for n, r in ex.map(go, M): print(f"{n}: {r}", flush=True)
