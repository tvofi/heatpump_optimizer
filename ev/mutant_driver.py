import subprocess, sys, pathlib, os
W = pathlib.Path(os.environ["HOME"]) / "wt"
C = "custom_components/heatpump_optimizer/"
M = [
 ("M1-restore-off", C+"coordinator.py", "state.slab_temperature = await self.slab_keep.async_first_seed(dt_util.now(), state, _ctx_of(self)._thermal_params)", "state.slab_temperature = state.room_temperature + 1.0"),
 ("M2-seed-nostop", C+"coordinator.py", "self._pump_signals, loop_stopped)\n\n        # The lower", "self._pump_signals)\n\n        # The lower"),
 ("M3-judge-nostop", C+"coordinator.py", "room_temperature, self._pump_signals, loop_stopped)", "room_temperature, self._pump_signals)"),
 ("M4-unload-flush-off", C+"__init__.py", "        await coordinator.slab_keep.async_flush()\n", ""),
 ("M5-ahead-ignored", C+"slab_seed.py", "    if ahead or not isinstance", "    if not isinstance"),
 ("M6-age-lower-off", C+"slab_seed.py", "0.0 <= age_h <= KEPT", "age_h <= KEPT"),
 ("M7-no-relax", C+"slab_seed.py", "return zone_c + (slab_c - zone_c) * math.exp(-age_h / tau_h)", "return slab_c"),
 ("M8-zone-room", C+"slab_seed.py", "zone_c = state.lower_floor_temperature if params.two_zone_enabled else state.room_temperature", "zone_c = state.room_temperature"),
 ("M9-age-upper-off", C+"slab_seed.py", "0.0 <= age_h <= KEPT_MAX_AGE_TAU * tau_h", "0.0 <= age_h"),
 ("M10-noflow-off", C+"slab_seed.py", "    if stopped:\n        return REFUSED_NO_FLOW\n", ""),
 ("M11-lowerfloor-order", C+"coordinator.py", "            if not lower_floor.ok:\n                state.lower_floor_temperature = state.room_temperature\n            if seed is not None:\n                state.slab_temperature = seed\n            elif self.slab_keep.noted is None:\n                state.slab_temperature = await self.slab_keep.async_first_seed(dt_util.now(), state, _ctx_of(self)._thermal_params)\n",
  "            if seed is not None:\n                state.slab_temperature = seed\n            elif self.slab_keep.noted is None:\n                state.slab_temperature = await self.slab_keep.async_first_seed(dt_util.now(), state, _ctx_of(self)._thermal_params)\n            if not lower_floor.ok:\n                state.lower_floor_temperature = state.room_temperature\n"),
 ("M12-domain-off", C+"store.py", '    "slab_state": {"slab_c": _R, "at": _AT},\n', ""),
 ("M13-hourly-off", C+"slab_keep.py", "        if self.saved_at is None or not 0.0", "        if self.saved_at is None or False and not 0.0"),
]
only = sys.argv[1:]
for name, f, old, new in M:
    if only and name not in only: continue
    p = W / f; src = p.read_text()
    assert src.count(old) == 1, (name, src.count(old))
    p.write_text(src.replace(old, new))
    try:
        r = subprocess.run(["python3", "tests/features_surface.py"], cwd=W, env={**os.environ, "PYTHONPATH": "tests/hastub"}, capture_output=True, text=True, timeout=600)
        out = (r.stdout + r.stderr).strip().splitlines()
        fails = [l for l in out if "FAIL" in l][:4]
        print(f"MUTANT {name}: rc={r.returncode} {'KILLED' if r.returncode else 'SURVIVED'} | {out[-1] if out else ''}", flush=True)
        for l in fails: print("   ", l[:220], flush=True)
    finally:
        p.write_text(src)
