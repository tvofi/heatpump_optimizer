import json,os
H=os.path.expanduser("~"); R=H+"/rerun-D9-1"
d=json.load(open(H+"/FINDINGS.json"));d=d if isinstance(d,list) else d.get("findings",d)
P="PYTHONPATH=tests/hastub python3 "
B="dev/audit/rounds/round13/D9/"
s1=P+B+"s1/";t1=P+B+"s1-twin/";t2="PYTHONPATH=tests/hastub python3 -u "+B+"s2-twin/"
G="gil_hold.py --repeats 2 --only winter_single_dhw,winter_two_zone_dhw,wood_coil,dhw_build_store_program,whatif_reference_days,two_zone_dhw_48h"
NM="name_match_loop.py"
# id: (run, perturb, null, metric)
m={
"D9-s1-01":(s1+"prefill_flow.py",None,None,"n2000_t10.loop_hold_pi_ms_at_F5"),
"D9-s1-02":(s1+"solve_cpu.py --group tank --jobs 1",None,s1+"""cycle_cost.py --fixture synthetic --heat --set 'mixing_valve_mode="manual"' --set buffer_tank_volume=500.0""","tank.l35.cpu_pi_s_at_F5"),
"D9-s1-03":(s1+"solve_cpu.py --group coil --jobs 1",None,None,"coil.wood_coil_start_stop.cpu_pi_s_at_F5"),
"D9-s1-04":(s1+"cycle_cost.py --fixture owner --cycles 16",s1+"cycle_cost.py --fixture owner --cycles 16 --set price_tiles_enabled=false",None,"solver_cpu_per_cycle_max_pi_s_at_F5"),
"D9-s1-71":(t1+"wood_valved_cost.py",t1+"wood_valved_cost.py --perturb horizon_6h",t1+"wood_valved_cost.py --perturb null_direct","valve_storage_small_tank_proc_ms"),
"D9-s1-72":(t1+"solves_per_cycle.py",None,None,"max_row_pi_s"),
"D9-s1-73":(t1+NM+" --perturb entities_300",t1+NM,t1+NM+" --perturb null_humidity","max_gap_ms"),
"D9-s1-74":(t1+G,None,t1+NM+" --perturb null_humidity","baseline_worst_max_gap_ms"),
"D9-s1-75":(t1+"open_meteo_scan.py --perturb scale_10x",t1+"open_meteo_scan.py",t1+"open_meteo_scan.py --perturb null_empty","loop_thread_ms"),
"D9-s1-76":(t1+"sse_per_gradient.py --only winter_single_dhw,horizon_48h",t1+"sse_per_gradient.py --only winter_single_dhw",t1+"sse_per_gradient.py --only horizon_6h","max_dhw_build_total_cpu_ms"),
"D9-s1-77":(t1+"unreached_solves.py --perturb cap_repair_35l",t1+"unreached_solves.py",t1+"unreached_solves.py --perturb cap_repair_cold","max_opt_pi_s"),
"D9-s2-71":(t2+"h_payload.py --mode full --months 24 --rooms 32 --stale-inputs",t2+"h_payload.py --mode full --months 24 --rooms 32 --stale-inputs --exclude-savings-months",None,"rec_attrs_compact"),
"D9-s2-72":(t2+"h_rss.py --mode coord --fixture owner --cycles 2",t2+"h_rss.py --mode coord --fixture owner --no-solve --cycles 2",None,"ru_maxrss_mib"),
}
assert set(m)=={f["id"] for f in d}, set(m)^{f["id"] for f in d}
for f in d:
    i=f["id"];run,p,n,met=m[i]
    def tee(c,arm): return f"set -o pipefail; {c} | tee {R}/out/{i}.{arm}.log"
    j={"run":tee(run,"main"),"metric":met,"tolerance":f["evidence"]["tolerance"]}
    if p: j["perturb"]=tee(p,"perturb")
    if n: j["null"]=tee(n,"null")
    f["judge_batch"]=j
def dump(name,ids): json.dump([f for f in d if f["id"] in ids],open(R+"/"+name,"w"),indent=1)
dump("INPUT.json",set(m))
dump("IN-1.json",{"D9-s1-01","D9-s1-02","D9-s1-03","D9-s1-04","D9-s1-71","D9-s1-72","D9-s1-73"})
dump("IN-2.json",{"D9-s1-74","D9-s1-75","D9-s1-76","D9-s1-77"})
dump("IN-3.json",{"D9-s2-71","D9-s2-72"})
