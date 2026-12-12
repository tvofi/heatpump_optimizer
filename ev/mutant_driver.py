import subprocess, sys, pathlib
R = pathlib.Path(sys.argv[1]); P = R/"custom_components/heatpump_optimizer/coordinator.py"
orig = P.read_text()
A = "            if not lower_floor.ok:\n                state.lower_floor_temperature = state.room_temperature\n            if seed is not None:"
assert orig.count(A) == 1
muts = {
 "M1 absent-path lower-floor assignment -> pass": orig.replace(A, "            if not lower_floor.ok:\n                pass\n            if seed is not None:"),
 "M2 (prev M11) assignment moved after slab restore": orig.replace(A, "            if seed is not None:").replace(
   "                state.slab_temperature = await self.slab_keep.async_first_seed(dt_util.now(), state, _ctx_of(self)._thermal_params)\n",
   "                state.slab_temperature = await self.slab_keep.async_first_seed(dt_util.now(), state, _ctx_of(self)._thermal_params)\n            if not lower_floor.ok:\n                state.lower_floor_temperature = state.room_temperature\n",1),
}
S = R/"custom_components/heatpump_optimizer/slab_seed.py"; so = S.read_text()
Z = "    zone_c: float = state.lower_floor_temperature if params.two_zone_enabled else state.room_temperature"
assert so.count(Z) == 1
smuts = {"M3 kept() zone always room": so.replace(Z, "    zone_c: float = state.room_temperature"),
         "M4 kept() zone always lower floor": so.replace(Z, "    zone_c: float = state.lower_floor_temperature")}
def run():
    r = subprocess.run([sys.executable, "tests/features_surface.py"], cwd=R, env={"PYTHONPATH":"tests/hastub","PATH":"/opt/hpo/venv-ci/bin:/usr/bin:/bin","OPENBLAS_CORETYPE":"Haswell"}, capture_output=True, text=True)
    out = r.stdout + r.stderr
    tail = [l for l in out.splitlines() if "FEATURE CHECKS" in l or "FAIL" in l][-4:]
    return r.returncode, tail
try:
    for name, txt in muts.items():
        assert txt != orig; P.write_text(txt); rc, t = run(); P.write_text(orig)
        print(name, "KILLED" if rc else "SURVIVED", rc, t, flush=True)
    for name, txt in smuts.items():
        assert txt != so; S.write_text(txt); rc, t = run(); S.write_text(so)
        print(name, "KILLED" if rc else "SURVIVED", rc, t, flush=True)
finally:
    P.write_text(orig); S.write_text(so)
rc, t = run(); print("HEAD", rc, t)
