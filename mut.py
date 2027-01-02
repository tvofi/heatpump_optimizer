"""mut.py <worktree> <shard> <shards>: one-place changes of this range's production lines; each is run against guard_pins' and features_model's own verdicts"""
import subprocess,sys,os,re
W,SH,NS=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); C=W+"/custom_components/heatpump_optimizer/"
M=[("slab error gone","emitter_learning.py"," + slab_kwh ** 2)",")"),
("draw kept with the window","emitter_learning.py","lr._store_win = lr._draw_kw = None","lr._store_win = None"),
("water bound gone","emitter_learning.py","min(sp.configured_loss_kw_per_k * s.house_loss_scale * max(0.0, rooms[k] - s.outdoor_c), float(lr.scales[k]) * draws[k][1])","sp.configured_loss_kw_per_k * s.house_loss_scale * max(0.0, rooms[k] - s.outdoor_c)"),
("loop answer read for groups","emitters.py"," and not p.nzone_active else -1]"," else -1]"),
("loop answer ignored","emitters.py","floor_slabs(p)[0 if p.floor_return_loop == LOOP_UPPER","floor_slabs(p)[0 if False"),
("answer kept in one zone","emitters.py","answer if two_zone and (","answer if ("),
("upper merges the lower's","emitters.py","+ 0.3 * held","+ 0.3 * state.slab_temperature"),
("a loop on any floor","setup_history.py","if params.floor_return_loop == LOOP_UPPER:","if False:"),
("defrost window unread","thermal_learning.py","defrosted = self._ports.defrost_window().peek(dt_util.now()).any_defrost or bool(","defrosted = bool("),
("defrost signal unread","thermal_learning.py",".any_defrost or bool(self._ports.signals().defrosting)\n        return valve",".any_defrost\n        return valve"),
("defrost folded","valve_store.py","None if defrosted else outlet.ok_value","outlet.ok_value"),
("cap by any slab","valve_store.py",'g.emitter_kind == "slab" and not g.bypasses_valve','g.emitter_kind == "slab"'),
("cap by the house","valve_store.py","if p.nzone_active\n                 else any(","if False\n                 else any("),
("coarse small tank","zone_physics.py","max(valve_ua(p), nameplate_ua(p))","valve_ua(p)"),
("limit gone","slab_seed.py","return return_c - room_c > SLAB_SEED_MAX_ABOVE_ROOM_K","return False"),
("question for one zone","config_flow.py","bool(c.get(CONF_FLOOR_RETURN_TEMP_ENTITY)) and not _single_zone(c)","bool(c.get(CONF_FLOOR_RETURN_TEMP_ENTITY))"),
("return zone dropped","topology.py",'return {"return_zone": "upper_zone"} if','return {} if')]
E={**os.environ,"PYTHONPATH":W+"/tests:"+W+"/tests/hastub","OMP_NUM_THREADS":"1","OPENBLAS_NUM_THREADS":"1"}
def run(t):
    r=subprocess.run([sys.executable,f"tests/{t}.py"],cwd=W,env=E,capture_output=True,text=True); return r.returncode,[l.strip()[:150] for l in (r.stdout+r.stderr).splitlines() if l.strip().startswith("FAIL") or "Error:" in l][:2]
M=[m for m in M if m[0] not in("slab error gone","draw kept with the window")]
for n,f,a,b in M[SH::NS]:
    s=open(C+f).read(); c=s.count(a)
    if c!=1: print(n,"NOMATCH",c,flush=True); continue
    open(C+f,"w").write(s.replace(a,b))
    try:
        for t in("guard_pins","config_flow_steps" if f=="config_flow.py" else "features_surface","features_model"):
            rc,w=run(t)
            if rc: break
        print(n,"| KILLED by "+t if rc else "| ALIVE",w,flush=True)
    finally: open(C+f,"w").write(s)
