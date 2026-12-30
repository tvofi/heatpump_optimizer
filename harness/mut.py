import sys,os,subprocess,shutil
h=os.environ["HOME"]; H="custom_components/heatpump_optimizer/"
M={
"clamp":("thermal_model.py","max(0.0, float(external_heat_kw))","float(external_heat_kw)"),
"onegroup":("sysid.py","        if p.several_zones and p.nzone_active:\n            mass = sum(g","        if p.nzone_active:\n            mass = sum(g"),
"slabweight":("zone_groups.py","_weighted_sum_last(slab, zones.c_slab) / slab_mass if slab_mass > 0.0 else None","(_weighted_sum_last(slab, zones.c_slab) / slab_mass if slab.ndim > 1 else _weighted_sum_last(slab, zones.area_share)) if slab_mass > 0.0 else None"),
"stepsum":("zone_physics.py","    rise = np.einsum(\"kj,j->k\", gain_air, np.array(held))","    rise = np.array([sum(g * v for g, v in zip(row, held)) for row in gain_air.tolist()])"),
"noshare":("zone_physics.py","    q = shares[:, None] * total_heat\n","    q = np.maximum(shares, 0.1)[:, None] * total_heat\n"),
"metered":("zone_physics.py","    if limits is None:\n        return _Flows(q, stood, wood, refused)","    if limits is None:\n        return _Flows(0.9 * q, stood, wood, 0.1 * total_heat)"),
"diverter":("process_plant.py","    separate = not p.one_store","    separate = True"),
"refuse":("process_plant.py","return not p.dhw_enabled or p.one_store","return not p.dhw_enabled"),
"refuseall":("process_plant.py","return not p.dhw_enabled or p.one_store","return True"),
"ulp":("emitters.py","nameplate_ua(p) * (weight / total_w)","nameplate_ua(p) * (1.0 + 2.0**-50) * (weight / total_w)"),
"writeable":("valve_store.py","    weights.setflags(write=False)\n",""),
"uakey":("valve_store.py","np.array(ua, dtype=np.float64))\n    weights","np.full(len(ua), 0.3))\n    weights"),
}
n=sys.argv[1]; f,a,b=M[n]; t=f"{h}/w/m-{n}"
shutil.rmtree(t,ignore_errors=True); os.makedirs(t)
subprocess.run(f"cd {h}/w/fix && tar cf - --exclude=.git --exclude=__pycache__ . | tar xf - -C {t}",shell=True,check=True)
subprocess.run(f"cp {h}/w/fix/.git {t}/.git",shell=True,check=True)
p=f"{t}/{H}{f}"; s=open(p).read(); assert s.count(a)==1,(n,s.count(a)); open(p,"w").write(s.replace(a,b))
env=dict(os.environ,PYTHONPATH="tests/hastub",GOLDEN_MODE="drift",GOLDEN_REF="897ad68493c99734f24491af63b52992f74ad281",OMP_NUM_THREADS="1",OPENBLAS_NUM_THREADS="1",PYTHONDONTWRITEBYTECODE="1")
r=subprocess.run([sys.executable,"tests/features_surface.py"],cwd=t,env=env,capture_output=True,text=True)
out=r.stdout+r.stderr; open(f"{h}/w/logs/mut-{n}.log","w").write(out+f"\nrc={r.returncode}\n")
shutil.rmtree(t)
