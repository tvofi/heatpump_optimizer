"""mut.py <pins|wide>: mutants of the joined tree's repairs, each in its own copy, judged by the scripts named."""
import os, shutil, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
H = os.environ["HOME"]; SRC = H + "/wt/head"; P = "custom_components/heatpump_optimizer/"
A, C, O, W, S, V, T, E, M, L, D, SH = (P + x + ".py" for x in ("pump_arbiter", "coordinator", "off_restore", "wood_fuel", "scenario_offer", "valve_store", "thermal_learning", "emitter_learning", "emitters", "slab_seed", "worker_pipe", "setup_history"))
MU = {
 "clean": None,
 "33 loop not capped": (A, "for v in (_heat_ceiling_c(inp.config), _combi_heat_stop_c(inp)) if v is not None]", "for v in (_heat_ceiling_c(inp.config),) if v is not None]"),
 "33 stop never": (A, 'if not getattr(inp.params, "combi_store_limited", False):', "if True:"),
 "33 not in the level map": (A, "math.inf if stop_c is None else stop_c)", "math.inf)"),
 "33 not in the hold": (A, "ceiling = _heat_ceiling_c(inp.config) if stop_c is None else min(_heat_ceiling_c(inp.config), stop_c)", "ceiling = _heat_ceiling_c(inp.config)"),
 "33 return offset dropped": (A, "return None if stop is None else _as_target(inp.config, stop)", "return stop"),
 "39 one level for a combi store gone": (C, "            if ctx._thermal_params.combi_tank_active:\n                buf = dhw = buf if buf is not None else dhw\n", ""),
 "39 combi takes hot water first": (C, "buf = dhw = buf if buf is not None else dhw", "buf = dhw = dhw if dhw is not None else buf"),
 "39 live reads dropped": (C, "st = replace(st, **live) if live else st", "st = st"),
 "39 outdoor dropped": (C, ', ("outdoor_temperature", out_r.value if out_r.ok else None)', ""),
 "39 stale tank used": (C, "rdr.read(CONF_BUFFER_TANK_TEMP_ENTITY).ok_value, rdr.read(CONF_DHW_TEMP_ENTITY).ok_value\n            if ctx", "rdr.read(CONF_BUFFER_TANK_TEMP_ENTITY).value, rdr.read(CONF_DHW_TEMP_ENTITY).value\n            if ctx"),
 "39 stale room used": (C, "room_r.value if room_r.ok else None", "room_r.value"),
 "39 stale outdoor used": (C, "out_r.value if out_r.ok else None", "out_r.value"),
 "51 no save per key": (O, "                if held.armed != was:\n                    await _save(held)\n", ""),
 "54 full step credit": (W, "out[i] += rate * max(0.0, overlap) / step_s", "out[i] += rate if overlap > 0 else 0.0"),
 "60 no bounds": (S, " or (lim is not None and not lim[0] <= v <= lim[1])", ""),
 "60 bound back to 1000": (S, "_MAX_LTS_PRICE: Final = 100000.0", "_MAX_LTS_PRICE: Final = 1000.0"),
 "shift: loop_still False in the coordinator": (C, "loop_still=circulation.flow_of(self) is not None", "loop_still=False"),
 "shift: learner drops loop_still": (T, "now_h, loop_still=loop_still)", "now_h)"),
 "shift: age always renewed": (V, "        if regulating or lb >= active:", "        if True:"),
 "shift: sticky again": (V, "        if not regulating and lb <= 0.0:", "        if False:"),
 "shift: no warm-up": (V, "VALVE_PROBE_WARMUP_H = 0.25", "VALVE_PROBE_WARMUP_H = 0.0"),
 "shift: flow meter not asked": (M, "    return bool(flow.ok and val is not None and val < LOOP_MIN_FLOW_KG_S)", "    return False"),
 "lift: shortcut ignores the end": (V, "(tank_c >= lift_c) & (t_end >= lift_c) & (t_end >= floor_c)", "(tank_c >= lift_c)"),
 "lift: shortcut not averaged": (V, "[circuit_total([q + zero] * n_sub) / n_sub for q, _ in circuits]", "[q + zero for q, _ in circuits]"),
 "lift: one substep for a capped source": (V, "max(2 if capped else 1,", "max(1,"),
 "lift: factor 4 to 2.5": (V, "(4.0 if capped else 2.5)", "2.5"),
 "learner: store draws not frozen": (T, "            not self._store_admitted(split, since, CONF_BUFFER_TANK_TEMP_ENTITY),\n", ""),
 "learner: unconfirmed store kept": (E, "and isinstance(confirmed, bool) and (confirmed or metered)", "and isinstance(confirmed, bool)"),
 "buffer: no anchor on load": (T, "(_buffer_load_key(self, stored, params), ", '("buffer_cooling_rate", '),
 "buffer: old store without an anchor kept (the repair of finding 1)": (T, "    if _anchor_moved(stored, BUFFER_VOLUME_ANCHOR_KEY, _buffer_volume_anchor(params), stored.get(\"buffer_cooling_samples\")):\n        _LOGGER", "    if BUFFER_VOLUME_ANCHOR_KEY in stored and _anchor_moved(stored, BUFFER_VOLUME_ANCHOR_KEY, _buffer_volume_anchor(params), None):\n        _LOGGER"),
}
mode = sys.argv[1]; only = [x for x in MU if not sys.argv[2:] or any(a in x for a in sys.argv[2:]) or x == "clean"]
X = ["guard_pins"] if mode == "pins" else ["features_actuation", "features_inputs"]
def job(n):
    d = f"{H}/m/{mode}-{list(MU).index(n)}"; shutil.rmtree(d, ignore_errors=True); shutil.copytree(SRC, d, symlinks=True, ignore=shutil.ignore_patterns(".git", "__pycache__", "node_modules"))
    if MU[n]:
        f, a, b = MU[n]; t = open(f"{d}/{f}").read()
        if t.count(a) != 1: shutil.rmtree(d); return n, [f"NOT APPLIED ({t.count(a)} matches)"]
        open(f"{d}/{f}", "w").write(t.replace(a, b))
    out = []
    for x in X:
        r = subprocess.run([sys.executable, f"tests/{x}.py"], cwd=d, env=dict(os.environ, PYTHONPATH="tests/hastub", OMP_NUM_THREADS="1", OPENBLAS_NUM_THREADS="1"), capture_output=True, text=True)
        o = (r.stdout + r.stderr).splitlines(); f = [l.strip()[:130] for l in o if l.lstrip().startswith("FAIL")]
        out.append((x, "rc", r.returncode, "fails", len(f), f[:3], "" if r.returncode in (0, 1) and (f or not r.returncode) else o[-1:]))
    shutil.rmtree(d); return n, out
with ThreadPoolExecutor(int(os.environ.get("MJ", "2"))) as ex:
    for n, o in ex.map(job, only): print(n, "->", o, flush=True)
